#!/usr/bin/env python3
"""本仓库自检——.claude/rules/ 可确定性判定红线的机器投影（供 precommit-check.py 总检调用）。

B 红线（确定性，机器可判，命中 exit 1）：
  R1  README 插件列表 ↔ 磁盘插件目录双向同步（三处同步的第三处）
  R2  自研 SKILL.md ≤ 500 行（反模式六；收录插件内容禁改，跳过）
  R3  .claude/rules/*.md ≤ 150 行（会话全量自动加载的体量红线）
  R4  skills 内「归 <插件>:<agent>」边界指路——应指 skill/插件名，不指具体 agent（反模式一/八）
  R5  hooks.json 装配硬约束：内层 hook 必带 shell=bash、onFailure=continue、
      双引号 "${CLAUDE_PLUGIN_ROOT}"（Windows 兼容 + 失败静默 红线）
  R6  upstream.json 必备字段完备（收录同步依赖；LICENSE 随上游有无决定 copy_extra，
      以上游 license 字段声明为准——上游无 LICENSE 文件时 copy_extra 为空是正确形态）
  R7  插件文案禁「提炼自」来源归属句（反模式十二）
  R11 「反模式 N」引用 ↔ known-bad-patterns.md 实际编号一致（跨文件引用同步，确定性）
  R13 living 文档墓碑句：标题/正文「（原 X）」原名注记与「原插件已删除」演进史宣告
      （B，保鲜规范红线；宽词已退役/已迁移/已废弃 等进 W 自查——外部世界弃用知识豁免）
  R15 过程产物：.claude/todo|.claude/plans 文件名须 YYYYMMDD-<kebab-slug>.md；且禁止入库
      （git ls-files 非空即红——G14 只扫暂存区，本条补存量 tracked 盲区）
  R16 git hooks 活性：.githooks/pre-commit|commit-msg 必须在库（随 clone 分发）；core.hooksPath
      已设则必须指向含二者的目录（死挂即红——门禁静默失效形态）；未设挂载进 W 提示装机
  R17 hook-log.mjs 复制件 ↔ guardian canonical 逐字一致（七份装机复制件防漂移；
      .mjs 注释/格式机检归 L2 工具链 eslint+prettier，本脚本不做正则投影）

W 提醒（启发式，误报用 ALLOW 收口，只提示 exit 0）：
  R8  插件文案「暂缓 / 待定 / 待实测 / 预研」不确定表述（反模式十八；领域术语/流程选项文案误报见 ALLOW）
  R9  「归/见/查/用/参考/加载 + `裸skill名`」跨插件引用——应写完整 `插件:skill`（反模式一；
      后接「插件」二字的插件名指代与工具名提及见 ALLOW）
  R10 skills 内其他 `<插件>:<agent>` 引用（疑似反向引用消费方 agent；跨插件协作契约见 ALLOW）
  R12 隐藏 skill（user-invocable: false）未被任何 agent/command/skill 装配清单引用——
      疑似孤岛（反模式十一接线；工具型/直驱型见 SKILL_WIRING_EXEMPT）
  R14 agent 正文自称只读/不落码（不落码/只返回内容/交调用方落盘/不落任何码）但 frontmatter
      未声明 tools 或 disallowedTools——只读约束疑似未落工具层（W：执行型 agent 刻意继承
      全量工具是各插件 README 在案设计，不含只读表述即不命中）

范围约定：收录插件（有 upstream.json）的同步内容禁改——无 target 字段时 skills/ 全部视为
上游内容跳过文案类检查；有 target 字段（数据收录形态）时仅 target 目录为上游内容，
插件层自研 skill 照常检查。hooks.json / upstream.json / 目录结构等装配检查对所有插件生效。

用法：python3 scripts/repo-lint.py
退出码：0 全绿（W 仅提示）；1 任一 B 红线命中。
"""

import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGINS = os.path.join(ROOT, "plugins")

# 误报收口**内置默认**：相对仓库根的路径 → 允许的命中子串（命中行含任一子串即跳过）。
# 真相源：仓库根 project.yaml 的 nexusops.exemptions.repo_lint.allow（载体规范见 .claude/rules/plugin-config.md）。
DEFAULT_ALLOW = {
    # 领域术语：字段判定列「语义待定 / 风险待定」是业务词汇，非不确定表述
    "plugins/autotest/skills/pytest-api-autotest/references/field-contract-consistency.md": [
        "语义待定",
        "风险待定",
    ],
    # 用户流程选项文案：AskUserQuestion「暂缓该部件」是执行事实，非讨论
    "plugins/project/skills/new/SKILL.md": ["暂缓该部件"],
    # 工具名提及（非 skill 引用）：CRG CLI 可用性探测
    "plugins/ainmm/commands/initialize.md": ["见 `code-review-graph`"],
    # 跨插件协作契约（漏洞交接修复 + 复验闭环例外）
    "plugins/security/skills/pentest-method/SKILL.md": ["agile-dev:security-developer"],
    "plugins/security/skills/pentest-method/references/web-vuln-testing.md": ["agile-dev:security-developer"],
    # 保鲜规范定义文件：判据本身要写墓碑句字面量（规则文本，非演进史）
    ".claude/rules/memory-and-decisions-hygiene.md": ["（原", "原插件已删除"],
}

