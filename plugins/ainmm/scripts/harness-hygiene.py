#!/usr/bin/env python3
"""项目 harness 载体卫生扫描（确定性信号，只读）。

用法:
  python3 harness-hygiene.py [--root <repo>] [--format text|json] [--only <规则ID,...>]

扫描十五类载体问题:
  - always-loaded-duplicate: AGENTS.md / CLAUDE.md 与 .claude/rules/*.md 之间逐字重复的规范行
  - always-loaded-near-duplicate: 归一化后近似重复的长行（抓改写式复述）
  - always-loaded-concept-duplicate: 同一概念簇在多个常驻文件里各有实质段落（发版 / 静默 / 配置 / 产出落点）
  - rule-path-noise: 对自动加载规则写「以 .claude/rules/... 为准 / 存在则读」的路径复述
  - auto-load-restatement: 对自动加载事实本身的复述（「项目规则已自动加载」等）
  - load-process-narration: 长篇描述「读 AGENTS.md/MEMORY + rules」的加载过程
  - memory-rule: .claude/rules 下的记忆专用规则文件（本地记忆无需 rule）
  - prose-date: AGENTS.md / rules / skills / commands 正文里的变更史日期
  - monster-table-cell: 表格单元格超过 300 字
  - summary-duplication: SKILL.md 与自家 references 之间重复的长行
  - cross-skill-duplicate: 同一长行出现在多个 skill / command / agent（canonical 指针句豁免）
  - pointer-orphan: docs 知识文档没有从 AGENTS.md / rules / README / docs 索引可达的入链
  - requirements-duplicate: 需求资产层重复（epic `_index.md` / feature `_feature.md` / story 之间）
  - spec-duplicate: spec 资产层重复（feature 基线 ↔ story，或 ≥3 个基线共用样板）
  - always-loaded-budget: 不作为 finding；输出常驻文件字符/行数指标供 eval 评分

输出: text 摘要或 JSON findings；退出码 0 正常、2 根目录错误。
"""

from __future__ import annotations

import argparse
import difflib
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
LOAD_NARRATION_EXCEPTIONS = ("load-process-narration", "加载过程复述", "不描述加载过程", "CLAUDE.md", "不读")
MIN_DUP_LEN = 30
MIN_SKILL_DUP_LEN = 40
MAX_TABLE_CELL = 300
MIN_NEAR_LEN = 28
NEAR_RATIO = 0.90
MIN_CROSS_SKILL_LEN = 50
PUNCT_RE = re.compile(r"[\s`*_>#|:：，。；、！？!?（）()\[\]{}<>\-—=~·\"'“”‘’/]+")
LINK_ONLY_RE = re.compile(r"^[-*]\s*\[[^\]]+\]\([^)]+\)\s*$")
POINTER_TOKENS = ("见 ", "详见", "指向", "canonical=", "指针")
CANONICAL_POINTERS = (
    "项目有 AGENTS.md / .claude/rules/ 时按项目实例化约定执行（缺失按本方法论执行，不凭记忆、不阻塞）。",
)
CONCEPT_CLUSTERS = {
    "release": re.compile(r"release\.sh|CHANGELOG|单提交发版"),
    "silent-failure": re.compile(r"exit 0|失败静默|静默 exit|不阻塞 Claude"),
    "config-carrier": re.compile(r"project\.local\.yaml|project\.example\.yaml|project\.yaml"),
    "artifact-location": re.compile(r"\.claude/reports|\.claude/logs|\.claude/handoff"),
}
ORPHAN_DOC_DIRS = ("domain", "decisions", "topics", "troubleshooting", "hooks")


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
    """跳过标题、表格分隔、代码围栏、纯链接与纯符号行。"""
    return (
        line.startswith(("#", "|", "```", "---", ">"))
        or bool(LINK_ONLY_RE.match(line))
        or not re.search(r"[\w一-鿿]", line)
    )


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


def _normalize(line: str) -> str:
    """归一化一行用于近似比较：去 markdown 符号、标点与空白，转小写。"""
    return PUNCT_RE.sub("", line).lower()


