#!/usr/bin/env python3
"""跨插件引用解析：agent / command 正文里的 `插件:skill`、reference 文件、节号引用是否还能解析。

判据出处（本模块只做机械复验）：
  引用可解析与节号脆引用约定
  .claude/rules/decision-hygiene.md 红线（删后不修正引用它的文档链接）

供 agent-check.py / command-check.py 调用，不单独运行。

引用口径：
  - `插件:组件`：插件在本仓 plugins/ 或 external_plugins/ 下存在，组件却不是它的 skill / agent / command → ERROR
  - 同一行先出现 `插件:skill`、后面跟 reference 文件（references/… 或小写连字符 .md 文件名）：
    文件须在同行所指插件或本文件所属插件下存在；只在别的插件下有 → WARN，哪都没有 → ERROR（仅限带目录前缀的写法）
  - 同一行先出现 `插件:skill` 或 .md 文件名、其后出现 §N → WARN（跨文件节号脆引用，改「文件名 + 节名」）
  - reference 回指自身 SKILL.md → ERROR（读 reference 时主文已在上下文，删回指、判据内联）
  - markdown 链接目标与链接文字、反引号内的节号示例不参与解析
  - 本仓外使用（找不到 plugins/ 目录）一律跳过
"""

import glob
import os
import re
from collections import Counter

SKILL_REF_RE = re.compile(r"(?<![A-Za-z0-9_/.:\-])([a-z][a-z0-9-]*):([a-z][a-z0-9-]*)(?![\w*])")
FILE_TOKEN_RE = re.compile(
    r"(?<![\w./\]\(-])([A-Za-z0-9_][A-Za-z0-9_./-]*\.(?:md|json|ya?ml|py|sh|mjs|c?js|ts))"
    r"(?![\w\]]|\.[A-Za-z0-9])"
)
SECTION_RE = re.compile(r"§[0-9一二三四五六七八九十]")
CODE_SPAN_RE = re.compile(r"`[^`]*`")
REF_LINK_RE = re.compile(r"\]\(([^)\s]+\.md)(?:#[^)]*)?\)")
LOCAL_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
INLINE_SKILL_BACKLINK_RE = re.compile(r"(?:见|参见|详见)\s*SKILL\.md")
# reference 索引节是 skill 关联 reference 的主入口，其中的链接不按重复指针计。
HEADING_RE = re.compile(r"^#{1,6}\s")
INDEX_SECTION_RE = re.compile(
    r"^#{1,6}\s*(References?|参考文件|参考文档|相关文档|何时读|延伸阅读|参考(?:$|[（(]))", re.I
)
DOC_EXT_RE = re.compile(r"\.(?:md|json|ya?ml|py|sh|mjs|c?js|ts)$", re.IGNORECASE)
LOWER_KEBAB_MD_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)+\.md$")
# 插件内相对目录：出现时按「插件根 / 各 skill 根」两处解析，单复数两种写法都认
PLUGIN_DIR_PREFIXES = ("references/", "reference/", "assets/")
# 交付卡、项目侧与清单文件：不属于任何 skill，不参与解析
SKIP_FILES = {
    "INTENT.md",
    "PLAN.md",
    "SUMMARY.md",
    "TASKS.md",
    "DESIGN.md",
    "DECISIONS.md",
    "TODO.md",
    "PRODUCT.md",
    "TEST-DESIGN.md",
    "UI-DESIGN.md",
    "README.md",
    "CLAUDE.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "MEMORY.md",
    "ui-states.json",
    "design-tokens.json",
    "ac-examples.json",
    "package.json",
    "tsconfig.json",
    "known-bad-patterns.md",
    "verification-gates.md",
    "collaboration-contract.md",
    "docs-convention.md",
    "project.yaml",
    "project.local.yaml",
    "project.example.yaml",
    "plugin.json",
    "marketplace.json",
    "upstream.json",
    "hooks.json",
}
MAX_REPORT = 20
# 与插件名同形但不是 skill 引用的记号（Go 指令、Maven goal 前缀）
NON_SKILL_TOKENS = {"go:embed", "go:generate", "jacoco:check", "jacoco:report", "jacoco:prepare-agent"}

