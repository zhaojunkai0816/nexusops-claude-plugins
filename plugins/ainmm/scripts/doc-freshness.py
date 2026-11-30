#!/usr/bin/env python3
# 同步件：canonical 在 plugins/knowledge/scripts/doc-freshness.py，ainmm 插件逐字复制（repo-plugin-script-sync 机检）。
"""doc-freshness —— 知识条目 git 轴新鲜度（对象轴，possibly_stale）。

为什么存在：知识保鲜有两根轴——「知识多大了」（自身年龄轴）与「知识描述的对象变没变」
（对象轴）。本脚本把对象轴钉死成确定性判据：引用源文件最后一次 git 提交晚于条目日期
（留缓冲吸收当天提交噪声）即 possibly_stale；判据不可得如实返回 unknown——「不知道」
不是失败，不猜。

取值顺序与边界：
  - 条目日期锚点：frontmatter `confirmed`（协议文档）→ 条目自身最后 git 提交（tracked）
    → 正文首个 YYYY-MM-DD → 无（unknown）。
  - 关联源文件：frontmatter `source_files`（协议文档）→ 正文路径形 token 抽取（存在且在
    docs/ 与 .claude/ 之外、排除 .md，单条目上限 30 个）。
  - 源文件新鲜度只认 git 提交时间——禁 mtime（clone 场景全量假阳性，已否决）。
  - 扫描范围剔除 gitignore 忽略的文件（.claude/memory/ 显式纳入例外）——第三方参考
    目录（gitignore 的 docs/<vendor>/ 等）不进对象轴。

范围：docs/（--docs-root）知识文档 + .claude/memory/ 记忆条目（--no-memory 关闭）。
协议挂载文档另有 `nexusops-rules docs drift` 漂移检测；本脚本补无协议文档与 memory 的
对象轴，供 /ainmm:update 保鲜对账引用（只列清单不自动改，处置走 update 提议-确认）。

用法:
  python3 doc-freshness.py [--root <repo>] [--docs-root docs] [--no-memory]
                           [--buffer-days 1] [--format text|json] [--budget 30]

输出: text 摘要（fresh / possibly_stale / unknown 分组 + 超预算压行）；json 完整结构。
退出码: 0 正常；2 根目录或 docs-root 不存在。git 不可用不阻塞——全量 unknown 并在
stderr 如实警告。
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

FRONTMATTER_BLOCK_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
# 路径形 token：路径段 + 代码扩展名结尾，容忍 `path:123` 行号后缀与反引号包裹（排除 .md——文档互链不是对象轴）。
SOURCE_PATH_RE = re.compile(
    r"[A-Za-z0-9_\-./]+\.(?:java|kt|py|ts|tsx|js|jsx|vue|go|rs|c|h|cpp|hpp|cs|sql|yaml|yml|json"
    r"|toml|xml|properties|sh|bat|ps1|gradle|groovy|rb|php)(?::\d+)?"
)
BUDGET_DEFAULT = 30  # 注入预算：possibly_stale / unknown 列举行数上限（0 = 全量），超限压行
MAX_SOURCES_PER_ITEM = 30


def parse_args() -> argparse.Namespace:
    """解析命令行参数（根目录 / docs / memory 开关 / 缓冲 / 输出格式 / 注入预算）。"""
    ap = argparse.ArgumentParser(description="知识条目 git 轴新鲜度（对象轴，possibly_stale）")
    ap.add_argument("--root", default=".", help="项目根（默认当前目录）")
    ap.add_argument("--docs-root", default="docs", help="知识文档目录（默认 docs）")
    ap.add_argument(
        "--memory",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="是否并入 .claude/memory/ 记忆条目（默认并入；--no-memory 关闭）",
    )
    ap.add_argument("--buffer-days", type=int, default=1, help="缓冲天数（吸收当天提交噪声，默认 1）")
    ap.add_argument("--format", choices=("text", "json"), default="text", help="输出格式（默认 text）")
    ap.add_argument("--budget", type=int, default=BUDGET_DEFAULT, help="分组列举行数上限（默认 30；0 = 全量）")
    return ap.parse_args()


def parse_frontmatter(text: str) -> dict[str, object]:
    """解析文首 YAML frontmatter 的常用子集（与 knowledge-audit.py 同口径）。

    只覆盖用到的键：顶层标量、`metadata` 嵌套标量、`source_files` 列表。
    解析失败返回空 dict（新鲜度不因文头坏掉而中断）。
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