UNCERTAIN_WORDS = re.compile(r"暂缓|待定|待实测|预研")
BARE_SKILL_REF = re.compile(r"(归|见|查|用|参考|加载)\s*`([a-z][a-z0-9-]{2,})`(?!\s*插件)")
NAMESPACED_AGENT = re.compile(r"([a-z0-9-]+):([a-z][a-z0-9-]+)")
BOUNDARY_TO_AGENT = re.compile(r"归\s*`?([a-z0-9-]+):([a-z][a-z0-9-]+)`?")
ANTI_PATTERN_REF = re.compile(r"反模式\s*([一二三四五六七八九十]+|\d+)(?!\s*[~～\-—至到])")
ANTI_PATTERN_HEADING = re.compile(r"^##\s*([一二三四五六七八九十]+)、", re.M)

# R13 墓碑句：B 只收确定性形态（标题「（原 X）」原名注记 + 显式删除宣告）；
# 宽词（已退役/已迁移/已废弃 等）进 W——外部世界弃用知识（框架/语言弃用事实）与
# 迁移操作指令合法提及，关键词分不出，人工自查。
TOMBSTONE_HEADING_ORIG = re.compile(r"（原(?:名)? [^）]{1,60}）|\(原(?:名)? [^)]{1,60}\)")
TOMBSTONE_B_WORDS = re.compile(r"原插件已删除|原插件已退役")
TOMBSTONE_W_WORDS = re.compile(r"已退役|已迁移|已并入|已废弃|已弃用|不再使用|deprecated|入口退役", re.I)

# R13 豁免内置默认（标题正则 / 跳过命令 / R12 装配豁免）；config 缺失或缺键时用。
DEFAULT_TOMBSTONE_EXEMPT_HEADINGS = [
    "来源",
    "来源与致谢",
    "整合来源",
    "整合",
    "迁移说明",
    "状态与后续",
    "状态",
    "演进史",
    "变更记录",
]
DEFAULT_TOMBSTONE_SKIP_COMMANDS = ["ainmm"]
DEFAULT_SKILL_WIRING_EXEMPT = [["component-cli", "component-cli-method"], ["skills", "skill-design"]]

# 配置载体：仓库根 project.yaml 的 nexusops.exemptions.repo_lint。
CONFIG_FILE = os.path.join(ROOT, "project.yaml")


def _load_repo_lint_exemptions():
    """读 project.yaml 的 nexusops.exemptions.repo_lint；缺失 / 语法错 / 缺 pyyaml 回退空。"""
    try:
        import yaml  # 延迟导入：pyyaml 缺失时静默回退内置默认，不阻塞
    except Exception:
        return {}
    try:
        with open(CONFIG_FILE, encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except Exception:
        return {}
    node = data
    for key in ("nexusops", "exemptions", "repo_lint"):
        node = node.get(key) if isinstance(node, dict) else None
    return node if isinstance(node, dict) else {}


def _string_list(value):
    """取非空字符串列表（非列表返回空）。"""
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str) and item.strip()]


_EXEMPTIONS = _load_repo_lint_exemptions()
_TOMBSTONE = _EXEMPTIONS.get("tombstone") if isinstance(_EXEMPTIONS.get("tombstone"), dict) else {}

ALLOW = _EXEMPTIONS.get("allow") if isinstance(_EXEMPTIONS.get("allow"), dict) else DEFAULT_ALLOW
_HEADINGS = _string_list(_TOMBSTONE.get("exempt_headings")) or DEFAULT_TOMBSTONE_EXEMPT_HEADINGS
TOMBSTONE_EXEMPT_HEADING = re.compile(
    r"^#{1,6}\s+(?:" + "|".join(re.escape(heading) for heading in _HEADINGS) + r")(?:[（(：:·—\-]|$)"
)
_SKIP_COMMANDS = _string_list(_TOMBSTONE.get("skip_commands"))
TOMBSTONE_SKIP_COMMANDS = set(_SKIP_COMMANDS) if _SKIP_COMMANDS else set(DEFAULT_TOMBSTONE_SKIP_COMMANDS)
_WIRING = _EXEMPTIONS.get("skill_wiring_exempt")
SKILL_WIRING_EXEMPT = (
    {tuple(item) for item in _WIRING if isinstance(item, list) and len(item) == 2}
    if isinstance(_WIRING, list)
    else {tuple(item) for item in DEFAULT_SKILL_WIRING_EXEMPT}
)

