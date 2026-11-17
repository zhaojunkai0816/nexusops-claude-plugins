#!/usr/bin/env python3
"""proof_pack.py —— 重构证明判定计算器（refactor 插件）

从原始证据文件按固定规则计算每个单元的判定（PROVEN / PARTLY PROVEN /
NOT PROVEN）。**脚本算判定，不信模型口算**：测试计数从 JUnit XML 解析，
新旧输出比对逐字节执行，老侧零改动用 git 复核——模型手填的计数不作数。

用法:
    python3 proof_pack.py <工作区根> <name>

输入（均在 .claude/refactor/<name>/ 下，路径相对该目录）:

  evidence/test-runs.json —— 全部测试运行的账本（执行序产生，一次写就）:
    {
      "date": "YYYY-MM-DD",
      "legacy": {"ran": true, "how": "老侧怎么跑的一句", "why": ""},
      "suites":    [{"unit": "U01", "name": "单元测试", "command": "mvn test",
                     "junit": ["evidence/U01/surefire"], "log": ["evidence/U01/run.log"],
                     "skippedReason": "", "note": ""}],
      "canaries":  [{"unit": "U01", "change": "改坏了什么",
                     "junit": ["evidence/canary/U01"], "log": []}],
      "comparisons": [{"unit": "U01", "cases": "evidence/comparisons/U01/dev-cases.json"}]
    }
    junit 路径是文件或目录（目录取 *.xml），相对 <name>/ 目录。

  cases JSON 文件（comparisons 引用；路径相对该 cases 文件所在目录）:
    {"cases": [{"id": "D01", "title": "...", "legacy": "legacy/D01/out.txt",
                "new": "new/D01/out.txt", "mask": ["正则"],
                "approvedDifference": "", "note": ""}],
     "leftOut": ["F17: 老侧拒绝（原因）"],
     "approvedInputs": {"F23": "批准理由"}}

  evidence/baseline.json —— 老仓锚（S5 记，S7 复核）:
    {"repos": [{"key": "REPO_PTY_PCX", "fallback": "pty-pcx", "head": "<sha>"}]}

  UNITS.md —— 进度台账（表行: | Unit | 文件集 | 状态 | 判定 | 提交 | 轮次 |；
    文件集逗号分隔，相对新树根 refactor-output/<name>/）

  BUSINESS_RULES.md —— 规则卡片（P0 背书检查；uplift 无此文件则跳过该检查）
  evidence/rule-trace.json —— trace_rules.py 产物；缺失时自动重算

判定规则（固定，写入输出）:
  1. suite: 执行 0 条 / 有失败 / 无结果文件 → NOT PROVEN
  2. canary: 缺失 → 最高 PARTLY；跑了但 0 失败（测试盯不住改坏）→ NOT PROVEN
  3. 比对: 未批准差异 > 0 → NOT PROVEN；transform/reimagine 未做比对 → 最高 PARTLY
  4. P0: 任一条无「执行且通过」的测试背书 → NOT PROVEN（P1/P2 缺口只列出不降档）
  5. 老侧: 任一仓脏/HEAD 变化/解析不到 → 全部 NOT PROVEN；无 baseline.json → 最高 PARTLY
  6. 台账: proven 单元哈希后有新提交或新树出现计划外文件 → 对应单元 NOT PROVEN；
     UNITS.md 不可解析 → 最高 PARTLY
  7. legacy.ran=false → 最高 PARTLY（trace 型证明）
  8. 单元判定取其全部检查的最坏档；无任何单元 → NOT PROVEN

输出: VERIFICATION.md + VERIFICATION.json（<name>/ 下）
退出码: 0 = 全部 PROVEN 且工作区检查干净；1 = 存在未 PROVEN；2 = 输入缺失。

纯 stdlib。工具脚本（主动调用），失败如实报错，不适用 hook 静默红线。
"""

import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import trace_rules  # noqa: E402  规则追踪复用同一实现

MASK_TOKEN = "␀MASK␀"
SEVERITY = {"PROVEN": 0, "PARTLY PROVEN": 1, "NOT PROVEN": 2}


# ---------- 输入解析 ----------


def read_json(path: Path):
    """读 JSON 文件；文件缺失返回 None，结构损坏抛 ValueError。"""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"proof_pack: JSON 解析失败 {path}: {e}")
        return None


