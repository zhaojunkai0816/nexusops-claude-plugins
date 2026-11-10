#!/usr/bin/env python3
"""docs/ 知识库目录索引生成器——frontmatter 是真相源，docs/README.md「目录索引」自动段是派生物。

机制（需求与设计锚点见 docs/requirements/epic-docs-index-derivation/）：
  - 扫描 docs/ 各分组目录的 .md，解析文头元数据（优先级：① YAML frontmatter 的
    title/description/status/tags ② 旧式 blockquote 文头的「来源/日期/状态」行——等价解析，
    标题取首个 `# ` 大标题 ③ 都缺 → 首个大标题兜底，并进「缺元数据清单」；不失败、不猜简介）
  - 只重写 docs/README.md 中 <!-- index:auto:begin --> / <!-- index:auto:end --> 标记对
    之间的内容，人写区（知识地图/维护规则等）一字不碰
  - 收录白名单（结构性规则，写死在本脚本）：requirements 只收 README.md + epic-*/_index.md
    （story/design 由 _index 承载，不进索引）；references 只收 methodology-sources.md +
    claude/ 固定目录行（vendor 快照不递归）——gitignore 目录天然不在扫描范围
  - 幂等：连续两次运行产物逐字节一致（新鲜度/清单只打印不写入）

用法：python3 scripts/gen-docs-index.py            生成并写回；末尾打印新鲜度参考 + 缺元数据清单
      python3 scripts/gen-docs-index.py --check    只读比对：漂移打印 diff 行并 exit 1（提交前/CI 用）；干净 exit 0 静默

退出码：0 干净；1 --check 有漂移，或真错误（标记对缺失/重复/顺序错、README 读不了）。
"""
import difflib
import glob
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
README = os.path.join(DOCS, "README.md")

BEGIN_MARK = "<!-- index:auto:begin（生成器管理，手工改动会被覆盖） -->"
END_MARK = "<!-- index:auto:end -->"

# 分组固定顺序与描述（结构性元数据——「目录行」的固定文案，不来自文档 frontmatter）
GROUP_DESC = {
    "requirements": "需求体系（已确认要做的需求，epic-feature-story 三层；索引与状态总览见 [requirements/README.md](requirements/README.md)）",
    "backlog": "创意池（未确认要做的候选）",
    "domain": "概念消歧",
    "decisions": "设计裁定 ADR（为什么这样设计；历史意图勿凭现状臆断）",
    "references": "参考资料",
    "topics": "按主题的开发知识（按主题涌现；空目录 = 知识缺口清单）",
    "troubleshooting": "排错",
}
GROUP_ORDER = list(GROUP_DESC)

# references 组的固定目录行（vendor 快照是资料位不是知识文档，只留目录行不递归）
REFERENCES_DIR_LINES = [
    "  - [claude/](references/claude/) —— Claude Code 官方文档 vendor 快照（本地参考，git 跟踪）",
    "  - [ZCode 插件规范](references/zcode-plugins/hooks.md) —— ZCode hooks/plugin/skill/subagent 规范（跨工具 hook 兼容依据）",
    "  - [lint 规则全量登记表](references/lint-rules.md) —— 各插件机械 lint 规则唯一检索入口：全局规则 ID、档位、作用域、实现函数、规则文档",
]

# 旧式 blockquote 文头的元数据字段名（中英文冒号都认）
BQ_FIELD_RE = re.compile(r"(来源|日期|状态|整理|裁定)\s*[:：]")


def collect_relpaths() -> dict:
    """各分组的收录文件（相对 docs/ 的路径），返回 {group: [relpath, ...]}。

    白名单制收录，天然跳过 gitignore 目录（vendor 目录根本不在扫描范围）。
    """
    groups = {}
    # requirements：README.md + epic-*/_index.md（顶层其他文件与 feature/ 子目录一律不收）
    req_dir = os.path.join(DOCS, "requirements")
    items = []
    readme = os.path.join("requirements", "README.md")
    if os.path.isfile(os.path.join(DOCS, readme)):
        items.append(readme)
    for d in sorted(os.listdir(req_dir)) if os.path.isdir(req_dir) else []:
        idx_rel = os.path.join("requirements", d, "_index.md")
        if d.startswith("epic-") and os.path.isfile(os.path.join(DOCS, idx_rel)):
            items.append(idx_rel)
    groups["requirements"] = items
    # 全量目录组
    for g in ("backlog", "domain", "decisions", "topics", "troubleshooting"):
        groups[g] = sorted(
            os.path.relpath(p, DOCS) for p in glob.glob(os.path.join(DOCS, g, "*.md"))
        )
    # references：只收 methodology-sources.md（claude/ 目录行走固定行）
    ms_rel = os.path.join("references", "methodology-sources.md")
    groups["references"] = [ms_rel] if os.path.isfile(os.path.join(DOCS, ms_rel)) else []
    return groups


def first_h1(text: str):
    """首个 `# ` 一级大标题（跳过 frontmatter 区）。"""
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    for line in lines[start:]:
        s = line.strip()
        if s.startswith("# ") and not s.startswith("## "):
            return s[2:].strip()
    return None


def parse_frontmatter(text: str):
    """极简 YAML frontmatter 解析（纯 stdlib）。

    只认本仓库文头用到的形态：`key: value`（plain 标量）、`key: ""` 空串、
    tags 的内联数组 `[a, b]` 与块列表（`tags:` 后缩进 `- item`）。无 frontmatter 返回 None。
    """
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None
    meta = {}
    list_key = None
    for line in lines[1:end]:
        s = line.strip()
        if not s:
            continue
        if s.startswith("- ") and list_key:
            meta[list_key].append(s[2:].strip().strip("'\""))
            continue
        if ":" not in line:
            list_key = None
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            meta[key] = [t.strip().strip("'\"") for t in value[1:-1].split(",") if t.strip()]
            list_key = None
        elif value == "":
            meta[key] = []
            list_key = key  # 可能是块列表开头
        else:
            meta[key] = value.strip("'\"")
            list_key = None
    return meta