# R11 跳过第三方参考文献快照（其「反模式 N」不指本仓编号）
VENDOR_DOC_PREFIXES = (
    "docs/references/claude/",
    "docs/references/claude-plugins-official/",
    "docs/superpowers/",
    "docs/ui-ux-pro-max/",
    "docs/ui-ux-pro-max-skill/",
    "docs/vercel-",
)

CN_DIGITS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}

# R15 过程产物（.claude/todo|.claude/plans）：文件名约定 + 入库禁令（G14 只扫暂存区，此处补存量）
PROCESS_FILE_NAME = re.compile(r"^\d{8}-[a-z0-9]+(-[a-z0-9]+)*\.md$")

# R17 hook-log 装机复制件：canonical 在 guardian（文件头声明），其余插件逐字一致
HOOK_LOG_REL = os.path.join("hooks", "lib", "hook-log.mjs")
HOOK_LOG_CANONICAL = "guardian"


def cn_number(token):
    """中文数字 token 转阿拉伯数字（「十」「十二」等）；无法识别返回 0。"""
    if token.isdigit():
        return int(token)
    if token == "十":
        return 10
    if "十" in token:
        left, _, right = token.partition("十")
        tens = CN_DIGITS.get(left, 0) if left else 1
        ones = CN_DIGITS.get(right, 0) if right else 0
        return tens * 10 + ones
    return CN_DIGITS.get(token, 0)


problems = []  # (rule, message) B 红线
warnings = []  # (rule, message) W 提醒


RULE_LABELS = {
    "R7": "来源归属句",
    "R8": "不确定表述",
    "R9": "裸 skill 引用",
    "R10": "skills 反向引用 agent",
    "R11": "反模式编号引用不一致",
    "R12": "隐藏 skill 装配孤岛",
    "R13": "墓碑句",
    "R14": "只读约束未落工具层",
    "R15": "过程产物文件名/入库",
    "R16": "git hooks 死挂",
    "R17": "hook-log 复制件漂移",
}

# 组头一次说清的处置指引（逐条重复只会淹没命中本身）
RULE_HINTS = {
    "R13": "逐条判类：本仓演进史→删句（历史进 git/ADR/状态段）/ 外部世界知识→保留",
}


def read_text(path):
    """读取 UTF-8 文本文件全文。"""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def excerpt_around(line, match, before=12, after=36):
    """命中词上下文片段——提醒自带判类信息，不用打开文件对照行号。"""
    start = max(0, match.start() - before)
    end = min(len(line), match.end() + after)
    snippet = line[start:end].strip()
    return f"{'…' if start else ''}{snippet}{'…' if end < len(line) else ''}"


def print_grouped(entries, marker):
    """按规则分组输出条目（组头带标签、条数与 W 档处置指引）。"""
    by_rule = {}
    for rule, message in entries:
        by_rule.setdefault(rule, []).append(message)
    for rule in sorted(by_rule):
        label = RULE_LABELS.get(rule, "")
        hint = RULE_HINTS.get(rule, "") if marker.strip() == "⚠️" else ""
        head = f"{marker} [{rule}] {label}（{len(by_rule[rule])} 条）"
        print(f"{head}——{hint}" if hint else head)
        for message in by_rule[rule]:
            print(f"    - {message}")
        print()


def line_count(path):
    """返回文件行数。"""
    return len(read_text(path).splitlines())


def plugin_dirs():
    """列出带 plugin.json 的插件目录名（排序）。"""
    return sorted(
        d for d in os.listdir(PLUGINS) if os.path.isfile(os.path.join(PLUGINS, d, ".claude-plugin", "plugin.json"))
    )


def upstream_meta(plugin):
    """读插件 upstream.json；缺失返回 None，JSON 损坏记 R6 并返回空字典。"""
    path = os.path.join(PLUGINS, plugin, "upstream.json")
    if not os.path.isfile(path):
        return None
    try:
        return json.loads(read_text(path))
    except json.JSONDecodeError:
        problems.append(("R6", f"[{plugin}] upstream.json 不是合法 JSON"))
        return {}


def self_authored_plugin(plugin):
    """无 target 的数据收录/整插件收录形态下 skills/ 为上游内容；target 形态仅 target 目录为上游。"""
    meta = upstream_meta(plugin)
    return meta is None or bool(meta.get("target"))


def is_vendored_file(rel_path, plugin):
    """判断文件是否属于收录内容（禁改，跳过文案类检查）。"""
    meta = upstream_meta(plugin)
    if meta is None:
        return False
    if rel_path.startswith(f"plugins/{plugin}/{meta.get('target', '')}/") and meta.get("target"):
        return True
    if not meta.get("target") and rel_path.startswith(f"plugins/{plugin}/skills/"):
        return True
    return False