def parse_units_md(path: Path):
    """UNITS.md → [{unit, files, status, verdict, commit}]；解析失败返回 None。"""
    if not path.exists():
        return None
    rows = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 5 or cells[0] in ("Unit", "单元", ":---", "---"):
            continue
        if set(cells[0]) <= {":", "-", " "}:
            continue
        files = [f.strip() for f in re.split(r"[,，;；]", cells[1]) if f.strip()]
        rows.append(
            {
                "unit": cells[0],
                "files": files,
                "status": cells[2].lower(),
                "verdict": cells[3].upper(),
                "commit": cells[4],
            }
        )
    return rows or None


def parse_track(intent_md: Path) -> str:
    """INTENT.md 的「轨：transform」行 → uplift|transform|reimagine|unknown。"""
    if not intent_md.exists():
        return "unknown"
    m = re.search(
        r"轨[:：]\s*(uplift|transform|reimagine)",
        intent_md.read_text(encoding="utf-8", errors="replace"),
        re.IGNORECASE,
    )
    return m.group(1).lower() if m else "unknown"


# ---------- JUnit 与比对 ----------


def junit_dir_stats(path: Path):
    """文件或目录（*.xml）→ {files:[...], total, failures, errors, skipped}。"""
    xmls = sorted(path.glob("*.xml")) if path.is_dir() else ([path] if path.exists() else [])
    stats = {"files": [str(x) for x in xmls], "total": 0, "failures": 0, "errors": 0, "skipped": 0}
    import xml.etree.ElementTree as ET

    for x in xmls:
        try:
            root = ET.parse(x).getroot()
        except ET.ParseError:
            stats["errors"] += 1
            continue
        for tc in root.iter("testcase"):
            stats["total"] += 1
            for child in tc:
                tag = child.tag.lower()
                if tag == "skipped":
                    stats["skipped"] += 1
                elif tag == "failure":
                    stats["failures"] += 1
                elif tag == "error":
                    stats["errors"] += 1
    return stats


def mask_text(text: str, masks):
    """按给定正则遮罩文本中的噪声片段（非法正则跳过，不中断）。"""
    for m in masks or []:
        try:
            text = re.sub(m, MASK_TOKEN, text)
        except re.error:
            pass
    return text


def compare_cases(cases_path: Path):
    """一个 cases 文件 → {total, diff, approved, cases:[...]}。路径相对该文件目录。"""
    base = cases_path.parent
    data = read_json(cases_path) or {}
    approved_inputs = data.get("approvedInputs") or {}
    out = {"file": str(cases_path), "total": 0, "diff": 0, "approved": 0, "detail": []}
    for c in data.get("cases", []):
        out["total"] += 1
        rec = {"id": c.get("id"), "result": "identical", "reason": ""}
        lid, nid = c.get("legacy"), c.get("new")
        lp, np_ = (base / lid if lid else None), (base / nid if nid else None)

        def read(p):
            if p is None or not p.exists():
                return None
            return p.read_bytes().decode("utf-8", errors="replace")

        old, new = read(lp), read(np_)
        case_approved = bool(c.get("approvedDifference")) or c.get("id") in approved_inputs
        if old is None or new is None:
            rec["result"], rec["reason"] = "missing", "输出文件缺失（两侧都应有，空输出存空文件）"
        else:
            mo, mn = mask_text(old, c.get("mask")), mask_text(new, c.get("mask"))
            if mo != mn:
                rec["result"] = "differs"
        if rec["result"] in ("differs", "missing"):
            if case_approved:
                rec["result"] = "approved"
                rec["reason"] = c.get("approvedDifference") or approved_inputs.get(c.get("id"), "")
            else:
                out["diff"] += 1
        elif rec["result"] == "approved":
            pass
        if rec["result"] == "approved":
            out["approved"] += 1
        out["detail"].append(rec)
    out["leftOut"] = data.get("leftOut", [])
    return out


# ---------- 老侧零改动与 git ----------