def _near_ratio(a: str, b: str) -> float:
    """归一化行的近似相似度；先用 4-gram 交集粗筛，再跑 difflib。"""
    if not a or not b:
        return 0.0
    longest = max(len(a), len(b))
    if abs(len(a) - len(b)) > max(8, int(0.3 * longest)):
        return 0.0
    grams_a = {a[i : i + 4] for i in range(max(0, len(a) - 3))}
    grams_b = {b[i : i + 4] for i in range(max(0, len(b) - 3))}
    if len(grams_a & grams_b) < 3:
        return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def _substantive(line: str) -> bool:
    """判断是否为实质规范行（非指针、非表格、非标题、非红线）。"""
    if len(_normalize(line)) < 20 or _skippable(line) or "**禁**" in line:
        return False
    return not any(token in line for token in POINTER_TOKENS)


def _always_loaded_files(root: Path) -> list[Path]:
    """返回每会话常驻的 markdown 文件（AGENTS / CLAUDE / rules）。"""
    return _md_files([root / "AGENTS.md", root / "CLAUDE.md", root / ".claude" / "rules"])


def _rule_has_paths(path: Path) -> bool:
    """判断 rules 文件是否用 paths frontmatter 条件加载。"""
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    if not text.startswith("---"):
        return False
    parts = text.split("---", 2)
    if len(parts) < 3:
        return False
    return bool(re.search(r"^paths:", parts[1], re.M))


def _local_link_targets(path: Path) -> set[Path]:
    """提取 markdown 文件里的本地链接目标（解析为绝对路径）。"""
    targets: set[Path] = set()
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return targets
    for match in re.finditer(r"\[[^\]]*\]\(([^)\s]+)\)", text):
        raw = match.group(1).split("#", 1)[0].strip()
        if not raw or raw.startswith(("http://", "https://", "mailto:")):
            continue
        targets.add((path.parent / raw).resolve())
    return targets


def _skill_command_files(root: Path) -> list[Path]:
    """返回 skill / command / agent 的 markdown 文件。"""
    files = _md_files([root / ".claude" / "skills"])
    for plugin in _our_plugin_dirs(root):
        files.extend(_md_files([plugin / "skills", plugin / "commands", plugin / "agents"]))
    return sorted(set(files))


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


def scan_always_loaded_near_duplicates(root: Path) -> list[dict]:
    """扫描常驻载体之间归一化后近似重复的长行（抓改写式复述）。"""
    entries: list[tuple[str, str, str]] = []
    for path in _always_loaded_files(root):
        fenced = _code_fence_ranges(path)
        for i, line in _lines(path):
            if i in fenced or _skippable(line):
                continue
            norm = _normalize(line)
            if len(norm) < MIN_NEAR_LEN or any(token in line for token in POINTER_TOKENS):
                continue
            entries.append((f"{path.relative_to(root)}:{i}", norm, line))
    findings = []
    for idx, (loc_a, norm_a, raw_a) in enumerate(entries):
        for loc_b, norm_b, _ in entries[idx + 1 :]:
            if loc_a.rsplit(":", 1)[0] == loc_b.rsplit(":", 1)[0]:
                continue
            longest = max(len(norm_a), len(norm_b))
            if abs(len(norm_a) - len(norm_b)) > max(10, int(0.35 * longest)):
                continue
            ratio = difflib.SequenceMatcher(None, norm_a, norm_b).ratio()
            if ratio >= NEAR_RATIO:
                findings.append(
                    {
                        "rule": "always-loaded-near-duplicate",
                        "evidence": raw_a,
                        "locations": sorted([loc_a, loc_b]),
                        "similarity": round(ratio, 3),
                    }
                )
    return findings