def parse_date(value: object) -> datetime.date | None:
    """从标量里提取首个 YYYY-MM-DD；无则 None。"""
    if not isinstance(value, str):
        return None
    match = DATE_RE.search(value)
    return datetime.date.fromisoformat(match.group(0)) if match else None


def extract_source_paths(text: str) -> list[str]:
    """从正文抽路径形 token（去重保序、去 :行号 后缀；单条目上限 MAX_SOURCES_PER_ITEM）。"""
    seen: list[str] = []
    for match in SOURCE_PATH_RE.findall(text):
        token = re.sub(r":\d+$", "", match)
        if token not in seen:
            seen.append(token)
        if len(seen) >= MAX_SOURCES_PER_ITEM:
            break
    return seen


def git_last_commit(root: Path, rel: str, cache: dict[str, str | None]) -> str | None:
    """取 rel 相对路径文件最后一次提交时间（ISO8601）；未跟踪/失败 → None（缓存防重复查询）。"""
    if rel in cache:
        return cache[rel]
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "log", "-1", "--format=%cI", "--", rel],
            capture_output=True,
            text=True,
            timeout=10,
        )
        out = (proc.stdout or "").strip()
        cache[rel] = out.splitlines()[0] if out else None
    except (OSError, subprocess.SubprocessError):
        cache[rel] = None
    return cache[rel]


def pick_item_date(
    fm: dict[str, object], text: str, root: Path, rel: str, tracked: bool, cache: dict[str, str | None]
) -> tuple[datetime.date | None, str]:
    """条目日期锚点：confirmed → 自身最后 git 提交 → 正文日期 → 无。

    返回（日期, 锚点来源），来源 ∈ confirmed / git / body / none。
    """
    meta = fm.get("metadata") if isinstance(fm.get("metadata"), dict) else {}
    confirmed = parse_date(fm.get("confirmed")) or parse_date(meta.get("confirmed") if isinstance(meta, dict) else None)
    if confirmed:
        return confirmed, "confirmed"
    if tracked:
        iso = git_last_commit(root, rel, cache)
        if iso:
            return datetime.date.fromisoformat(iso[:10]), "git"
    body = parse_date(text)
    if body:
        return body, "body"
    return None, "none"


def resolve_sources(raw: list[object], text: str, root: Path, docs_root: Path) -> tuple[list[str], str]:
    """关联源文件：协议 source_files 优先，否则正文抽取；返回（相对路径列表, 来源）。"""
    declared = [str(v) for v in raw] if isinstance(raw, list) else []
    if declared:
        return declared, "source_files"
    docs_prefix = docs_root.as_posix().strip("/") + "/"
    picked: list[str] = []
    for token in extract_source_paths(text):
        rel = token
        if rel.startswith(("/", "~")):
            continue  # 机器私有绝对路径不猜映射（update 路径漂移另有对账）
        rel_posix = rel.replace("\\", "/")
        if rel_posix.startswith(docs_prefix) or rel_posix.startswith(".claude/") or rel_posix.startswith(".git/"):
            continue
        if (root / rel_posix).is_file():
            if rel_posix not in picked:
                picked.append(rel_posix)
        if len(picked) >= MAX_SOURCES_PER_ITEM:
            break
    return picked, "extracted"