def resolve_legacy(root: Path, key: str, fallback: str):
    """与 resolve_legacy.sh 同序：环境变量 → 机器私有配置 KEY → ../fallback。返回 Path 或 None。

    机器私有配置优先 project.local.yaml 的 nexusops.env，回退旧 project.local（KEY=value）。
    """
    env_val = os.environ.get(key)
    if env_val:
        p = Path(env_val).expanduser()
        if p.is_dir():
            return p.resolve()
        return None
    value = _read_private_key(root, key)
    if value:
        p = Path(value).expanduser()
        return p.resolve() if p.is_dir() else None
    cand = root.parent / fallback
    return cand.resolve() if cand.is_dir() else None


def _read_private_key(root: Path, key: str):
    """读机器私有配置的单个 KEY：优先 project.local.yaml 的 nexusops.env，回退旧 project.local。"""
    yaml_file = root / "project.local.yaml"
    if yaml_file.exists():
        try:
            import yaml

            data = yaml.safe_load(yaml_file.read_text(encoding="utf-8"))
            env = (data.get("nexusops") or {}).get("env") if isinstance(data, dict) else None
            if isinstance(env, dict) and key in env:
                return str(env[key])
        except Exception:
            pass
        return None
    legacy = root / "project.local"
    if legacy.exists():
        for line in legacy.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if line.startswith("#") or not line:
                continue
            m = re.match(rf"{re.escape(key)}\s*=(.+)$", line)
            if m:
                val = m.group(1).strip().strip("\"'")
                return val or None
    return None


def git(args, cwd):
    """跑 git 子命令并返回 (returncode, stdout, stderr)；超时/缺失按失败元组返回。"""
    try:
        r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, timeout=60)
        return (r.returncode, r.stdout.strip(), r.stderr.strip())
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as e:
        return (1, "", str(e))


# ---------- 判定组装 ----------


class Unit:
    """证明单元：收集封顶原因并按最严档位得出 PROVEN / PARTLY PROVEN / NOT PROVEN。"""

    def __init__(self, name):
        self.name = name
        self.reasons = []  # [(severity_label, 原因)]

    def add(self, label, reason):
        """追加一条封顶原因。"""
        self.reasons.append((label, reason))

    def cap(self, label, reason):
        """封顶入口（当前与 add 同语义，保留独立命名便于调用方表达意图）。"""
        self.add(label, reason)

    @property
    def verdict(self):
        """按最严封顶原因得出判定标签。"""
        v = "PROVEN"
        for label, _ in self.reasons:
            if SEVERITY[label] > SEVERITY[v]:
                v = label
        return v