def md_files(plugin):
    """遍历插件内全部 .md 文件，产出（仓库相对路径, 绝对路径）。"""
    root = os.path.join(PLUGINS, plugin)
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            if name.endswith(".md"):
                full = os.path.join(dirpath, name)
                yield os.path.relpath(full, ROOT).replace(os.sep, "/"), full


def skill_md_files(plugin):
    """插件内全部 SKILL.md（500 行红线只查本体；references/ 是细节下沉位，不限行数）。"""
    root = os.path.join(PLUGINS, plugin, "skills")
    for dirpath, _dirnames, filenames in os.walk(root):
        if "SKILL.md" in filenames:
            full = os.path.join(dirpath, "SKILL.md")
            yield os.path.relpath(full, ROOT).replace(os.sep, "/"), full


def allowed(rel_path, line):
    """判断命中行是否含项目豁免子串（nexusops.exemptions.repo_lint.allow）。"""
    return any(token in line for token in ALLOW.get(rel_path, []))


def check_r1_readme_sync(plugins):
    """R1：README 插件列表 ↔ 磁盘插件目录双向同步。"""
    readme = read_text(os.path.join(ROOT, "README.md"))
    referenced = set(re.findall(r"plugins/([a-z0-9-]+)/", readme))
    on_disk = set(plugins)
    for name in sorted(on_disk - referenced):
        problems.append(("R1", f"插件 plugins/{name}/ 未出现在 README 插件列表"))
    for name in sorted(referenced - on_disk):
        problems.append(("R1", f"README 引用 plugins/{name}/ 但磁盘无此插件"))


def check_r2_skill_lines(plugins):
    """R2：自研插件 SKILL.md 本体 ≤500 行（references/ 为细节下沉位，不限）。"""
    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        for rel_path, full in skill_md_files(plugin):
            if is_vendored_file(rel_path, plugin):
                continue
            lines = line_count(full)
            if lines > 500:
                problems.append(("R2", f"{rel_path} {lines} 行，超 SKILL.md 500 行红线（拆条件性细节进 references/）"))


def check_r3_rules_lines():
    """R3：.claude/rules/ 单文件 ≤150 行（会话全量自动加载）。"""
    rules_dir = os.path.join(ROOT, ".claude", "rules")
    if not os.path.isdir(rules_dir):
        return
    for name in sorted(os.listdir(rules_dir)):
        if not name.endswith(".md"):
            continue
        lines = line_count(os.path.join(rules_dir, name))
        if lines > 150:
            problems.append(
                (
                    "R3",
                    f".claude/rules/{name} {lines} 行，超 150 行红线"
                    "（会话全量自动加载；完整判例下沉 .claude/pitfalls/）",
                )
            )


def agent_registry():
    """收集全仓 agent 名称集合。"""
    names = set()
    for plugin in plugin_dirs():
        agents_dir = os.path.join(PLUGINS, plugin, "agents")
        if os.path.isdir(agents_dir):
            names.update(f[: -len(".md")] for f in os.listdir(agents_dir) if f.endswith(".md"))
    return names


def skill_registry(plugins):
    """Skill 名 → 所属插件（跨插件引用校验用）。"""
    registry = {}
    for plugin in plugins:
        skills_dir = os.path.join(PLUGINS, plugin, "skills")
        if os.path.isdir(skills_dir):
            for name in os.listdir(skills_dir):
                if os.path.isdir(os.path.join(skills_dir, name)):
                    registry.setdefault(name, plugin)
    return registry


def check_r4_r9_r10_references(plugins):
    """R4/R9/R10：边界指路指向 agent（B）、跨插件裸 skill 引用（W）、skills 反向引用 agent（W）。"""
    agents = agent_registry()
    skills = skill_registry(plugins)
    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        search_dirs = [
            os.path.join(PLUGINS, plugin, "skills"),
            os.path.join(PLUGINS, plugin, "agents"),
            os.path.join(PLUGINS, plugin, "commands"),
        ]
        for base in search_dirs:
            if not os.path.isdir(base):
                continue
            for dirpath, _dirnames, filenames in os.walk(base):
                for name in filenames:
                    if not name.endswith(".md"):
                        continue
                    full = os.path.join(dirpath, name)
                    rel_path = os.path.relpath(full, ROOT).replace(os.sep, "/")
                    if is_vendored_file(rel_path, plugin):
                        continue
                    in_skills = "/skills/" in rel_path
                    for lineno, line in enumerate(read_text(full).splitlines(), 1):
                        if allowed(rel_path, line):
                            continue
                        # R4：边界指路指 agent（B，明确违反「不要用于指向 skill/插件名」）
                        boundary = BOUNDARY_TO_AGENT.search(line)
                        if boundary and in_skills and boundary.group(2) in agents:
                            problems.append(
                                (
                                    "R4",
                                    f"{rel_path}:{lineno} 边界指路指向 agent「{boundary.group(0)}」——"
                                    "应指 skill/插件名（反模式一/八）",
                                )
                            )
                            continue
                        # R9：跨插件裸 skill 名引用（W，应写完整 `插件:skill`）
                        for match in BARE_SKILL_REF.finditer(line):
                            token = match.group(2)
                            owner = skills.get(token)
                            if owner and owner != plugin:
                                warnings.append(
                                    (
                                        "R9",
                                        f"{rel_path}:{lineno} 「{match.group(0)}」裸引用 {owner}:{token} 的 skill——"
                                        f"应写完整 `{owner}:{token}`",
                                    )
                                )
                        # R10：skills 内其他 <插件>:<agent> 引用（W，疑似反向引用）
                        if in_skills:
                            for match in NAMESPACED_AGENT.finditer(line):
                                if match.group(2) in agents:
                                    warnings.append(
                                        (
                                            "R10",
                                            f"{rel_path}:{lineno} skills 引用 agent「{match.group(0)}」——"
                                            "疑似反向引用（协作契约例外请登记 ALLOW）",
                                        )
                                    )


