#!/usr/bin/env python3
"""AINMM 知识库确定性审计（只读）。

用法:
  python3 knowledge-audit.py [--root <repo>] [--docs-root docs] [--only <dirs>]
                             [--exclude <glob>] [--depth-threshold 0.7]
                             [--format text|json]

输入: 项目根下的 docs/ 目录（默认）；`--only` 限定顶层目录，`--exclude` 排除
      glob（可重复或逗号分隔）。
输出: 逐文件指标（类型/行数/标题数/frontmatter/占位标记/过程产物引用/绝对路径/
      墓碑句/缺失小节/深度分/入链数）+ 逐目录指标（README/索引段/文件数）+
      summary。text 为摘要，json 为完整结构。
退出码: 0 正常；2 根目录或 docs-root 不存在。
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

# 文档类型 → 深度契约必含关键词（启发式；权威表见 knowledge-audit.md 第 2 节）。
REQUIRED_SECTIONS: dict[str, tuple[str, ...]] = {
    "architecture": ("边界", "视图", "分层", "决策", "原则", "失败", "部署"),
    "flows": ("触发", "步骤", "状态", "异常", "失败", "补偿"),
    "services": ("职责", "契约", "语义", "错误", "依赖", "所有权"),
    "domain": ("术语", "不变式", "约束", "状态", "规则", "反例"),
    "data-model": ("决策", "约束", "索引", "迁移", "归档", "保留"),
    "infrastructure": ("中间件", "缓存", "MQ", "消息", "降级", "版本"),
    "ops": ("环境", "配置", "发布", "回滚", "监控", "告警"),
    "sop": ("前置", "步骤", "完成", "验证", "回退", "异常"),
    "ui": ("路由", "交互", "状态", "组件", "可访问", "a11y"),
    "decisions": ("背景", "备选", "结论", "决定", "后果", "影响"),
    "debt": ("成因", "影响", "偿还", "证据"),
    "dir-readme": ("定位", "放什么", "命名", "索引"),
    "root-readme": ("索引", "知识地图", "约定"),
}

PLACEHOLDER_RE = re.compile(r"AI 初稿|待人工确认|待确认|待补|占位|TODO|TBD")
PROCESS_REF_RE = re.compile(
    r"\.claude/(?:specs|todo|plans|reports|memory)\b|workspace\.(?:local|example)|\.claude/settings\.local\.json"
)
ABS_PATH_RE = re.compile(r"(?<![\w.])/(?:Users|home)/[^\s`)\]\"']+|[A-Za-z]:\\[^\s`)\]\"']+")
TOMBSTONE_RE = re.compile(r"已退役|已删除|已迁移|已并入|（原 |\(原 ")
EVIDENCE_RE = re.compile(r"`[^`\n]+\.(?:java|kt|py|ts|tsx|js|jsx|vue|sql|ya?ml|json|md|sh|xml|properties):\d+`")
FRONTMATTER_BLOCK_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
LEGACY_FRESHNESS_RE = re.compile(r"^>\s*保鲜[:：].*source_files", re.MULTILINE)
MISPLACED_NAME_RE = re.compile(r"(?:^|[-_])(?:plan|roadmap|milestone|todo|schedule)(?:[-_.]|$)", re.IGNORECASE)
MISPLACED_TEXT_RE = re.compile(r"里程碑|任务清单|排期|开发顺序|执行计划")
REWRITE_EXEMPT_TYPES = {"requirements", "spec", "backlog"}
README_EXEMPT_DIRS = {"requirements", "spec", "backlog"}


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(description="AINMM 知识库确定性审计（只读）")
    parser.add_argument("--root", default=".", help="项目根目录（默认当前目录）")
    parser.add_argument("--docs-root", default="docs", help="知识库根（默认 docs）")
    parser.add_argument("--only", action="append", default=[], help="限定顶层目录（可重复或逗号分隔）")
    parser.add_argument("--exclude", action="append", default=[], help="排除 glob（可重复或逗号分隔）")
    parser.add_argument("--depth-threshold", type=float, default=0.7, help="深度分阈值（默认 0.7）")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="输出格式")
    return parser.parse_args()


def split_csv(values: list[str]) -> list[str]:
    """展开重复传入或逗号分隔的参数。"""
    items: list[str] = []
    for value in values:
        items.extend(part.strip() for part in value.split(",") if part.strip())
    return items


def parse_frontmatter(text: str) -> dict[str, object]:
    """解析文首 YAML frontmatter 的常用子集。

    只覆盖知识文档用到的键：顶层标量、`metadata` 嵌套标量、`source_files` 列表。
    解析失败返回空 dict（审计不因文头坏掉而中断）。
    """
    match = FRONTMATTER_BLOCK_RE.match(text)
    if not match:
        return {}
    result: dict[str, object] = {}
    current_map: dict[str, object] | None = None
    current_list: list[str] | None = None
    for raw_line in match.group(1).splitlines():
        line = raw_line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        stripped = line.strip()
        if stripped.startswith("- ") and current_list is not None:
            current_list.append(stripped[2:].strip().strip("'\""))
            continue
        if ":" not in stripped:
            continue
        key, value = stripped.split(":", 1)
        key = key.strip()
        value = value.strip().strip("'\"")
        indent = len(line) - len(line.lstrip())
        if indent == 0:
            current_list = None
            if value:
                result[key] = value
                current_map = None
            else:
                result[key] = {}
                current_map = result[key] if isinstance(result[key], dict) else None
        elif current_map is not None:
            current_map[key] = value
            current_list = None
            if not value:
                nested: list[str] = []
                current_map[key] = nested
                current_list = nested
    return result


def doc_type(rel_path: Path) -> str:
    """按相对路径推断文档类型（glossary 独立类型——术语表是词条清单，不做深度契约）。"""
    parts = rel_path.parts
    if len(parts) == 1:
        return "root-readme" if rel_path.name == "README.md" else "root-doc"
    if rel_path.name == "README.md":
        return "dir-readme"
    if rel_path.stem == "glossary":
        return "glossary"
    return parts[0]


def required_sections(kind: str) -> tuple[str, ...]:
    """返回文档类型的深度契约关键词。"""
    return REQUIRED_SECTIONS.get(kind, ())


def matches_scope(rel_root: str, rel_docs: str, only: list[str]) -> bool:
    """判断路径是否命中 --only（同时接受项目根相对与 docs 根相对）。"""
    if not only:
        return True
    for item in only:
        prefix = item.rstrip("/")
        if rel_root == prefix or rel_root.startswith(prefix + "/"):
            return True
        if rel_docs == prefix or rel_docs.startswith(prefix + "/"):
            return True
    return False


def matches_exclude(rel_root: str, rel_docs: str, excludes: list[str]) -> bool:
    """判断路径是否命中 --exclude glob（两种相对路径都试）。"""
    return any(fnmatch.fnmatch(rel_root, pattern) or fnmatch.fnmatch(rel_docs, pattern) for pattern in excludes)


def discover_docs(root: Path, docs_root: Path, only: list[str], excludes: list[str]) -> list[Path]:
    """列出 docs-root 下的 markdown 文件（优先用 git 遵守 .gitignore）。"""
    rel_docs = docs_root.relative_to(root).as_posix() if docs_root.is_relative_to(root) else docs_root.as_posix()
    paths: list[Path] = []
    try:
        completed = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "--", rel_docs],
            capture_output=True,
            text=True,
            check=True,
        )
        paths = [root / line.strip() for line in completed.stdout.splitlines() if line.strip().endswith(".md")]
    except (OSError, subprocess.CalledProcessError):
        paths = sorted(docs_root.rglob("*.md"))
    result: list[Path] = []
    for path in paths:
        rel = path.relative_to(root)
        rel_posix = rel.as_posix()
        docs_posix = path.relative_to(docs_root).as_posix()
        if not matches_scope(rel_posix, docs_posix, only):
            continue
        if matches_exclude(rel_posix, docs_posix, excludes):
            continue
        result.append(path)
    return sorted(set(result))


def count_headings(text: str) -> int:
    """统计 markdown 标题行数。"""
    return sum(1 for line in text.splitlines() if re.match(r"^#{1,6}\s", line))


PROSE_BLOCK_MAX = 300
PROSE_SECTION_BLOCKS = 20
PROSE_SECTION_LINES = 150
PROSE_LIST_DEPTH = 3
LIST_ITEM_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def _prose_scan(text: str) -> tuple[list[tuple[int, int]], list[tuple[int, int, str]], list[int], int]:
    """解析正文块与标题，返回 (blocks[(起始行, 字数)], headings[(行, 级别, 标题)], 嵌套括号行, 最大列表深度)。"""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() in ("---", "..."):
                start = idx + 1
                break
    blocks: list[tuple[int, int]] = []
    headings: list[tuple[int, int, str]] = []
    nested: list[int] = []
    max_depth = 0
    buffer: list[str] = []
    block_line = 0
    in_fence = False
    in_comment = False

    def flush() -> None:
        nonlocal buffer, block_line
        if buffer:
            blocks.append((block_line, len(re.sub(r"\s+", "", " ".join(buffer)))))
            buffer = []

    for idx in range(start, len(lines)):
        raw = lines[idx]
        line_no = idx + 1
        stripped = raw.strip()
        if in_comment:
            if "-->" in stripped:
                in_comment = False
            continue
        if stripped.startswith("<!--"):
            flush()
            if "-->" not in stripped:
                in_comment = True
            continue
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            flush()
            continue
        if in_fence:
            continue
        if not stripped:
            flush()
            continue
        if stripped.startswith("#"):
            flush()
            level = len(stripped) - len(stripped.lstrip("#"))
            if 1 <= level <= 6 and stripped[level : level + 1] in (" ", "\t"):
                headings.append((line_no, level, stripped[level:].strip()))
            continue
        if stripped.startswith("|"):
            flush()
            continue
        clean = INLINE_CODE_RE.sub("", raw)
        depth = 0
        for char in clean:
            if char == "（":
                depth += 1
                if depth >= 2 and line_no not in nested:
                    nested.append(line_no)
            elif char == "）":
                depth = max(0, depth - 1)
        match = LIST_ITEM_RE.match(raw)
        if match:
            flush()
            block_line = line_no
            max_depth = max(max_depth, len(match.group(1).expandtabs(2)) // 2 + 1)
        elif not buffer:
            block_line = line_no
        if stripped.startswith(">"):
            stripped = stripped.lstrip(">").strip()
        buffer.append(stripped)
    flush()
    return blocks, headings, nested, max_depth


def prose_metrics(text: str) -> dict[str, object]:
    """正文可读性指标（块 >300 字、嵌套括号、标题跳级、超长小节、列表深度）。"""
    blocks, headings, nested, max_depth = _prose_scan(text)
    long_blocks = [(line, size) for line, size in blocks if size > PROSE_BLOCK_MAX]
    jumps = [
        (line, prev[1], level) for prev, (line, level, _title) in zip(headings, headings[1:]) if level > prev[1] + 1
    ]
    long_sections: list[tuple[int, int, int]] = []
    total_lines = len(text.splitlines())
    boundaries = [(line, level) for line, level, _title in headings] + [(total_lines + 1, 0)]
    owners: list[int] = []
    cursor = -1
    for block_line, _size in blocks:
        while cursor + 1 < len(headings) and headings[cursor + 1][0] < block_line:
            cursor += 1
        owners.append(cursor)
    for index, (line_no, level, _title) in enumerate(headings):
        if level not in (2, 3):
            continue
        end_line = next(
            (line for line, lv in boundaries[index + 1 :] if lv and lv <= level),
            boundaries[-1][0],
        )
        has_children = any(lv > level for line, lv in boundaries[index + 1 :] if line_no < line < end_line)
        direct_blocks = sum(1 for owner in owners if owner == index)
        if direct_blocks > PROSE_SECTION_BLOCKS or (not has_children and end_line - line_no > PROSE_SECTION_LINES):
            long_sections.append((line_no, direct_blocks, end_line - line_no))
    return {
        "long_blocks": [{"line": line, "chars": size} for line, size in long_blocks],
        "max_block_chars": max((size for _line, size in blocks), default=0),
        "nested_paren_lines": nested,
        "heading_jumps": [{"line": line, "from": src, "to": dst} for line, src, dst in jumps],
        "long_sections": [{"line": line, "blocks": count, "lines": size} for line, count, size in long_sections],
        "max_list_depth": max_depth,
    }


def missing_sections(text: str, kind: str) -> list[str]:
    """返回深度契约中未出现的关键词。"""
    lowered = text.lower()
    return [word for word in required_sections(kind) if word.lower() not in lowered]


def depth_score(text: str, kind: str, lines: int, headings: int, source_files: int) -> float:
    """按小节覆盖、证据密度、结构、长度计算 0-1 深度分（启发式）。"""
    required = required_sections(kind)
    section_ratio = 1.0 if not required else 1.0 - len(missing_sections(text, kind)) / len(required)
    evidence_count = len(EVIDENCE_RE.findall(text)) + source_files
    evidence_ratio = min(1.0, evidence_count / 3.0)
    structure_ratio = min(1.0, headings / 5.0)
    length_ratio = min(1.0, lines / 80.0)
    return round(0.5 * section_ratio + 0.25 * evidence_ratio + 0.15 * structure_ratio + 0.10 * length_ratio, 2)


def audit_file(root: Path, docs_root: Path, path: Path, texts: dict[str, str], threshold: float) -> dict[str, object]:
    """审计单篇文档并返回指标。"""
    rel = path.relative_to(root)
    rel_posix = rel.as_posix()
    text = texts[rel_posix]
    kind = doc_type(path.relative_to(docs_root))
    frontmatter = parse_frontmatter(text)
    metadata = frontmatter.get("metadata") if isinstance(frontmatter.get("metadata"), dict) else {}
    source_files = metadata.get("source_files") if isinstance(metadata, dict) else None
    if not isinstance(source_files, list):
        source_files = []
    lines = text.count("\n") + (0 if text.endswith("\n") else 1)
    headings = count_headings(text)
    targets = {rel_posix}
    if path.name == "README.md":
        targets.add(f"{path.parent.name}/README.md")
    else:
        targets.add(path.name)
    inbound = sum(
        1
        for other, other_text in texts.items()
        if other != rel_posix and any(target in other_text for target in targets)
    )
    score = depth_score(text, kind, lines, headings, len(source_files))
    return {
        "path": rel_posix,
        "type": kind,
        "lines": lines,
        "headings": headings,
        "frontmatter": frontmatter,
        "has_confirmed": bool(metadata.get("confirmed")) if isinstance(metadata, dict) else False,
        "has_source_files": bool(source_files),
        "has_anchor_commit": bool(metadata.get("anchor_commit")) if isinstance(metadata, dict) else False,
        "has_origin_session_id": bool(metadata.get("originSessionId")) if isinstance(metadata, dict) else False,
        "legacy_freshness_blockquote": bool(LEGACY_FRESHNESS_RE.search(text)),
        "placeholder_markers": sorted(set(PLACEHOLDER_RE.findall(text))),
        "process_refs": sorted(set(PROCESS_REF_RE.findall(text))),
        "absolute_paths": sorted(set(ABS_PATH_RE.findall(text))),
        "tombstone_hits": []
        if kind in {"decisions", "topics", "dir-readme", "root-readme"}
        else sorted(set(TOMBSTONE_RE.findall(text))),
        "required_sections": list(required_sections(kind)),
        "missing_sections": missing_sections(text, kind),
        "depth_score": score,
        "thin": score < threshold,
        "prose": prose_metrics(text),
        "rewrite_allowed": kind not in REWRITE_EXEMPT_TYPES,
        "misplaced_hint": kind not in REWRITE_EXEMPT_TYPES | {"root-readme", "dir-readme", "decisions", "topics"}
        and (bool(MISPLACED_NAME_RE.search(path.stem)) or bool(MISPLACED_TEXT_RE.search(text))),
        "inbound_refs": inbound,
    }


def audit_directories(root: Path, docs_root: Path, only: list[str], excludes: list[str]) -> list[dict[str, object]]:
    """审计 docs 下每个目录的 README 与索引段。"""
    results: list[dict[str, object]] = []
    directories = [docs_root] + sorted(path for path in docs_root.rglob("*") if path.is_dir())
    for directory in directories:
        if not directory.is_dir():
            continue
        rel = directory.relative_to(root)
        rel_posix = rel.as_posix()
        docs_posix = directory.relative_to(docs_root).as_posix() if directory != docs_root else "."
        if not matches_scope(rel_posix, docs_posix, only):
            continue
        if matches_exclude(rel_posix, docs_posix, excludes):
            continue
        readme = directory / "README.md"
        files = sorted(path for path in directory.glob("*.md") if path != readme)
        text = readme.read_text(encoding="utf-8", errors="replace") if readme.is_file() else ""
        docs_top = docs_posix.split("/", 1)[0] if docs_posix != "." else ""
        results.append(
            {
                "path": rel_posix,
                "readme": readme.is_file(),
                "readme_expected": docs_top not in README_EXEMPT_DIRS,
                "readme_lines": text.count("\n") + (0 if text.endswith("\n") else 1) if text else 0,
                "has_index_section": bool(re.search(r"^##\s+索引", text, re.MULTILINE)) or "index:auto:begin" in text,
                "file_count": len(files),
            }
        )
    return results


def build_report(
    root: Path, docs_root: Path, threshold: float, only: list[str], excludes: list[str]
) -> dict[str, object]:
    """构建完整审计报告。"""
    paths = discover_docs(root, docs_root, only, excludes)
    texts = {path.relative_to(root).as_posix(): path.read_text(encoding="utf-8", errors="replace") for path in paths}
    files = [audit_file(root, docs_root, path, texts, threshold) for path in paths]
    directories = audit_directories(root, docs_root, only, excludes)
    return {
        "version": 1,
        "root": str(root),
        "docs_root": docs_root.relative_to(root).as_posix() if docs_root.is_relative_to(root) else str(docs_root),
        "depth_threshold": threshold,
        "summary": {
            "files": len(files),
            "thin": sum(1 for item in files if item["thin"]),
            "thin_rewritable": sum(1 for item in files if item["thin"] and item["rewrite_allowed"]),
            "rewrite_exempt": sum(1 for item in files if not item["rewrite_allowed"]),
            "misplaced_hint_files": sum(1 for item in files if item["misplaced_hint"]),
            "process_ref_files": sum(1 for item in files if item["process_refs"]),
            "absolute_path_files": sum(1 for item in files if item["absolute_paths"]),
            "tombstone_files": sum(1 for item in files if item["tombstone_hits"]),
            "missing_frontmatter": sum(1 for item in files if not item["frontmatter"]),
            "missing_freshness": sum(
                1
                for item in files
                if item["type"] not in {"root-readme", "dir-readme", "requirements", "spec", "backlog"}
                and not item["has_source_files"]
            ),
            "legacy_freshness_blockquote": sum(1 for item in files if item["legacy_freshness_blockquote"]),
            "long_block_files": sum(1 for item in files if item["prose"]["long_blocks"]),
            "long_blocks_total": sum(len(item["prose"]["long_blocks"]) for item in files),
            "nested_paren_files": sum(1 for item in files if item["prose"]["nested_paren_lines"]),
            "heading_jump_files": sum(1 for item in files if item["prose"]["heading_jumps"]),
            "long_section_files": sum(1 for item in files if item["prose"]["long_sections"]),
            "dirs_without_readme": sum(1 for item in directories if item["readme_expected"] and not item["readme"]),
            "dirs_without_index": sum(
                1
                for item in directories
                if item["readme_expected"] and item["readme"] and not item["has_index_section"]
            ),
        },
        "files": files,
        "directories": directories,
    }


def print_text(report: dict[str, object]) -> None:
    """打印人类可读摘要。"""
    summary = report["summary"]
    print(
        f"docs-root: {report['docs_root']}  files: {summary['files']}  "
        f"thin: {summary['thin']} (rewritable {summary['thin_rewritable']})"
    )
    print(
        "problems: "
        f"process_refs={summary['process_ref_files']} "
        f"absolute_paths={summary['absolute_path_files']} "
        f"tombstones={summary['tombstone_files']} "
        f"misplaced={summary['misplaced_hint_files']} "
        f"missing_frontmatter={summary['missing_frontmatter']} "
        f"missing_freshness={summary['missing_freshness']} "
        f"legacy_freshness_blockquote={summary['legacy_freshness_blockquote']}"
    )
    print(f"directories: without_readme={summary['dirs_without_readme']} without_index={summary['dirs_without_index']}")
    print(
        "prose: "
        f"long_block_files={summary['long_block_files']} "
        f"long_blocks={summary['long_blocks_total']} "
        f"nested_paren_files={summary['nested_paren_files']} "
        f"heading_jump_files={summary['heading_jump_files']} "
        f"long_section_files={summary['long_section_files']}"
    )
    for item in report["files"]:
        if (
            item["thin"]
            or item["process_refs"]
            or item["absolute_paths"]
            or item["tombstone_hits"]
            or item["misplaced_hint"]
            or item["prose"]["long_blocks"]
        ):
            print(
                f"- {item['path']} type={item['type']} score={item['depth_score']} "
                f"rewrite={item['rewrite_allowed']} misplaced={item['misplaced_hint']} "
                f"missing={item['missing_sections']} refs={item['process_refs']} "
                f"long_blocks={len(item['prose']['long_blocks'])}"
            )


def main() -> int:
    """入口：解析参数、构建报告、输出。"""
    args = parse_args()
    root = Path(args.root).expanduser().resolve()
    docs_root = (root / args.docs_root).resolve() if not Path(args.docs_root).is_absolute() else Path(args.docs_root)
    if not root.is_dir() or not docs_root.is_dir():
        print(f"knowledge-audit: 根目录或 docs-root 不存在: root={root} docs={docs_root}", file=sys.stderr)
        return 2
    report = build_report(root, docs_root, args.depth_threshold, split_csv(args.only), split_csv(args.exclude))
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_text(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