def has_blockquote_meta(text: str) -> bool:
    """旧式文头兜底判定：frontmatter 之外的文头 blockquote 行含「来源/日期/状态」等字段。"""
    for line in text.split("\n"):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith(">"):
            if BQ_FIELD_RE.search(s):
                return True
            continue
        break  # 文头区结束（第一个普通文本行）
    return False


def parse_doc(relpath: str):
    """解析一篇文档 → (title, description, missing)。

    missing：'meta' = frontmatter 与旧式文头都缺（进缺元数据清单）；
             'desc' = 有元数据文头但无一句话简介（进简介待补清单）；None = 齐全。
    """
    with open(os.path.join(DOCS, relpath), encoding="utf-8") as f:
        text = f.read()
    h1 = first_h1(text)
    fm = parse_frontmatter(text)
    if fm is not None:
        title = fm.get("title") or h1
        desc = fm.get("description") or ""
        if isinstance(desc, list):
            desc = "、".join(str(d) for d in desc)
        return title, desc, ("desc" if not desc else None)
    if has_blockquote_meta(text):
        # 旧式 blockquote 文头：等价解析——标题取首个 `# ` 大标题，该文头无简介字段 → description 空
        return h1, "", "desc"
    return h1, "", "meta"


def build_lines():
    """生成索引行 + 附带清单与最新 mtime。返回 (lines, missing_meta, missing_desc, newest_mtime)。"""
    lines = []
    missing_meta, missing_desc = [], []
    newest = 0.0
    groups = collect_relpaths()
    for g in GROUP_ORDER:
        lines.append(f"- [{g}/]({g}/) —— {GROUP_DESC[g]}")
        if g == "references":
            lines.extend(REFERENCES_DIR_LINES)
        for rel in groups[g]:
            title, desc, missing = parse_doc(rel)
            title = title or rel  # 连大标题都没有的极端文件，路径兜底
            if missing == "meta":
                missing_meta.append(rel)
            elif missing == "desc":
                missing_desc.append(rel)
            try:
                newest = max(newest, os.path.getmtime(os.path.join(DOCS, rel)))
            except OSError:
                pass
            row = f"  - [{title}]({rel})"
            if desc:
                row += f" —— {desc}"
            lines.append(row)
    return lines, missing_meta, missing_desc, newest


def rewrite(readme_text: str, new_lines: list):
    """重写标记对之间的内容。标记对异常（缺失/重复/顺序错）返回 None（真错误）。"""
    n_begin, n_end = readme_text.count(BEGIN_MARK), readme_text.count(END_MARK)
    if n_begin != 1 or n_end != 1:
        print(f"❌ docs/README.md 标记对异常：begin×{n_begin} / end×{n_end}（应各恰 1 个）")
        return None
    bi, ei = readme_text.index(BEGIN_MARK), readme_text.index(END_MARK)
    if ei < bi:
        print("❌ docs/README.md 标记对顺序异常：end 在 begin 之前")
        return None
    head = readme_text[: bi + len(BEGIN_MARK)]
    tail = readme_text[ei:]
    return head + "\n" + "\n".join(new_lines) + "\n" + tail


def fmt_age(seconds: float) -> str:
    minutes = int(seconds // 60)
    if minutes < 1:
        return "不足 1 分钟"
    hours = minutes // 60
    if hours < 1:
        return f"{minutes} 分钟"
    days = hours // 24
    if days < 1:
        return f"{hours} 小时 {minutes % 60} 分钟"
    return f"{days} 天 {hours % 24} 小时"


def main() -> int:
    check = "--check" in sys.argv[1:]
    try:
        with open(README, encoding="utf-8") as f:
            readme_text = f.read()
    except Exception as e:  # noqa: BLE001
        print(f"❌ 读 docs/README.md 失败: {e}")
        return 1

    lines, missing_meta, missing_desc, newest = build_lines()
    new_text = rewrite(readme_text, lines)
    if new_text is None:
        return 1

    if check:
        if new_text == readme_text:
            return 0  # 无漂移，静默通过（AC：无漂移不产生噪音）
        print("❌ 索引漂移：docs/README.md 自动段与文档现状不一致（重新生成：python3 scripts/gen-docs-index.py）")
        for dl in difflib.unified_diff(
            readme_text.splitlines(), new_text.splitlines(),
            fromfile="docs/README.md（现状）", tofile="docs/README.md（应生成）", lineterm="",
        ):
            print(dl)
        return 1

    # 默认模式：生成并写回（只动标记对之间）
    if new_text != readme_text:
        with open(README, "w", encoding="utf-8") as f:
            f.write(new_text)
        print(f"✅ 已重写 docs/README.md 目录索引自动段（{len(lines)} 行）")
    else:
        print(f"✅ 索引已是最新（{len(lines)} 行），未改动")
    if newest:
        print(f"🕒 新鲜度参考：最新文档 mtime 距今 {fmt_age(time.time() - newest)}")
    if missing_meta:
        print("⚠️ 缺元数据清单（无 frontmatter 也无旧式文头，仅以首标题兜底）——照常生成，请补文头：")
        for rel in missing_meta:
            print(f"  - {rel}")
    if missing_desc:
        print(f"ℹ️ 简介待补清单（有元数据文头但无一句话简介）{len(missing_desc)} 篇——不猜简介，交人补：")
        for rel in missing_desc:
            print(f"  - {rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