def check_r5_hooks(plugins):
    """R5：hooks.json 装配（shell=bash / onFailure=continue / ${CLAUDE_PLUGIN_ROOT} 双引号）。"""
    for plugin in plugins:
        path = os.path.join(PLUGINS, plugin, "hooks", "hooks.json")
        if not os.path.isfile(path):
            continue
        try:
            data = json.loads(read_text(path))
        except json.JSONDecodeError as exc:
            problems.append(("R5", f"[{plugin}] hooks.json 不是合法 JSON：{exc}"))
            continue
        for event, entries in (data.get("hooks") or {}).items():
            if not isinstance(entries, list):
                continue
            for entry in entries:
                for hook in (entry or {}).get("hooks") or []:
                    if hook.get("type") != "command":
                        continue
                    cmd = hook.get("command", "")
                    if hook.get("shell") != "bash":
                        problems.append(("R5", f"[{plugin}] {event} hook 缺 shell=bash（Windows 兼容红线）"))
                    if hook.get("onFailure") != "continue":
                        problems.append(("R5", f"[{plugin}] {event} hook 缺 onFailure=continue（失败静默红线）"))
                    if '"${CLAUDE_PLUGIN_ROOT}' not in cmd:
                        problems.append(
                            (
                                "R5",
                                f"[{plugin}] {event} hook 命令未用双引号包裹 "
                                "${{CLAUDE_PLUGIN_ROOT}}（禁写死绝对路径）",
                            )
                        )


def check_r6_upstream(plugins):
    """R6：收录插件 upstream.json 必备字段齐全。"""
    required = ["upstream_repo", "upstream_ref", "upstream_path", "vendored_sha", "vendored_date", "mirror", "license"]
    for plugin in plugins:
        meta = upstream_meta(plugin)
        if meta is None:
            continue
        missing = [key for key in required if not meta.get(key)]
        if missing:
            problems.append(("R6", f"[{plugin}] upstream.json 缺必备字段：{', '.join(missing)}"))


def check_r7_r8_words(plugins):
    """R7/R8：来源归属句（B）与不确定表述（W）。"""
    # 「X自」归属句家族；负向预查排除「自然/自动」等跨词边界子串误报（如「随重构自然淘汰」）
    attribution_re = re.compile(r"(提炼|衍生|重构|改写|改编|摘编|借鉴)自(?![然动])")
    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        for rel_path, full in md_files(plugin):
            if is_vendored_file(rel_path, plugin):
                continue
            # 反模式十二：来源归属句只允许放插件 README（外部开源借鉴只在 README 署名），
            # skill 面（SKILL.md/references/agents/commands）一律拦截；README 豁免。
            is_plugin_readme = rel_path == f"plugins/{plugin}/README.md"
            for lineno, line in enumerate(read_text(full).splitlines(), 1):
                hit = attribution_re.search(line)
                if hit and not is_plugin_readme:
                    problems.append(
                        (
                            "R7",
                            f"{rel_path}:{lineno} 来源归属句「{hit.group(0)}」——迁插件 README（反模式十二）",
                        )
                    )
                word = UNCERTAIN_WORDS.search(line)
                if word and not allowed(rel_path, line):
                    warnings.append(
                        (
                            "R8",
                            f"{rel_path}:{lineno} 不确定表述「{word.group(0)}」 "
                            f"{excerpt_around(line, word)}——插件只放执行事实，讨论落 docs/topics/（反模式十八）",
                        )
                    )