def verdict_of(
    item_date: datetime.date | None,
    sources: list[str],
    source_dates: list[datetime.date | None],
    buffer_days: int,
) -> tuple[str, str]:
    """对象轴判定：possibly_stale / fresh / unknown（带原因），不知道不是失败。"""
    if item_date is None:
        return "unknown", "条目无日期锚点"
    if not sources:
        return "unknown", "未检出关联源文件"
    known = [d for d in source_dates if d]
    if not known:
        return "unknown", "源文件无 git 历史"
    latest = max(known)
    cutoff = item_date + datetime.timedelta(days=buffer_days)
    if latest > cutoff:
        return "possibly_stale", "源文件最后提交 %s 晚于条目日期 %s（+%d 天缓冲）" % (
            latest.isoformat(),
            item_date.isoformat(),
            buffer_days,
        )
    return "fresh", "源最后提交 %s 未晚于条目日期 %s" % (latest.isoformat(), item_date.isoformat())


def collect_items(root: Path, docs_root: Path, with_memory: bool) -> list[tuple[str, str]]:
    """枚举受检条目（相对 posix 路径, kind），docs 文档 + 可选 memory。"""
    items: list[tuple[str, str]] = []
    if docs_root.is_dir():
        for p in sorted(docs_root.rglob("*.md")):
            items.append((p.relative_to(root).as_posix(), "doc"))
    if with_memory:
        mem = root / ".claude" / "memory"
        if mem.is_dir():
            for p in sorted(mem.glob("*.md")):
                items.append((p.relative_to(root).as_posix(), "memory"))
    return items