_INDEX: dict[str, dict[str, object]] = {}


def find_plugins_root(path: str) -> str | None:
    """从被检文件向上找含 plugins/ 子目录的仓根；找不到返回 None（本仓外使用）。"""
    current = os.path.dirname(os.path.abspath(path))
    for _ in range(10):
        if os.path.isdir(os.path.join(current, "plugins")):
            return current
        parent = os.path.dirname(current)
        if parent == current:
            return None
        current = parent
    return None


def self_plugin(path: str, root: str) -> str | None:
    """取被检文件所属的插件名；不在 plugins/ 或 external_plugins/ 下返回 None。"""
    rel = os.path.relpath(os.path.abspath(path), root).replace(os.sep, "/")
    parts = rel.split("/")
    if len(parts) > 2 and parts[0] in ("plugins", "external_plugins"):
        return parts[1]
    return None


def build_index(root: str) -> dict[str, object]:
    """索引本仓全部插件：插件名、`插件:组件` 名、按插件分组的文档文件名。"""
    plugins = set()
    components = set()
    files_by_plugin: dict[str, set] = {}
    files_all = set()
    for base in ("plugins", "external_plugins"):
        for plugin_root in sorted(glob.glob(os.path.join(root, base, "*"))):
            if not os.path.isdir(plugin_root):
                continue
            if not os.path.isfile(os.path.join(plugin_root, ".claude-plugin", "plugin.json")):
                continue
            plugin = os.path.basename(plugin_root)
            plugins.add(plugin)
            names = files_by_plugin.setdefault(plugin, set())
            for full in glob.glob(os.path.join(plugin_root, "**", "*"), recursive=True):
                if not os.path.isfile(full) or os.sep + "node_modules" + os.sep in full:
                    continue
                name = os.path.basename(full)
                rel = os.path.relpath(full, plugin_root).replace(os.sep, "/")
                if DOC_EXT_RE.search(name):
                    names.add(name)
                    files_all.add(name)
                if rel.startswith("skills/") and name == "SKILL.md":
                    components.add(f"{plugin}:{rel.split('/')[1]}")
                elif name.endswith(".md") and (rel.startswith("agents/") or rel.startswith("commands/")):
                    components.add(f"{plugin}:{name[:-3]}")
    return {
        "plugins": plugins,
        "components": components,
        "files_by_plugin": files_by_plugin,
        "files_all": files_all,
    }


def get_index(root: str) -> dict[str, object]:
    """取缓存索引；仓根变化时重建。"""
    if root not in _INDEX:
        _INDEX[root] = build_index(root)
    return _INDEX[root]


def _dir_variants(token: str) -> list[str]:
    """references/ 与 reference/ 两种写法互换，文件在哪种目录下都能解析到。"""
    for prefix in PLUGIN_DIR_PREFIXES:
        if not token.startswith(prefix):
            continue
        rest = token[len(prefix) :]
        if prefix == "references/":
            return [token, f"reference/{rest}"]
        if prefix == "reference/":
            return [f"references/{rest}", token]
        return [token]
    return [token]


def _file_exists(root: str, plugins: list[str], token: str) -> bool:
    """判断 token（插件内相对路径或裸文件名）在给定插件下是否存在。"""
    files_by_plugin = get_index(root)["files_by_plugin"]
    for plugin in plugins:
        plugin_root = os.path.join(root, "plugins", plugin)
        if not os.path.isdir(plugin_root):
            plugin_root = os.path.join(root, "external_plugins", plugin)
        if token.startswith(PLUGIN_DIR_PREFIXES):
            for candidate in _dir_variants(token):
                if os.path.isfile(os.path.join(plugin_root, candidate)):
                    return True
                if glob.glob(os.path.join(plugin_root, "skills", "*", candidate)):
                    return True
        elif token in files_by_plugin.get(plugin, set()):  # type: ignore[union-attr]
            return True
    return False


