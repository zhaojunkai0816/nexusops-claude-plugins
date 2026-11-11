#!/usr/bin/env python3
"""doc_drift.py —— 知识文档漂移检测（保鲜协议的工具端）。

读知识文档 frontmatter 的保鲜协议字段（source_files / anchor_commit / confirmed），
对确认锚点以来的代码变更做两级比对，输出过期文档清单。协议约定与「确认态保护」
的真相源在 ainmm:ainmm-knowledge 的 knowledge-methodology.md（文头元数据节 +
保鲜与废弃节）；本脚本只实现检测，不自动改写任何文档。

协议字段（YAML frontmatter，均为可选；缺失=未纳管）：
  source_files:            本文依赖的代码/配置文件清单，相对项目根
  anchor_commit: <sha>     最近一次人工确认时的 HEAD（确认时刷新）
  confirmed: YYYY-MM-DD    人工确认日期（沿用既有约定）；缺失 = AI 初稿未确认
  status: active|deprecated（既有效力字段，不属本协议；deprecated 仍检测）

检测两级：
  直接命中  source_files 在 <anchor_commit>..HEAD（或 --base）内有变更（M/D/R/A/C）
  间接影响  code-review-graph CLI 可用且图谱已建时，detect-changes 的波及文件集
            与某文档 source_files 相交 → 标「可能过期」（弱信号）；CLI/图谱不可用
            则跳过并在 notes 注明（不回退报错）
  未纳管    扫描范围内缺协议字段的 md：只计数 + 列样例（推动纳管，不算过期）

用法：
  python3 doc_drift.py [--repo <项目根>] [--docs-root docs] [--base <ref>]
                       [--exclude <glob> ...] [--report-unmanaged] [--json]

  --repo       项目根（默认 cwd）
  --docs-root  扫描根，相对 --repo（默认 docs，递归 **/*.md）
  --base       统一比对基线 ref（默认逐篇用各自 anchor_commit；间接影响取全部
               锚点中最早者做基线，一次 detect-changes 覆盖所有窗口）
  --exclude    排除路径（可重复，glob 可写项目根相对或 docs-root 相对，
               如 'docs/references/claude/**' 或 'references/claude/**'）；
               用于跳过 vendor 快照/第三方资料目录
  --report-unmanaged  列出未纳管清单（默认只报计数；成熟仓未纳管多时避免刷屏）
  --json       输出 JSON（机器消费；默认人读文本）

配置：`<repo>/.claude/ainmm-knowledge.yaml` 的 `freshness.exclude`（列表）在
`enabled: true` 时作为默认排除项，与 `--exclude` 合并；缺失/语法错/无 pyyaml 静默跳过。

出参（--json）：{"repo","base_mode","compared","scanned","stale":[{doc,file,
git_status,suggestion,confirmed}],"indirect":[{doc,file}],"invalid_anchor":
[{doc,anchor,"reason"}],"unmanaged":{"count","reported","samples"},"notes":[...]}
默认人读文本：过期（直接命中）/ 可能过期（间接）/ 锚点失效 / 未纳管 / 汇总。

退出码：0 = 成功（有无过期发现都算成功）；1 = 自身运行错误（非 git 仓、git
命令失败）。本脚本是工具脚本（agent/人主动调），如实报错——不适用 hook 静默
红线；但「有过期发现」不是错误，exit 0。
"""

import argparse
import fnmatch
import json
import os
import shutil
import subprocess
import sys

# 建议动作：按 git 变更类型给下一步（R/C = 改名/拷贝，取首字母判）
_SUGGEST = {
    "M": "复核更新正文，刷新 confirmed 与 anchor_commit",
    "D": "依赖文件已删除：修订或废弃（status: deprecated）该文档",
    "A": "依赖文件新增：核对是否需补写本文",
    "R": "依赖路径已改名：更新 source_files",
    "C": "依赖路径已拷贝：核对 source_files 是否需补",
}
_TEXT_SAMPLE_CAP = 10  # 人读文本里未纳管清单最多列几条
CONFIG_REL = os.path.join(".claude", "ainmm-knowledge.yaml")