def scan_always_loaded_concepts(root: Path) -> list[dict]:
    """扫描同一概念簇在多个常驻文件里各有实质段落的情况。"""
    per_concept: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for path in _always_loaded_files(root):
        fenced = _code_fence_ranges(path)
        rel = str(path.relative_to(root))
        for i, line in _lines(path):
            if i in fenced or not _substantive(line):
                continue
            for concept, pattern in CONCEPT_CLUSTERS.items():
                if pattern.search(line):
                    per_concept[concept][rel].append(f"{rel}:{i}")
    findings = []
    for concept, files in per_concept.items():
        hit_files = {name: locs for name, locs in files.items() if len(locs) >= 2}
        if len(hit_files) >= 2:
            findings.append(
                {
                    "rule": "always-loaded-concept-duplicate",
                    "concept": concept,
                    "locations": sorted(loc for locs in hit_files.values() for loc in locs),
                    "evidence": f"概念 {concept} 在 {len(hit_files)} 个常驻文件各有实质段落",
                }
            )
    return findings


def scan_cross_skill_duplicates(root: Path) -> list[dict]:
    """扫描同一长行出现在多个 skill / command / agent 的情况。"""
    canonical = {_normalize(line) for line in CANONICAL_POINTERS}
    owners: dict[str, dict] = {}
    for path in _skill_command_files(root):
        fenced = _code_fence_ranges(path)
        for i, line in _lines(path):
            if i in fenced or _skippable(line):
                continue
            norm = _normalize(line)
            if len(norm) < MIN_CROSS_SKILL_LEN or norm in canonical or "投影：canonical" in line:
                continue
            if any(token in line for token in POINTER_TOKENS):
                continue
            entry = owners.setdefault(norm, {"evidence": line, "locations": []})
            entry["locations"].append(f"{path.relative_to(root)}:{i}")
    findings = []
    for entry in owners.values():
        if len({loc.rsplit(":", 1)[0] for loc in entry["locations"]}) >= 3:
            findings.append(
                {
                    "rule": "cross-skill-duplicate",
                    "evidence": entry["evidence"],
                    "locations": sorted(entry["locations"]),
                }
            )
    return findings


def scan_pointer_orphans(root: Path) -> list[dict]:
    """扫描 docs 知识文档没有可达入链的情况。"""
    docs = root / "docs"
    if not docs.is_dir():
        return []
    starts = [root / "AGENTS.md", root / "CLAUDE.md", root / "README.md", docs / "README.md"]
    starts += _md_files([root / ".claude" / "rules"])
    seen: set[Path] = set()
    queue = [path.resolve() for path in starts if path.is_file()]
    root_resolved = root.resolve()
    while queue:
        path = queue.pop()
        if path in seen or not path.is_file():
            continue
        seen.add(path)
        for target in _local_link_targets(path):
            try:
                target.relative_to(root_resolved)
            except ValueError:
                continue
            if target.is_file() and target not in seen:
                queue.append(target)
    findings = []
    for sub in ORPHAN_DOC_DIRS:
        base = docs / sub
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.md")):
            if path.resolve() not in seen:
                findings.append(
                    {
                        "rule": "pointer-orphan",
                        "file": str(path.relative_to(root)),
                        "evidence": "无 AGENTS / rules / README / docs 索引入链",
                    }
                )
    return findings


def _frontmatter_line_numbers(path: Path) -> set[int]:
    """返回 frontmatter 的行号集合（0 基，含两条 ---）。"""
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return set()
    if not lines or lines[0].strip() != "---":
        return set()
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return set(range(0, i + 1))
    return set()


def _asset_entries(paths: list[Path], root: Path) -> list[tuple[str, str, str]]:
    """收集资产文件的有效行（排除 frontmatter、指针、标题与代码围栏）。"""
    entries: list[tuple[str, str, str]] = []
    for path in paths:
        frontmatter = _frontmatter_line_numbers(path)
        fenced = _code_fence_ranges(path)
        for i, line in _lines(path):
            if (i - 1) in frontmatter or i in fenced or _skippable(line):
                continue
            norm = _normalize(line)
            if len(norm) < 30 or line.startswith("- 依赖") or any(token in line for token in POINTER_TOKENS):
                continue
            entries.append((f"{path.relative_to(root)}:{i}", norm, line))
    return entries