def check_r11_anti_pattern_refs(plugins):
    """「反模式 N」引用 ↔ known-bad-patterns.md 编号一致（确定性，跨文件同步）。"""
    rules_path = os.path.join(ROOT, ".claude", "rules", "known-bad-patterns.md")
    if not os.path.isfile(rules_path):
        return
    headings = ANTI_PATTERN_HEADING.findall(read_text(rules_path))
    valid = {cn_number(token) for token in headings}
    if not valid:
        return

    targets = []
    for base in (".claude/rules", ".claude/pitfalls", "plugins", "docs"):
        full_base = os.path.join(ROOT, base)
        if not os.path.isdir(full_base):
            continue
        for dirpath, _dirnames, filenames in os.walk(full_base):
            for name in filenames:
                if not name.endswith(".md"):
                    continue
                full = os.path.join(dirpath, name)
                rel_path = os.path.relpath(full, ROOT).replace(os.sep, "/")
                if rel_path.startswith(VENDOR_DOC_PREFIXES):
                    continue
                parts = rel_path.split("/")
                if parts[0] == "plugins" and len(parts) > 1:
                    plugin = parts[1]
                    if plugin in plugins and is_vendored_file(rel_path, plugin):
                        continue
                targets.append((rel_path, full))
    for name in ("AGENTS.md", "README.md"):
        full = os.path.join(ROOT, name)
        if os.path.isfile(full):
            targets.append((name, full))

    for rel_path, full in targets:
        for lineno, line in enumerate(read_text(full).splitlines(), 1):
            for match in ANTI_PATTERN_REF.finditer(line):
                number = cn_number(match.group(1))
                if number and number not in valid:
                    problems.append(
                        (
                            "R11",
                            f"{rel_path}:{lineno} 引用「{match.group(0)}」不存在——"
                            f"known-bad-patterns.md 实际编号 1–{max(valid)}（跨文件同步）",
                        )
                    )


def hidden_skills(plugins):
    """自研插件内 user-invocable: false 的 skill：(plugin, name)。"""
    result = []
    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        skills_dir = os.path.join(PLUGINS, plugin, "skills")
        if not os.path.isdir(skills_dir):
            continue
        for name in sorted(os.listdir(skills_dir)):
            path = os.path.join(skills_dir, name, "SKILL.md")
            if not os.path.isfile(path):
                continue
            if "user-invocable: false" in read_text(path)[:800]:
                result.append((plugin, name))
    return result


def check_r12_skill_wiring(plugins):
    """隐藏 skill 的装配孤岛检测（W，启发式；反模式十一接线）。"""
    corpus = []
    for plugin in plugins:
        for sub in ("agents", "commands", "skills"):
            base = os.path.join(PLUGINS, plugin, sub)
            if not os.path.isdir(base):
                continue
            for dirpath, _dirnames, filenames in os.walk(base):
                for name in filenames:
                    if not name.endswith(".md"):
                        continue
                    full = os.path.join(dirpath, name)
                    rel_path = os.path.relpath(full, ROOT).replace(os.sep, "/")
                    if is_vendored_file(rel_path, plugin):
                        continue
                    corpus.append((rel_path, read_text(full)))
    for extra in ("AGENTS.md",):
        full = os.path.join(ROOT, extra)
        if os.path.isfile(full):
            corpus.append((extra, read_text(full)))
    rules_dir = os.path.join(ROOT, ".claude", "rules")
    if os.path.isdir(rules_dir):
        for name in sorted(os.listdir(rules_dir)):
            if name.endswith(".md"):
                corpus.append((f".claude/rules/{name}", read_text(os.path.join(rules_dir, name))))

    for plugin, name in hidden_skills(plugins):
        if (plugin, name) in SKILL_WIRING_EXEMPT:
            continue
        pattern = re.compile(
            rf"\b{re.escape(plugin)}:{re.escape(name)}\b"
            rf"|skills/{re.escape(name)}(?:/|`|\b)"
            rf"|(?<![\w-]){re.escape(name)}(?![\w-])"
        )
        own_dir = f"plugins/{plugin}/skills/{name}/"
        if any(not rel_path.startswith(own_dir) and pattern.search(text) for rel_path, text in corpus):
            continue
        warnings.append(
            (
                "R12",
                f"[{plugin}:{name}] user-invocable:false 但未被任何 agent/command/skill 引用——"
                "确认是否直驱型；方法论类需进消费方装配清单（反模式十一）",
            )
        )