def _load_config_excludes(repo):
    """读 .claude/ainmm-knowledge.yaml 的 freshness.exclude。

    仅 `enabled: true` 生效；文件缺失/语法错/无 pyyaml 一律返回 []（静默跳过）。
    """
    path = os.path.join(repo, CONFIG_REL)
    if not os.path.isfile(path):
        return []
    try:
        import yaml  # noqa: PLC0415 —— 配置可选，缺库静默跳过
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
    except Exception:
        return []
    if not isinstance(data, dict) or data.get("enabled") is not True:
        return []
    fresh = data.get("freshness") or {}
    if not isinstance(fresh, dict):
        return []
    excludes = fresh.get("exclude") or []
    if isinstance(excludes, str):
        excludes = [excludes]
    return [str(x) for x in excludes if isinstance(x, str) and x.strip()]


def _norm(path):
    """路径归一：反斜杠→正斜杠、去 ./ 与 / 前缀（frontmatter 与 git diff 两端统一）。"""
    p = (path or "").replace("\\", "/").strip()
    while p.startswith("./"):
        p = p[2:]
    return p.lstrip("/")


def _git(repo, *args):
    """跑 git 命令；返回 (rc, stdout, stderr)。"""
    try:
        proc = subprocess.run(
            ["git", "-C", repo] + list(args),
            capture_output=True, text=True, timeout=60,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, "", str(exc)


def _crg_detect(repo, base, notes):
    """跑 code-review-graph detect-changes，防御性收集波及文件集合。

    图谱/CLI 不可用 → 返回 None 并在 notes 注明（跳过间接影响，不算失败）。
    """
    cli = shutil.which("code-review-graph")
    if not cli:
        notes.append("code-review-graph CLI 不可用，跳过间接影响（只做直接命中）")
        return None
    try:
        proc = subprocess.run(
            [cli, "detect-changes", "--repo", repo, "--base", base],
            capture_output=True, text=True, timeout=120,
        )
        if proc.returncode != 0:
            notes.append(
                "CRG detect-changes 失败（图谱未建或基线无效），跳过间接影响："
                + (proc.stderr or "").strip().splitlines()[-1][:120]
            )
            return None
        data = json.loads(proc.stdout)
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        notes.append(f"CRG 输出解析失败，跳过间接影响：{exc}")
        return None
    impacted = set()

    def _collect(obj):
        if isinstance(obj, dict):
            for key, val in obj.items():
                if isinstance(val, str) and (
                    key == "file" or key.endswith("_file") or key == "path"
                ) and val:
                    impacted.add(_norm(val))
                else:
                    _collect(val)
        elif isinstance(obj, list):
            for item in obj:
                _collect(item)

    _collect(data.get("changed_functions"))
    _collect(data.get("affected_flows"))
    return impacted


def _parse_frontmatter(text):
    """提取并解析 frontmatter；优先 pyyaml，缺库回退极简解析（key: value + 列表）。"""
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    block = text[4:end]
    try:
        import yaml  # noqa: PLC0415 —— 缺库回退，不作为硬依赖
        data = yaml.safe_load(block)
        return data if isinstance(data, dict) else {}
    except ImportError:
        pass
    except Exception:
        return {}
    data, current_key = {}, None
    for line in block.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if line.startswith((" ", "-", "\t")) and current_key:
            item = line.strip().lstrip("-").strip().strip("'\"")
            if item:
                data.setdefault(current_key, []).append(item)
        elif ":" in line:
            key, _, val = line.partition(":")
            current_key = key.strip()
            val = val.strip().strip("'\"")
            data[current_key] = val if val else []
    return data


def _scan_docs(root):
    """递归收集扫描根下的 md 文件（跳过隐藏目录与常见构建目录）。"""
    skip = {".git", ".claude", ".qoder", "node_modules", "dist", "target",
            ".code-review-graph", "__pycache__", ".venv", "venv"}
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip and not d.startswith(".")]
        for name in filenames:
            if name.endswith(".md"):
                found.append(os.path.join(dirpath, name))
    return sorted(found)