def _asset_duplicate_findings(files: list[Path], root: Path, rule: str, scope: str) -> list[dict]:
    """在给定文件集合中找逐字重复行。"""
    entries = _asset_entries(files, root)
    exact: dict[str, dict] = {}
    for loc, norm, line in entries:
        entry = exact.setdefault(norm, {"evidence": line, "locations": []})
        entry["locations"].append(loc)
    findings = []
    for entry in exact.values():
        if len({loc.rsplit(":", 1)[0] for loc in entry["locations"]}) >= 2:
            findings.append(
                {
                    "rule": rule,
                    "scope": scope,
                    "match": "exact",
                    "evidence": entry["evidence"],
                    "locations": sorted(entry["locations"]),
                }
            )
    return findings


def _asset_near_findings(primary: list[Path], secondary: list[Path], root: Path, rule: str, scope: str) -> list[dict]:
    """跨层近似重复：主载体（index/feature/baseline）↔ 次级载体（story），每文件取最佳匹配。"""
    prim_entries = _asset_entries(primary, root)
    sec_entries = _asset_entries(secondary, root)
    best: dict[tuple[str, str], tuple[float, str, str, str]] = {}
    for loc_a, norm_a, raw_a in prim_entries:
        for loc_b, norm_b, _ in sec_entries:
            ratio = _near_ratio(norm_a, norm_b)
            if ratio < 0.95:
                continue
            key = (loc_a, loc_b.rsplit(":", 1)[0])
            if key not in best or ratio > best[key][0]:
                best[key] = (ratio, loc_a, loc_b, raw_a)
    findings = []
    for ratio, loc_a, loc_b, raw_a in best.values():
        findings.append(
            {
                "rule": rule,
                "scope": scope,
                "match": "near",
                "similarity": round(ratio, 3),
                "evidence": raw_a,
                "locations": sorted([loc_a, loc_b]),
            }
        )
    return findings


def scan_requirements_duplicates(root: Path) -> list[dict]:
    """扫描需求资产层重复：epic _index.md / feature _feature.md / story 之间。"""
    base = root / "docs" / "requirements"
    if not base.is_dir():
        return []
    findings = []
    for epic in sorted(p for p in base.iterdir() if p.is_dir() and p.name.startswith("epic-")):
        files = _md_files([epic])
        files = [
            path
            for path in files
            if path.name == "_index.md" or path.name == "_feature.md" or path.name.startswith("story-")
        ]
        if len(files) >= 2:
            findings.extend(_asset_duplicate_findings(files, root, "requirements-duplicate", epic.name))
            primary = [path for path in files if path.name in ("_index.md", "_feature.md")]
            secondary = [path for path in files if path.name.startswith("story-")]
            if primary and secondary:
                findings.extend(_asset_near_findings(primary, secondary, root, "requirements-duplicate", epic.name))
    return findings


def scan_spec_duplicates(root: Path) -> list[dict]:
    """扫描 spec 资产层重复：feature 基线 ↔ story，以及跨基线样板。"""
    base = root / "docs" / "spec"
    if not base.is_dir():
        return []
    findings = []
    baselines: list[Path] = []
    for baseline in sorted(base.rglob("_baseline.md")):
        baselines.append(baseline)
        feature = baseline.parent
        files = [baseline] + sorted(feature.glob("story-*.md"))
        if len(files) >= 2:
            scope = str(feature.relative_to(root))
            findings.extend(_asset_duplicate_findings(files, root, "spec-duplicate", scope))
            findings.extend(
                _asset_near_findings(
                    [baseline],
                    [path for path in files if path.name.startswith("story-")],
                    root,
                    "spec-duplicate",
                    scope,
                )
            )
    if len(baselines) >= 3:
        owners: dict[str, dict] = {}
        for path in baselines:
            frontmatter = _frontmatter_line_numbers(path)
            fenced = _code_fence_ranges(path)
            for i, line in _lines(path):
                if (i - 1) in frontmatter or i in fenced or _skippable(line):
                    continue
                norm = _normalize(line)
                if len(norm) < 30 or any(token in line for token in POINTER_TOKENS):
                    continue
                entry = owners.setdefault(norm, {"evidence": line, "locations": []})
                entry["locations"].append(f"{path.relative_to(root)}:{i}")
        for entry in owners.values():
            if len({loc.rsplit(":", 1)[0] for loc in entry["locations"]}) >= 3:
                findings.append(
                    {
                        "rule": "spec-duplicate",
                        "scope": "baseline-boilerplate",
                        "match": "exact",
                        "evidence": entry["evidence"],
                        "locations": sorted(entry["locations"]),
                    }
                )
    return findings


