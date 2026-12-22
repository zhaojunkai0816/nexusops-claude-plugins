#!/usr/bin/env python3
"""本仓库自检——.claude/rules/ 可确定性判定红线的机器投影（供 precommit-check.py 总检调用）。

ERROR 拦截（确定性，机器可判，命中 exit 1）：
  repo-hooks-assembly      hooks.json 装配与脚本路径/事件/静默约束
  repo-skill-reference-linked  自研 skill 的 references/ 文件必须从 SKILL.md 链达
                          （孤儿 reference = 文件存在却没人点开；收录插件内容禁改，跳过）
  repo-skill-agent-pointer  skills 内「归 <插件>:<agent>」边界指路——应指 skill/插件名，不指具体 agent（反模式一/八）
  repo-hooks-assembly     hooks.json 装配硬约束：内层 hook 必带 shell=bash、onFailure=continue、
                          双引号 "${CLAUDE_PLUGIN_ROOT}"（Windows 兼容 + 失败静默 红线）；
                          工具事件 matcher 只写 Bash 缺 PowerShell 覆盖即红（无 Git Bash 的
                          Windows 不注册 Bash 工具，只写 Bash 永不触发——门禁静默失效形态）
  repo-upstream-manifest  upstream.json 必备字段完备（收录同步依赖；LICENSE 随上游有无决定 copy_extra，
                          以上游 license 字段声明为准——上游无 LICENSE 文件时 copy_extra 为空是正确形态）
  repo-source-attribution  插件文案禁「提炼自」来源归属句（反模式十二）
  repo-antipattern-reference  「反模式 N」引用 ↔ known-bad-patterns.md 实际编号一致（跨文件引用同步，确定性）
  repo-process-artifact   过程产物：.claude/todo|plans 文件名须 YYYYMMDD-<kebab-slug>.md；.claude/todo|plans|specs
                          禁入库；tracked 文档（ADR 只查来源 / 关联行）禁引过程产物具体文件（clone 后死链）
                          （git ls-files 非空即红——commit-artifact-process 只扫暂存区，本条补存量 tracked 盲区）
  repo-git-hooks-active   git hooks 活性：.githooks/pre-commit|commit-msg 必须在库（随 clone 分发）；core.hooksPath
                          已设则必须指向含二者的目录（死挂即红——门禁静默失效形态）；未设挂载进 W 提示装机
  repo-hook-log-guardian-only  hook-log.mjs 仅 guardian 持有（其余插件日志统一走 nexusops-host，
                          出现副本即 ERROR——插件侧不再携带本库）
  repo-host-launcher-sync nexusops-host.sh 通用 launcher 复制件 ↔ java canonical 逐字一致（防改一处漂六处）
  repo-component-reference-target  插件内容中的本地 `插件:组件名` 引用目标存在（skills/agents/commands）；只校验
                          含连字符的组件名——单段 token（`jacoco:check` Maven goal、`code-review-graph:up`
                          Taskfile task）是工具命令不是组件引用；收录内容跳过（机器可判，防陈旧引用）
  repo-output-badge       脚本用户可见输出禁 emoji / 对勾 / 叉号 / 三角等视觉符号；判定行只用
                          [PASS] / [WARN] / [FAIL]（结论）与 [ERROR] / [WARN]（发现），
                          说明行不戴 [INFO] 徽章（字符级判定）
  repo-plugin-docs-link   插件内容链仓库 docs——插件装到消费项目后是死链（反模式十八；docs 可引插件基线）

WARN 提醒（结构确定性检查，误报用 allow / ignore 收口，只提示 exit 0）：
  repo-skill-bare-reference  「归/见/查/用/参考/加载 + `裸skill名`」跨插件引用——应写完整 `插件:skill`（反模式一；
                          后接「插件」二字的插件名指代与工具名提及见 allow）
  repo-skill-reverse-reference  skills 内其他 `<插件>:<agent>` 引用（疑似反向引用消费方 agent；跨插件协作契约见 allow）
  repo-skill-wiring-orphan  隐藏 skill（user-invocable: false）未被任何 agent/command/skill 装配清单引用——
                          疑似孤岛（反模式十一接线；工具型/直驱型见 skill_wiring_exempt）
  repo-link-direction     站内 markdown 链接单向无环：双向（A↔B）与多向环（A→B→C→A）WARN；
                          reference 回指 SKILL.md WARN。处理：先判 owner，删非 owner 一侧回链，
                          共享内容抽公共 owner。
  repo-reference-economy  引用经济性：自指链接、正文同一处重复链接、reference 行内回指
                          SKILL.md（反模式十；索引表与「何时读 reference」保留）
  repo-ai-link-style      AI 加载内容用 markdown 链接——应改行内代码路径加加载触发句（反模式十）
  repo-dead-link          本地 markdown 链接目标不存在——改指向或删（模板占位不写成链接）

规则豁免：`project.yaml` 的 `nexusops.exemptions.repo_lint`（allow / tombstone / skill_wiring_exempt）
与 `nexusops.exemptions.ignore`（按规则 + 路径 glob，与 CLI lint / docs check 共读）统一由本脚本读取；
ignore 命中在收尾汇总「已豁免 N 条」，未知规则 / 非法条目进配置告警。

范围约定：收录插件（有 upstream.json）的同步内容禁改——无 target 字段时 skills/ 全部视为
上游内容跳过文案类检查；有 target 字段（数据收录形态）时仅 target 目录为上游内容，
插件层自研 skill 照常检查。hooks.json / upstream.json / 目录结构等装配检查对所有插件生效。

用法：python3 scripts/repo-lint.py [--changed|--verbose]
  --changed  只详述命中暂存文件的 WARN（pre-commit 用；ERROR 仍全量拦截）
  --verbose  WARN 逐条详述、附命中上下文（全仓报告用；默认只给每规则计数）
退出码：0 全绿（W 仅提示）；1 任一 ERROR 拦截命中。
"""

import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGINS = os.path.join(ROOT, "plugins")
# 第三方收录插件（有 upstream.json）独立放 external_plugins/，与自研插件物理隔离
EXTERNAL_PLUGINS = os.path.join(ROOT, "external_plugins")
PLUGIN_ROOTS = (PLUGINS, EXTERNAL_PLUGINS)


def plugin_root(plugin):
    """插件目录所属根（plugins/ 或 external_plugins/）；未知插件回退 plugins/。"""
    for root in PLUGIN_ROOTS:
        if os.path.isdir(os.path.join(root, plugin)):
            return root
    return PLUGINS


def plugin_dirname(plugin):
    """插件目录相对仓库根的路径前缀（如 external_plugins/antd）。"""
    return os.path.relpath(plugin_root(plugin), ROOT).replace(os.sep, "/")


# 误报收口**内置默认**：相对仓库根的路径 → 允许的命中子串（命中行含任一子串即跳过）。
# 真相源：仓库根 project.yaml 的 nexusops.exemptions.repo_lint.allow（载体规范见 .claude/rules/plugin-development.md）。
DEFAULT_ALLOW = {
    # 领域术语：字段判定列「语义待定 / 风险待定」是业务词汇，非不确定表述
    "plugins/autotest/skills/pytest-api-autotest/references/field-contract-consistency.md": [
        "语义待定",
        "风险待定",
    ],
    # 用户流程选项文案：AskUserQuestion「暂缓该部件」是执行事实，非讨论
    "plugins/better-project/skills/project-scaffold/SKILL.md": ["暂缓该部件"],
    # 跨插件协作契约（漏洞交接修复 + 复验闭环例外）
    "plugins/security/skills/pentest-techniques/SKILL.md": ["agile-dev:security-developer"],
    "plugins/security/skills/pentest-techniques/references/web-vuln-testing.md": ["agile-dev:security-developer"],
    # 保鲜/反模式规范定义文件：判据本身要写墓碑句字面量（规则文本，非演进史）
    ".claude/rules/decision-hygiene.md": ["（原", "原插件已删除"],
    ".claude/rules/known-bad-patterns.md": ["（原"],
}