def filter_ignored(root: Path, items: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """剔除 gitignore 忽略的条目（.claude/memory/ 例外——本地记忆显式纳入）。

    git 不可用原样返回（后续判定已按 unknown 如实兜底）；一次 check-ignore 批量判定。
    """
    if not items:
        return items
    try:
        payload = "\0".join(rel for rel, _kind in items) + "\0"
        proc = subprocess.run(
            ["git", "-C", str(root), "check-ignore", "-z", "--stdin"],
            input=payload,
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return items
    ignored = {p for p in (proc.stdout or "").split("\0") if p}
    return [(rel, kind) for rel, kind in items if kind == "memory" or rel not in ignored]


def audit_items(root: Path, items: list[tuple[str, str]], docs_root: Path, buffer_days: int) -> dict[str, object]:
    """逐条目算对象轴新鲜度，返回汇总结构（summary + items）。"""
    tracked_set: set[str] = set()
    try:
        proc = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, timeout=30)
        tracked_set = {line.replace("\\", "/") for line in (proc.stdout or "").splitlines() if line.strip()}
    except (OSError, subprocess.SubprocessError):
        print("[doc-freshness] git 不可用——对象轴全量 unknown（如实标注，不猜）", file=sys.stderr)
    cache: dict[str, str | None] = {}
    results: list[dict[str, object]] = []
    for rel, kind in items:
        path = root / rel
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        fm = parse_frontmatter(text)
        raw_sources = fm.get("source_files")
        sources, src_origin = resolve_sources(
            raw_sources if isinstance(raw_sources, list) else [], text, root, docs_root
        )
        item_date, date_origin = pick_item_date(fm, text, root, rel, rel in tracked_set, cache)
        source_dates = [parse_date((git_last_commit(root, s, cache) or "")[:10]) for s in sources]
        verdict, reason = verdict_of(item_date, sources, source_dates, buffer_days)
        results.append(
            {
                "path": rel,
                "kind": kind,
                "verdict": verdict,
                "reason": reason,
                "date": item_date.isoformat() if item_date else None,
                "date_origin": date_origin,
                "source_origin": src_origin,
                "sources": [{"path": s, "last_commit": (git_last_commit(root, s, cache) or None)} for s in sources],
            }
        )
    counts = {"fresh": 0, "possibly_stale": 0, "unknown": 0}
    for r in results:
        counts[str(r["verdict"])] += 1
    return {"summary": {"total": len(results), **counts, "buffer_days": buffer_days}, "items": results}


def budget_split(items: list, budget: int) -> tuple[list, list]:
    """注入预算降级：返回（预算内条目, 超限条目）；budget<=0 视为全量不降级。"""
    if not budget or budget <= 0:
        return items, []
    return items[:budget], items[budget:]


def rest_hint(rest: list, render=None) -> str | None:
    """超限条目压行提示：render 给出时名称逗号连排保留线索，否则只报条数。"""
    if not rest:
        return None
    names = ("：" + "、".join(render(x) for x in rest)) if render else ""
    return "（其余 %d 项压行%s——`--budget 0` 看全量）" % (len(rest), names)


def format_text(report: dict[str, object], budget: int) -> str:
    """Text 摘要：分组列举（超预算压行）+ 判据尾注。"""
    summary = report["summary"]
    items = report["items"]
    lines: list[str] = []
    lines.append(
        "git 轴新鲜度（对象轴）：共 %d 项——fresh %d / possibly_stale %d / unknown %d（缓冲 %d 天）"
        % (summary["total"], summary["fresh"], summary["possibly_stale"], summary["unknown"], summary["buffer_days"])
    )
    stale = [r for r in items if r["verdict"] == "possibly_stale"]
    if stale:
        lines.append("")
        lines.append("possibly_stale（引用源文件在条目落定后改过——先人工复核再处置，不自动改写）：")
        kept, rest = budget_split(stale, budget)
        for r in kept:
            srcs = "、".join(s["path"] for s in r["sources"][:3] if isinstance(s, dict)) or "-"
            suffix = " 等" if len(r["sources"]) > 3 else ""
            lines.append("- %s（锚点 %s：%s%s）" % (r["path"], r["date"] or "-", srcs, suffix))
        hint = rest_hint(rest, lambda r: r["path"])
        if hint:
            lines.append(hint)
    unknown = [r for r in items if r["verdict"] == "unknown"]
    if unknown:
        lines.append("")
        by_reason: dict[str, int] = {}
        for r in unknown:
            by_reason[str(r["reason"])] = by_reason.get(str(r["reason"]), 0) + 1
        lines.append(
            "unknown（判据不可得，如实标注不猜）：%s"
            % ("；".join("%s %d 项" % (k, v) for k, v in sorted(by_reason.items())))
        )
        kept, rest = budget_split(unknown, budget)
        for r in kept:
            lines.append("- %s（%s）" % (r["path"], r["reason"]))
        hint = rest_hint(rest, lambda r: r["path"])
        if hint:
            lines.append(hint)
    lines.append("")
    lines.append(
        "> 判据：引用源文件最后 git 提交 > 条目日期 + 缓冲 → possibly_stale；mtime 禁用"
        "（clone 场景全量假阳性，已否决）。fresh 只代表对象轴未报警，不代表知识仍正确。"
    )
    lines.append(
        "> 协议挂载文档（frontmatter source_files）另有 `nexusops-rules docs drift` 漂移检测；"
        "本脚本补无协议文档与 memory 的对象轴。处置走 /ainmm:update 提议-确认。"
    )
    return "\n".join(lines)


def main() -> int:
    """命令行入口：枚举条目 → 逐项判定 → text/json 输出。"""
    args = parse_args()
    root = Path(args.root).resolve()
    docs_root = (root / args.docs_root).resolve()
    if not root.is_dir() or not docs_root.is_dir():
        print("[错误] 根目录或 docs-root 不存在：%s / %s" % (root, docs_root), file=sys.stderr)
        return 2
    items = collect_items(root, docs_root, with_memory=args.memory)
    items = filter_ignored(root, items)
    report = audit_items(root, items, docs_root, args.buffer_days)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_text(report, args.budget))
    return 0


if __name__ == "__main__":
    sys.exit(main())
