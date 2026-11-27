#!/usr/bin/env python3
"""AINMM 文档生命周期扫描（确定性信号，只读）。

用法:
  python3 clean-scan.py [--root <repo>] [--only <carriers>] [--older-than <days>]
                        [--format text|json]

载位: decisions / topics / backlog / requirements / debt / memory / todo。
输出: 每个条目的动作建议（keep / review / merge / distill / delete / blocked）
      与证据（status / inbound_refs / age_days / checkboxes / tracked / stale_refs）。
退出码: 0 正常；2 根目录或 git 环境错误。
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

CARRIERS = ("decisions", "topics", "backlog", "requirements", "debt", "memory", "todo")
TEXT_EXTS = {".md", ".mjs", ".py", ".sh", ".json", ".yaml", ".yml", ".ts"}
DEAD_STATUS = {"superseded", "deprecated", "withdrawn", "archived"}
STATUS_RE = re.compile(r"^\s+status:\s*(\S+)\s*$", re.MULTILINE)
HEADING_RE = re.compile(r"^##\s+", re.MULTILINE)
D_HEADING_RE = re.compile(r"^##\s+D\d+\b", re.MULTILINE)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def run_git(root: Path, *args: str) -> str:
    """Run git in root and return stdout, or an empty string on failure."""
    try:
        return subprocess.check_output(["git", "-C", str(root), *args], text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def resolve_root(explicit: str | None) -> Path:
    """Resolve the repository root from an explicit path or git."""
    if explicit:
        root = Path(explicit).expanduser().resolve()
    else:
        guess = run_git(Path.cwd(), "rev-parse", "--show-toplevel")
        root = Path(guess).resolve() if guess else Path.cwd().resolve()
    if not root.is_dir():
        raise SystemExit(f"clean-scan: root not found: {root}")
    return root


def read_text(path: Path) -> str:
    """Read a text file, tolerating undecodable bytes."""
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def parse_frontmatter(text: str) -> dict[str, str]:
    """Parse top-level and one-level nested YAML keys from a markdown header."""
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}
    header = text[4:end]
    values: dict[str, str] = {}
    for line in header.splitlines():
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if match:
            values[match.group(1)] = match.group(2).strip().strip("\"'")
            continue
        nested = re.match(r"^\s+([A-Za-z_][\w-]*):\s*(.*)$", line)
        if nested:
            values.setdefault(nested.group(1), nested.group(2).strip().strip("\"'"))
    return values


def status_of(text: str) -> str | None:
    """Return a document status from frontmatter, or None."""
    match = STATUS_RE.search(text)
    return match.group(1).strip().strip("\"'").lower() if match else None


def age_days(root: Path, rel: str) -> int | None:
    """Return days since the last git commit or mtime."""
    raw = run_git(root, "log", "-1", "--format=%cs", "--", rel)
    if raw:
        try:
            return (date.today() - date.fromisoformat(raw)).days
        except ValueError:
            pass
    path = root / rel
    try:
        mtime = datetime.fromtimestamp(path.stat().st_mtime).date()
    except OSError:
        return None
    return (date.today() - mtime).days


def tracked_paths(root: Path) -> set[str]:
    """Return repo-relative tracked file paths."""
    raw = run_git(root, "ls-files", "-z")
    return {item for item in raw.split("\0") if item} if raw else set()


def build_corpus(root: Path) -> dict[str, str]:
    """Build living-document text corpus for reference counting."""
    roots = [root / "docs", root / ".claude" / "rules", root / "plugins"]
    corpus: dict[str, str] = {}
    for base in roots:
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in TEXT_EXTS:
                continue
            rel = path.relative_to(root).as_posix()
            if rel.startswith("docs/references/"):
                continue
            if rel.startswith((".claude/todo/", ".claude/plans/", ".claude/specs/")):
                continue
            if rel == "docs/README.md":
                continue
            corpus[rel] = read_text(path)
    for name in ("AGENTS.md", "README.md", "MEMORY.md"):
        path = root / name
        if path.is_file():
            corpus[name] = read_text(path)
    return corpus


def count_refs(corpus: dict[str, str], basename: str, exclude: str) -> int:
    """Count living documents that mention a filename, excluding its own file."""
    return sum(1 for rel, text in corpus.items() if rel != exclude and basename in text)


def in_index(root: Path, basename: str) -> bool:
    """Return whether docs/README.md indexes a filename."""
    readme = root / "docs" / "README.md"
    return readme.is_file() and basename in read_text(readme)


def checkbox_counts(text: str) -> dict[str, int]:
    """Count markdown checklist states."""
    return {
        "done": len(re.findall(r"^\s*-\s*\[x\]", text, re.MULTILINE | re.IGNORECASE)),
        "open": len(re.findall(r"^\s*-\s*\[ \]", text, re.MULTILINE)),
        "wip": len(re.findall(r"^\s*-\s*\[~\]", text, re.MULTILINE)),
        "shelved": len(re.findall(r"^\s*-\s*\[-\]", text, re.MULTILINE)),
    }


def stale_paths(root: Path, text: str) -> list[str]:
    """Find backticked repo-relative paths that no longer exist."""
    stale: list[str] = []
    for raw in re.findall(r"`([^`\n]+)`", text):
        value = raw.strip()
        if not value or value.startswith(("http://", "https://")):
            continue
        if any(token in value for token in ("<", ">", "*", "$", "...", " ", "\t")):
            continue
        if value.startswith(("/", "~")):
            continue
        if not (
            value.startswith(("docs/", "plugins/", "scripts/", "../"))
            or (value.startswith(".claude/") and value.count("/") >= 2)
        ):
            continue
        if not (
            value.endswith((".md", ".yaml", ".yml", ".json"))
            or value.startswith(("docs/", "plugins/", "scripts/", "../"))
        ):
            continue
        candidate = Path(value).expanduser()
        if not candidate.is_absolute():
            candidate = root / candidate
        if not candidate.exists():
            stale.append(value)
    return stale


def make_item(
    carrier: str,
    rel: str,
    action: str,
    reason: str,
    tracked: bool,
    status: str | None,
    age: int | None,
    refs: int,
    evidence: dict | None = None,
) -> dict:
    """Build one normalized scan item."""
    return {
        "carrier": carrier,
        "path": rel,
        "action": action,
        "reason": reason,
        "tracked": tracked,
        "status": status,
        "age_days": age,
        "inbound_refs": refs,
        "evidence": evidence or {},
    }


def scan_decisions(root: Path, corpus: dict[str, str], tracked: set[str], older: int) -> list[dict]:
    """Scan docs/decisions ADRs."""
    items: list[dict] = []
    base = root / "docs" / "decisions"
    if not base.is_dir():
        return items
    for path in sorted(base.glob("*.md")):
        rel = path.relative_to(root).as_posix()
        text = read_text(path)
        status = status_of(text)
        family = "## 决策索引" in text
        d_count = len(D_HEADING_RE.findall(text))
        refs = count_refs(corpus, path.name, rel)
        age = age_days(root, rel)
        if status in DEAD_STATUS:
            action, reason = "delete", f"status={status}"
        elif family:
            action, reason = "keep", f"family ADR (D={d_count})"
        elif refs == 0 and age is not None and age >= older:
            action, reason = "merge", f"single ADR, no living refs, age={age}d"
        else:
            action, reason = "review", "single ADR; consider merging into a family"
        items.append(
            make_item(
                "decisions",
                rel,
                action,
                reason,
                rel in tracked,
                status,
                age,
                refs,
                {"family": family, "d_count": d_count, "lines": text.count("\n") + 1},
            )
        )
    return items


def scan_topics(root: Path, corpus: dict[str, str], tracked: set[str], older: int) -> list[dict]:
    """Scan docs/topics research notes."""
    items: list[dict] = []
    base = root / "docs" / "topics"
    if not base.is_dir():
        return items
    for path in sorted(base.glob("*.md")):
        rel = path.relative_to(root).as_posix()
        text = read_text(path)
        status = status_of(text)
        refs = count_refs(corpus, path.name, rel)
        age = age_days(root, rel)
        if status in DEAD_STATUS:
            action, reason = "review", f"status={status}"
        elif refs == 0 and age is not None and age >= older:
            action, reason = "review", f"index-only, no living refs, age={age}d"
        else:
            action, reason = "keep", "has living refs or is recent"
        items.append(
            make_item(
                "topics",
                rel,
                action,
                reason,
                rel in tracked,
                status,
                age,
                refs,
                {"in_index": in_index(root, path.name)},
            )
        )
    return items


def scan_backlog(root: Path, corpus: dict[str, str], tracked: set[str], older: int) -> list[dict]:
    """Scan docs/backlog idea pools."""
    items: list[dict] = []
    base = root / "docs" / "backlog"
    if not base.is_dir():
        return items
    for path in sorted(base.glob("*.md")):
        rel = path.relative_to(root).as_posix()
        text = read_text(path)
        status = status_of(text)
        refs = count_refs(corpus, path.name, rel)
        age = age_days(root, rel)
        headings = len(HEADING_RE.findall(text))
        consumed = bool(re.search(r"已落地|consumed|implemented", text))
        if status in DEAD_STATUS:
            action, reason = "review", f"status={status}"
        elif consumed:
            action, reason = "review", "contains consumed/implemented items"
        elif age is not None and age >= older:
            action, reason = "review", f"age={age}d; review or expire"
        else:
            action, reason = "keep", "recent backlog"
        items.append(
            make_item(
                "backlog",
                rel,
                action,
                reason,
                rel in tracked,
                status,
                age,
                refs,
                {"items": headings},
            )
        )
    return items


def scan_requirements(root: Path, corpus: dict[str, str], tracked: set[str], older: int) -> list[dict]:
    """Scan docs/requirements epic indexes."""
    items: list[dict] = []
    base = root / "docs" / "requirements"
    if not base.is_dir():
        return items
    for path in sorted(base.glob("epic-*/_index.md")):
        rel = path.relative_to(root).as_posix()
        text = read_text(path)
        status = status_of(text)
        stories = sorted(path.parent.rglob("story-*.md"))
        story_status: dict[str, int] = {}
        for story in stories:
            key = status_of(read_text(story)) or "unknown"
            story_status[key] = story_status.get(key, 0) + 1
        if status in DEAD_STATUS:
            action, reason = "review", f"status={status}"
        elif not stories:
            action, reason = "review", "epic has no story files"
        else:
            action, reason = "keep", f"status={status}, stories={story_status}"
        items.append(
            make_item(
                "requirements",
                rel,
                action,
                reason,
                rel in tracked,
                status,
                age_days(root, rel),
                count_refs(corpus, path.name, rel),
                {"stories": len(stories), "story_status": story_status},
            )
        )
    return items


def scan_debt(root: Path, corpus: dict[str, str], tracked: set[str], older: int) -> list[dict]:
    """Scan docs/debt ledger when present."""
    items: list[dict] = []
    ledger = root / "docs" / "debt" / "README.md"
    if not ledger.is_file():
        return items
    rel = ledger.relative_to(root).as_posix()
    text = read_text(ledger)
    repaid = len(re.findall(r"\b(repaid|closed|done)\b", text, re.IGNORECASE))
    open_count = len(re.findall(r"\b(open|accepted)\b", text, re.IGNORECASE))
    action = "review" if repaid else "keep"
    reason = f"repaid/closed markers={repaid}, open/accepted markers={open_count}"
    items.append(
        make_item(
            "debt",
            rel,
            action,
            reason,
            rel in tracked,
            status_of(text),
            age_days(root, rel),
            count_refs(corpus, ledger.name, rel),
            {"repaid_markers": repaid, "open_markers": open_count},
        )
    )
    return items


def scan_memory(root: Path, corpus: dict[str, str], tracked: set[str], older: int) -> list[dict]:
    """Scan .claude/memory entries and MEMORY.md index health."""
    items: list[dict] = []
    base = root / ".claude" / "memory"
    if not base.is_dir():
        return items
    index_path = root / "MEMORY.md"
    index_text = read_text(index_path) if index_path.is_file() else ""
    for path in sorted(base.glob("*.md")):
        rel = path.relative_to(root).as_posix()
        text = read_text(path)
        status = status_of(text)
        age = age_days(root, rel)
        indexed = path.name in index_text
        stale = stale_paths(root, text)
        if not indexed:
            action, reason = "review", "orphan: not indexed in MEMORY.md"
        elif stale:
            action, reason = "review", f"stale path refs: {', '.join(stale[:3])}"
        elif status in DEAD_STATUS:
            action, reason = "delete", f"status={status}"
        elif age is not None and age >= older:
            action, reason = "review", f"age={age}d; verify still pending"
        else:
            action, reason = "keep", "indexed and recent"
        items.append(
            make_item(
                "memory",
                rel,
                action,
                reason,
                rel in tracked,
                status,
                age,
                0,
                {"indexed": indexed, "stale_refs": stale},
            )
        )
    return items


def scan_todo(root: Path, corpus: dict[str, str], tracked: set[str], older: int) -> list[dict]:
    """Scan local todo/plan process artifacts."""
    items: list[dict] = []
    for folder in (".claude/todo", ".claude/plans"):
        base = root / folder
        if not base.is_dir():
            continue
        for path in sorted(base.glob("*.md")):
            rel = path.relative_to(root).as_posix()
            text = read_text(path)
            counts = checkbox_counts(text)
            age = age_days(root, rel)
            is_tracked = rel in tracked
            actionable = counts["open"] + counts["wip"]
            if counts["done"] > 0 and actionable == 0:
                if is_tracked:
                    action, reason = "delete", f"completed (done={counts['done']})"
                else:
                    action, reason = "distill", f"completed but gitignored; distill first (done={counts['done']})"
            elif counts["done"] == 0 and actionable == 0 and counts["shelved"] > 0:
                action, reason = "review", f"all remaining items shelved ({counts['shelved']})"
            elif counts["done"] == 0 and actionable == 0:
                action, reason = "review", "no checklist items; may be a design note"
            else:
                action, reason = "keep", f"open={counts['open']}, wip={counts['wip']}"
            items.append(
                make_item(
                    "todo",
                    rel,
                    action,
                    reason,
                    is_tracked,
                    None,
                    age,
                    0,
                    {"checkboxes": counts},
                )
            )
    return items


SCANNERS = {
    "decisions": scan_decisions,
    "topics": scan_topics,
    "backlog": scan_backlog,
    "requirements": scan_requirements,
    "debt": scan_debt,
    "memory": scan_memory,
    "todo": scan_todo,
}


def memory_index_health(root: Path) -> list[str]:
    """Return MEMORY.md links that point at missing files."""
    index_path = root / "MEMORY.md"
    if not index_path.is_file():
        return []
    missing: list[str] = []
    for target in LINK_RE.findall(read_text(index_path)):
        if not target.endswith(".md"):
            continue
        candidate = (root / target).resolve()
        if not candidate.exists():
            missing.append(target)
    return missing


def summarize(items: list[dict]) -> dict[str, int]:
    """Count actions across all items."""
    counts: dict[str, int] = {}
    for item in items:
        counts[item["action"]] = counts.get(item["action"], 0) + 1
    counts["total"] = len(items)
    return counts


def main(argv: list[str] | None = None) -> int:
    """Run the deterministic cleanup scan."""
    parser = argparse.ArgumentParser(description="AINMM 文档生命周期扫描（只读）")
    parser.add_argument("--root", help="仓库根；缺省用 git rev-parse --show-toplevel")
    parser.add_argument(
        "--only",
        default="all",
        help="载位，逗号分隔：decisions,topics,backlog,requirements,debt,memory,todo,all",
    )
    parser.add_argument("--older-than", type=int, default=90, help="缓存载体的年龄阈值（天）")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    root = resolve_root(args.root)
    selected = (
        list(CARRIERS)
        if args.only.strip().lower() == "all"
        else [part.strip() for part in args.only.split(",") if part.strip()]
    )
    unknown = [name for name in selected if name not in SCANNERS]
    if unknown:
        print(f"clean-scan: unknown carrier(s): {', '.join(unknown)}", file=sys.stderr)
        return 2

    corpus = build_corpus(root)
    tracked = tracked_paths(root)
    carriers: dict[str, list[dict]] = {}
    all_items: list[dict] = []
    for name in selected:
        items = SCANNERS[name](root, corpus, tracked, args.older_than)
        carriers[name] = items
        all_items.extend(items)

    payload = {
        "root": str(root),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "older_than_days": args.older_than,
        "only": selected,
        "summary": summarize(all_items),
        "carriers": carriers,
        "memory_index_missing": memory_index_health(root),
    }

    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"clean-scan root={root} older-than={args.older_than}d only={','.join(selected)}")
    for name in selected:
        items = carriers[name]
        counts = summarize(items)
        brief = ", ".join(f"{key}={value}" for key, value in sorted(counts.items()) if key != "total")
        print(f"\n[{name}] {len(items)} 项  {brief or '-'}")
        for item in sorted(items, key=lambda row: (row["action"], row["path"])):
            print(f"  {item['action']:<8} {item['path']}  {item['reason']}")
    print("\nsummary:", json.dumps(payload["summary"], ensure_ascii=False))
    if payload["memory_index_missing"]:
        print("MEMORY.md missing targets:", ", ".join(payload["memory_index_missing"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