BARE_SKILL_REF = re.compile(r"(归|见|查|用|参考|加载)\s*`([a-z][a-z0-9-]{2,})`(?!\s*插件)")
NAMESPACED_AGENT = re.compile(r"([a-z0-9-]+):([a-z][a-z0-9-]+)")
LOCAL_COMPONENT_REF = re.compile(r"`([a-z0-9-]+):([a-z][a-z0-9-]*)`")
BOUNDARY_TO_AGENT = re.compile(r"归\s*`?([a-z0-9-]+):([a-z][a-z0-9-]+)`?")
ANTI_PATTERN_REF = re.compile(r"反模式\s*([一二三四五六七八九十]+|\d+)(?!\s*[~～\-—至到])")
ANTI_PATTERN_HEADING = re.compile(r"^##\s*([一二三四五六七八九十]+)、", re.M)

DEFAULT_SKILL_WIRING_EXEMPT = [["component-cli", "component-cli"]]

# 配置载体：仓库根 project.yaml 的 nexusops.exemptions（repo_lint 结构化豁免 + ignore 统一豁免）。
CONFIG_FILE = os.path.join(ROOT, "project.yaml")
CONFIG_WARNINGS = []  # 配置未加载 / 解析失败——如实报告，不静默降级为无配置

# 规则 ID 兼容：旧短码 → 现行全拼 ID（ignore 条目与输出归一；旧配置继续可用）。
LEGACY_RULE_IDS = {
    "R4": "repo-skill-agent-pointer",
    "R5": "repo-hooks-assembly",
    "R6": "repo-upstream-manifest",
    "R7": "repo-source-attribution",
    "R9": "repo-skill-bare-reference",
    "R10": "repo-skill-reverse-reference",
    "R11": "repo-antipattern-reference",
    "R12": "repo-skill-wiring-orphan",
    "R15": "repo-process-artifact",
    "R16": "repo-git-hooks-active",
    "R17": "repo-hook-log-guardian-only",
    "R18": "repo-component-reference-target",
    "R27": "repo-skill-reference-linked",
    "R28": "repo-host-launcher-sync",
    "R29": "repo-output-badge",
    "R30": "repo-link-direction",
}

REPO_RULE_IDS = frozenset(LEGACY_RULE_IDS.values()) | {
    "repo-reference-economy",
    "repo-ai-link-style",
    "repo-plugin-docs-link",
    "repo-dead-link",
}


def canonical_rule_id(rule):
    """旧短码归一为现行全拼 ID（非旧短码原样返回）。"""
    return LEGACY_RULE_IDS.get(rule, rule)


def _load_project_nexusops():
    """读 project.yaml 顶层 nexusops 节点；缺 pyyaml / 语法错记入 CONFIG_WARNINGS，不静默。"""
    try:
        import yaml  # 延迟导入：不装 PyYAML 时仍可跑，但必须报告配置未加载
    except Exception:
        CONFIG_WARNINGS.append(
            "PyYAML 未安装——project.yaml 未加载，exemptions 与规则配置不生效；"
            "安装：python3 -m pip install pyyaml（或跑 bash scripts/setup.sh）"
        )
        return {}
    try:
        with open(CONFIG_FILE, encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except FileNotFoundError:
        return {}
    except Exception as exc:
        CONFIG_WARNINGS.append(f"project.yaml 解析失败（{exc}）——exemptions 与规则配置未生效")
        return {}
    node = data.get("nexusops") if isinstance(data, dict) else None
    return node if isinstance(node, dict) else {}


def _config_section(*keys):
    """按点分路径取 project.yaml 配置分节（缺失返回空字典）。"""
    node = _NEXUSOPS
    for key in keys:
        node = node.get(key) if isinstance(node, dict) else None
    return node if isinstance(node, dict) else {}


def _string_list(value):
    """取非空字符串列表（非列表返回空）。"""
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str) and item.strip()]


_NEXUSOPS = _load_project_nexusops()
_EXEMPTIONS = _config_section("exemptions")
_REPO_LINT = _config_section("exemptions", "repo_lint")

ALLOW = _REPO_LINT.get("allow") if isinstance(_REPO_LINT.get("allow"), dict) else DEFAULT_ALLOW
_WIRING = _REPO_LINT.get("skill_wiring_exempt")
SKILL_WIRING_EXEMPT = (
    {tuple(item) for item in _WIRING if isinstance(item, list) and len(item) == 2}
    if isinstance(_WIRING, list)
    else {tuple(item) for item in DEFAULT_SKILL_WIRING_EXEMPT}
)

# 统一 ignore 豁免：nexusops.exemptions.ignore（与 CLI lint / docs check 共读）。
# 条目：- rule: <repo 全拼 ID>（接受旧 R 编码）/ paths: [glob]（可选）/ reason（可选）。
IGNORE_KEYS = {"rule", "paths", "reason"}
MESSAGE_PATH = re.compile(
    r"(?<![\w./-])((?:plugins|external_plugins|docs|scripts|\.claude|\.githooks)/[A-Za-z0-9_./\-]+"
    r"|README\.md|AGENTS\.md|MEMORY\.md)"
)


def _validate_glob(pattern):
    """校验相对项目根的 glob：禁绝对路径 / .. 越界 / 空串。"""
    normalized = pattern.replace("\\", "/").strip().removeprefix("./").rstrip("/")
    if normalized == "":
        return None, "空路径"
    if normalized.startswith("/") or re.match(r"^[A-Za-z]:/", normalized):
        return None, "禁绝对路径"
    if ".." in normalized.split("/"):
        return None, "禁 .. 越界"
    return normalized, None


def _glob_regex(pattern):
    """Globstar 语义转正则：** 跨目录、* 不跨 /、? 单字符。"""
    out = ["^"]
    index = 0
    while index < len(pattern):
        char = pattern[index]
        if char == "*":
            if index + 1 < len(pattern) and pattern[index + 1] == "*":
                if index + 2 < len(pattern) and pattern[index + 2] == "/":
                    out.append("(?:.*/)?")
                    index += 3
                    continue
                out.append(".*")
                index += 2
                continue
            out.append("[^/]*")
        elif char == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(char))
        index += 1
    out.append("$")
    return re.compile("".join(out))


def _glob_match(path, pattern):
    """路径命中 glob；`dir/**` 同时匹配目录本身（目录级命中落在 `docs/design`）。"""
    if _glob_regex(pattern).match(path):
        return True
    return pattern.endswith("/**") and _glob_regex(pattern[:-3]).match(path)


def _load_ignore_entries():
    """读 nexusops.exemptions.ignore；非法条目跳过并告警，异域规则（CLI）静默跳过。"""
    raw = _EXEMPTIONS.get("ignore")
    entries = []
    warnings = []
    if raw is None:
        return entries, warnings
    if not isinstance(raw, list):
        warnings.append("ignore 须为条目列表（- rule: … / paths: […] / reason: …）")
        return entries, warnings
    for index, item in enumerate(raw):
        label = f"ignore[{index}]"
        if not isinstance(item, dict):
            warnings.append(f"{label} 须为对象（rule / paths / reason）")
            continue
        unknown = set(item) - IGNORE_KEYS
        if unknown:
            warnings.append(f"{label} 含未知键「{sorted(unknown)[0]}」（可用 rule / paths / reason）")
            continue
        rule_raw = item.get("rule")
        if not isinstance(rule_raw, str) or not rule_raw.strip():
            warnings.append(f"{label} 缺 rule（repo 规则 ID，必填）")
            continue
        rule = canonical_rule_id(rule_raw.strip())
        if rule not in REPO_RULE_IDS:
            if rule.startswith("repo-") or re.fullmatch(r"R\d+", rule):
                warnings.append(f"{label} 未知 repo 规则「{rule_raw.strip()}」")
            # 其他消费方（CLI lint / docs check）的规则：静默跳过，由该消费方校验
            continue
        raw_paths = item.get("paths")
        paths = None
        if raw_paths is not None:
            if not isinstance(raw_paths, list):
                warnings.append(f"{label} 的 paths 须为 glob 字符串列表")
                continue
            patterns = []
            invalid = False
            for pattern in raw_paths:
                if not isinstance(pattern, str) or not pattern.strip():
                    warnings.append(f"{label} 的 paths 条目须为非空字符串")
                    invalid = True
                    break
                normalized, reason = _validate_glob(pattern)
                if normalized is None:
                    warnings.append(f"{label} 的路径{reason}：{pattern}")
                    invalid = True
                    break
                patterns.append(normalized)
            if invalid:
                continue
            paths = patterns or None
        reason = item.get("reason")
        if reason is not None and not isinstance(reason, str):
            warnings.append(f"{label} 的 reason 须为字符串")
            continue
        entries.append({"rule": rule, "paths": paths, "reason": reason.strip() if isinstance(reason, str) else None})
    return entries, warnings


