#!/usr/bin/env python3
"""trace_rules.py —— 业务规则 ↔ 测试覆盖追踪（refactor 插件）

解析 BUSINESS_RULES.md 的规则卡片，扫描 JUnit XML 结果文件，判定每条规则被
哪些测试命名、这些测试是否真的跑过且绿——识别「named, not run」与「claimed」。

用法:
    python3 trace_rules.py <工作区根> <name> [--junit <xml路径>...] [--out <输出json>]

参数:
    工作区根   含 .claude/refactor/<name>/ 的目录
    name       重构工作名（.claude/refactor/<name>/）
    --junit    参与匹配的 JUnit XML；缺省取 evidence/test-runs.json 里登记的全部
    --out      输出路径；缺省 .claude/refactor/<name>/evidence/rule-trace.json

BUSINESS_RULES.md 解析约定（与 references/rule-cards.md 一致）:
    ### RULE-017: <名称>        → 规则 id 与名称
    - 优先级：P0 / P1 / P2      → 优先级（标题后首个「优先级」行）

规则判定（固定规则）:
    tested        被 ≥1 条「执行且通过」的测试命名（RULE-017 或 rule017 出现在
                  测试名或类名，大小写不敏感）
    named-not-run 只被跳过/失败/错误的测试命名
    claimed       无任何测试命名（只有笔记提到的都不算）

输出: evidence/rule-trace.json（规则清单 + 状态 + 命中测试）+ stdout 摘要。
退出码: 0 正常（规则有缺口也是 0——缺口由 proof_pack.py 据此判档）；1 解析失败。

纯 stdlib 实现。本脚本是工具脚本（主动调用、按结果决策），失败如实报错。
"""

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

RULE_HEADING = re.compile(r"^#{2,4}\s+RULE-(\d+):\s*(.+?)\s*$")
PRIORITY_LINE = re.compile(r"优先级[:：]\s*(P[012])\b", re.IGNORECASE)
TESTED_SUFFIX = re.compile(r"^(tested|named[-_]not[-_]run|claimed)$")


def parse_rules(rules_md: Path):
    """返回 [{id: 'RULE-017', num: '017', name, priority}]，按文件出现顺序。"""
    rules, current = [], None
    for line in rules_md.read_text(encoding="utf-8", errors="replace").splitlines():
        m = RULE_HEADING.match(line.strip())
        if m:
            if current:
                rules.append(current)
            current = {"id": f"RULE-{m.group(1)}", "num": m.group(1), "name": m.group(2), "priority": None}
        elif current:
            pm = PRIORITY_LINE.search(line)
            if pm and current["priority"] is None:
                current["priority"] = pm.group(1).upper()
    if current:
        rules.append(current)
    return rules


def load_junit_paths(ws_root: Path, name: str, explicit):
    """显式参数优先；否则读 test-runs.json 登记的全部 junit/log 候选。"""
    if explicit:
        return [Path(p) for p in explicit]
    runs = ws_root / ".claude" / "refactor" / name / "evidence" / "test-runs.json"
    paths = []
    if runs.exists():
        data = json.loads(runs.read_text(encoding="utf-8"))
        for suite in data.get("suites", []) + data.get("canaries", []):
            paths += [Path(p) for p in suite.get("junit", [])]
    return paths


def scan_tests(junit_paths):
    """扫 JUnit XML → {规范化测试标识: passed|skipped|failed}。

    返回 (tests, parse_errors)。tests 的 key 是 name/classname 的小写原文，
    值取该测试的最坏结果（skipped > failed > passed 的判定顺序见下）。
    """
    tests, parse_errors = {}, []
    for p in junit_paths:
        if not p.exists():
            parse_errors.append(f"结果文件不存在: {p}")
            continue
        try:
            root = ET.parse(p).getroot()
        except ET.ParseError as e:
            parse_errors.append(f"XML 解析失败 {p}: {e}")
            continue
        for tc in root.iter("testcase"):
            name = tc.get("name") or ""
            cls = tc.get("classname") or ""
            for label in {name, f"{cls}.{name}"}:
                if not label:
                    continue
                status = "passed"
                for child in tc:
                    tag = child.tag.lower()
                    if tag == "skipped":
                        status = "skipped"
                    elif tag in ("failure", "error") and status != "skipped":
                        status = "failed"
                key = label.lower()
                old = tests.get(key)
                # 最坏结果保留：任一文件里失败即算失败
                rank = {"passed": 0, "failed": 1, "skipped": 2}
                if old is None or rank[status] > rank[old]:
                    tests[key] = status
    return tests, parse_errors


def trace(rules, tests):
    """规则 → 状态与命中测试。id 匹配 RULE-017 / rule017（大小写不敏感）。"""
    out = []
    for r in rules:
        variants = {r["id"].lower(), f"rule{r['num']}"}
        hits = {"passed": [], "skipped": [], "failed": []}
        for label, status in tests.items():
            if any(v in label for v in variants):
                hits[status].append(label)
        if hits["passed"]:
            status, named = "tested", hits["passed"] + hits["skipped"] + hits["failed"]
        elif hits["skipped"] or hits["failed"]:
            status = "named-not-run"
            named = hits["skipped"] + hits["failed"]
        else:
            status, named = "claimed", []
        out.append(
            {
                "id": r["id"],
                "name": r["name"],
                "priority": r["priority"],
                "status": status,
                "tests": sorted(set(named))[:10],
            }
        )
    return out


def main():
    """命令行入口：解析追踪输入 → 汇总规则覆盖状态 → 输出报告；参数不足返回 2。"""
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    ws_root, name = Path(args[0]), args[1]
    junit, out_path = [], None
    i = 2
    while i < len(args):
        if args[i] == "--junit":
            i += 1
            while i < len(args) and not args[i].startswith("--"):
                junit.append(args[i])
                i += 1
        elif args[i] == "--out":
            i += 1
            out_path = Path(args[i])
            i += 1
        else:
            i += 1

    rules_md = ws_root / ".claude" / "refactor" / name / "BUSINESS_RULES.md"
    if not rules_md.exists():
        print(f"trace_rules: 找不到 {rules_md}（transform/reimagine 轨才需要规则卡片）")
        return 1
    rules = parse_rules(rules_md)
    if not rules:
        print(f"trace_rules: {rules_md} 未解析到任何 RULE-NNN 卡片（检查标题格式）")
        return 1
    tests, parse_errors = scan_tests(load_junit_paths(ws_root, name, junit))
    result = trace(rules, tests)

    dest = out_path or (ws_root / ".claude" / "refactor" / name / "evidence" / "rule-trace.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(
        json.dumps({"rules": result, "parseErrors": parse_errors}, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    tested = sum(1 for r in result if r["status"] == "tested")
    nnr = sum(1 for r in result if r["status"] == "named-not-run")
    claimed = sum(1 for r in result if r["status"] == "claimed")
    p0 = [r for r in result if r["priority"] == "P0"]
    p0_bad = [r["id"] for r in p0 if r["status"] != "tested"]
    print(f"规则 {len(result)} 条：tested {tested} / named-not-run {nnr} / claimed {claimed}")
    if p0:
        print(f"P0 {len(p0)} 条，未测试背书 {len(p0_bad)} 条" + (f"：{', '.join(p0_bad)}" if p0_bad else ""))
    for e in parse_errors:
        print(f"警告: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