def _excluded(rel, patterns, docs_root):
    """rel 是否命中任一排除 glob——同时接受项目根相对与 docs-root 相对写法。"""
    alt = rel[len(docs_root) + 1:] if rel.startswith(docs_root + "/") else rel
    return any(
        fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(alt, pat)
        or fnmatch.fnmatch(rel + "/", pat) or fnmatch.fnmatch(alt + "/", pat)
        for pat in patterns
    )


def _doc_entries(repo, docs_root, excludes):
    """读全部候选文档 → {path: entry}；entry 含协议字段与解析异常标记。"""
    entries = {}
    for full in _scan_docs(os.path.join(repo, docs_root)):
        rel = _norm(os.path.relpath(full, repo))
        if _excluded(rel, excludes, docs_root):
            continue
        try:
            with open(full, encoding="utf-8", errors="replace") as fh:
                meta = _parse_frontmatter(fh.read())
        except OSError:
            continue
        sources = meta.get("source_files") or []
        if isinstance(sources, str):
            sources = [sources]
        entries[rel] = {
            "sources": [_norm(s) for s in sources if isinstance(s, str) and s.strip()],
            "anchor": _norm(str(meta.get("anchor_commit") or "")) or None,
            "confirmed": str(meta.get("confirmed") or "").strip() or None,
            "status": str(meta.get("status") or "").strip() or None,
        }
    return entries


def _diff_map(repo, base):
    """git diff --name-status base..HEAD → {norm_path: git_status}（改名取新旧两路）。"""
    rc, out, err = _git(repo, "diff", "--name-status", f"{base}..HEAD")
    if rc != 0:
        return None, (err or "git diff 失败").strip()
    changed = {}
    for line in out.splitlines():
        parts = line.split("\t")
        if not parts or not parts[0]:
            continue
        code = parts[0][0]  # R100→R
        for path in parts[1:]:
            changed[_norm(path)] = code
    return changed, None


def _anchor_epoch(repo, anchor):
    """锚点提交时间戳（取最早锚点做间接基线用）；失败返回 0。"""
    rc, out, _ = _git(repo, "show", "-s", "--format=%ct", anchor)
    return int(out.strip()) if rc == 0 and out.strip().isdigit() else 0