IGNORE_ENTRIES, IGNORE_WARNINGS = _load_ignore_entries()


def _message_path(message):
    """从命中文案提取仓库相对路径（无路径返回 None）。"""
    match = MESSAGE_PATH.search(message)
    if match is None:
        return None
    return match.group(1).rstrip(".,:;）)]/").removeprefix("./")


def _changed_files():
    """暂存区文件清单（--changed 模式）；取不到返回空集，不阻塞。"""
    try:
        proc = subprocess.run(
            ["git", "diff", "--cached", "--name-only", "-z"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return set()
    return {name for name in proc.stdout.split("\0") if name}


def _warning_in_scope(message, changed):
    """WARN 是否命中本次提交：能定位到暂存文件才详述；无归属条目不详述。"""
    path = _message_path(message)
    if path is not None:
        return path in changed
    match = re.match(r"^\[([a-z0-9-]+)(?::[^\]]+)?\]", message)
    if match is None:
        return True  # 配置/基础设施类全局告警，保留
    plugin = match.group(1)
    return any(f.startswith(f"plugins/{plugin}/") or f.startswith(f"external_plugins/{plugin}/") for f in changed)


def _split_ignored(entries):
    """按 ignore 条目拆分「保留 / 已豁免」两组（rule + 路径）。"""
    if not IGNORE_ENTRIES:
        return entries, []
    kept = []
    exempted = []
    for rule, message in entries:
        rule = canonical_rule_id(rule)
        path = _message_path(message)
        hit = any(
            entry["rule"] == rule
            and (
                entry["paths"] is None
                or (path is not None and any(_glob_match(path, pattern) for pattern in entry["paths"]))
            )
            for entry in IGNORE_ENTRIES
        )
        (exempted if hit else kept).append((rule, message))
    return kept, exempted


def _counts_text(entries):
    """规则 ID → 条数的可读汇总（如 repo-dead-link×2）。"""
    counts = {}
    for rule, _ in entries:
        counts[rule] = counts.get(rule, 0) + 1
    return "、".join(f"{rule}×{count}" for rule, count in sorted(counts.items()))


# repo-antipattern-reference 跳过第三方参考文献快照（其「反模式 N」不指本仓编号）
VENDOR_DOC_PREFIXES = (
    "docs/references/claude/",
    "docs/references/claude-plugins-official/",
    "docs/references/cursor-plugins-official/",
    "docs/references/multica/",
    "docs/superpowers/",
    "docs/ui-ux-pro-max/",
    "docs/ui-ux-pro-max-skill/",
    "docs/vercel-",
)

CN_DIGITS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}

# repo-process-artifact 过程产物（.claude/todo|plans|specs）：文件名约定 + 入库禁令
# （commit-artifact-process 只扫暂存区，此处补存量）；tracked 文档只引长期载体
# （来源/关联指向 gitignore 过程产物 = clone 后死链，见 decision-hygiene 与 ADR-20261117-knowledge-carriers）
PROCESS_FILE_NAME = re.compile(r"^\d{8}-[a-z0-9]+(-[a-z0-9]+)*\.md$")
PROCESS_ARTIFACT_DIRS = (".claude/todo", ".claude/plans", ".claude/specs")
PROCESS_ARTIFACT_TOKEN = re.compile(
    r"\.claude/(?:todo|plans|specs|handoff|reports|memory|eval|worktrees)/[^\s`'\"（）()]+\.(?:md|json|ya?ml)"
)
# ADR 是历史载体：正文里「过程产物落在哪」的机制定义合法，只拦来源 / 关联指针
ADR_META_LINE = re.compile(r"^\s*>?\s*(来源|关联)[:：]")
TRACKED_DOC_EXACT = ("AGENTS.md", "README.md", "USER-GUIDE.md", "MEMORY.md")

# repo-hook-log-guardian-only hook-log 为 guardian 专用库：其余插件写日志走 nexusops-host，禁带副本
HOOK_LOG_REL = os.path.join("hooks", "lib", "hook-log.mjs")
HOOK_LOG_CANONICAL = "guardian"

# repo-host-launcher-sync 宿主 hook 通用 launcher 复制件：canonical 在 java，其余插件逐字一致
HOST_LAUNCHER_REL = os.path.join("hooks", "scripts", "nexusops-host.sh")
HOST_LAUNCHER_CANONICAL = "java"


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


problems = []  # (rule, message) ERROR 拦截
warnings = []  # (rule, message) WARN 提醒

# 输出分层：pre-commit 只详述本次提交命中（--changed），全仓报告用 --verbose；
# 默认只给每规则计数——门禁输出应与本次改动成正比，不是与仓库存量成正比。
CHANGED_ONLY = "--changed" in sys.argv[1:]
VERBOSE = "--verbose" in sys.argv[1:]


RULE_LABELS = {
    "repo-skill-reference-linked": "reference 未从 SKILL.md 链达",
    "repo-skill-agent-pointer": "边界指路指 agent",
    "repo-hooks-assembly": "hooks.json 装配",
    "repo-upstream-manifest": "upstream.json 字段",
    "repo-source-attribution": "来源归属句",
    "repo-skill-bare-reference": "裸 skill 引用",
    "repo-skill-reverse-reference": "skills 反向引用 agent",
    "repo-antipattern-reference": "反模式编号引用不一致",
    "repo-skill-wiring-orphan": "隐藏 skill 装配孤岛",
    "repo-process-artifact": "过程产物文件名/入库",
    "repo-git-hooks-active": "git hooks 死挂",
    "repo-hook-log-guardian-only": "hook-log 非 guardian 副本",
    "repo-host-launcher-sync": "host launcher 复制件漂移",
    "repo-component-reference-target": "组件引用目标不存在",
    "repo-link-direction": "站内链接方向",
    "repo-reference-economy": "引用经济性（重复/自指/回指）",
    "repo-ai-link-style": "AI 内容 markdown 链接",
    "repo-plugin-docs-link": "插件内容链仓库 docs",
    "repo-dead-link": "本地链接目标不存在",
    "repo-output-badge": "脚本输出视觉符号",
}

# 组头一次说清的处置指引（逐条重复只会淹没命中本身）
RULE_HINTS = {
    "repo-link-direction": (
        "主子关系（owner → 子文档 / 子文档 → owner）可引用；对等 peer 成环才判 owner，"
        "删非 owner 回链；自动加载载体不写引用"
    ),
    "repo-reference-economy": (
        "同一行每目标只留一处；reference 索引表与「何时读 reference」保留；自指删链接；不写「见 SKILL.md」回指"
    ),
    "repo-ai-link-style": "AI 加载内容用行内代码路径加加载触发句，不用 markdown 链接",
    "repo-plugin-docs-link": "插件内容不链仓库 docs（装到消费项目是死链）；需要说明的点改行内代码或删",
    "repo-dead-link": "链接目标不存在：改指向真实文件或删链接；模板占位用行内代码不写成链接",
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


def print_grouped(entries, level):
    """按规则分组输出条目（组头带标签、条数与 WARN 档处置指引）。"""
    marker = f"[{level}]"
    by_rule = {}
    for rule, message in entries:
        by_rule.setdefault(rule, []).append(message)
    for rule in sorted(by_rule):
        label = RULE_LABELS.get(rule, "")
        hint = RULE_HINTS.get(rule, "") if level == "WARN" else ""
        head = f"{marker} [{rule}] {label}（{len(by_rule[rule])} 条）"
        print(f"{head}——{hint}" if hint else head)
        for message in by_rule[rule]:
            print(f"    - {message}")
        print()


def print_warning_counts(entries):
    """WARN 默认视图：每规则一行计数；逐条明细按需 --verbose。"""
    by_rule = {}
    for rule, _message in entries:
        by_rule[rule] = by_rule.get(rule, 0) + 1
    for rule in sorted(by_rule):
        print(f"    - {rule}×{by_rule[rule]}（{RULE_LABELS.get(rule, '')}）")
    print()


def line_count(path):
    """返回文件行数。"""
    return len(read_text(path).splitlines())


def plugin_dirs():
    """列出两个插件根下带 plugin.json 的插件目录名（排序去重）。"""
    names = set()
    for root in PLUGIN_ROOTS:
        if not os.path.isdir(root):
            continue
        names.update(
            d for d in os.listdir(root) if os.path.isfile(os.path.join(root, d, ".claude-plugin", "plugin.json"))
        )
    return sorted(names)


def upstream_meta(plugin):
    """读插件 upstream.json；缺失返回 None，JSON 损坏记 repo-upstream-manifest 并返回空字典。"""
    path = os.path.join(plugin_root(plugin), plugin, "upstream.json")
    if not os.path.isfile(path):
        return None
    try:
        return json.loads(read_text(path))
    except json.JSONDecodeError:
        problems.append(("repo-upstream-manifest", f"[{plugin}] upstream.json 不是合法 JSON"))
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
    prefix = f"{plugin_dirname(plugin)}/{plugin}"
    if rel_path.startswith(f"{prefix}/{meta.get('target', '')}/") and meta.get("target"):
        return True
    if not meta.get("target") and rel_path.startswith(f"{prefix}/skills/"):
        return True
    return False


def md_files(plugin):
    """遍历插件内全部 .md 文件，产出（仓库相对路径, 绝对路径）。"""
    root = os.path.join(plugin_root(plugin), plugin)
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            if name.endswith(".md"):
                full = os.path.join(dirpath, name)
                yield os.path.relpath(full, ROOT).replace(os.sep, "/"), full


def skill_md_files(plugin):
    """插件内全部 SKILL.md。"""
    root = os.path.join(plugin_root(plugin), plugin, "skills")
    for dirpath, _dirnames, filenames in os.walk(root):
        if "SKILL.md" in filenames:
            full = os.path.join(dirpath, "SKILL.md")
            yield os.path.relpath(full, ROOT).replace(os.sep, "/"), full


def allowed(rel_path, line):
    """判断命中行是否含项目豁免子串（nexusops.exemptions.repo_lint.allow）。"""
    return any(token in line for token in ALLOW.get(rel_path, []))


PROSE_DOCS_SKIP = (
    "docs/references/claude",
    "docs/references/claude-mods",
    "docs/references/zcode-plugins",
)
PROSE_FILE_SKIP = set()
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
LINK_RE = re.compile(r'(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
INLINE_SKILL_BACKLINK_RE = re.compile(r"(?:见|参见|详见)\s*SKILL\.md")
# reference 索引节是 skill 关联 reference 的主入口，其中的链接不按重复指针计。
INDEX_SECTION_RE = re.compile(
    r"^#{1,6}\s*(References?|参考文件|参考文档|相关文档|何时读|延伸阅读|参考(?:$|[（(]))", re.I
)
HEADING_RE = re.compile(r"^#{1,6}\s")


def _rel_under(rel_dir, prefixes):
    """目录是否落在给定前缀之下（同时兼容 `dir/` 与 `docs/vercel-` 形态）。"""
    for prefix in prefixes:
        clean = prefix.rstrip("/")
        if (
            rel_dir == clean
            or rel_dir.startswith(clean + "/")
            or (not prefix.endswith("/") and rel_dir.startswith(prefix))
        ):
            return True
    return False


def prose_files(plugins):
    """正文可读性扫描范围：自研插件内容 + rules + AGENTS/README + 非 vendor docs。"""
    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        for rel_path, full in md_files(plugin):
            if is_vendored_file(rel_path, plugin) or rel_path in PROSE_FILE_SKIP:
                continue
            if "/evals/" in rel_path:
                continue
            yield rel_path, full
    for rel_path in ("AGENTS.md", "README.md"):
        full = os.path.join(ROOT, rel_path)
        if os.path.isfile(full):
            yield rel_path, full
    rules_dir = os.path.join(ROOT, ".claude", "rules")
    if os.path.isdir(rules_dir):
        for name in sorted(os.listdir(rules_dir)):
            if name.endswith(".md"):
                yield f".claude/rules/{name}", os.path.join(rules_dir, name)
    docs_root = os.path.join(ROOT, "docs")
    for dirpath, dirnames, filenames in os.walk(docs_root):
        rel_dir = os.path.relpath(dirpath, ROOT).replace(os.sep, "/")
        if _rel_under(rel_dir, PROSE_DOCS_SKIP) or _rel_under(rel_dir, VENDOR_DOC_PREFIXES):
            dirnames[:] = []
            continue
        for name in filenames:
            if name.endswith(".md"):
                yield f"{rel_dir}/{name}", os.path.join(dirpath, name)


def _link_sccs(graph):
    """Tarjan：返回节点数 ≥2 的强连通分量（双向对与多向环）。"""
    index = {}
    low = {}
    stack = []
    on_stack = set()
    result = []
    counter = [0]

    def visit(node):
        index[node] = low[node] = counter[0]
        counter[0] += 1
        stack.append(node)
        on_stack.add(node)
        for nxt in graph.get(node, ()):
            if nxt not in index:
                visit(nxt)
                low[node] = min(low[node], low[nxt])
            elif nxt in on_stack:
                low[node] = min(low[node], index[nxt])
        if low[node] == index[node]:
            comp = []
            while True:
                item = stack.pop()
                on_stack.discard(item)
                comp.append(item)
                if item == node:
                    break
            if len(comp) > 1:
                result.append(comp)

    for node in graph:
        if node not in index:
            visit(node)
    return result


def check_r30_link_direction(plugins):
    """repo-link-direction：站内 markdown 链接单向无环（WARN）。"""
    files = [(rel, full) for rel, full in prose_files(plugins) if not rel.startswith("external_plugins/")]
    file_set = {os.path.abspath(full) for _, full in files}
    rel_of = {os.path.abspath(full): rel for rel, full in files}
    graph = {}
    for rel_path, full in files:
        src = os.path.abspath(full)
        try:
            text = read_text(full)
        except OSError:
            continue
        for _label, target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            raw = target.split("#", 1)[0].strip()
            if not raw or not raw.endswith(".md"):
                continue
            dst = os.path.abspath(os.path.normpath(os.path.join(os.path.dirname(full), raw)))
            if dst not in file_set:
                continue
            graph.setdefault(src, set()).add(dst)
            if "/references/" in src.replace(os.sep, "/") and os.path.basename(dst) == "SKILL.md":
                warnings.append(
                    (
                        "repo-link-direction",
                        f"{rel_path} 回指 {rel_of.get(dst, os.path.relpath(dst, ROOT))}"
                        "——reference 不反向挂入口；删回链或改由入口单向指向",
                    )
                )
    for comp in _link_sccs(graph):
        members = sorted(rel_of.get(node, os.path.relpath(node, ROOT)) for node in comp)
        if len(members) == 2:
            detail = f"双向链接：{members[0]} ↔ {members[1]}"
        else:
            detail = f"多向环（{len(members)} 个文件互相可达）：{'、'.join(members)}"
        warnings.append(
            (
                "repo-link-direction",
                f"{detail}——先判 owner，删非 owner 一侧回链；共享内容抽公共 owner",
            )
        )


def check_r31_reference_economy(plugins):
    """repo-reference-economy / repo-ai-link-style / repo-plugin-docs-link（反模式十）。

    引用经济性只判事实：自指、正文同一处重复链接、reference 行内回指 SKILL.md、
    AI 加载内容用 markdown 链接（WARN）、插件内容链仓库 docs（ERROR）。
    索引节（References / 参考文件 / 何时读 reference 等）是 skill 关联 reference 的主入口，
    其中的链接不计重复。收录插件跳过；docs 与 rules 属人读载体，不判插件链 docs。
    """
    for rel_path, full in prose_files(plugins):
        if rel_path.startswith(("external_plugins/", "docs/references/")):
            continue
        try:
            text = read_text(full)
        except (OSError, UnicodeDecodeError):
            continue
        here = os.path.abspath(full)
        rel_posix = rel_path.replace(os.sep, "/")
        in_plugin = rel_posix.startswith("plugins/")
        is_reference = "/references/" in f"/{rel_posix}"
        is_ai = in_plugin and (
            "/skills/" in f"/{rel_posix}" or "/commands/" in f"/{rel_posix}" or "/agents/" in f"/{rel_posix}"
        )
        link_count = 0
        in_index = False
        for lineno, line in enumerate(text.splitlines(), 1):
            if HEADING_RE.match(line.strip()):
                in_index = bool(INDEX_SECTION_RE.match(line.strip()))
            line_counts = {}
            for _label, target_token in LINK_RE.findall(INLINE_CODE_RE.sub("", line)):
                if not target_token or target_token.startswith(("#", "http://", "https://", "mailto:")):
                    continue
                raw = target_token.split("#", 1)[0]
                if not raw.endswith(".md"):
                    continue
                target = os.path.abspath(os.path.normpath(os.path.join(os.path.dirname(full), raw)))
                line_counts[target] = line_counts.get(target, 0) + 1
                if not in_index:
                    link_count += 1
                if (
                    not os.path.exists(target)
                    and not rel_posix.startswith("docs/references/")
                    and not any(mark in target_token for mark in ("${", "{{", "<", "xxx"))
                    and target.startswith(ROOT + os.sep)
                ):
                    warnings.append(
                        (
                            "repo-dead-link",
                            f"{rel_path}:{lineno} 链接目标不存在（{target_token}）——改指向或删",
                        )
                    )
                if target == here:
                    warnings.append(
                        (
                            "repo-reference-economy",
                            f"{rel_path}:{lineno} 链接指向文件自身——删链接，保留纯文本",
                        )
                    )
                if in_plugin:
                    rel_target = os.path.relpath(target, ROOT).replace(os.sep, "/")
                    if rel_target.startswith("docs/"):
                        problems.append(
                            (
                                "repo-plugin-docs-link",
                                f"{rel_path}:{lineno} 插件内容链仓库 docs（{target_token}）——"
                                "装到消费项目是死链，改行内代码或删",
                            )
                        )
            if is_reference and INLINE_SKILL_BACKLINK_RE.search(line):
                warnings.append(
                    (
                        "repo-reference-economy",
                        f"{rel_path}:{lineno} 回指 SKILL.md——删回指，判据内联（反模式二十九）",
                    )
                )
            if not in_index:
                for target, count in sorted(line_counts.items()):
                    if count >= 2:
                        shown = os.path.relpath(target, os.path.dirname(full)).replace(os.sep, "/")
                        warnings.append(
                            (
                                "repo-reference-economy",
                                f"{rel_path}:{lineno} 同一行重复挂 {shown} {count} 次——同处留一处",
                            )
                        )
        if is_ai and link_count:
            warnings.append(
                (
                    "repo-ai-link-style",
                    f"{rel_path} 正文含 {link_count} 处本地 markdown 链接——AI 加载内容用行内代码路径",
                )
            )


def reference_mentioned(text, ref_rel, name, parent):
    """判断 reference 是否以完整路径 / 独立文件名 / 所在子目录出现在文本里。

    文件名按 token 边界匹配（`bulk-ui.md` 不算提到 `ui.md`）；子目录按目录名边界匹配
    （`references/case-design2/` 不算提到 `references/case-design/`）。裸子串命中不算可达。
    """
    if ref_rel in text:
        return True
    if re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w.-])", text):
        return True
    if parent != "references/" and re.search(re.escape(parent.rstrip("/")) + r"(?=[/\s`）)]|$)", text):
        return True
    return False


def check_r27_skill_reference_linked(plugins):
    """repo-skill-reference-linked：自研 skill 的 references/ 文件必须从 SKILL.md 链达。

    可达 = SKILL.md 或其链达的 reference 中出现完整路径 / 独立文件名 / 所在子目录；
    根目录 `references/` 本身不算（否则目录一提就全绿）。收录内容禁改，跳过。
    """
    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        for rel_path, full in skill_md_files(plugin):
            if is_vendored_file(rel_path, plugin):
                continue
            skill_dir = os.path.dirname(full)
            ref_dir = os.path.join(skill_dir, "references")
            if not os.path.isdir(ref_dir):
                continue
            ref_files = []
            for dirpath, _dirnames, filenames in os.walk(ref_dir):
                for name in filenames:
                    if name.startswith("."):
                        continue
                    ref_full = os.path.join(dirpath, name)
                    ref_rel = os.path.relpath(ref_full, skill_dir).replace(os.sep, "/")
                    ref_files.append((ref_rel, name, ref_full))
            reachable_text = read_text(full)
            reached = set()
            changed = True
            while changed:
                changed = False
                for ref_rel, name, ref_full in ref_files:
                    if ref_rel in reached:
                        continue
                    parent = ref_rel.rsplit("/", 1)[0] + "/"
                    if reference_mentioned(reachable_text, ref_rel, name, parent):
                        reached.add(ref_rel)
                        try:
                            reachable_text += "\n" + read_text(ref_full)
                        except UnicodeDecodeError:
                            pass
                        changed = True
            for ref_rel, _name, _ref_full in ref_files:
                if ref_rel not in reached:
                    problems.append(
                        (
                            "repo-skill-reference-linked",
                            f"{rel_path} 的 {ref_rel} 未从 SKILL.md 链达——孤儿 reference，文件存在但没人点开",
                        )
                    )


def agent_registry():
    """收集全仓 agent 名称集合。"""
    names = set()
    for plugin in plugin_dirs():
        agents_dir = os.path.join(plugin_root(plugin), plugin, "agents")
        if os.path.isdir(agents_dir):
            names.update(f[: -len(".md")] for f in os.listdir(agents_dir) if f.endswith(".md"))
    return names


def skill_registry(plugins):
    """Skill 名 → 所属插件（跨插件引用校验用）。"""
    registry = {}
    for plugin in plugins:
        skills_dir = os.path.join(plugin_root(plugin), plugin, "skills")
        if os.path.isdir(skills_dir):
            for name in os.listdir(skills_dir):
                if os.path.isdir(os.path.join(skills_dir, name)):
                    registry.setdefault(name, plugin)
    return registry


def component_registry(plugins):
    """插件 → 组件名集合（skills 目录 + agents/commands 的 .md 文件名）。"""
    registry = {}
    for plugin in plugins:
        names = set()
        skills_dir = os.path.join(plugin_root(plugin), plugin, "skills")
        if os.path.isdir(skills_dir):
            names.update(name for name in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, name)))
        for sub in ("agents", "commands"):
            base = os.path.join(plugin_root(plugin), plugin, sub)
            if not os.path.isdir(base):
                continue
            names.update(name[:-3] for name in os.listdir(base) if name.endswith(".md"))
        registry[plugin] = names
    return registry