def check_r13_tombstones(plugins):
    """Living 文档墓碑句检测（B：确定性形态；W：宽词提醒自查——保鲜规范红线）。"""
    targets = []
    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        readme = os.path.join(PLUGINS, plugin, "README.md")
        if os.path.isfile(readme):
            targets.append((f"plugins/{plugin}/README.md", readme, plugin, "root"))
        for sub in ("skills", "commands", "agents"):
            directory = os.path.join(PLUGINS, plugin, sub)
            if not os.path.isdir(directory):
                continue
            for dirpath, _dirnames, filenames in os.walk(directory):
                for name in filenames:
                    if not name.endswith(".md"):
                        continue
                    full = os.path.join(dirpath, name)
                    rel_path = os.path.relpath(full, ROOT).replace(os.sep, "/")
                    targets.append((rel_path, full, plugin, sub))
        manifest = os.path.join(PLUGINS, plugin, ".claude-plugin", "plugin.json")
        if os.path.isfile(manifest):
            targets.append((f"plugins/{plugin}/.claude-plugin/plugin.json", manifest, plugin, "manifest"))
    for name in ("AGENTS.md", "README.md", "MEMORY.md"):
        full = os.path.join(ROOT, name)
        if os.path.isfile(full):
            targets.append((name, full, None, "root"))
    rules_dir = os.path.join(ROOT, ".claude", "rules")
    if os.path.isdir(rules_dir):
        for name in sorted(os.listdir(rules_dir)):
            if name.endswith(".md"):
                targets.append((f".claude/rules/{name}", os.path.join(rules_dir, name), None, "rules"))

    for rel_path, full, plugin, kind in targets:
        if plugin and is_vendored_file(rel_path, plugin):
            continue
        if kind == "manifest":
            try:
                data = json.load(open(full, encoding="utf-8"))
            except (OSError, ValueError):
                continue
            description = data.get("description", "")
            if TOMBSTONE_B_WORDS.search(description):
                problems.append(("R13", f"{rel_path} description 含「原插件已删除」式演进史宣告——description 只写现状"))
            elif word := TOMBSTONE_W_WORDS.search(description):
                warnings.append(
                    (
                        "R13",
                        f"{rel_path} description 宽词「{word.group(0)}」 {excerpt_around(description, word)}",
                    )
                )
            continue
        if kind == "commands" and plugin in TOMBSTONE_SKIP_COMMANDS:
            continue
        in_exempt_section = False
        in_fence = False
        for lineno, line in enumerate(read_text(full).splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            if stripped.startswith("#"):
                in_exempt_section = bool(TOMBSTONE_EXEMPT_HEADING.match(stripped))
                if TOMBSTONE_HEADING_ORIG.search(line):
                    problems.append(
                        (
                            "R13",
                            f"{rel_path}:{lineno} 标题含「（原 X）」原名注记——标题只写现名（保鲜规范墓碑句）",
                        )
                    )
                continue
            if in_exempt_section:
                continue
            if allowed(rel_path, line):
                continue
            if TOMBSTONE_B_WORDS.search(line) or TOMBSTONE_HEADING_ORIG.search(line):
                problems.append(
                    (
                        "R13",
                        f"{rel_path}:{lineno} 含本仓演进史宣告（原插件已删除/（原 X））"
                        "——删句改现状，历史进 git/ADR/状态段",
                    )
                )
                continue
            if stripped.startswith("|"):
                continue  # 表格行常为领域/世界知识，宽词不查
            word = TOMBSTONE_W_WORDS.search(line)
            if word:
                warnings.append(("R13", f"{rel_path}:{lineno} 宽词「{word.group(0)}」 {excerpt_around(line, word)}"))


READONLY_CLAIM = re.compile(r"不落码|只返回内容|交调用方落盘|不落任何码")


def check_r14_agent_tool_decl(plugins):
    """Agent 只读约束的工具层落地检测（W，启发式）：正文自称只读但 frontmatter 未声明工具面。"""
    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        agents_dir = os.path.join(PLUGINS, plugin, "agents")
        if not os.path.isdir(agents_dir):
            continue
        for name in sorted(os.listdir(agents_dir)):
            if not name.endswith(".md"):
                continue
            full = os.path.join(agents_dir, name)
            text = read_text(full)
            if not text.startswith("---"):
                continue
            split = text.split("---", 2)
            if len(split) < 3:
                continue
            frontmatter, body = split[1], split[2]
            if re.search(r"^\s*(tools|disallowedTools)\s*:", frontmatter, re.MULTILINE):
                continue
            # 边界指路行（「归 `<角色>`」）描述的是其他角色的行为，不是本 agent 的只读声明——跳过
            claim_lines = [
                line for line in body.splitlines() if READONLY_CLAIM.search(line) and not re.search(r"归\s*`", line)
            ]
            if claim_lines:
                warnings.append(
                    (
                        "R14",
                        f"plugins/{plugin}/agents/{name} 正文自称只读/不落码但 frontmatter "
                        "未声明 tools/disallowedTools——只读约束疑似未落工具层（提示词约束高负荷会漂移）",
                    )
                )


def check_r15_process_dirs():
    """过程产物：.claude/todo|.claude/plans 文件名约定 + 入库禁令（tracked 即红，G14 补存量盲区）。"""
    for rel_dir in (".claude/todo", ".claude/plans"):
        full_dir = os.path.join(ROOT, rel_dir)
        if not os.path.isdir(full_dir):
            continue
        for name in sorted(os.listdir(full_dir)):
            if name.endswith(".md") and not PROCESS_FILE_NAME.match(name):
                problems.append(
                    ("R15", f"{rel_dir}/{name} 文件名不合约定（须 YYYYMMDD-<kebab-slug>.md）——git mv 补日期前缀")
                )
    try:
        tracked = subprocess.run(
            ["git", "ls-files", ".claude/todo", ".claude/plans"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if tracked.returncode == 0 and tracked.stdout.strip():
            for line in tracked.stdout.strip().splitlines():
                problems.append(("R15", f"{line} 过程产物被 git 跟踪（G14 禁入库）——git rm --cached + .gitignore 排除"))
    except (OSError, subprocess.TimeoutExpired):
        warnings.append(("R15", "git ls-files 执行失败，过程产物入库检查本轮跳过"))


def check_r16_git_hooks():
    """Git hooks 活性：门禁脚本必须在库；hooksPath 已设必须指向含门禁的目录（死挂即红）。"""
    for name in ("pre-commit", "commit-msg"):
        if not os.path.isfile(os.path.join(ROOT, ".githooks", name)):
            problems.append(("R16", f".githooks/{name} 缺失——本仓提交硬门（G01–G17 + repo-lint）依赖它，须随仓库分发"))
    try:
        cfg = subprocess.run(["git", "config", "core.hooksPath"], cwd=ROOT, capture_output=True, text=True, timeout=10)
        hooks_path = cfg.stdout.strip() if cfg.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        hooks_path = ""
    if hooks_path:
        resolved = hooks_path if os.path.isabs(hooks_path) else os.path.join(ROOT, hooks_path)
        for name in ("pre-commit", "commit-msg"):
            if not os.path.isfile(os.path.join(resolved, name)):
                problems.append(
                    (
                        "R16",
                        f"core.hooksPath={hooks_path} 指向目录缺 {name}——"
                        "hooks 死挂（门禁静默失效形态），修 hooksPath 或补脚本",
                    )
                )
    else:
        warnings.append(
            (
                "R16",
                "core.hooksPath 未设——本仓提交门禁未挂载；"
                "装机：git config core.hooksPath .githooks（见 PREREQUISITES.md）",
            )
        )


def check_r17_hook_log_sync(plugins):
    """hook-log.mjs 装机复制件 ↔ guardian canonical 逐字一致（防改一处漂六处）。"""
    canonical = os.path.join(PLUGINS, HOOK_LOG_CANONICAL, HOOK_LOG_REL)
    if not os.path.isfile(canonical):
        problems.append(("R17", f"[{HOOK_LOG_CANONICAL}] canonical {HOOK_LOG_REL} 缺失"))
        return
    with open(canonical, "rb") as fh:
        canonical_bytes = fh.read()
    for plugin in plugins:
        if plugin == HOOK_LOG_CANONICAL:
            continue
        path = os.path.join(PLUGINS, plugin, HOOK_LOG_REL)
        if not os.path.isfile(path):
            continue  # 未采用本库的插件不适用
        with open(path, "rb") as fh:
            if fh.read() != canonical_bytes:
                problems.append(
                    (
                        "R17",
                        f"[{plugin}] {HOOK_LOG_REL} 与 guardian canonical 不一致——cp 同步（canonical 见文件头声明）",
                    )
                )


def main():
    """跑全部 R1–R17 检查并输出分组结果；B 命中退出码 1，否则 0。"""
    plugins = plugin_dirs()
    check_r1_readme_sync(plugins)
    check_r2_skill_lines(plugins)
    check_r3_rules_lines()
    check_r4_r9_r10_references(plugins)
    check_r5_hooks(plugins)
    check_r6_upstream(plugins)
    check_r7_r8_words(plugins)
    check_r11_anti_pattern_refs(plugins)
    check_r12_skill_wiring(plugins)
    check_r13_tombstones(plugins)
    check_r14_agent_tool_decl(plugins)
    check_r15_process_dirs()
    check_r16_git_hooks()
    check_r17_hook_log_sync(plugins)

    if warnings:
        print(f"⚠️  W 档提醒 {len(warnings)} 条（仅提示、不阻塞；已附命中词与上下文）\n")
        print_grouped(warnings, "⚠️ ")
    if problems:
        print_grouped(problems, "❌ ")

    def counts_text(entries):
        counts = {}
        for rule, _ in entries:
            counts[rule] = counts.get(rule, 0) + 1
        return "、".join(f"{rule}×{n}" for rule, n in sorted(counts.items()))

    if problems:
        print(f"❌ repo-lint 未通过：{len(problems)} 条 B 红线（{counts_text(problems)}；另有 {len(warnings)} 条提醒）")
        return 1
    summary = f"✅ repo-lint 全绿（{len(plugins)} 个插件；{len(warnings)} 条提醒"
    print(summary + (f"：{counts_text(warnings)}）" if warnings else "）"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