def main():
    parser = argparse.ArgumentParser(description="知识文档漂移检测（保鲜协议工具端）")
    parser.add_argument("--repo", default=os.getcwd(), help="项目根（默认 cwd）")
    parser.add_argument("--docs-root", default="docs", help="扫描根（默认 docs）")
    parser.add_argument("--base", default=None, help="统一比对基线 ref（默认逐篇 anchor_commit）")
    parser.add_argument("--exclude", action="append", default=[],
                        help="排除路径 glob（可重复，相对项目根，如 'references/claude/**'）")
    parser.add_argument("--report-unmanaged", action="store_true",
                        help="列出未纳管清单（默认只报计数）")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()

    repo = os.path.abspath(args.repo)
    docs_root = _norm(args.docs_root) or "docs"
    rc, _, err = _git(repo, "rev-parse", "--git-dir")
    if rc != 0:
        print(f"doc_drift: {repo} 不是 git 仓库（{err.strip()}）", file=sys.stderr)
        return 1

    excludes = _load_config_excludes(repo) + list(args.exclude)
    entries = _doc_entries(repo, docs_root, excludes)
    managed = {d: e for d, e in entries.items() if e["sources"]}
    notes = []

    # 比对基线：--base 统一基线（diff 只算一次），否则逐篇锚点（按锚点缓存）
    base_mode = f"unified:{args.base}" if args.base else "per-anchor"
    compared = None
    unified_diff = _diff_map(repo, args.base) if args.base else (None, None)
    diff_cache = {}

    def _diff_for(anchor):
        if anchor not in diff_cache:
            rc, _, _ = _git(repo, "cat-file", "-e", f"{anchor}^{{commit}}")
            if rc != 0:
                diff_cache[anchor] = (None, "锚点不在当前历史（rebase/强制推送？）")
            else:
                diff_cache[anchor] = _diff_map(repo, anchor)
        return diff_cache[anchor]

    stale, invalid = [], []
    for doc, entry in sorted(managed.items()):
        if args.base:
            changed, failure = unified_diff
            compared = f"{args.base}..HEAD"
        else:
            if not entry["anchor"]:
                # 有依赖面没锚点：无从比对，单独提示（不算过期）
                invalid.append({"doc": doc, "anchor": None,
                                "reason": "未设 anchor_commit，逐锚点模式无法比对 → 补锚点或改用 --base"})
                continue
            changed, failure = _diff_for(entry["anchor"])
            compared = f"{entry['anchor']}..HEAD"
        if failure:
            invalid.append({"doc": doc, "anchor": entry["anchor"], "reason": failure})
            continue
        hits = {f: code for f, code in changed.items() if f in entry["sources"]}
        for f, code in sorted(hits.items()):
            tip = _SUGGEST.get(code, _SUGGEST["M"])
            if not entry["confirmed"]:
                tip += "（AI 初稿未确认：重生成或删除均可）"
            stale.append({"doc": doc, "file": f, "git_status": code,
                          "suggestion": tip, "confirmed": entry["confirmed"]})

    # 间接影响：CRG 波及集 ∩ 各文档 source_files（去掉已直接命中的）
    anchors = [e["anchor"] for e in managed.values() if e["anchor"]]
    indirect = []
    if anchors:
        base_ref = args.base or min(anchors, key=lambda a: _anchor_epoch(repo, a))
        impacted = _crg_detect(repo, base_ref, notes)
        if impacted:
            direct_docs = {s["doc"] for s in stale}
            for doc, entry in sorted(managed.items()):
                if doc in direct_docs:
                    continue
                for f in sorted(set(entry["sources"]) & impacted):
                    indirect.append({"doc": doc, "file": f,
                                     "suggestion": "可能过期（图谱波及，弱信号）：复核"})

    unmanaged = sorted(d for d, e in entries.items() if not e["sources"])
    report = {
        "repo": repo,
        "base_mode": base_mode,
        "compared": compared,
        "scanned": len(managed),
        "stale": stale,
        "indirect": indirect,
        "invalid_anchor": invalid,
        "unmanaged": {"count": len(unmanaged),
                      "reported": args.report_unmanaged,
                      "samples": unmanaged[:_TEXT_SAMPLE_CAP] if args.report_unmanaged else []},
        "notes": notes,
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    head = f"doc-drift 报告  repo={repo}  比对={report['compared'] or '—'}  纳管={len(managed)} 篇"
    print(head)
    if stale:
        print(f"\n== 过期（直接命中，{len(stale)} 处）==")
        for s in stale:
            print(f"  {s['doc']}\n    {s['git_status']} {s['file']} → {s['suggestion']}")
    if indirect:
        print(f"\n== 可能过期（间接影响，{len(indirect)} 处，弱信号）==")
        for s in indirect:
            print(f"  {s['doc']}\n    波及 {s['file']} → {s['suggestion']}")
    if invalid:
        print(f"\n== 锚点问题（{len(invalid)} 篇）==")
        for s in invalid:
            print(f"  {s['doc']}  anchor={s['anchor'] or '（未设）'}  {s['reason']}")
    if unmanaged:
        if args.report_unmanaged:
            print(f"\n== 未纳管（{len(unmanaged)} 篇缺 source_files，样例 ≤{_TEXT_SAMPLE_CAP}）==")
            for doc in unmanaged[:_TEXT_SAMPLE_CAP]:
                print(f"  {doc}")
        else:
            print(f"\n[注] 另有 {len(unmanaged)} 篇文档未纳管（未挂 source_files）；"
                  "如需清单加 --report-unmanaged")
    if not (stale or indirect or invalid or unmanaged):
        print("\n无过期发现；扫描范围暂无纳管文档。")
    for n in notes:
        print(f"\n[注] {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