def check_r4_r9_r10_references(plugins):
    """边界指路 / 裸 skill 引用 / 反向引用 agent（repo-skill-* 三条，ERROR/WARNARN 档）。"""
    agents = agent_registry()
    skills = skill_registry(plugins)
    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        search_dirs = [
            os.path.join(plugin_root(plugin), plugin, "skills"),
            os.path.join(plugin_root(plugin), plugin, "agents"),
            os.path.join(plugin_root(plugin), plugin, "commands"),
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
                        # repo-skill-agent-pointer：边界指路指 agent（ERROR，明确违反「不要用于指向 skill/插件名」）
                        boundary = BOUNDARY_TO_AGENT.search(line)
                        if boundary and in_skills and boundary.group(2) in agents:
                            problems.append(
                                (
                                    "repo-skill-agent-pointer",
                                    f"{rel_path}:{lineno} 边界指路指向 agent「{boundary.group(0)}」——"
                                    "应指 skill/插件名（反模式一/八）",
                                )
                            )
                            continue
                        # repo-skill-bare-reference：跨插件裸 skill 名引用（WARN，应写完整 `插件:skill`）
                        for match in BARE_SKILL_REF.finditer(line):
                            token = match.group(2)
                            owner = skills.get(token)
                            if owner and owner != plugin:
                                warnings.append(
                                    (
                                        "repo-skill-bare-reference",
                                        f"{rel_path}:{lineno} 「{match.group(0)}」裸引用 {owner}:{token} 的 skill——"
                                        f"应写完整 `{owner}:{token}`",
                                    )
                                )
                        # repo-skill-reverse-reference：skills 内其他 <插件>:<agent> 引用（WARN，疑似反向引用）
                        if in_skills:
                            for match in NAMESPACED_AGENT.finditer(line):
                                if match.group(2) in agents:
                                    warnings.append(
                                        (
                                            "repo-skill-reverse-reference",
                                            f"{rel_path}:{lineno} skills 引用 agent「{match.group(0)}」——"
                                            "疑似反向引用（协作契约例外请登记 ALLOW）",
                                        )
                                    )


def check_r18_component_reference_target(plugins):
    """repo-component-reference-target：插件内容中的本地 `插件:组件名` 引用目标存在（skills/agents/commands）。

    单段组件名（`tdd:tdd` / `guardian:status`）同样校验：只要该名字是任一插件的真实组件名。
    其余单段 token 是工具命令（Maven goal `jacoco:check`、Taskfile task `code-review-graph:up`），跳过。
    收录插件内容禁改，跳过。
    """
    registry = component_registry(plugins)
    known_components = set().union(*registry.values()) if registry else set()

    def is_component_ref(target_plugin, component):
        """判断 `插件:token` 是否构成组件引用（plugin 已知且 token 是某插件的真实组件名）。"""
        if target_plugin not in registry:
            return False
        return "-" in component or component in known_components

    for plugin in plugins:
        if not self_authored_plugin(plugin):
            continue
        for dirpath, _dirnames, filenames in os.walk(os.path.join(plugin_root(plugin), plugin)):
            for name in filenames:
                if not name.endswith(".md"):
                    continue
                full = os.path.join(dirpath, name)
                rel_path = os.path.relpath(full, ROOT).replace(os.sep, "/")
                if is_vendored_file(rel_path, plugin):
                    continue
                for lineno, line in enumerate(read_text(full).splitlines(), 1):
                    if allowed(rel_path, line):
                        continue
                    for match in LOCAL_COMPONENT_REF.finditer(line):
                        target_plugin, component = match.group(1), match.group(2)
                        if not is_component_ref(target_plugin, component):
                            continue
                        if component in registry[target_plugin]:
                            continue
                        problems.append(
                            (
                                "repo-component-reference-target",
                                f"{rel_path}:{lineno} 引用 `{target_plugin}:{component}` "
                                f"但 {target_plugin} 无此组件——改引用目标或补组件"
                                f"（组件清单见 {plugin_dirname(target_plugin)}/"
                                f"{target_plugin}/ 的 skills|agents|commands）",
                            )
                        )
    # 常驻层与判例层也引用组件：rules / pitfalls / AGENTS 的陈旧指针同样拦截。
    carrier_files = ["AGENTS.md"]
    for sub in (".claude/rules", ".claude/pitfalls"):
        directory = os.path.join(ROOT, sub)
        if os.path.isdir(directory):
            carrier_files += [f"{sub}/{name}" for name in sorted(os.listdir(directory)) if name.endswith(".md")]
    for rel_path in carrier_files:
        full = os.path.join(ROOT, rel_path)
        if not os.path.isfile(full):
            continue
        for lineno, line in enumerate(read_text(full).splitlines(), 1):
            if allowed(rel_path, line):
                continue
            for match in LOCAL_COMPONENT_REF.finditer(line):
                target_plugin, component = match.group(1), match.group(2)
                if not is_component_ref(target_plugin, component):
                    continue
                if component in registry[target_plugin]:
                    continue
                problems.append(
                    (
                        "repo-component-reference-target",
                        f"{rel_path}:{lineno} 引用 `{target_plugin}:{component}` "
                        f"但 {target_plugin} 无此组件——改引用目标或补组件",
                    )
                )


def hook_script_silent_issues(rel_script, text):
    """检查 hook shell 脚本的失败静默硬约束：禁 errexit、禁 exit 1；缺少 exit 0 兜底进 W 提示。"""
    issues = []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        flags = re.match(r"set\s+([-+][A-Za-z]+)", stripped)
        if flags and "e" in flags.group(1):
            issues.append(
                f"{rel_script}:{lineno} 启用 errexit（set -e）——单条命令失败即非零退出，"
                "hook 失败非静默（改 set -uo pipefail）"
            )
        if re.match(r"set\s+-o\s+errexit\b", stripped):
            issues.append(f"{rel_script}:{lineno} 启用 errexit——hook 失败非静默（改 set -uo pipefail）")
        if re.match(r"exit\s+1\b", stripped):
            issues.append(
                f"{rel_script}:{lineno} 用 exit 1 报错——宿主会把 stderr 摊给用户；"
                "内部失败静默 exit 0，拒绝用 exit 2 + permissionDecision"
            )
    if not re.search(r"\bexit\s+0\b", text):
        warnings.append(
            (
                "repo-hooks-assembly",
                f"{rel_script} 全文无 exit 0 兜底——失败静默不可见，确认缺依赖 / 异常路径显式 exit 0",
            )
        )
    return issues


def check_r5_hooks(plugins):
    """repo-hooks-assembly：hooks.json 装配（shell=bash / onFailure=continue / 引号 / PowerShell / 脚本契约）。"""
    for plugin in plugins:
        path = os.path.join(plugin_root(plugin), plugin, "hooks", "hooks.json")
        if not os.path.isfile(path):
            continue
        try:
            data = json.loads(read_text(path))
        except json.JSONDecodeError as exc:
            problems.append(("repo-hooks-assembly", f"[{plugin}] hooks.json 不是合法 JSON：{exc}"))
            continue
        for module in data.get("modules") or []:
            module_rel = str(module).removeprefix("./")
            if not os.path.isfile(os.path.join(os.path.dirname(path), module_rel)):
                problems.append(
                    (
                        "repo-hooks-assembly",
                        f"[{plugin}] modules 入口不存在：{module_rel}——路径笔误或漏打包，mod 静默不注册",
                    )
                )
        hooks_section = data.get("hooks") or {}
        checked_scripts = set()
        has_powershell_matcher = any(
            "PowerShell" in str((entry or {}).get("matcher", ""))
            for entries in hooks_section.values()
            if isinstance(entries, list)
            for entry in entries
        )
        for event, entries in hooks_section.items():
            if not isinstance(entries, list):
                continue
            for entry in entries:
                for hook in (entry or {}).get("hooks") or []:
                    if hook.get("type") != "command":
                        continue
                    cmd = hook.get("command", "")
                    if hook.get("shell") != "bash":
                        problems.append(
                            (
                                "repo-hooks-assembly",
                                f"[{plugin}] {event} hook 缺 shell=bash（Windows 兼容红线）",
                            )
                        )
                    if hook.get("onFailure") != "continue":
                        problems.append(
                            (
                                "repo-hooks-assembly",
                                f"[{plugin}] {event} hook 缺 onFailure=continue（失败静默红线）",
                            )
                        )
                    if '"${CLAUDE_PLUGIN_ROOT}' not in cmd:
                        problems.append(
                            (
                                "repo-hooks-assembly",
                                f"[{plugin}] {event} hook 命令未用双引号包裹 "
                                "${{CLAUDE_PLUGIN_ROOT}}（禁写死绝对路径）",
                            )
                        )
                    quoted = re.search(r'"\$\{CLAUDE_PLUGIN_ROOT\}/([^"]+)"', cmd)
                    if quoted:
                        script_rel = quoted.group(1)
                        script_path = os.path.join(plugin_root(plugin), plugin, script_rel)
                        prefixed = f"{plugin_dirname(plugin)}/{plugin}/{script_rel}"
                        if not os.path.isfile(script_path):
                            problems.append(
                                (
                                    "repo-hooks-assembly",
                                    f"[{plugin}] {event} hook 脚本不存在：{script_rel}"
                                    "——路径笔误或漏打包，hook 静默挂死",
                                )
                            )
                        elif script_rel.endswith(".sh") and prefixed not in checked_scripts:
                            checked_scripts.add(prefixed)
                            for issue in hook_script_silent_issues(prefixed, read_text(script_path)):
                                problems.append(("repo-hooks-assembly", f"[{plugin}] {issue}"))
                    # 无 Git Bash 的 Windows 不注册 Bash 工具、PowerShell 是主 shell：
                    # 只写 Bash 的工具事件 matcher 在那类机器永不触发（门禁静默失效形态）
                    if (
                        event in ("PreToolUse", "PostToolUse", "PostToolUseFailure")
                        and str((entry or {}).get("matcher", "")) == "Bash"
                        and not has_powershell_matcher
                    ):
                        problems.append(
                            (
                                "repo-hooks-assembly",
                                f"[{plugin}] {event} matcher 只写 Bash 缺 PowerShell 覆盖"
                                "（无 Git Bash 的 Windows 永不触发；写 Bash|PowerShell 或补 PowerShell 组）",
                            )
                        )


def check_r6_upstream(plugins):
    """repo-upstream-manifest：收录插件 upstream.json 必备字段齐全。"""
    required = ["upstream_repo", "upstream_ref", "upstream_path", "vendored_sha", "vendored_date", "mirror", "license"]
    for plugin in plugins:
        meta = upstream_meta(plugin)
        if meta is None:
            continue
        missing = [key for key in required if not meta.get(key)]
        if missing:
            problems.append(("repo-upstream-manifest", f"[{plugin}] upstream.json 缺必备字段：{', '.join(missing)}"))


def check_r7_source_attribution(plugins):
    """repo-source-attribution：来源归属句（ERROR，反模式十二）。"""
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
            is_plugin_readme = rel_path == f"{plugin_dirname(plugin)}/{plugin}/README.md"
            for lineno, line in enumerate(read_text(full).splitlines(), 1):
                hit = attribution_re.search(line)
                if hit and not is_plugin_readme:
                    problems.append(
                        (
                            "repo-source-attribution",
                            f"{rel_path}:{lineno} 来源归属句「{hit.group(0)}」——迁插件 README（反模式十二）",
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
                            "repo-antipattern-reference",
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
        skills_dir = os.path.join(plugin_root(plugin), plugin, "skills")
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
    """隐藏 skill 的装配孤岛检测（WARN，启发式；反模式十一接线）。"""
    corpus = []
    for plugin in plugins:
        for sub in ("agents", "commands", "skills"):
            base = os.path.join(plugin_root(plugin), plugin, sub)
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
        # 装配引用只认三种形态：完整 `插件:skill`、`skills/<name>` 路径、行内代码 `name`。
        # 裸词命中不算——散文里出现同名词（如 docker）不代表装配清单挂了它。
        pattern = re.compile(
            rf"\b{re.escape(plugin)}:{re.escape(name)}\b"
            rf"|skills/{re.escape(name)}(?:/|`|\b)"
            rf"|`{re.escape(name)}`"
        )
        own_dir = f"{plugin_dirname(plugin)}/{plugin}/skills/{name}/"
        if any(not rel_path.startswith(own_dir) and pattern.search(text) for rel_path, text in corpus):
            continue
        warnings.append(
            (
                "repo-skill-wiring-orphan",
                f"[{plugin}:{name}] user-invocable:false 但未被任何 agent/command/skill 引用——"
                "确认是否直驱型；方法论类需进消费方装配清单（反模式十一）",
            )
        )


def process_artifact_pointers(rel_path, text):
    """扫描 tracked 文档内的过程产物指针：产出（行号, 命中的过程产物路径）。

    ADR 只查来源 / 关联元数据行（正文机制定义合法）；占位符与 glob（`<slug>` / `*.md`）不算指针。
    """
    adr = rel_path.startswith("docs/decisions/")
    pointers = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if adr and not ADR_META_LINE.match(line):
            continue
        for match in PROCESS_ARTIFACT_TOKEN.finditer(line):
            token = match.group(0)
            if "<" in token or "*" in token:
                continue
            pointers.append((lineno, token))
    return pointers


def check_r15_process_dirs():
    """过程产物：.claude/todo|plans|specs 文件名约定 + 入库禁令 + tracked 文档指针（tracked 即红）。"""
    for rel_dir in (".claude/todo", ".claude/plans"):
        full_dir = os.path.join(ROOT, rel_dir)
        if not os.path.isdir(full_dir):
            continue
        for name in sorted(os.listdir(full_dir)):
            if name.endswith(".md") and not PROCESS_FILE_NAME.match(name):
                problems.append(
                    (
                        "repo-process-artifact",
                        f"{rel_dir}/{name} 文件名不合约定（须 YYYYMMDD-<kebab-slug>.md）——git mv 补日期前缀",
                    )
                )
    try:
        tracked = subprocess.run(
            ["git", "ls-files", *PROCESS_ARTIFACT_DIRS],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if tracked.returncode == 0 and tracked.stdout.strip():
            for line in tracked.stdout.strip().splitlines():
                problems.append(
                    (
                        "repo-process-artifact",
                        f"{line} 过程产物被 git 跟踪（commit-artifact-process 禁入库）"
                        "——git rm --cached + .gitignore 排除",
                    )
                )
        docs = subprocess.run(
            ["git", "ls-files", "--", "*.md"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=20,
        )
        if docs.returncode == 0:
            for rel_path in docs.stdout.splitlines():
                if not _tracked_doc_in_scope(rel_path):
                    continue
                full = os.path.join(ROOT, rel_path)
                if not os.path.isfile(full):
                    continue
                for lineno, token in process_artifact_pointers(rel_path, read_text(full)):
                    problems.append(
                        (
                            "repo-process-artifact",
                            f"{rel_path}:{lineno} 引用过程产物 {token}——clone 后不存在"
                            "（来源 / 关联改指 ADR 或 docs/ 长期文档；载体规范见 decision-hygiene）",
                        )
                    )
    except (OSError, subprocess.TimeoutExpired):
        warnings.append(("repo-process-artifact", "git ls-files 执行失败，过程产物入库检查本轮跳过"))


def _tracked_doc_in_scope(rel_path):
    """划定 tracked 文档指针检查范围：入口文档 + docs/（排除 vendor 快照）+ .claude 规则 / 判例层。"""
    if rel_path in TRACKED_DOC_EXACT:
        return True
    if rel_path.startswith(VENDOR_DOC_PREFIXES):
        return False
    return rel_path.startswith(("docs/", ".claude/rules/", ".claude/pitfalls/"))


def check_r16_git_hooks():
    """Git hooks 活性：门禁脚本必须在库；hooksPath 已设必须指向含门禁的目录（死挂即红）。"""
    for name in ("pre-commit", "commit-msg"):
        if not os.path.isfile(os.path.join(ROOT, ".githooks", name)):
            problems.append(
                (
                    "repo-git-hooks-active",
                    f".githooks/{name} 缺失——本仓提交硬门（commit / signature 规则组 + repo-lint）依赖它，须随仓库分发",
                )
            )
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
                        "repo-git-hooks-active",
                        f"core.hooksPath={hooks_path} 指向目录缺 {name}——"
                        "hooks 死挂（门禁静默失效形态），修 hooksPath 或补脚本",
                    )
                )
    else:
        warnings.append(
            (
                "repo-git-hooks-active",
                "core.hooksPath 未设——本仓提交门禁未挂载；"
                "装机：git config core.hooksPath .githooks（或跑 scripts/setup.sh）",
            )
        )


def check_r17_hook_log_guardian_only(plugins):
    """hook-log.mjs 只允许 guardian 持有（状态锁 / 原子写）；其余插件写日志统一走 nexusops-host。"""
    canonical = os.path.join(plugin_root(HOOK_LOG_CANONICAL), HOOK_LOG_CANONICAL, HOOK_LOG_REL)
    if not os.path.isfile(canonical):
        problems.append(
            ("repo-hook-log-guardian-only", f"[{HOOK_LOG_CANONICAL}] {HOOK_LOG_REL} 缺失（状态锁 / 原子写依赖它）")
        )
        return
    for plugin in plugins:
        if plugin == HOOK_LOG_CANONICAL:
            continue
        if os.path.isfile(os.path.join(plugin_root(plugin), plugin, HOOK_LOG_REL)):
            problems.append(
                (
                    "repo-hook-log-guardian-only",
                    f"[{plugin}] {HOOK_LOG_REL} 为 guardian 专用库——插件侧写日志走 nexusops-host，禁带副本",
                )
            )


def check_r28_host_launcher_sync(plugins):
    """nexusops-host.sh 通用 launcher 复制件 ↔ java canonical 逐字一致（防改一处漂六处）。"""
    canonical = os.path.join(plugin_root(HOST_LAUNCHER_CANONICAL), HOST_LAUNCHER_CANONICAL, HOST_LAUNCHER_REL)
    if not os.path.isfile(canonical):
        problems.append(("repo-host-launcher-sync", f"[{HOST_LAUNCHER_CANONICAL}] canonical {HOST_LAUNCHER_REL} 缺失"))
        return
    with open(canonical, "rb") as fh:
        canonical_bytes = fh.read()
    for plugin in plugins:
        if plugin == HOST_LAUNCHER_CANONICAL:
            continue
        path = os.path.join(plugin_root(plugin), plugin, HOST_LAUNCHER_REL)
        if not os.path.isfile(path):
            continue  # 未采用本 launcher 的插件不适用
        with open(path, "rb") as fh:
            if fh.read() != canonical_bytes:
                problems.append(
                    (
                        "repo-host-launcher-sync",
                        f"[{plugin}] {HOST_LAUNCHER_REL} 与 java canonical 不一致——cp 同步（canonical 见文件头声明）",
                    )
                )


def _iter_output_scripts():
    """遍历用户可见输出所在的脚本（仓库 scripts、.githooks、插件 scripts 目录）。"""
    for base in ("scripts", ".githooks", "plugins"):
        for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, base)):
            dirnames[:] = [d for d in dirnames if d not in {"tests", "__pycache__", "node_modules", "dist"}]
            rel_dir = os.path.relpath(dirpath, ROOT)
            parts = rel_dir.split(os.sep)
            if "scripts" not in parts and not rel_dir.startswith(".githooks"):
                continue
            for name in filenames:
                if rel_dir.startswith(".githooks") or os.path.splitext(name)[1] in {".py", ".sh", ".mjs", ".ts"}:
                    yield os.path.join(dirpath, name)


def check_r29_output_badge():
    """repo-output-badge：脚本输出禁视觉符号与 [INFO] 徽章，判定行只用四类标准徽章。"""
    symbols = re.compile("[\\u2705\\u274c\\u26a0\\u2139\\u2714\\u2716\\u2717\\u2713\\u2718\\u2298\\u25b6\\U0001F527]")
    output_call = re.compile(
        r"(?:^|[\s;(])"
        r"(?:print|printf|echo|console\.(?:log|error|warn)|sys\.(?:stdout|stderr)\.write|"
        r"(?:lines|out|parts|rows|buf|buffer)\.push)\b"
    )
    badge_token = re.compile(r"\[([A-Z][A-Z_]{1,})\]")
    allowed = {"PASS", "WARN", "FAIL", "ERROR"}
    forbidden = {"INFO", "MISS", "OK", "SKIP", "ABORT", "NOTICE", "WARNING"}
    for full in _iter_output_scripts():
        rel_path = os.path.relpath(full, ROOT).replace(os.sep, "/")
        try:
            text = read_text(full)
        except (OSError, UnicodeDecodeError):
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.lstrip()
            if stripped.startswith(("#", "//", "/*", "*")):
                continue
            if output_call.search(line) is None:
                continue
            hit = symbols.search(line)
            if hit is not None:
                problems.append(
                    (
                        "repo-output-badge",
                        f"{rel_path}:{lineno} 输出含视觉符号「{hit.group()}」——"
                        "判定行只用 [PASS] / [WARN] / [FAIL] / [ERROR]",
                    )
                )
            for match in badge_token.finditer(line):
                token = match.group(1)
                if token in forbidden:
                    problems.append(
                        (
                            "repo-output-badge",
                            f"{rel_path}:{lineno} 输出用了 [{token}] 徽章——"
                            "说明行改语义前缀（跳过：… / 已截断：…），判定行只用 "
                            "[PASS] / [WARN] / [FAIL] / [ERROR]",
                        )
                    )
                elif token not in allowed:
                    warnings.append(
                        (
                            "repo-output-badge",
                            f"{rel_path}:{lineno} 输出含疑似自定义徽章 [{token}]——"
                            "判定行只用 [PASS] / [WARN] / [FAIL] / [ERROR]",
                        )
                    )


def main():
    """跑全部 repo 规则组检查并输出分组结果；ERROR 命中退出码 1，否则 0。"""
    global problems, warnings
    plugins = plugin_dirs()
    for message in CONFIG_WARNINGS:
        print(f"[WARN] 配置：{message}")
    if CONFIG_WARNINGS:
        print()
    check_r4_r9_r10_references(plugins)
    check_r5_hooks(plugins)
    check_r6_upstream(plugins)
    check_r7_source_attribution(plugins)
    check_r11_anti_pattern_refs(plugins)
    check_r12_skill_wiring(plugins)
    check_r15_process_dirs()
    check_r16_git_hooks()
    check_r17_hook_log_guardian_only(plugins)
    check_r28_host_launcher_sync(plugins)
    check_r29_output_badge()
    check_r18_component_reference_target(plugins)
    check_r30_link_direction(plugins)
    check_r31_reference_economy(plugins)
    check_r27_skill_reference_linked(plugins)

    problems, ignored_problems = _split_ignored(problems)
    warnings, ignored_warnings = _split_ignored(warnings)
    exempted = ignored_problems + ignored_warnings

    if IGNORE_WARNINGS:
        for warning in IGNORE_WARNINGS:
            print(f"[WARN] ignore 配置：{warning}")
        print()
    if exempted:
        print(f"已按 project.yaml exemptions.ignore 豁免 {len(exempted)} 条（{_counts_text(exempted)}）\n")
    if warnings:
        if CHANGED_ONLY:
            changed = _changed_files()
            scoped = [(rule, message) for rule, message in warnings if _warning_in_scope(message, changed)]
            if scoped:
                print(f"[WARN] 本次提交命中 {len(scoped)} 条提醒（仅提示、不阻塞）\n")
                print_grouped(scoped, "WARN")
            rest = len(warnings) - len(scoped)
            if rest:
                print(f"另有 {rest} 条存量提醒未命中本次提交（全量见 bash scripts/verify.sh）\n")
        elif VERBOSE:
            print(f"[WARN] WARN 档提醒 {len(warnings)} 条（仅提示、不阻塞；已附命中词与上下文）\n")
            print_grouped(warnings, "WARN")
        else:
            print(f"[WARN] WARN 档提醒 {len(warnings)} 条（仅提示、不阻塞；明细用 --verbose）")
            print_warning_counts(warnings)
    if problems:
        print_grouped(problems, "ERROR")

    counts_text = _counts_text

    if problems:
        tail = f"；已豁免 {len(exempted)} 条" if exempted else ""
        print(
            f"[FAIL] repo-lint 未通过：{len(problems)} 条 ERROR 拦截"
            f"（{counts_text(problems)}；另有 {len(warnings)} 条提醒{tail}）"
        )
        return 1
    summary = f"[PASS] repo-lint 全绿（{len(plugins)} 个插件；{len(warnings)} 条提醒"
    detail = counts_text(warnings) if warnings else ""
    if exempted:
        detail = (detail + "；" if detail else "") + f"已豁免 {len(exempted)} 条"
    print(summary + (f"：{detail}）" if detail else "）"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