def always_loaded_metrics(root: Path) -> dict:
    """统计常驻与条件加载文件的字符/行数，供 eval 成本评分。"""
    rows = []
    conditional = []
    for path in _always_loaded_files(root):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        row = {"file": str(path.relative_to(root)), "lines": len(text.splitlines()), "chars": len(text)}
        (conditional if _rule_has_paths(path) else rows).append(row)
    rows.sort(key=lambda row: -row["chars"])
    conditional.sort(key=lambda row: -row["chars"])
    return {
        "files": rows,
        "lines": sum(row["lines"] for row in rows),
        "chars": sum(row["chars"] for row in rows),
        "conditional": conditional,
        "conditional_lines": sum(row["lines"] for row in conditional),
        "conditional_chars": sum(row["chars"] for row in conditional),
    }


def collect(root: Path, only: set[str] | None = None) -> dict:
    """运行扫描，返回 findings、按规则计数与常驻预算指标。"""
    scanners = {
        "always-loaded-duplicate": scan_always_loaded_duplicates,
        "always-loaded-near-duplicate": scan_always_loaded_near_duplicates,
        "always-loaded-concept-duplicate": scan_always_loaded_concepts,
        "rule-path-noise": scan_rule_path_noise,
        "auto-load-restatement": scan_auto_load_restatement,
        "load-process-narration": scan_load_process_narration,
        "memory-rule": scan_memory_rules,
        "prose-date": scan_prose_dates,
        "monster-table-cell": scan_monster_cells,
        "summary-duplication": scan_summary_duplication,
        "cross-skill-duplicate": scan_cross_skill_duplicates,
        "pointer-orphan": scan_pointer_orphans,
        "requirements-duplicate": scan_requirements_duplicates,
        "spec-duplicate": scan_spec_duplicates,
    }
    findings = []
    for rule, scanner in scanners.items():
        if only and rule not in only:
            continue
        findings.extend(scanner(root))
    summary: dict[str, int] = defaultdict(int)
    for finding in findings:
        summary[finding["rule"]] += 1
    return {
        "root": str(root),
        "findings": findings,
        "summary": dict(sorted(summary.items())),
        "metrics": {"always_loaded": always_loaded_metrics(root)},
    }


def print_text(result: dict) -> None:
    """打印人类可读摘要。"""
    print(f"载体卫生扫描：{result['root']}")
    metrics = result.get("metrics", {}).get("always_loaded")
    if metrics:
        print(f"常驻层：{len(metrics['files'])} 文件 / {metrics['lines']} 行 / {metrics['chars']} 字符")
        for row in metrics["files"]:
            print(f"  - {row['file']}：{row['lines']} 行 / {row['chars']} 字符")
        if metrics.get("conditional"):
            print(
                f"条件层（paths）：{len(metrics['conditional'])} 文件 / "
                f"{metrics['conditional_lines']} 行 / {metrics['conditional_chars']} 字符"
            )
            for row in metrics["conditional"]:
                print(f"  - {row['file']}：{row['lines']} 行 / {row['chars']} 字符")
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
    ap.add_argument("--only", default="", help="逗号分隔的规则 ID 子集（默认全部）")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"[错误] 根目录不存在：{root}", file=sys.stderr)
        sys.exit(2)
    only = {item.strip() for item in args.only.split(",") if item.strip()} or None
    result = collect(root, only=only)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_text(result)
    sys.exit(0)


if __name__ == "__main__":
    main()