def main():
    """命令行入口：读输入 → 组装证明单元 → 输出 proof pack；参数不足返回 2。"""
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    root, name = Path(sys.argv[1]).resolve(), sys.argv[2]
    ndir = root / ".claude" / "refactor" / name
    ev = ndir / "evidence"
    if not ndir.exists():
        print(f"proof_pack: 找不到 {ndir}")
        return 2
    runs = read_json(ev / "test-runs.json")
    if runs is None:
        print(f"proof_pack: 缺 {ev / 'test-runs.json'}（验证执行序先跑测试并写账本）")
        return 2
    baseline = read_json(ev / "baseline.json")
    track = parse_track(ndir / "INTENT.md")
    units_rows = parse_units_md(ndir / "UNITS.md")
    newtree = root / "refactor-output" / name

    all_units = {}

    def unit(nm):
        return all_units.setdefault(nm, Unit(nm))

    legacy_ran = bool(runs.get("legacy", {}).get("ran"))
    legacy_how = runs.get("legacy", {}).get("how", "")
    legacy_why = runs.get("legacy", {}).get("why", "")

    # ---- 工作区级: 老侧零改动 ----
    ws_reasons = []  # (severity_label, reason) 施加到全部单元
    if baseline is None or not baseline.get("repos"):
        ws_reasons.append(("PARTLY PROVEN", "老侧零改动未锚定（缺 evidence/baseline.json）"))
    else:
        for repo in baseline["repos"]:
            key, fb, head = repo.get("key", ""), repo.get("fallback", ""), repo.get("head", "")
            p = resolve_legacy(root, key, fb)
            if p is None:
                ws_reasons.append(("NOT PROVEN", f"老仓解析不到: {key}（回退 {fb}）"))
                continue
            rc, out, _ = git(["status", "--porcelain"], p)
            if rc != 0 or out:
                ws_reasons.append(("NOT PROVEN", f"老仓 {key}（{p}）工作区不干净或 git 不可用"))
            elif head:
                rc2, out2, _ = git(["rev-parse", "HEAD"], p)
                if rc2 != 0 or out2 != head:
                    ws_reasons.append(("NOT PROVEN", f"老仓 {key} HEAD 变化: 基线 {head[:10]} → 现在 {out2[:10]}"))

    # ---- 工作区级: 台账对账（漂移 + 越界）----
    proven_units = []
    planned_files = set()
    units_parse_note = None
    if units_rows is None:
        units_parse_note = "UNITS.md 缺失或不可解析——漂移/越界查未执行"
    else:
        for r in units_rows:
            if r["status"] == "proven" and r["commit"]:
                proven_units.append(r)
            planned_files.update(r["files"])
        if newtree.is_dir() and (newtree / ".git").exists():
            for r in proven_units:
                for f in r["files"]:
                    rc, out, _ = git(["diff", "--name-only", f"{r['commit']}..HEAD", "--", f], newtree)
                    if rc == 0 and out:
                        unit(r["unit"]).add("NOT PROVEN", f"状态漂移: proven 提交 {r['commit'][:10]} 后 {f} 又有改动")
            rc, out, _ = git(["ls-files"], newtree)
            if rc == 0 and planned_files:
                tracked = {t for t in out.splitlines() if t}
                extra = sorted(tracked - planned_files)
                if extra:
                    unit("_workspace").add(
                        "NOT PROVEN",
                        f"越界文件（不在任何单元文件集）: {', '.join(extra[:8])}" + ("…" if len(extra) > 8 else ""),
                    )
        else:
            units_parse_note = "新树不存在或未 git init——漂移/越界查未执行"

    # ---- 逐单元: suites ----
    for s in runs.get("suites", []):
        u = unit(s.get("unit", "_unassigned"))
        label = f"{s.get('name', 'suite')}"
        if s.get("skippedReason"):
            u.add("NOT PROVEN", f"{label}: 未执行（{s['skippedReason']}）——没跑不是通过")
            continue
        jp = [ev.parent / p for p in (s.get("junit") or [])]
        if not any(Path(p).exists() for p in jp):
            u.add("NOT PROVEN", f"{label}: 无结果文件（junit 路径不存在）")
            continue
        agg = {"total": 0, "failures": 0, "errors": 0, "skipped": 0, "files": 0}
        for p in jp:
            st = junit_dir_stats(Path(p))
            agg["total"] += st["total"]
            agg["failures"] += st["failures"]
            agg["errors"] += st["errors"]
            agg["skipped"] += st["skipped"]
            agg["files"] += len(st["files"])
        if agg["files"] == 0:
            u.add("NOT PROVEN", f"{label}: junit 路径下没有 XML")
        elif agg["total"] == 0:
            u.add("NOT PROVEN", f"{label}: 结果文件里执行 0 条测试")
        elif agg["failures"] + agg["errors"] > 0:
            u.add("NOT PROVEN", f"{label}: {agg['failures'] + agg['errors']} 失败 / {agg['total']} 执行")
        else:
            u.add(
                "PROVEN",
                f"{label}: {agg['total']} 执行全绿" + f"（skipped {agg['skipped']}）"
                if agg["skipped"]
                else f"{label}: {agg['total']} 执行全绿",
            )

    # ---- 逐单元: canaries ----
    canary_units = {c.get("unit") for c in runs.get("canaries", [])}
    for c in runs.get("canaries", []):
        u = unit(c.get("unit", "_unassigned"))
        jp = [ev.parent / p for p in (c.get("junit") or [])]
        if not any(Path(p).exists() for p in jp):
            u.add("PARTLY PROVEN", f"金丝雀无结果文件（改坏: {c.get('change', '?')}）")
            continue
        fails = 0
        for p in jp:
            st = junit_dir_stats(Path(p))
            fails += st["failures"] + st["errors"]
        if fails == 0:
            u.add("NOT PROVEN", f"金丝雀没红（改坏 {c.get('change', '?')} 但 0 失败）——测试盯不住这行逻辑")
        else:
            u.add("PROVEN", f"金丝雀变红（{c.get('change', '?')} → {fails} 失败），测试能失败")
    for s in runs.get("suites", []):
        if s.get("unit") not in canary_units and not s.get("skippedReason"):
            unit(s.get("unit", "_unassigned")).add("PARTLY PROVEN", "缺金丝雀自证——测试能否失败未证明")

    # ---- 逐单元: comparisons ----
    comp_units = set()
    for comp in runs.get("comparisons", []):
        u = unit(comp.get("unit", "_unassigned"))
        comp_units.add(u.name)
        cp = ndir / comp.get("cases", "")
        if not cp.exists():
            u.add("PARTLY PROVEN", f"比对用例文件缺失: {comp.get('cases')}")
            continue
        r = compare_cases(cp)
        if r["diff"] > 0:
            bad = [d["id"] for d in r["detail"] if d["result"] in ("differs", "missing")]
            u.add("NOT PROVEN", f"新旧比对 {r['diff']} 处未批准差异: {', '.join(map(str, bad))}")
        else:
            u.add("PROVEN", f"新旧比对 {r['total']} 用例一致（批准差异 {r['approved']}）")
    needs_compare = track in ("transform", "reimagine")
    if needs_compare and not comp_units:
        for s in runs.get("suites", []):
            if not s.get("skippedReason"):
                unit(s.get("unit", "_unassigned")).add(
                    "PARTLY PROVEN", "transform/reimagine 轨未登记新旧比对（comparisons）"
                )

    # ---- 工作区级: P0 规则背书 ----
    rule_lines = []
    rules_md = ndir / "BUSINESS_RULES.md"
    if rules_md.exists():
        rt_json = ev / "rule-trace.json"
        traced = None
        rt = read_json(rt_json)
        if rt and rt.get("rules"):
            traced = rt["rules"]
        else:
            rules = trace_rules.parse_rules(rules_md)
            tests, errs = trace_rules.scan_tests(trace_rules.load_junit_paths(root, name, []))
            traced = trace_rules.trace(rules, tests)
            rt_json.parent.mkdir(parents=True, exist_ok=True)
            rt_json.write_text(
                json.dumps({"rules": traced, "parseErrors": errs}, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        p0_bad = [r for r in traced if r.get("priority") == "P0" and r["status"] != "tested"]
        p1p2_gap = [r for r in traced if r.get("priority") in ("P1", "P2") and r["status"] != "tested"]
        for r in p0_bad:
            ws_reasons.append(("NOT PROVEN", f"P0 规则无执行测试背书: {r['id']} {r['name']}（{r['status']}）"))
        rule_lines = traced

    # legacy 不能跑 → 全体 trace 型封顶
    if not legacy_ran:
        ws_reasons.append(("PARTLY PROVEN", f"老侧未运行（{legacy_why or '原因未记'}）——无行为比对，trace 型证明"))

    # ---- 施加工作区原因到全部单元 ----
    unit_names = [u for u in all_units if u != "_workspace"] or ["_none"]
    if unit_names == ["_none"]:
        unit("_none").add("NOT PROVEN", "没有任何单元留下证据（suites 为空）")
        unit_names = ["_none"]
    for un in unit_names:
        u = unit(un)
        for label, reason in ws_reasons:
            u.add(label, reason)
        if units_parse_note:
            u.cap("PARTLY PROVEN", units_parse_note)

    # ---- 输出 ----
    ws_unit = all_units.get("_workspace")
    verdicts = {un: unit(un).verdict for un in unit_names}
    overall_ok = all(v == "PROVEN" for v in verdicts.values()) and (ws_unit is None or ws_unit.verdict == "PROVEN")

    n_proven = sum(1 for v in verdicts.values() if v == "PROVEN")
    n_partly = sum(1 for v in verdicts.values() if v == "PARTLY PROVEN")
    n_not = sum(1 for v in verdicts.values() if v == "NOT PROVEN")

    lines = [
        f"# VERIFICATION — {name}",
        "",
        f"生成：{date.today().isoformat()}　由 `scripts/proof_pack.py` 按固定规则计算（规则见文末）。"
        "模型只呈现，不软化、不改判；认为规则有误请说明，文件保持原样。",
        "",
        "## 判定汇总",
        "",
        f"**PROVEN {n_proven} / PARTLY PROVEN {n_partly} / NOT PROVEN {n_not}**"
        f"　轨：{track}　老侧：{'已运行（' + legacy_how + '）' if legacy_ran else '未运行'}",
        "",
        "| 单元 | 判定 | 原因（脚本原文） |",
        "| --- | --- | --- |",
    ]
    for un in unit_names:
        u = unit(un)
        reasons = "；".join(r for lab, r in u.reasons if SEVERITY[lab] == SEVERITY[u.verdict])
        lines.append(f"| {un} | **{u.verdict}** | {reasons or '—'} |")
    if ws_unit and ws_unit.reasons:
        lines += ["", "### 工作区级（越界查）", ""]
        for lab, r in ws_unit.reasons:
            lines.append(f"- **{lab}** {r}")

    if rule_lines:
        lines += ["", "## P0 规则覆盖", "", "| 规则 | 优先级 | 状态 | 背书测试 |", "| --- | --- | --- | --- |"]
        for r in rule_lines:
            if r.get("priority") == "P0":
                lines.append(f"| {r['id']} {r['name']} | P0 | {r['status']} | {', '.join(r['tests'][:3]) or '—'} |")
        p1p2_gap = [r for r in rule_lines if r.get("priority") in ("P1", "P2") and r["status"] != "tested"]
        if p1p2_gap:
            lines += [
                "",
                f"P1/P2 未背书 {len(p1p2_gap)} 条（不降档，如实列出）：" + ", ".join(r["id"] for r in p1p2_gap),
            ]

    lines += [
        "",
        "## 本证明不覆盖什么",
        "",
    ]
    for comp in runs.get("comparisons", []):
        cp = ndir / comp.get("cases", "")
        if cp.exists():
            r = compare_cases(cp)
            if r["leftOut"]:
                lines.append(f"- 排除未试的输入（{comp.get('unit')}）：" + "；".join(r["leftOut"]))
    if not legacy_ran:
        lines.append("- 老侧行为未比对（trace 型证明）")
    lines.append("- 掩码字段按 cases 文件 mask 正则屏蔽后比对；掩码清单见各用例文件")

    lines += [
        "",
        "## 待人工处置（脚本永不代答）",
        "",
        "- 差异接受：把批准理由写进对应 cases 文件（`approvedDifference` 字段或 `approvedInputs`），重跑本脚本",
        "- 签收：",
        "",
        "  - [ ] 本人已审阅以上证据，签收本证明　签名：________　日期：________",
        "",
        "## 判定规则（固定）",
        "",
        "1. suite 执行 0 条 / 有失败 / 无结果文件 → NOT PROVEN；没跑不是通过",
        "2. 金丝雀缺失 → 最高 PARTLY；跑了没红 → NOT PROVEN",
        "3. 未批准差异 > 0 → NOT PROVEN；transform/reimagine 未登记比对 → 最高 PARTLY",
        "4. P0 无执行测试背书 → NOT PROVEN；P1/P2 缺口只列出不降档",
        "5. 老侧任一仓脏 / HEAD 变化 → 全部 NOT PROVEN；无 baseline.json → 最高 PARTLY",
        "6. proven 单元漂移 / 新树越界文件 → 对应判定 NOT PROVEN；UNITS.md 不可解析 → 最高 PARTLY",
        "7. legacy.ran=false → 最高 PARTLY（trace 型）",
        "8. 单元判定取全部检查的最坏档，每次从当前证据重算，不继承上次结果",
    ]

    (ndir / "VERIFICATION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (ndir / "VERIFICATION.json").write_text(
        json.dumps(
            {
                "date": date.today().isoformat(),
                "track": track,
                "units": {
                    un: {
                        "verdict": unit(un).verdict,
                        "reasons": [{"severity": lab, "reason": r} for lab, r in unit(un).reasons],
                    }
                    for un in unit_names
                },
                "workspace": {
                    "reasons": [{"severity": lab, "reason": r} for lab, r in (ws_reasons)]
                    + ([{"severity": lab, "reason": r} for lab, r in ws_unit.reasons] if ws_unit else [])
                },
                "rules": rule_lines,
                "summary": {"proven": n_proven, "partly": n_partly, "not": n_not},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"PROVEN {n_proven} / PARTLY {n_partly} / NOT PROVEN {n_not} → {ndir / 'VERIFICATION.md'}")
    for un in unit_names:
        print(f"  {un}: {unit(un).verdict}")
    return 0 if overall_ok else 1


if __name__ == "__main__":
    sys.exit(main())
