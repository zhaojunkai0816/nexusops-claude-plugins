#!/usr/bin/env python3
"""项目 harness 载体卫生扫描（确定性信号，只读）。

用法:
  python3 harness-hygiene.py [--root <repo>] [--format text|json]

扫描八类载体问题:
  - always-loaded-duplicate: AGENTS.md / CLAUDE.md 与 .claude/rules/*.md 之间重复的规范行
  - rule-path-noise: 对自动加载规则写「以 .claude/rules/... 为准 / 存在则读」的路径复述
  - auto-load-restatement: 对自动加载事实本身的复述（「项目规则已自动加载」等）
  - load-process-narration: 长篇描述「读 AGENTS.md/MEMORY + rules」的加载过程
  - memory-rule: .claude/rules 下的记忆专用规则文件（本地记忆无需 rule）
  - prose-date: AGENTS.md / rules / skills / commands 正文里的变更史日期
  - monster-table-cell: 表格单元格超过 300 字
  - summary-duplication: SKILL.md 与自家 references 之间重复的长行
输出: text 摘要或 JSON findings；退出码 0 正常、2 根目录错误。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

DATE_RE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
PATH_NOISE_RES = (
    re.compile(r"以[^。\n]{0,40}\.claude/rules/[^。\n]{0,40}为准"),
    re.compile(r"存在则读[^。\n]{0,40}\.claude/rules/"),
    re.compile(r"读项目[^。\n]{0,40}\.claude/rules/"),
)
DATE_EXCEPTIONS = (
    "adr-",
    "debt-",
    "YYYY",
    "confirmed",
    "review_by",
    "createdAt",
    "updatedAt",
    "created_at",
    "ISO-8601",
)
RULE_PATH_EXCEPTIONS = ("不读", "禁", "例外", "防双份", "反模式", "规则路径噪音", "rule-path-noise", "路径噪音")
AUTO_LOAD_RE = re.compile(r"项目规则已自动加载|项目规则自动加载|规则自动加载|自动加载的规则")
AUTO_LOAD_SKIP_FILES = {"known-bad-patterns.md"}
AUTO_LOAD_EXCEPTIONS = ("auto-load-restatement", "自动加载复述", "规则自动加载")
LOAD_NARRATION_RE = re.compile(r"读\s*`?\s*(项目\s*)?(AGENTS\.md|MEMORY\.md|\.claude/rules)")
LOAD_NARRATION_EXCEPTIONS = ("load-process-narration", "加载过程复述", "不描述加载过程", "CLAUDE.md")
MIN_DUP_LEN = 30
MIN_SKILL_DUP_LEN = 40
MAX_TABLE_CELL = 300


def _md_files(paths: list[Path]) -> list[Path]:
    """展开文件/目录列表，返回去重后的 markdown 文件。"""
    out: list[Path] = []
    for p in paths:
        if p.is_file() and p.suffix == ".md":
            out.append(p)
        elif p.is_dir():
            out.extend(sorted(p.rglob("*.md")))
    return sorted(set(out))


def _our_plugin_dirs(root: Path) -> list[Path]:
    """返回自研插件目录（跳过带 upstream.json 的收录插件，内容禁改）。"""
    base = root / "plugins"
    if not base.is_dir():
        return []
    return [p for p in sorted(base.iterdir()) if p.is_dir() and not (p / "upstream.json").exists()]


def _plugin_docs(root: Path, *leaves: str) -> list[Path]:
    """展开自研插件下的指定子目录/文件。"""
    return [p / leaf for p in _our_plugin_dirs(root) for leaf in leaves]


def _lines(path: Path) -> list[tuple[int, str]]:
    """读取 markdown 文件，返回 (行号, 去空白行)。"""
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    return [(i, line.strip()) for i, line in enumerate(text.splitlines(), 1) if line.strip()]


def _skippable(line: str) -> bool:
    """跳过标题、表格分隔、代码围栏与纯符号行。"""
    return line.startswith(("#", "|", "```", "---", ">")) or not re.search(r"[\w一-鿿]", line)


def _code_fence_ranges(path: Path) -> set[int]:
    """返回位于代码围栏内的行号。"""
    inside = False
    fenced: set[int] = set()
    for i, line in _lines(path):
        if line.startswith("```"):
            inside = not inside
            fenced.add(i)
        elif inside:
            fenced.add(i)
    return fenced


def scan_always_loaded_duplicates(root: Path) -> list[dict]:
    """扫描常驻载体（AGENTS.md / CLAUDE.md / rules）之间的重复规范行。"""
    files = _md_files([root / "AGENTS.md", root / "CLAUDE.md", root / ".claude" / "rules"])
    owners: dict[str, list[str]] = defaultdict(list)
    for path in files:
        for i, line in _lines(path):
            if len(line) < MIN_DUP_LEN or _skippable(line):
                continue
            owners[line].append(f"{path.relative_to(root)}:{i}")
    findings = []
    for line, locs in owners.items():
        files_hit = {loc.rsplit(":", 1)[0] for loc in locs}
        if len(files_hit) >= 2:
            findings.append({"rule": "always-loaded-duplicate", "evidence": line, "locations": sorted(locs)})
    return findings


def scan_rule_path_noise(root: Path) -> list[dict]:
    """扫描对自动加载规则写读取路径/优先级的行。"""
    files = _md_files(
        [
            root / "AGENTS.md",
            root / "CLAUDE.md",
            root / ".claude" / "rules",
            root / ".claude" / "skills",
            root / ".claude" / "commands",
        ]
    ) + _md_files(_plugin_docs(root, "skills", "commands"))
    findings = []
    for path in files:
        if path.name == "known-bad-patterns.md":
            continue
        for i, line in _lines(path):
            if any(token in line for token in RULE_PATH_EXCEPTIONS):
                continue
            if any(rx.search(line) for rx in PATH_NOISE_RES):
                findings.append(
                    {"rule": "rule-path-noise", "file": str(path.relative_to(root)), "line": i, "evidence": line}
                )
    return findings


def scan_auto_load_restatement(root: Path) -> list[dict]:
    """扫描对「规则自动加载」这一事实的复述行。"""
    files = _md_files(
        [
            root / "AGENTS.md",
            root / "CLAUDE.md",
            root / ".claude" / "rules",
            root / ".claude" / "skills",
            root / ".claude" / "commands",
        ]
    ) + _md_files(_plugin_docs(root, "skills", "commands"))
    findings = []
    for path in files:
        if path.name in AUTO_LOAD_SKIP_FILES:
            continue
        for i, line in _lines(path):
            if any(token in line for token in AUTO_LOAD_EXCEPTIONS):
                continue
            if AUTO_LOAD_RE.search(line):
                findings.append(
                    {
                        "rule": "auto-load-restatement",
                        "file": str(path.relative_to(root)),
                        "line": i,
                        "evidence": line,
                    }
                )
    return findings


def scan_load_process_narration(root: Path) -> list[dict]:
    """扫描长篇描述项目上下文/rules 加载过程的句子。"""
    files = _md_files(
        [
            root / "AGENTS.md",
            root / "CLAUDE.md",
            root / ".claude" / "rules",
            root / ".claude" / "skills",
            root / ".claude" / "commands",
        ]
    ) + _md_files(_plugin_docs(root, "skills", "commands", "agents", "README.md"))
    findings = []
    for path in files:
        if path.name == "known-bad-patterns.md":
            continue
        for i, line in _lines(path):
            if any(token in line for token in LOAD_NARRATION_EXCEPTIONS):
                continue
            if LOAD_NARRATION_RE.search(line):
                findings.append(
                    {
                        "rule": "load-process-narration",
                        "file": str(path.relative_to(root)),
                        "line": i,
                        "evidence": line,
                    }
                )
    return findings


def scan_memory_rules(root: Path) -> list[dict]:
    """扫描 .claude/rules 下的记忆专用规则文件。"""
    rules = root / ".claude" / "rules"
    if not rules.is_dir():
        return []
    findings = []
    for path in sorted(rules.glob("*.md")):
        name = path.name.lower()
        if "memory" in name or "记忆" in path.name:
            findings.append(
                {
                    "rule": "memory-rule",
                    "file": str(path.relative_to(root)),
                    "evidence": "本地记忆无需独立 rule：压到 AGENTS.md「记忆」段 3 行后删文件",
                }
            )
    return findings


def scan_prose_dates(root: Path) -> list[dict]:
    """扫描正文里的变更史日期（排除 ADR/debt ID、外部出处与格式示例）。"""
    files = _md_files(
        [
            root / "AGENTS.md",
            root / "CLAUDE.md",
            root / ".claude" / "rules",
            root / ".claude" / "skills",
            root / ".claude" / "commands",
        ]
    ) + _md_files(_plugin_docs(root, "skills", "commands"))
    findings = []
    for path in files:
        fenced = _code_fence_ranges(path)
        for i, line in _lines(path):
            if i in fenced or not DATE_RE.search(line):
                continue
            if any(token in line for token in DATE_EXCEPTIONS) or "http" in line:
                continue
            findings.append({"rule": "prose-date", "file": str(path.relative_to(root)), "line": i, "evidence": line})
    return findings


def scan_monster_cells(root: Path) -> list[dict]:
    """扫描表格中超长单元格。"""
    files = _md_files(
        [
            root / "README.md",
            root / "AGENTS.md",
            root / ".claude" / "rules",
            root / ".claude" / "skills",
            root / ".claude" / "commands",
        ]
    ) + _md_files(_plugin_docs(root, "README.md"))
    findings = []
    for path in files:
        fenced = _code_fence_ranges(path)
        for i, line in _lines(path):
            if i in fenced or not line.startswith("|") or set(line) <= set("|-: "):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            longest = max((len(c) for c in cells), default=0)
            if longest > MAX_TABLE_CELL:
                findings.append(
                    {
                        "rule": "monster-table-cell",
                        "file": str(path.relative_to(root)),
                        "line": i,
                        "evidence": f"单元格 {longest} 字 > {MAX_TABLE_CELL}：表格只做索引，明细下沉小节或 reference",
                    }
                )
    return findings


def scan_summary_duplication(root: Path) -> list[dict]:
    """扫描 SKILL.md 与自家 references 之间重复的长行。"""
    findings = []
    skills = sorted((root / ".claude" / "skills").glob("*/SKILL.md"))
    skills += sorted(p for plugin in _our_plugin_dirs(root) for p in (plugin / "skills").glob("*/SKILL.md"))
    for skill in skills:
        ref_dir = skill.parent / "references"
        if not ref_dir.is_dir():
            continue
        ref_lines: dict[str, list[str]] = defaultdict(list)
        for ref in _md_files([ref_dir]):
            fenced = _code_fence_ranges(ref)
            for i, line in _lines(ref):
                if i in fenced or len(line) < MIN_SKILL_DUP_LEN or _skippable(line):
                    continue
                ref_lines[line].append(f"{ref.relative_to(root)}:{i}")
        fenced_skill = _code_fence_ranges(skill)
        for i, line in _lines(skill):
            if i in fenced_skill or len(line) < MIN_SKILL_DUP_LEN or _skippable(line):
                continue
            if line in ref_lines:
                findings.append(
                    {
                        "rule": "summary-duplication",
                        "file": str(skill.relative_to(root)),
                        "line": i,
                        "evidence": line,
                        "reference_locations": ref_lines[line],
                    }
                )
    return findings


def collect(root: Path) -> dict:
    """运行全部扫描，返回 findings 与按规则计数。"""
    findings = (
        scan_always_loaded_duplicates(root)
        + scan_rule_path_noise(root)
        + scan_auto_load_restatement(root)
        + scan_load_process_narration(root)
        + scan_memory_rules(root)
        + scan_prose_dates(root)
        + scan_monster_cells(root)
        + scan_summary_duplication(root)
    )
    summary: dict[str, int] = defaultdict(int)
    for f in findings:
        summary[f["rule"]] += 1
    return {"root": str(root), "findings": findings, "summary": dict(sorted(summary.items()))}


def print_text(result: dict) -> None:
    """打印人类可读摘要。"""
    print(f"载体卫生扫描：{result['root']}")
    if not result["findings"]:
        print("未发现载体卫生问题。")
        return
    for rule, count in result["summary"].items():
        print(f"\n[{rule}] {count} 处")
        for f in result["findings"]:
            if f["rule"] != rule:
                continue
            loc = f.get("file", "")
            if f.get("line"):
                loc += f":{f['line']}"
            elif f.get("locations"):
                loc = " ↔ ".join(f["locations"])
            print(f"  - {loc} — {f['evidence']}")
    print(f"\n汇总：{result['summary']}")


def main() -> None:
    """命令行入口：扫描项目 harness 载体并输出结果。"""
    ap = argparse.ArgumentParser(description="项目 harness 载体卫生确定性扫描")
    ap.add_argument("--root", default=".", help="项目根目录（默认当前目录）")
    ap.add_argument("--format", choices=("text", "json"), default="text", help="输出格式")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"[错误] 根目录不存在：{root}", file=sys.stderr)
        sys.exit(2)
    result = collect(root)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_text(result)
    sys.exit(0)


if __name__ == "__main__":
    main()