def prose_rows(text: str) -> list[str]:
    """去掉代码围栏内的行，返回「行号 + NUL + 行文本」列表。"""
    rows: list[str] = []
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if not in_fence:
            rows.append(f"{lineno}\x00{line}")
    return rows


def check_xref(path: str, text: str, errors: list[str], warnings: list[str]) -> None:
    """检查一份 agent / command 正文里的跨插件引用是否可解析，结果追加到 errors / warnings。"""
    root = find_plugins_root(path)
    if not root:
        return
    index = get_index(root)
    known_plugins = index["plugins"]
    components = index["components"]
    all_files = index["files_all"]
    own = self_plugin(path, root)
    reported = 0
    for row in prose_rows(text):
        lineno, line = row.split("\x00", 1)
        refs = [
            (match.start(), match.group(1), match.group(2))
            for match in SKILL_REF_RE.finditer(line)
            if match.group(0) not in NON_SKILL_TOKENS
        ]
        candidates: list[str] = [own] if own else []
        for _, plugin, component in refs:
            if plugin not in known_plugins:
                continue
            if plugin not in candidates:
                candidates.append(plugin)
            if f"{plugin}:{component}" not in components:
                if reported < MAX_REPORT:
                    errors.append(f"{lineno} 行引用「{plugin}:{component}」在本仓找不到对应 skill / agent / command")
                reported += 1
        if not refs:
            continue
        for match in FILE_TOKEN_RE.finditer(line):
            token = match.group(1)
            base = os.path.basename(token)
            if base in SKIP_FILES or any(char in token for char in "<>*…"):
                continue
            prefixed = token.startswith(PLUGIN_DIR_PREFIXES)
            if not prefixed and not LOWER_KEBAB_MD_RE.match(base):
                continue  # 项目内相对路径与项目侧文件名：不是插件文件
            if _file_exists(root, candidates, token):
                continue
            if reported < MAX_REPORT:
                if base in all_files:
                    warnings.append(f"{lineno} 行引用文件「{token}」不在同行所指插件下（核对引用是否指错了插件）")
                elif prefixed:
                    errors.append(f"{lineno} 行引用文件「{token}」在本仓对应插件下不存在（死引用）")
                else:
                    continue
            reported += 1
        first_mention = refs[0][0] if refs else -1
        first_file = FILE_TOKEN_RE.search(line)
        if first_file and first_mention < 0:
            first_mention = first_file.start()
        if first_mention < 0:
            continue
        # 反引号内的节号是「禁裸 §4.1」这类示例，不算引用
        code_spans = [span.span() for span in CODE_SPAN_RE.finditer(line)]
        brittle = any(
            start > first_mention and not any(lo <= start < hi for lo, hi in code_spans)
            for start in (match.start() for match in SECTION_RE.finditer(line))
        )
        if brittle:
            if reported < MAX_REPORT:
                warnings.append(f"{lineno} 行跨文件节号引用（§N），改「文件名 + 节名」（反模式二十二）")
            reported += 1
    if reported > MAX_REPORT:
        warnings.append(f"另有 {reported - MAX_REPORT} 处引用问题未逐条列出")


def check_reference_backlinks(path: str, text: str) -> tuple[list[str], list[str]]:
    """Reference 回指自身 SKILL.md 或指向同目录其他 Reference：导航只由 SKILL.md 加载表承担。"""
    errors: list[str] = []
    parts = os.path.abspath(path).split(os.sep)
    if "references" not in parts:
        return errors, []
    idx = len(parts) - 1 - parts[::-1].index("references")
    skill_md = os.path.abspath(os.sep.join(parts[:idx] + ["SKILL.md"]))
    here = os.path.abspath(path)
    sibling_refs = sorted(
        name
        for name in os.listdir(os.path.dirname(here))
        if name.endswith(".md") and name != "SKILL.md" and os.path.join(os.path.dirname(here), name) != here
    )
    if sibling_refs and os.path.isfile(skill_md):
        ref_pattern = re.compile("|".join(re.escape(name) for name in sibling_refs))
    else:
        ref_pattern = None
    for row in prose_rows(text):
        lineno, line = row.split("\x00", 1)
        for match in REF_LINK_RE.finditer(line):
            token = match.group(1)
            if re.match(r"^[a-z]+://", token):
                continue
            if os.path.abspath(os.path.join(os.path.dirname(path), token)) == skill_md:
                errors.append(f"{lineno} 行回指自身 SKILL.md（删回指，判据内联，反模式二十九）")
        if ref_pattern is not None:
            hit = ref_pattern.search(line)
            if hit:
                errors.append(
                    f"{lineno} 行指向同目录其他 Reference「{hit.group(0)}」"
                    "（Reference 不互相导航，加载表只在 SKILL.md）"
                )
    return errors, []


def check_reference_economy(path: str, text: str) -> tuple[list[str], list[str]]:
    """引用经济性：自指、正文同一处重复链接、插件链 docs、行内回指 SKILL.md、AI 内容用 markdown 链接。

    判据出处：known-bad-patterns 反模式十与二十九。
    索引节（References / 参考文件 / 何时读 reference 等）是 skill 关联 reference 的主入口，
    其中的链接不计重复。自指与重复指针给 WARN；插件内容链仓库 docs 给 ERROR（装到消费项目是死链）。
    """
    errors: list[str] = []
    warnings: list[str] = []
    root = find_plugins_root(path)
    here = os.path.abspath(path)
    rel_path = os.path.relpath(here, root).replace(os.sep, "/") if root else path
    in_plugin = rel_path.startswith(("plugins/", "external_plugins/"))
    is_reference = "/references/" in f"/{rel_path}"
    link_count = 0
    in_index = False
    for row in prose_rows(text):
        lineno, line = row.split("\x00", 1)
        stripped = line.strip()
        if HEADING_RE.match(stripped):
            in_index = bool(INDEX_SECTION_RE.match(stripped))
        line_counts: Counter = Counter()
        for match in LOCAL_LINK_RE.finditer(CODE_SPAN_RE.sub("", line)):
            token = match.group(1)
            if not token or token.startswith(("#", "http://", "https://", "mailto:")):
                continue
            raw = token.split("#", 1)[0]
            if not raw.endswith(".md"):
                continue
            target = os.path.abspath(os.path.normpath(os.path.join(os.path.dirname(here), raw)))
            if not in_index:
                link_count += 1
            line_counts[target] += 1
            if target == here:
                warnings.append(f"{lineno} 行链接指向文件自身（删链接，保留纯文本）")
            if root and in_plugin:
                rel_target = os.path.relpath(target, root).replace(os.sep, "/")
                if rel_target.startswith("docs/"):
                    errors.append(f"{lineno} 行插件内容链仓库 docs（{token}）——装到消费项目是死链，改行内代码或删")
        if is_reference and INLINE_SKILL_BACKLINK_RE.search(line):
            warnings.append(f"{lineno} 行回指 SKILL.md（删回指，判据内联，反模式二十九）")
        if not in_index:
            for target, count in sorted(line_counts.items()):
                if count >= 2:
                    shown = os.path.relpath(target, os.path.dirname(here)).replace(os.sep, "/")
                    warnings.append(f"{lineno} 行同一行重复挂 {shown} {count} 次（同处留一处）")
    if link_count:
        warnings.append(f"正文含 {link_count} 处本地 markdown 链接（AI 加载内容用行内代码路径）")
    return errors, warnings
