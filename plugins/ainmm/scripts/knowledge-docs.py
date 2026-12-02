#!/usr/bin/env python3
"""知识库文档工具：docs index / check / drift。

规则集按现行知识库设计瘦身：不再要求逐目录 README（debt / flows 的 README 索引规则已移除），
只保留确定性规则。目录定位统一在 `docs/README.md`。

用法：
  python3 knowledge-docs.py index [--check] [--docs-root docs] [--format text|json]
  python3 knowledge-docs.py check [--docs-root docs] [--format text|json]
      [--rule ID] [--level ERROR|WARN] [--exclude GLOB]
  python3 knowledge-docs.py drift [--base REF] [--docs-root docs]
      [--report-unmanaged] [--format text|json]
退出码：
  index：0 成功 / 已最新；1 索引漂移（--check）或读写失败
  check：0 无 ERROR；1 有 ERROR 或运行失败
  drift：0 成功（有过期发现不算错误）；1 非 git 仓 / git 失败
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover - 环境缺 PyYAML 时回退极简解析
    yaml = None  # type: ignore

# ---------------------------------------------------------------------------
# 常量
# ---------------------------------------------------------------------------

SCAN_SKIP_DIRS = {
    ".git",
    ".claude",
    ".qoder",
    "node_modules",
    "dist",
    "target",
    ".code-review-graph",
    "__pycache__",
    ".venv",
    "venv",
}

STANDARD_GROUPS = {
    "requirements",
    "spec",
    "backlog",
    "domain",
    "flows",
    "services",
    "decisions",
    "infrastructure",
    "references",
    "architecture",
    "ui",
    "data-model",
    "ops",
    "sop",
    "debt",
    "guide",
    "api",
    "examples",
    "changelog",
    "troubleshooting",
    "topics",
    "modules",
    "rules",
    "hooks",
}

GENERIC_GROUPS = {
    "domain",
    "services",
    "infrastructure",
    "architecture",
    "ui",
    "data-model",
    "ops",
    "guide",
    "api",
    "examples",
    "changelog",
    "troubleshooting",
    "topics",
}

DEFAULT_GROUP_ORDER = [
    "requirements",
    "backlog",
    "domain",
    "decisions",
    "references",
    "topics",
    "troubleshooting",
]

DEFAULT_GROUP_DESC = {
    "requirements": "需求体系（已确认要做的需求，epic-feature-story 三层）",
    "backlog": "创意池（未确认要做的候选）",
    "domain": "概念消歧",
    "decisions": "设计裁定 ADR（为什么这样设计；历史意图勿凭现状臆断）",
    "references": "参考资料",
    "topics": "按主题的开发知识（按主题涌现；空目录 = 知识缺口清单）",
    "troubleshooting": "排错",
}

INDEX_HEADING = re.compile(r"^##\s+索引\s*$")
INDEX_BEGIN_MARK = "<!-- index:auto:begin（生成器管理，手工改动会被覆盖） -->"
INDEX_END_MARK = "<!-- index:auto:end -->"

KEBAB = r"[a-z0-9]+(?:-[a-z0-9]+)*"
ADR_FILENAME = re.compile(rf"^adr-(\d{{8}})-({KEBAB})\.md$")
DEBT_FILENAME = re.compile(rf"^debt-(\d{{8}})-({KEBAB})-(\d{{3}})-({KEBAB})\.md$")
DEBT_TABLE_FILENAME = re.compile(rf"^({KEBAB})\.md$")
EPIC_DIR = re.compile(rf"^epic-{KEBAB}$")
FEATURE_DIR = re.compile(rf"^feature-{KEBAB}$")
SPEC_BASELINE_NAME = "_baseline.md"
STORY_FILENAME = re.compile(r"^story-.+\.md$")
STORY_ID_IN_NAME = re.compile(r"^story-.+-\d{3}\.md$")
STORY_ID = re.compile(r"^[a-z][a-z0-9]*-\d{3}$")
STORY_DECISION_ID = re.compile(r"^([a-z][a-z0-9]*-[0-9]{3})-D(\d+)$")
DOMAIN_DECISION_ID = re.compile(r"^([a-z][a-z0-9]*)-D(\d+)$")
BARE_DECISION_ID = re.compile(r"^D-(\d+)$")
DECISION_MENTION = re.compile(r"\b(?:[a-z][a-z0-9]*-[0-9]{3}|[a-z][a-z0-9]*)-D\d+\b")
BARE_DECISION_MENTION = re.compile(r"\bD-\d+\b")
STORY_SOURCE_PATH = re.compile(r"(?:^|/)requirements/.*/story-[^/]+\.md$")
VERSION_TOKEN = re.compile(r"(?:^|[-_.])v\d+(?:\.\d+)*(?:[-_.]|$)", re.IGNORECASE)
DATE_TOKEN = re.compile(r"(?:^|[-_.])(?:(?:19|20)\d{6}|\d{4}-\d{2}-\d{2})(?:[-_.]|$)")
MILESTONE_WORD = re.compile(
    r"(?:^|[-_.])(?:mvp|final|draft|wip|latest|new|old|tmp|temp|copy|backup|bak)(?:[-_.]|$)",
    re.IGNORECASE,
)
NAME_RE = re.compile(r"^[a-z0-9_][a-z0-9_-]*$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
SHA_RE = re.compile(r"^[0-9a-f]{7,40}$", re.IGNORECASE)
ID_PREFIX_RE = re.compile(r"^[a-z][a-z0-9]{1,4}$")
DOMAIN_RE = re.compile(r"^[a-z][a-z0-9]*$")
SESSION_ID_RE = re.compile(
    r"^(?:session_[0-9a-f]{32}|session_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
    r"|sess_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
    r"|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$",
    re.IGNORECASE,
)
BQ_FIELD = re.compile(r"(?:来源|日期|状态|整理|裁定)\s*[:：]")
HEADER_FIELD_PATTERN = re.compile(
    r"(?:^|[-+·；;|]\s*)(校准状态|状态|版本|日期|作者|决策人|负责人|owner|last_verified)\s*[:：]\s*([^·；;|]+)"
)
TOMBSTONE_B_MARKERS = re.compile(r"已退役|原插件已删除|原插件已退役|入口退役")
TOMBSTONE_ORIG_NAME = re.compile(r"（原(?:名)? [^）]{1,60}）|\(原(?:名)? [^)]{1,60}\)")
TOMBSTONE_W_MARKERS = re.compile(r"已废弃|已弃用|不再使用|已迁移|已并入|deprecated", re.IGNORECASE)
TOMBSTONE_DECISIONS_LINK = re.compile(r"\]\(decisions/")
DEFAULT_TOMBSTONE_HEADINGS = [
    "状态与后续",
    "状态",
    "演进史",
    "变更记录",
    "变更史",
    "来源",
    "来源与致谢",
    "整合来源",
    "整合",
]

PROSE_BLOCK_MAX = 300
PROSE_HEADING_MAX = 50
PROSE_SECTION_BLOCKS = 20
PROSE_SECTION_LINES = 150
PROSE_LIST_DEPTH = 3
LIST_ITEM_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
CIRCLED_RE = re.compile(r"[①②③④⑤⑥⑦⑧⑨⑩]")
PSEUDO_HEADING_RE = re.compile(r"^\*\*[^*]{1,40}\*\*[：:]")
CONSTRAINT_TABLE = re.compile(r"字段约束|约束（单维度）|约束值")
STORY_INPUT_HINT = re.compile(r"(?:表单|输入框|填写|必填|提交表单|保存配置|导入|上传)")

HEADER_KEYS = ("name", "description", "metadata")

# 规则目录（severity / label / hint；顺序即输出顺序）。
DOCS_RULES: list[dict[str, str]] = [
    {"id": "docs-dir-standard", "severity": "ERROR", "label": "顶层目录", "hint": "归入标准知识组，不新增顶层目录"},
    {
        "id": "docs-requirements-layout",
        "severity": "ERROR",
        "label": "requirements 布局",
        "hint": "epic-<kebab>/feature-<kebab>/story-<标识>.md 三层",
    },
    {
        "id": "docs-filename-adr",
        "severity": "ERROR",
        "label": "ADR 文件名",
        "hint": "adr-YYYYMMDD-<slug>.md（日期制、不编号）",
    },
    {
        "id": "docs-filename-debt",
        "severity": "ERROR",
        "label": "debt 文件名",
        "hint": "debt-YYYYMMDD-<域>-<3位序号>-<slug>.md",
    },
    {
        "id": "docs-filename-version-date",
        "severity": "ERROR",
        "label": "文件名版本/日期",
        "hint": "版本与日期写文头，历史归 git（ADR/debt 日期前缀例外）",
    },
    {
        "id": "docs-filename-milestone-word",
        "severity": "WARN",
        "label": "文件名里程碑词",
        "hint": "文件名表达内容语义（域/主题/链路/story 标识）",
    },
    {
        "id": "docs-header",
        "severity": "ERROR",
        "label": "H1 与 epic 状态",
        "hint": "每篇须有 H1；epic 须标 metadata.status",
    },
    {
        "id": "docs-freshness-metadata",
        "severity": "WARN",
        "label": "简介与状态",
        "hint": "补 frontmatter description/status；旧式文头迁 YAML",
    },
    {"id": "docs-metadata-valid", "severity": "ERROR", "label": "文头字段值", "hint": "按提示修正字段值"},
    {"id": "docs-story-id", "severity": "ERROR", "label": "story ID", "hint": "id 为 <域>-<NNN>，AC/R 标签带该前缀"},
    {"id": "docs-adr-header", "severity": "ERROR", "label": "ADR H1", "hint": "H1 写成「# ADR：<决策标题>」"},
    {
        "id": "docs-sop",
        "severity": "ERROR",
        "label": "SOP 字段",
        "hint": "frontmatter 写 owner + last_verified（真实日期）",
    },
    {
        "id": "docs-modules",
        "severity": "ERROR",
        "label": "模块卡片",
        "hint": "frontmatter 写 module/scope；modules/_index.yaml 必须可解析",
    },
    {"id": "docs-links", "severity": "ERROR", "label": "站内链接", "hint": "相对路径且目标存在"},
    {"id": "docs-file-link", "severity": "ERROR", "label": "文件引用", "hint": "用 [`路径`](相对路径) 替代行内代码"},
    {
        "id": "docs-story-status-field",
        "severity": "ERROR",
        "label": "story 状态",
        "hint": "story 写 status；epic.status 等于 story 汇总",
    },
    {
        "id": "docs-story-constraint-table",
        "severity": "WARN",
        "label": "字段约束表",
        "hint": "补必填/长度/唯一/默认值表，或说明为何不适用",
    },
    {
        "id": "docs-spec-metadata",
        "severity": "ERROR",
        "label": "spec 文头",
        "hint": "type/layer/status/sources 齐全，feature 层含 ≥2 共享 story",
    },
    {
        "id": "docs-spec-decision-id",
        "severity": "ERROR",
        "label": "决策 ID",
        "hint": "全 ID、定义唯一、前缀与 sources/domain 一致，禁裸 D-<n>",
    },
    {
        "id": "docs-spec-mirror-layout",
        "severity": "ERROR",
        "label": "spec 镜像目录",
        "hint": "镜像 requirements 的 epic/feature 目录，禁平铺",
    },
    {
        "id": "docs-tombstone",
        "severity": "ERROR",
        "label": "墓碑句",
        "hint": "删句或改写为现状；历史只进 git/ADR/状态段",
    },
    {
        "id": "docs-deprecated-word",
        "severity": "WARN",
        "label": "弃用词",
        "hint": "自查：本仓演进史（删句）/ 外部世界弃用知识（保留）",
    },
    {
        "id": "docs-header-schema",
        "severity": "ERROR",
        "label": "文头三键",
        "hint": "name / description / metadata；metadata.type 与目录一致",
    },
    {
        "id": "docs-header-status",
        "severity": "ERROR",
        "label": "metadata.status",
        "hint": "按 type 条件必填，命中固定英文枚举",
    },
    {
        "id": "docs-header-version",
        "severity": "ERROR",
        "label": "version",
        "hint": "仅 epic / spec-baseline，且为 X.Y.Z",
    },
    {
        "id": "docs-header-session",
        "severity": "ERROR",
        "label": "originSessionId",
        "hint": "必填且为 Claude / ZCode 会话 ID 形态",
    },
    {
        "id": "docs-prose-structure",
        "severity": "ERROR",
        "label": "正文结构",
        "hint": "先拆小节，再拆子列表，最后拆段落；标题短句化",
    },
    {
        "id": "docs-prose-layout",
        "severity": "WARN",
        "label": "正文排版",
        "hint": "小节拆直属块、列举改列表、伪标题改 ###、超深列表改子节",
    },
]
RULE_BY_ID = {rule["id"]: rule for rule in DOCS_RULES}

# 文档类型 schema：statuses=None 表示禁止写 status。
ADR_STATUSES = ["proposed", "accepted", "rejected", "superseded", "withdrawn"]
REQUIREMENT_STATUSES = ["planned", "in_progress", "implemented"]
STORY_STATUSES = ["planned", "in_progress", "blocked", "implemented"]
SPEC_STATUSES = ["draft", "in_progress", "implemented"]
KNOWLEDGE_STATUSES = ["draft", "active", "deprecated"]
UI_STATUSES = ["draft", "planned", "in_progress", "implemented", "deprecated"]
FLOW_STATUSES = ["draft", "calibrated"]
OPS_STATUSES = ["active", "deprecated"]
BACKLOG_STATUSES = ["active", "archived"]
KNOWLEDGE_OPTIONAL = ["status", "originSessionId", "source_files", "anchor_commit", "confirmed", "scope"]

DOC_SCHEMAS: dict[str, dict[str, Any]] = {
    "adr": {
        "statuses": ADR_STATUSES,
        "required": [],
        "optional": ["status", "originSessionId", "supersedes", "superseded_by"],
    },
    "epic": {
        "statuses": REQUIREMENT_STATUSES,
        "required": [],
        "optional": ["status", "originSessionId", "version", "owner"],
    },
    "feature": {"statuses": None, "required": [], "optional": ["id_prefix", "originSessionId"]},
    "story": {"statuses": STORY_STATUSES, "required": [], "optional": ["id", "status", "originSessionId"]},
    "spec-baseline": {
        "statuses": SPEC_STATUSES,
        "required": [],
        "optional": ["layer", "status", "sources", "originSessionId", "domain", "version"],
    },
    "spec-story": {
        "statuses": SPEC_STATUSES,
        "required": [],
        "optional": ["layer", "status", "sources", "originSessionId", "domain"],
    },
    "domain": {"statuses": KNOWLEDGE_STATUSES, "required": [], "optional": KNOWLEDGE_OPTIONAL},
    "architecture": {"statuses": KNOWLEDGE_STATUSES, "required": [], "optional": KNOWLEDGE_OPTIONAL},
    "service": {"statuses": KNOWLEDGE_STATUSES, "required": [], "optional": KNOWLEDGE_OPTIONAL},
    "infrastructure": {"statuses": KNOWLEDGE_STATUSES, "required": [], "optional": KNOWLEDGE_OPTIONAL},
    "data-model": {"statuses": KNOWLEDGE_STATUSES, "required": [], "optional": KNOWLEDGE_OPTIONAL},
    "ui": {"statuses": UI_STATUSES, "required": [], "optional": KNOWLEDGE_OPTIONAL},
    "flow": {
        "statuses": FLOW_STATUSES,
        "required": [],
        "optional": ["status", "originSessionId", "calibrated_at", "source_files", "anchor_commit", "confirmed"],
    },
    "ops": {
        "statuses": OPS_STATUSES,
        "required": [],
        "optional": ["status", "originSessionId", "owner", "last_verified", "source_files", "confirmed"],
    },
    "sop": {
        "statuses": OPS_STATUSES,
        "required": [],
        "optional": ["status", "originSessionId", "owner", "last_verified", "source_files", "confirmed"],
    },
    "debt": {
        "statuses": None,
        "required": [],
        "optional": ["scope", "baseline_commit", "originSessionId", "confirmed", "owner"],
    },
    "backlog": {
        "statuses": BACKLOG_STATUSES,
        "required": [],
        "optional": ["status", "origin", "originSessionId", "owner"],
    },
    "reference": {"statuses": None, "required": [], "optional": ["originSessionId", "confirmed"]},
    "topic": {"statuses": KNOWLEDGE_STATUSES, "required": [], "optional": KNOWLEDGE_OPTIONAL},
    "module": {
        "statuses": KNOWLEDGE_STATUSES,
        "required": [],
        "optional": ["module", "scope", "status", "originSessionId", "source_files", "anchor_commit", "confirmed"],
    },
}

BY_DIR_KIND = {
    "decisions": "adr",
    "domain": "domain",
    "architecture": "architecture",
    "services": "service",
    "infrastructure": "infrastructure",
    "data-model": "data-model",
    "database": "data-model",
    "ui": "ui",
    "flows": "flow",
    "ops": "ops",
    "sop": "sop",
    "debt": "debt",
    "backlog": "backlog",
    "references": "reference",
    "topics": "topic",
    "troubleshooting": "topic",
    "modules": "module",
    "guide": "topic",
    "api": "topic",
    "examples": "topic",
    "changelog": "topic",
}


# ---------------------------------------------------------------------------
# 路径 / glob / 配置
# ---------------------------------------------------------------------------


def norm_path(path: str) -> str:
    """统一为正斜杠路径。"""
    return path.replace("\\", "/")


def normalize_rel(path: str) -> str:
    """Docs 根口径相对路径归一（去 ./ 与前导 /、去尾部 /；空串回退 docs）。"""
    stripped = norm_path(path).strip()
    stripped = re.sub(r"^\./+", "", stripped)
    stripped = re.sub(r"^/+", "", stripped)
    stripped = re.sub(r"/+$", "", stripped)
    return stripped or "docs"


def glob_match_globstar(path: str, pattern: str) -> bool:
    """Globstar 语义：`**` 跨任意目录、`*` 不跨 `/`、`?` 单字符。"""
    out = ""
    i = 0
    special = ".+*?^${}()|[]\\"
    while i < len(pattern):
        char = pattern[i]
        if char == "*":
            if i + 1 < len(pattern) and pattern[i + 1] == "*":
                if i + 2 < len(pattern) and pattern[i + 2] == "/":
                    out += "(?:.*/)?"
                    i += 3
                else:
                    out += ".*"
                    i += 2
            else:
                out += "[^/]*"
                i += 1
            continue
        if char == "?":
            out += "[^/]"
            i += 1
            continue
        out += "\\" + char if char in special else char
        i += 1
    return re.fullmatch(out, path) is not None


def glob_match_cross(text: str, pattern: str) -> bool:
    """Fnmatch 语义：`*` 可跨 `/`、`?` 单字符。"""
    out = re.escape(pattern).replace(r"\*", ".*").replace(r"\?", ".")
    return re.fullmatch(out, text) is not None


def is_excluded(rel: str, patterns: Iterable[str], docs_root: str) -> bool:
    """Rel 是否命中任一排除 glob（项目根相对与 docs-root 相对两种写法）。"""
    alt = rel[len(docs_root) + 1 :] if rel.startswith(docs_root + "/") else rel
    for pattern in patterns:
        for candidate in (rel, alt, rel + "/", alt + "/"):
            if glob_match_cross(candidate, pattern):
                return True
    return False


def find_project_root(start: Path) -> Path:
    """从 start 向上找 project.yaml；找不到返回 start。"""
    current = start.resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "project.yaml").is_file():
            return candidate
    return current


def _read_yaml(path: Path) -> dict[str, Any]:
    """读 YAML 文件为 dict；缺失/解析失败返回空 dict。"""
    if not path.is_file():
        return {}
    try:
        text = path.read_text(encoding="utf-8")
        if yaml is None:
            return {}
        data = yaml.safe_load(text)
        return data if isinstance(data, dict) else {}
    except Exception:  # noqa: BLE001 —— 配置坏了按缺失处理，不阻塞
        return {}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """深合并 override 到 base（数组整体替换）。"""
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_project_config(root: Path) -> dict[str, Any]:
    """读 project.yaml + project.local.yaml（深合并），并兼容旧 ainmm 分节。"""
    base = _read_yaml(root / "project.yaml")
    local = _read_yaml(root / "project.local.yaml")
    config = _deep_merge(base, local)
    nexus = config.get("nexusops")
    return nexus if isinstance(nexus, dict) else {}


def knowledge_section(root: Path) -> dict[str, Any]:
    """取 nexusops.knowledge 分节（旧 ainmm 兼容）。"""
    nexus = load_project_config(root)
    section = nexus.get("knowledge")
    if isinstance(section, dict):
        return section
    legacy = nexus.get("ainmm")
    return legacy if isinstance(legacy, dict) else {}


# ---------------------------------------------------------------------------
# 文档解析
# ---------------------------------------------------------------------------


def parse_frontmatter(text: str) -> dict[str, Any] | None:
    """解析 YAML frontmatter；无 frontmatter 返回 None。"""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    end = -1
    for index in range(1, len(lines)):
        if lines[index].strip() in ("---", "..."):
            end = index
            break
    if end == -1:
        return None
    block = "\n".join(lines[1:end])
    if yaml is not None:
        try:
            data = yaml.safe_load(block)
            if isinstance(data, dict):
                return data
            return {}
        except Exception:  # noqa: BLE001 —— 回退逐行解析
            pass
    return _fallback_frontmatter(block)


def _fallback_frontmatter(block: str) -> dict[str, Any]:
    """极简逐行 frontmatter 解析（YAML 失败兜底）。"""
    meta: dict[str, Any] = {}
    list_key: str | None = None
    for line in block.split("\n"):
        trimmed = line.strip()
        if trimmed == "":
            continue
        if trimmed.startswith("- ") and list_key is not None:
            current = meta.get(list_key)
            if isinstance(current, list):
                current.append(trimmed[2:].strip().strip("'\""))
            continue
        if ":" not in line:
            list_key = None
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            meta[key] = [item.strip().strip("'\"") for item in value[1:-1].split(",") if item.strip()]
            list_key = None
        elif value == "":
            meta[key] = []
            list_key = key
        else:
            meta[key] = value.strip("'\"")
            list_key = None
    return meta


def first_h1(text: str) -> str | None:
    """取首个 `# ` 一级标题（跳过 frontmatter）。"""
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                start = index + 1
                break
    for line in lines[start:]:
        trimmed = line.strip()
        if trimmed.startswith("# ") and not trimmed.startswith("## "):
            return trimmed[2:].strip()
    return None


def has_blockquote_meta(text: str) -> bool:
    """Frontmatter 之外的文头 blockquote 行含来源/日期/状态等字段。"""
    for line in text.split("\n"):
        trimmed = line.strip()
        if trimmed == "" or trimmed.startswith("#"):
            continue
        if trimmed.startswith(">"):
            if BQ_FIELD.search(trimmed):
                return True
            continue
        break
    return False


def read_header_fields(text: str) -> dict[str, dict[str, Any]]:
    """读文头区旧式字段行（首个 `##` 前、最多 40 行）。"""
    fields: dict[str, dict[str, Any]] = {}
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                start = index + 1
                break
    limit = min(len(lines), start + 40)
    for index in range(start, limit):
        raw = lines[index]
        if raw.strip().startswith("## "):
            break
        cleaned = re.sub(r"[*`>]", " ", raw).strip()
        for match in HEADER_FIELD_PATTERN.finditer(cleaned):
            key = match.group(1)
            value = match.group(2).strip().rstrip("，,。;；")
            if value and key not in fields:
                fields[key] = {"value": value, "line": index + 1}
    return fields


def _as_str(value: Any) -> str | None:
    """把 YAML 标量归一为去空白字符串（PyYAML 会把日期解析成 date/datetime）。"""
    import datetime

    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def read_meta(fm: dict[str, Any] | None) -> dict[str, Any] | None:
    """读 metadata 对象。"""
    raw = (fm or {}).get("metadata")
    return raw if isinstance(raw, dict) else None


def read_meta_string(fm: dict[str, Any] | None, key: str) -> str | None:
    """读 metadata 字符串字段。"""
    meta = read_meta(fm)
    return _as_str((meta or {}).get(key))


def read_meta_list(fm: dict[str, Any] | None, key: str) -> list[str]:
    """读 metadata 字符串列表（兼容单字符串）。"""
    raw = (read_meta(fm) or {}).get(key)
    if isinstance(raw, list):
        return [item for item in (_as_str(entry) for entry in raw) if item]
    if isinstance(raw, str) and raw.strip():
        return [raw.strip()]
    return []


def read_string(fm: dict[str, Any] | None, key: str) -> str | None:
    """读 frontmatter 顶层字符串字段。"""
    return _as_str((fm or {}).get(key))


def is_valid_date(value: str) -> bool:
    """YYYY-MM-DD 是否为真实日期。"""
    match = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", value)
    if not match:
        return False
    year, month, day = (int(part) for part in match.groups())
    import datetime

    try:
        datetime.date(year, month, day)
        return True
    except ValueError:
        return False


def is_valid_compact_date(value: str) -> bool:
    """YYYYMMDD 是否为真实日期。"""
    if not re.fullmatch(r"\d{8}", value):
        return False
    return is_valid_date(f"{value[:4]}-{value[4:6]}-{value[6:]}")


def classify_kind(rel_docs: str) -> str | None:
    """按 docs 根相对路径判定文档类型。"""
    parts = [part for part in rel_docs.split("/") if part]
    name = parts[-1] if parts else ""
    if name == "README.md":
        return None
    group = parts[0] if parts else ""
    if group == "references" and len(parts) > 2:
        return None
    if group == "requirements":
        if name == "_index.md":
            return "epic"
        if name == "_feature.md":
            return "feature"
        if name.startswith("story-"):
            return "story"
        return None
    if group == "spec":
        if name == "_baseline.md":
            return "spec-baseline"
        if name.startswith("story-"):
            return "spec-story"
        return None
    return BY_DIR_KIND.get(group)


# ---------------------------------------------------------------------------
# 正文扫描（prose）
# ---------------------------------------------------------------------------


@dataclass
class ProseBlock:
    """正文块。"""

    line: int
    kind: str
    chars: int
    text: str


@dataclass
class ProseHeading:
    """标题。"""

    line: int
    level: int
    title: str


@dataclass
class ProseScan:
    """正文扫描结果。"""

    blocks: list[ProseBlock] = field(default_factory=list)
    headings: list[ProseHeading] = field(default_factory=list)
    nested: list[int] = field(default_factory=list)
    max_list_depth: int = 0


def _has_nested_paren(raw: str) -> bool:
    """行内嵌套全角括号（行内代码内不计，深度 ≥2）。"""
    clean = INLINE_CODE_RE.sub("", raw)
    depth = 0
    for char in clean:
        if char == "（":
            depth += 1
            if depth >= 2:
                return True
        elif char == "）":
            depth = max(0, depth - 1)
    return False


def _count_chars(text: str) -> int:
    """正文字数（忽略空白）。"""
    return len(re.sub(r"\s+", "", text))


def scan_prose(text: str) -> ProseScan:
    """解析 markdown 正文，产出块 / 标题 / 嵌套括号 / 列表深度。"""
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() in ("---", "..."):
                start = index + 1
                break
    scan = ProseScan()
    block: dict[str, Any] | None = None
    in_fence = False
    fence_mark = ""
    in_comment = False

    def close() -> None:
        nonlocal block
        if block is None:
            return
        body = " ".join(block["parts"])
        scan.blocks.append(ProseBlock(block["line"], block["kind"], _count_chars(body), body))
        block = None

    for index in range(start, len(lines)):
        raw = lines[index]
        line_number = index + 1
        stripped = raw.strip()
        if in_comment:
            if "-->" in stripped:
                in_comment = False
            continue
        if stripped.startswith("<!--"):
            close()
            if "-->" not in stripped:
                in_comment = True
            continue
        if stripped.startswith("```") or stripped.startswith("~~~"):
            mark = stripped[:3]
            if in_fence and mark == fence_mark:
                in_fence = False
            elif not in_fence:
                in_fence = True
                fence_mark = mark
            close()
            continue
        if in_fence:
            continue
        if stripped == "":
            close()
            continue
        if stripped.startswith("#"):
            close()
            level = len(stripped) - len(stripped.lstrip("#"))
            if 1 <= level <= 6 and stripped[level : level + 1] in (" ", "\t"):
                scan.headings.append(ProseHeading(line_number, level, stripped[level:].strip()))
            continue
        if stripped.startswith("|"):
            close()
            continue
        if _has_nested_paren(raw) and line_number not in scan.nested:
            scan.nested.append(line_number)
        if stripped.startswith(">"):
            if block is None or block["kind"] != "quote":
                close()
                block = {"line": line_number, "kind": "quote", "parts": []}
            block["parts"].append(re.sub(r"^>+", "", stripped).strip())
            continue
        item = LIST_ITEM_RE.match(raw)
        if item:
            close()
            block = {"line": line_number, "kind": "item", "parts": [stripped]}
            indent = len(item.group(1).replace("\t", "  "))
            scan.max_list_depth = max(scan.max_list_depth, indent // 2 + 1)
            continue
        if block is None:
            block = {"line": line_number, "kind": "para", "parts": []}
        block["parts"].append(stripped)
    close()
    return scan


def check_prose(rel: str, text: str, add: Callable[[str, str, int, str], None]) -> None:
    """正文结构与排版检查。"""
    scan = scan_prose(text)
    for item in scan.blocks:
        if item.chars > PROSE_BLOCK_MAX:
            add(
                "docs-prose-structure",
                rel,
                item.line,
                f"正文块 {item.chars} 字 > {PROSE_BLOCK_MAX}（先拆小节，再拆子列表，最后拆段落）",
            )
    for line in scan.nested:
        add("docs-prose-structure", rel, line, "嵌套全角括号（≥2 层）——条件分叉改缩进子项")
    previous: int | None = None
    for heading in scan.headings:
        if previous is not None and heading.level > previous + 1:
            add("docs-prose-structure", rel, heading.line, f"标题跳级 H{previous}→H{heading.level}")
        if len(heading.title) > PROSE_HEADING_MAX or heading.title.endswith(("。", "！", "？")):
            add(
                "docs-prose-structure",
                rel,
                heading.line,
                f"标题承载正文（{len(heading.title)} 字）——标题短句化，内容下移正文",
            )
        previous = heading.level
    if scan.max_list_depth > PROSE_LIST_DEPTH:
        add("docs-prose-layout", rel, 1, f"列表嵌套 {scan.max_list_depth} 级 > {PROSE_LIST_DEPTH}——改用子节")
    for item in scan.blocks:
        if item.kind == "item" or item.chars < 150:
            continue
        if item.text.count("；") >= 3 or len(CIRCLED_RE.findall(item.text)) >= 2:
            add("docs-prose-layout", rel, item.line, "段落内联枚举——改无序 / 有序列表")
    total_lines = len(text.split("\n"))
    owners: list[int] = []
    cursor = -1
    for item in scan.blocks:
        while cursor + 1 < len(scan.headings) and scan.headings[cursor + 1].line < item.line:
            cursor += 1
        owners.append(cursor)
    for index, heading in enumerate(scan.headings):
        if heading.level not in (2, 3):
            continue
        later = scan.headings[index + 1 :]
        end_line = next((item.line for item in later if item.level <= heading.level), total_lines + 1)
        has_children = any(item.level > heading.level and item.line < end_line for item in later)
        direct = sum(1 for owner in owners if owner == index)
        if direct > PROSE_SECTION_BLOCKS or (not has_children and end_line - heading.line > PROSE_SECTION_LINES):
            add(
                "docs-prose-layout",
                rel,
                heading.line,
                f"小节 {direct} 直属块/{end_line - heading.line} 行——拆子节或拆文件",
            )
    streak: list[int] = []
    for item in scan.blocks:
        if item.kind == "para" and PSEUDO_HEADING_RE.match(item.text):
            streak.append(item.line)
        else:
            streak.clear()
        if len(streak) == 3:
            add("docs-prose-layout", rel, streak[0], "连续伪标题段落——改用 ### 小节标题")


# ---------------------------------------------------------------------------
# 扫描 / 链接
# ---------------------------------------------------------------------------


def scan_markdown(root: Path) -> list[Path]:
    """递归收集 md 文件（跳过隐藏与构建目录），排序返回。"""
    found: list[Path] = []
    if not root.is_dir():
        return found
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SCAN_SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            if name.endswith(".md"):
                found.append(Path(current) / name)
    return sorted(found)


def content_lines(text: str) -> list[tuple[int, str]]:
    """非代码围栏行（行号 + 原文）。"""
    result: list[tuple[int, str]] = []
    fenced = False
    fence = ""
    for index, raw in enumerate(text.split("\n")):
        trimmed = raw.strip()
        match = re.match(r"^(```+|~~~+)", trimmed)
        if match:
            marker = match.group(1)
            if not fenced:
                fenced = True
                fence = marker[:3]
            elif marker.startswith(fence):
                fenced = False
                fence = ""
            continue
        if fenced:
            continue
        result.append((index + 1, raw))
    return result


def link_lines(text: str) -> list[tuple[int, str]]:
    """非代码围栏行 + 去行内代码。"""
    return [(line, INLINE_CODE_RE.sub(" ", raw)) for line, raw in content_lines(text)]


def extract_link_targets(line: str) -> list[str]:
    """提取一行里的 markdown 链接目标（行内 + 引用定义）。"""
    targets: list[str] = []
    for match in re.finditer(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", line):
        targets.append(match.group(1))
    definition = re.match(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s+\"[^\"]*\")?\s*$", line)
    if definition:
        targets.append(definition.group(1))
    return targets


def resolve_link_target(file: Path, raw: str) -> str | None:
    """解析站内链接；合法返回 None，否则返回问题描述。"""
    target = raw.strip()
    if target == "" or target.startswith("#") or target.startswith("//"):
        return None
    if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) and not re.match(r"^[a-z]:[\\/]", target, re.IGNORECASE):
        return None
    if target.startswith("www."):
        return None
    if target.startswith("/") or target.startswith("~") or re.match(r"^[a-z]:[\\/]", target, re.IGNORECASE):
        return f"绝对路径：{target}（须相对路径）"
    target = target.split("#")[0].split("?")[0]
    if target == "":
        return None
    try:
        from urllib.parse import unquote

        target = unquote(target)
    except Exception:  # noqa: BLE001
        pass
    resolved = (file.parent / target).resolve()
    if not resolved.exists():
        return f"目标不存在：{raw}"
    return None


def is_path_like_inline_code(raw: str) -> bool:
    """行内代码是否呈仓内相对路径形态。"""
    value = raw.strip()
    if value == "" or re.search(r"\s", value):
        return False
    if re.search(r"[<>*?{}|$`]", value):
        return False
    if value.startswith(("/", "~", "//")) or re.match(r"^[a-z]:[\\/]", value, re.IGNORECASE):
        return False
    if re.match(r"^[a-z][a-z0-9+.-]*:", value, re.IGNORECASE):
        return False
    if value.startswith("www."):
        return False
    if "/" not in value:
        return False
    segments = [seg for seg in value.split("/") if seg not in ("", ".")]
    return len(segments) >= 2


def resolve_existing_file(raw: str, bases: list[Path]) -> Path | None:
    """把行内代码路径解析到仓内已存在文件（依次按文档目录 / docs 根 / 项目根）。"""
    target = raw.strip().split("#")[0].split("?")[0]
    target = re.sub(r":\d+(?:-\d+)?$", "", target)
    if target == "":
        return None
    try:
        from urllib.parse import unquote

        target = unquote(target)
    except Exception:  # noqa: BLE001
        pass
    for base in bases:
        resolved = (base / target).resolve()
        if resolved.is_file():
            return resolved
    return None


def git_ignored(repo: Path, files: list[Path]) -> set[str]:
    """Git check-ignore 命中的文件（绝对路径字符串集合）；失败 fail-open。"""
    if not files:
        return set()
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), "check-ignore", "--stdin", "-z"],
            input="\0".join(str(path) for path in files),
            capture_output=True,
            text=True,
            timeout=10,
        )
    except Exception:  # noqa: BLE001
        return set()
    if proc.returncode == 0:
        return {item for item in proc.stdout.split("\0") if item}
    return set()


# ---------------------------------------------------------------------------
# 文档上下文
# ---------------------------------------------------------------------------


@dataclass
class Doc:
    """文档上下文。"""

    full: Path
    rel: str
    rel_docs: str
    parts: list[str]
    group: str
    name: str
    text: str
    h1: str | None
    fm: dict[str, Any] | None
    fields: dict[str, dict[str, Any]]


def to_doc(full: Path, rel: str, docs_root: str, text: str) -> Doc:
    """构造文档上下文。"""
    rel_docs = rel[len(docs_root) + 1 :] if rel.startswith(docs_root + "/") else rel
    parts = [part for part in rel_docs.split("/") if part]
    return Doc(
        full=full,
        rel=rel,
        rel_docs=rel_docs,
        parts=parts,
        group=parts[0] if len(parts) > 1 else "",
        name=full.name,
        text=text,
        h1=first_h1(text),
        fm=parse_frontmatter(text),
        fields=read_header_fields(text),
    )


# ---------------------------------------------------------------------------
# 规则实现
# ---------------------------------------------------------------------------


def check_top_level(root: Path, docs_root: str, excludes: list[str], add: Callable[[str, str, int, str], None]) -> None:
    """Docs 顶层目录/文件白名单。"""
    if not root.is_dir():
        return
    for entry in sorted(root.iterdir()):
        if entry.name.startswith("."):
            continue
        rel = f"{docs_root}/{entry.name}"
        if is_excluded(rel + "/", excludes, docs_root) or is_excluded(rel, excludes, docs_root):
            continue
        if not entry.is_dir():
            if entry.name != "README.md" and entry.name.endswith(".md"):
                add("docs-dir-standard", f"{docs_root}/{entry.name}", 1, f"docs 根只允许 README.md：{entry.name}")
            continue
        if entry.name not in STANDARD_GROUPS:
            add("docs-dir-standard", f"{docs_root}/{entry.name}", 1, f"自造顶层目录：{entry.name}/")


def check_requirements_layout(root: Path, docs_root: str, add: Callable[[str, str, int, str], None]) -> None:
    """Requirements 三层结构与 story 文件名。"""
    req_root = root / "requirements"
    if not req_root.is_dir():
        return
    for entry in sorted(req_root.iterdir()):
        rel = f"{docs_root}/requirements/{entry.name}"
        if not entry.is_dir():
            if entry.name != "README.md":
                add("docs-requirements-layout", rel, 1, f"requirements 根只允许 README.md 与 epic-*/：{entry.name}")
            continue
        if not EPIC_DIR.match(entry.name):
            add("docs-requirements-layout", rel, 1, f"epic 目录命名非法：{entry.name}（应为 epic-<kebab>）")
            continue
        if not (entry / "_index.md").exists():
            add("docs-requirements-layout", rel, 1, f"epic 缺 _index.md：{entry.name}/_index.md")
        for child in sorted(entry.iterdir()):
            child_rel = f"{rel}/{child.name}"
            if child.name == "_index.md" and not child.is_dir():
                continue
            if not child.is_dir():
                add("docs-requirements-layout", child_rel, 1, f"epic 下只允许 _index.md 与 feature-*/：{child.name}")
                continue
            if not FEATURE_DIR.match(child.name):
                add(
                    "docs-requirements-layout",
                    child_rel,
                    1,
                    f"feature 目录命名非法：{child.name}（应为 feature-<kebab>，不带序号）",
                )
                continue
            for story in sorted(child.iterdir()):
                story_rel = f"{child_rel}/{story.name}"
                if story.is_dir():
                    add("docs-requirements-layout", story_rel, 1, f"story 不能建子目录：{story.name}")
                    continue
                if not STORY_FILENAME.match(story.name):
                    add("docs-requirements-layout", story_rel, 1, f"feature 下只允许 story-<标识>.md：{story.name}")
                    continue
                if STORY_ID_IN_NAME.match(story.name):
                    add(
                        "docs-requirements-layout",
                        story_rel,
                        1,
                        f"story 文件名不承载 ID：{story.name}（稳定 ID 写 frontmatter id）",
                    )


def check_debt_layout(root: Path, docs_root: str, add: Callable[[str, str, int, str], None]) -> None:
    """Debt 详情文件命名（不再要求 debt/README.md 台账）。"""
    debt_root = root / "debt"
    if not debt_root.is_dir():
        return
    for entry in sorted(debt_root.iterdir()):
        rel = f"{docs_root}/debt/{entry.name}"
        if entry.is_dir() or not entry.name.endswith(".md") or entry.name == "README.md":
            continue
        if entry.name.startswith("debt-"):
            match = DEBT_FILENAME.match(entry.name)
            if match is None:
                add("docs-filename-debt", rel, 1, f"debt 详情文件名不合规：{entry.name}")
                continue
            if not is_valid_compact_date(match.group(1)):
                add("docs-filename-debt", rel, 1, f"debt 日期非法：{match.group(1)}")
            continue
        if not DEBT_TABLE_FILENAME.match(entry.name):
            add("docs-filename-debt", rel, 1, f"debt 分表名不合规：{entry.name}（应为 <域>.md）")


def check_filenames(doc: Doc, add: Callable[[str, str, int, str], None]) -> None:
    """ADR / 版本日期 / 里程碑文件名规则。"""
    if doc.group == "decisions" and doc.name != "README.md":
        match = ADR_FILENAME.match(doc.name)
        if match is None:
            add("docs-filename-adr", doc.rel, 1, f"ADR 文件名不合规：{doc.name}")
        elif not is_valid_compact_date(match.group(1)):
            add("docs-filename-adr", doc.rel, 1, f"ADR 日期非法：{match.group(1)}")
        return
    if doc.group == "debt":
        return
    stem = doc.name[:-3] if doc.name.endswith(".md") else doc.name
    if VERSION_TOKEN.search(stem) or DATE_TOKEN.search(stem):
        add("docs-filename-version-date", doc.rel, 1, f"文件名含版本/日期标签：{doc.name}")
    if MILESTONE_WORD.search(stem):
        add("docs-filename-milestone-word", doc.rel, 1, f"文件名疑似里程碑词：{doc.name}")


def is_epic_index(doc: Doc) -> bool:
    """是否 epic 索引页。"""
    return doc.group == "requirements" and len(doc.parts) == 3 and doc.name == "_index.md"


def is_story(doc: Doc) -> bool:
    """是否 requirements 的 story。"""
    return doc.group == "requirements" and len(doc.parts) >= 4 and doc.name.startswith("story-")


def is_generic_doc(doc: Doc) -> bool:
    """是否通用知识文档。"""
    return doc.group in GENERIC_GROUPS and doc.name not in ("README.md", "_index.md")


def read_status(doc: Doc) -> str | None:
    """读 metadata.status。"""
    return read_meta_string(doc.fm, "status")


def read_description(doc: Doc) -> str | None:
    """读 frontmatter description。"""
    return _as_str((doc.fm or {}).get("description"))


def read_source_files(fm: dict[str, Any] | None) -> list[str]:
    """读 source_files（metadata 优先，顶层兼容）。"""
    meta = read_meta_list(fm, "source_files")
    if meta:
        return [norm_path(item) for item in meta]
    raw = (fm or {}).get("source_files")
    if isinstance(raw, list):
        return [norm_path(item) for item in raw if isinstance(item, str) and item.strip()]
    if isinstance(raw, str) and raw.strip():
        return [norm_path(raw.strip())]
    return []


def check_header(doc: Doc, add: Callable[[str, str, int, str], None]) -> None:
    """H1 与 epic 状态。"""
    if doc.h1 is None or doc.h1.strip() == "":
        add("docs-header", doc.rel, 1, "缺 H1 标题")
    if is_epic_index(doc) and read_status(doc) is None:
        add("docs-header", doc.rel, 1, "epic 缺 metadata.status（planned / in_progress / implemented）")


def check_freshness(doc: Doc, add: Callable[[str, str, int, str], None]) -> None:
    """通用知识文档的简介/状态提醒 + 旧式文头 + 保鲜字段配对。"""
    if not is_generic_doc(doc):
        return
    if read_description(doc) is None:
        add("docs-freshness-metadata", doc.rel, 1, "缺 frontmatter description")
    if read_status(doc) is None:
        add("docs-freshness-metadata", doc.rel, 1, "缺 frontmatter status（active|deprecated）")
    if parse_frontmatter(doc.text) is None and doc.fields:
        line = min((item["line"] for item in doc.fields.values()), default=1)
        add("docs-freshness-metadata", doc.rel, line, "旧式文头（bold/blockquote），迁 YAML frontmatter")
    sources = read_source_files(doc.fm)
    anchor = read_string(doc.fm, "anchor_commit")
    if sources and anchor is None:
        add("docs-freshness-metadata", doc.rel, 1, "有 source_files 缺 anchor_commit")
    if anchor is not None and not sources:
        add("docs-freshness-metadata", doc.rel, 1, "有 anchor_commit 缺 source_files")


def check_story(doc: Doc, story_ids: dict[str, str], add: Callable[[str, str, int, str], None]) -> None:
    """Story 稳定 ID 与 AC/R 标签前缀。"""
    if not is_story(doc):
        return
    story_id = read_meta_string(doc.fm, "id") or read_string(doc.fm, "id")
    valid_id: str | None = None
    if story_id is None:
        add("docs-story-id", doc.rel, 1, "缺 frontmatter id（<域>-<NNN>）")
    elif not STORY_ID.match(story_id):
        add("docs-story-id", doc.rel, 1, f"id 格式非法：{story_id}（应为 <域>-<NNN>，如 order-003）")
    else:
        valid_id = story_id
        previous = story_ids.get(story_id)
        if previous is not None:
            add("docs-story-id", doc.rel, 1, f"id 重复：{story_id}（另见 {previous}）")
        else:
            story_ids[story_id] = doc.rel
    bare_ac = re.search(r"\*\*\s*AC\d+", doc.text)
    if bare_ac:
        add(
            "docs-story-id",
            doc.rel,
            _line_of_offset(doc.text, bare_ac.start()),
            f"AC 标签缺 ID 前缀{'' if valid_id is None else f'（如 **{valid_id}-AC1**）'}",
        )
    elif not re.search(r"\*\*[^*\s]+-AC\d+", doc.text):
        add("docs-story-id", doc.rel, 1, "缺带 ID 前缀的 AC 标签")
    bare_rule = re.search(r"\*\*\s*R\d+", doc.text)
    if bare_rule:
        add(
            "docs-story-id",
            doc.rel,
            _line_of_offset(doc.text, bare_rule.start()),
            f"R 标签缺 ID 前缀{'' if valid_id is None else f'（如 **{valid_id}-R1**）'}",
        )


def rollup_epic_status(statuses: list[str]) -> str:
    """计算 epic 汇总状态。"""
    if not statuses:
        return "planned"
    if all(status == "implemented" for status in statuses):
        return "implemented"
    if all(status == "planned" for status in statuses):
        return "planned"
    return "in_progress"


def check_epic_rollup(docs: list[Doc], add: Callable[[str, str, int, str], None]) -> None:
    """epic.status 等于 story 状态汇总。"""
    stories_by_epic: dict[str, list[str]] = {}
    for doc in docs:
        if classify_kind(doc.rel_docs) != "story":
            continue
        match = re.match(r"^(requirements/[^/]+)/", doc.rel_docs)
        status = read_status(doc)
        if not match or status is None:
            continue
        stories_by_epic.setdefault(match.group(1), []).append(status)
    for doc in docs:
        if classify_kind(doc.rel_docs) != "epic":
            continue
        epic_dir = re.sub(r"/_index\.md$", "", doc.rel_docs)
        status = read_status(doc)
        if status is None:
            continue
        expected = rollup_epic_status(stories_by_epic.get(epic_dir, []))
        if status != expected:
            add("docs-story-status-field", doc.rel, 1, f"epic.status={status} ≠ story 汇总 {expected}")


def _epic_lifecycle(doc: Doc, docs_root: str, cache: dict[str, str | None]) -> str | None:
    """读 story 所属 epic 的生命周期状态。"""
    if not is_story(doc):
        return None
    if len(doc.parts) < 2:
        return None
    key = f"{doc.parts[0]}/{doc.parts[1]}"
    if key in cache:
        return cache[key]
    index_path = Path(doc.full).parents[len(doc.parts) - 3] / "_index.md" if len(doc.parts) >= 3 else None
    status: str | None = None
    if index_path is not None and index_path.is_file():
        value = read_meta_string(parse_frontmatter(index_path.read_text(encoding="utf-8")), "status")
        status = value if value in ("planned", "in_progress", "implemented") else None
    cache[key] = status
    return status


def check_story_constraint_table(
    doc: Doc, cache: dict[str, str | None], add: Callable[[str, str, int, str], None]
) -> None:
    """含输入线索的 story 应有字段约束表（WARN 启发式）。"""
    status = _epic_lifecycle(doc, "docs", cache)
    if status is None or status == "implemented":
        return
    if CONSTRAINT_TABLE.search(doc.text):
        return
    hint = STORY_INPUT_HINT.search(doc.text)
    if hint:
        add("docs-story-constraint-table", doc.rel, _line_of_offset(doc.text, hint.start()), "含表单输入但缺字段约束表")


def check_adr(doc: Doc, add: Callable[[str, str, int, str], None]) -> None:
    """ADR H1 必须是「# ADR：<决策标题>」。"""
    if doc.group != "decisions" or doc.name == "README.md":
        return
    if doc.h1 is None or not re.match(r"^ADR\s*[:：]", doc.h1):
        add("docs-adr-header", doc.rel, 1, "H1 须写成「# ADR：<决策标题>」")


def check_sop(doc: Doc, add: Callable[[str, str, int, str], None]) -> None:
    """SOP owner / last_verified。"""
    if doc.group != "sop" or doc.name == "README.md":
        return
    if (read_meta_string(doc.fm, "owner") or read_string(doc.fm, "owner")) is None:
        add("docs-sop", doc.rel, 1, "缺 owner")
    verified = read_meta_string(doc.fm, "last_verified") or read_string(doc.fm, "last_verified")
    if verified is None:
        add("docs-sop", doc.rel, 1, "缺 last_verified（YYYY-MM-DD）")
    elif not is_valid_date(verified):
        add("docs-sop", doc.rel, 1, f"last_verified 日期非法：{verified}")


def check_modules(doc: Doc, root: Path, docs_root: str, add: Callable[[str, str, int, str], None]) -> None:
    """模块卡片字段与 _index.yaml。"""
    if doc.group != "modules" or doc.name == "README.md":
        return
    if (read_meta_string(doc.fm, "module") or read_string(doc.fm, "module")) is None:
        add("docs-modules", doc.rel, 1, "缺 module")
    if (read_meta_string(doc.fm, "scope") or read_string(doc.fm, "scope")) is None:
        add("docs-modules", doc.rel, 1, "缺 scope（模块路径）")
    index = root / "modules" / "_index.yaml"
    if not index.is_file():
        add("docs-modules", f"{docs_root}/modules/_index.yaml", 1, "modules 缺 _index.yaml")
        return
    try:
        data = yaml.safe_load(index.read_text(encoding="utf-8")) if yaml is not None else {}
        if not isinstance(data, (dict, list)):
            add("docs-modules", f"{docs_root}/modules/_index.yaml", 1, "_index.yaml 不是对象/数组")
    except Exception as exc:  # noqa: BLE001
        add("docs-modules", f"{docs_root}/modules/_index.yaml", 1, f"_index.yaml 解析失败：{exc}")


def check_links(doc: Doc, add: Callable[[str, str, int, str], None]) -> None:
    """站内 markdown 链接可达性。"""
    if doc.group == "references":
        return
    for line, text in link_lines(doc.text):
        for target in extract_link_targets(text):
            problem = resolve_link_target(doc.full, target)
            if problem is not None:
                add("docs-links", doc.rel, line, problem)


def collect_file_links(doc: Doc, cwd: Path, docs_root_path: Path) -> list[tuple[Doc, int, str, str, Path]]:
    """行内代码包住的仓内文件路径候选。"""
    if doc.group == "references":
        return []
    candidates: list[tuple[Doc, int, str, str, Path]] = []
    bases = [doc.full.parent, docs_root_path, cwd]
    for line, text in content_lines(doc.text):
        without_links = re.sub(r"!?\[[^\]]*\]\([^)]*\)", " ", text)
        for match in re.finditer(r"`([^`\n]+)`", without_links):
            raw = match.group(1)
            if not is_path_like_inline_code(raw):
                continue
            found = resolve_existing_file(raw, bases)
            if found is None:
                continue
            display = raw.strip()
            target = os.path.relpath(found, doc.full.parent).replace(os.sep, "/")
            candidates.append((doc, line, display, target, found))
    return candidates


def check_tombstone(doc: Doc, add: Callable[[str, str, int, str], None], exemptions: dict[str, Any]) -> None:
    """墓碑句（ERROR）与弃用宽词（WARN）。"""
    if doc.group == "decisions":
        return
    description = (doc.fm or {}).get("description")
    if isinstance(description, str):
        hit = TOMBSTONE_ORIG_NAME.search(description) or TOMBSTONE_B_MARKERS.search(description)
        if hit:
            add("docs-tombstone", doc.rel, 1, f"description 含演进史注记：{_excerpt(description, hit)}")
    in_exempt = False
    for line, text in content_lines(doc.text):
        heading = re.match(r"^#{1,6}\s+(.+)$", text)
        if heading:
            if exemptions["heading"].search(heading.group(1)):
                in_exempt = True
                continue
            in_exempt = False
            hit = TOMBSTONE_ORIG_NAME.search(text) or TOMBSTONE_B_MARKERS.search(text)
            if hit:
                add("docs-tombstone", doc.rel, line, f"标题含演进史注记：{_excerpt(text, hit)}")
            continue
        if in_exempt:
            continue
        if exemptions["skip_decisions_link"] and TOMBSTONE_DECISIONS_LINK.search(text):
            continue
        hit = TOMBSTONE_B_MARKERS.search(text)
        if hit:
            add("docs-tombstone", doc.rel, line, f"命中「{hit.group(0)}」：{_excerpt(text, hit)}")
            continue
        word = _first_standalone(TOMBSTONE_W_MARKERS, text)
        if word:
            add("docs-deprecated-word", doc.rel, line, f"命中「{word.group(0)}」：{_excerpt(text, word)}")


def _first_standalone(pattern: re.Pattern[str], text: str) -> re.Match[str] | None:
    """第一个独立词匹配（前后非 ASCII 字母/数字/连字符）。"""
    for match in pattern.finditer(text):
        before = text[match.start() - 1] if match.start() > 0 else ""
        after = text[match.end()] if match.end() < len(text) else ""
        if not re.match(r"[A-Za-z0-9_-]", before) and not re.match(r"[A-Za-z0-9_-]", after):
            return match
    return None


def _excerpt(line: str, match: re.Match[str], before: int = 12, after: int = 36) -> str:
    """命中词上下文片段。"""
    start = max(0, match.start() - before)
    end = min(len(line), match.end() + after)
    snippet = line[start:end].strip()
    return f"{'…' if start > 0 else ''}{snippet}{'…' if end < len(line) else ''}"


# ---------------------------------------------------------------------------
# 文头 schema
# ---------------------------------------------------------------------------


def _validate_header_schema(doc: Doc, cwd: Path, add: Callable[[str, str, int, str], None]) -> None:
    """校验新文头 schema（envelope / fields / status / type fields / session）。"""
    kind = classify_kind(doc.rel_docs)
    if kind is None:
        return
    fm = doc.fm
    if fm is None:
        add("docs-header-schema", doc.rel, 1, "缺少 YAML frontmatter（name / description / metadata）")
    else:
        for key in fm:
            if key not in HEADER_KEYS:
                add("docs-header-schema", doc.rel, 1, f"一级键只允许 name / description / metadata，发现「{key}」")
        name = fm.get("name").strip() if isinstance(fm.get("name"), str) else ""
        stem = doc.name[:-3] if doc.name.endswith(".md") else doc.name
        if name == "":
            add("docs-header-schema", doc.rel, 1, "缺少 name（默认等于文件名去 .md）")
        elif not NAME_RE.match(name):
            add("docs-header-schema", doc.rel, 1, f"name 必须是小写 kebab-case：{name}")
        elif name != stem:
            add("docs-header-schema", doc.rel, 1, f"name 与文件名不一致：{name} ≠ {stem}")
        description = fm.get("description").strip() if isinstance(fm.get("description"), str) else ""
        if description == "":
            add("docs-header-schema", doc.rel, 1, "缺少 description（一句话简介）")
        elif "\n" in description:
            add("docs-header-schema", doc.rel, 1, "description 必须是单行")
        elif len(description) > 160:
            add("docs-header-schema", doc.rel, 1, f"description 超过 160 字（{len(description)}）")
        meta = read_meta(fm)
        if meta is None:
            add("docs-header-schema", doc.rel, 1, "缺少 metadata 对象（type / status / originSessionId…）")
        else:
            doc_type = meta.get("type").strip() if isinstance(meta.get("type"), str) else ""
            if doc_type == "":
                add("docs-header-schema", doc.rel, 1, "metadata.type 必填")
            elif doc_type != kind:
                add("docs-header-schema", doc.rel, 1, f"metadata.type 与目录不符：{doc_type} ≠ {kind}")

    session = read_meta_string(fm, "originSessionId")
    if session is None:
        add("docs-header-session", doc.rel, 1, "缺少 metadata.originSessionId（创建文档的会话 ID）")
    elif not SESSION_ID_RE.match(session):
        add(
            "docs-header-session",
            doc.rel,
            1,
            f"originSessionId 格式非法：{session}（Claude session_… / ZCode sess_… / UUID）",
        )

    schema = DOC_SCHEMAS[kind]
    meta = read_meta(fm)
    if meta is None:
        return
    allowed = {"type", *schema["required"], *schema["optional"]}
    for key in meta:
        if key not in allowed:
            add(
                "docs-header-schema",
                doc.rel,
                1,
                f"{kind} 不允许 metadata 键「{key}」（允许：{' / '.join(sorted(allowed))}）",
            )
    for key in schema["required"]:
        value = meta.get(key)
        if value is None or (isinstance(value, str) and value.strip() == ""):
            add("docs-header-schema", doc.rel, 1, f"{kind} 缺少 metadata.{key}")

    statuses = schema["statuses"]
    status = meta.get("status").strip() if isinstance(meta.get("status"), str) else ""
    if statuses is None:
        if status != "":
            add("docs-header-status", doc.rel, 1, f"{kind} 不写 status（生命周期由父级承载）")
    elif status == "":
        add("docs-header-status", doc.rel, 1, f"{kind} 缺少 metadata.status")
    elif status not in statuses:
        add("docs-header-status", doc.rel, 1, f"status 非法：{status}（{kind} 允许：{' / '.join(statuses)}）")

    _check_type_fields(doc, kind, cwd, add)


def _check_type_fields(doc: Doc, kind: str, cwd: Path, add: Callable[[str, str, int, str], None]) -> None:
    """Type 专属字段格式与配对关系。"""
    meta = read_meta(doc.fm) or {}

    def text(key: str) -> str:
        return _as_str(meta.get(key)) or ""

    for key in ("confirmed", "last_verified", "calibrated_at"):
        value = text(key)
        if value and not is_valid_date(value):
            add("docs-metadata-valid", doc.rel, 1, f"{key} 日期非法：{value}（YYYY-MM-DD）")
    version = text("version")
    if version:
        if kind not in ("epic", "spec-baseline"):
            add("docs-header-version", doc.rel, 1, f"只有 epic / spec-baseline 允许 version（{kind} 不得写）")
        elif not VERSION_RE.match(version):
            add("docs-header-version", doc.rel, 1, f"version 必须是 X.Y.Z：{version}")
    sources = read_meta_list(doc.fm, "source_files")
    anchor = text("anchor_commit")
    if sources and not anchor:
        add("docs-metadata-valid", doc.rel, 1, "有 source_files 必须配 anchor_commit")
    if anchor and not sources:
        add("docs-metadata-valid", doc.rel, 1, "有 anchor_commit 必须配 source_files")
    if anchor and not SHA_RE.match(anchor):
        add("docs-metadata-valid", doc.rel, 1, f"anchor_commit 必须是 7–40 位十六进制：{anchor}")
    if len(sources) > 5:
        add("docs-metadata-valid", doc.rel, 1, f"source_files 最多 5 个锚点（当前 {len(sources)}）")
    for source in sources:
        if not (cwd / norm_path(source)).exists():
            add("docs-metadata-valid", doc.rel, 1, f"source_files 路径不存在：{source}")
    if kind == "story":
        story_id = text("id")
        if story_id and not STORY_ID.match(story_id):
            add("docs-metadata-valid", doc.rel, 1, f"story id 必须是 <域>-<NNN>：{story_id}")
    if kind == "feature":
        prefix = text("id_prefix")
        if prefix and not ID_PREFIX_RE.match(prefix):
            add("docs-metadata-valid", doc.rel, 1, f"id_prefix 必须是 2–5 位小写字母/数字：{prefix}")
    if kind in ("spec-baseline", "spec-story"):
        layer = text("layer")
        expected_layer = "feature" if kind == "spec-baseline" else "story"
        if layer and layer != expected_layer:
            add("docs-metadata-valid", doc.rel, 1, f"{kind} 的 layer 必须是 {expected_layer}：{layer}")
        domain = text("domain")
        if domain and not DOMAIN_RE.match(domain):
            add("docs-metadata-valid", doc.rel, 1, f"domain 必须是域前缀：{domain}")
        spec_sources = read_meta_list(doc.fm, "sources")
        if not spec_sources:
            add("docs-metadata-valid", doc.rel, 1, f"{kind} 必须写 sources")
        if kind == "spec-baseline" and len(spec_sources) < 2:
            add("docs-metadata-valid", doc.rel, 1, "spec-baseline 的 sources 至少含 2 个共享 story")
        for source in spec_sources:
            if not (cwd / norm_path(source)).exists():
                add("docs-metadata-valid", doc.rel, 1, f"sources 路径不存在：{source}")
    if kind == "flow":
        status = text("status")
        calibrated = text("calibrated_at")
        if status == "calibrated" and not calibrated:
            add("docs-metadata-valid", doc.rel, 1, "flow status=calibrated 必须写 calibrated_at")
        if status != "calibrated" and calibrated:
            add("docs-metadata-valid", doc.rel, 1, "flow 只有 status=calibrated 时才能写 calibrated_at")
    if kind == "debt":
        baseline = text("baseline_commit")
        if baseline and not SHA_RE.match(baseline):
            add("docs-metadata-valid", doc.rel, 1, f"baseline_commit 必须是 7–40 位十六进制：{baseline}")


# ---------------------------------------------------------------------------
# spec 规则
# ---------------------------------------------------------------------------


def _read_string_list(fm: dict[str, Any] | None, key: str) -> list[str]:
    """读字符串列表（metadata 优先，顶层兼容）。"""
    meta = read_meta_list(fm, key)
    if meta:
        return [norm_path(item) for item in meta]
    raw = (fm or {}).get(key)
    if isinstance(raw, list):
        return [norm_path(item.strip()) for item in raw if isinstance(item, str) and item.strip()]
    if isinstance(raw, str) and raw.strip():
        return [norm_path(raw.strip())]
    return []


def _parse_decision_rows(doc: Doc) -> list[tuple[str, int]]:
    """解析固定决策表行（首列像决策 ID）。"""
    rows: list[tuple[str, int]] = []
    for index, line in enumerate(doc.text.split("\n")):
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if len(cells) < 2:
            continue
        first = re.sub(r"[*`\s]", "", cells[0])
        if first == "" or re.match(r"^:?-{3,}:?$", first):
            continue
        if re.match(r"^(?:编号|id|设计点|决策)$", first, re.IGNORECASE):
            continue
        rows.append((first, index + 1))
    return rows


def check_specs(docs: list[Doc], cwd: Path, add: Callable[[str, str, int, str], None]) -> None:
    """Spec 文头与决策 ID。"""
    spec_docs = [doc for doc in docs if doc.group == "spec" and doc.name != "README.md"]
    if not spec_docs:
        return
    story_ids_by_path: dict[str, str] = {}
    for doc in docs:
        if not is_story(doc):
            continue
        story_id = read_meta_string(doc.fm, "id") or read_string(doc.fm, "id")
        if story_id and STORY_ID.match(story_id):
            story_ids_by_path[norm_path(doc.rel)] = story_id
    occurrences: dict[str, list[tuple[str, str, int]]] = {}
    definitions: dict[str, tuple[str, str, int]] = {}
    for doc in spec_docs:
        for decision_id, line in _parse_decision_rows(doc):
            if not STORY_DECISION_ID.match(decision_id) and not DOMAIN_DECISION_ID.match(decision_id):
                continue
            definition = (decision_id, doc.rel, line)
            occurrences.setdefault(decision_id, []).append(definition)
            definitions.setdefault(decision_id, definition)
    for doc in spec_docs:
        sources = _read_string_list(doc.fm, "sources")
        layer = read_meta_string(doc.fm, "layer") or read_string(doc.fm, "layer")
        domain = read_meta_string(doc.fm, "domain") or read_string(doc.fm, "domain")
        rows = _parse_decision_rows(doc)
        story_sources = [source for source in sources if STORY_SOURCE_PATH.search(source)]
        if layer not in ("story", "feature"):
            add("docs-spec-metadata", doc.rel, 1, "layer 必须是 story 或 feature")
        if layer == "story" and not STORY_FILENAME.match(doc.name):
            add("docs-spec-metadata", doc.rel, 1, f"layer=story 但文件名不是 story-<标识>.md：{doc.name}")
        if layer == "feature" and doc.name != SPEC_BASELINE_NAME:
            add("docs-spec-metadata", doc.rel, 1, f"layer=feature 但文件名不是 _baseline.md：{doc.name}")
        if layer == "story" and not story_sources:
            add("docs-spec-metadata", doc.rel, 1, "story 层 sources 缺对应 story 路径")
        if layer == "feature" and len(story_sources) < 2:
            add("docs-spec-metadata", doc.rel, 1, "feature 层 sources 需含 ≥2 个共享 story")
        domain_row = next((row for row in rows if DOMAIN_DECISION_ID.match(row[0])), None)
        if domain_row is not None and domain is None:
            add("docs-spec-metadata", doc.rel, domain_row[1], f"定义域级决策 {domain_row[0]} 但缺 frontmatter domain")
        for decision_id, line in rows:
            if BARE_DECISION_ID.match(decision_id):
                continue
            story_match = STORY_DECISION_ID.match(decision_id)
            domain_match = DOMAIN_DECISION_ID.match(decision_id)
            if story_match is None and domain_match is None:
                continue
            all_defs = occurrences.get(decision_id, [])
            first = all_defs[0] if all_defs else None
            if first is not None and (first[1] != doc.rel or first[2] != line):
                add(
                    "docs-spec-decision-id",
                    doc.rel,
                    line,
                    f"决策 ID 重复定义：{decision_id}（另见 {first[1]}:{first[2]}）",
                )
            if story_match is not None:
                prefix = story_match.group(1)
                expected = [story_ids_by_path.get(source) for source in story_sources]
                if prefix not in expected:
                    exists = prefix in story_ids_by_path.values()
                    add(
                        "docs-spec-decision-id",
                        doc.rel,
                        line,
                        f"决策 {decision_id} 的前缀 story {'不在 sources 内' if exists else 'ID 不存在'}：{prefix}",
                    )
            if domain_match is not None and domain is not None and domain_match.group(1) != domain:
                add(
                    "docs-spec-decision-id",
                    doc.rel,
                    line,
                    f"域级决策 {decision_id} 与 frontmatter domain={domain} 不一致",
                )
        defined_here = {row[0] for row in rows}
        reported: set[str] = set()
        for match in DECISION_MENTION.finditer(doc.text):
            decision_id = match.group(0)
            if decision_id in defined_here or decision_id in definitions or decision_id in reported:
                continue
            reported.add(decision_id)
            add(
                "docs-spec-decision-id",
                doc.rel,
                _line_of_offset(doc.text, match.start()),
                f"决策 ID 无定义处：{decision_id}",
            )
        for match in BARE_DECISION_MENTION.finditer(doc.text):
            decision_id = match.group(0)
            if decision_id in reported:
                continue
            reported.add(decision_id)
            add(
                "docs-spec-decision-id",
                doc.rel,
                _line_of_offset(doc.text, match.start()),
                f"裸短号决策 ID：{decision_id}（须带 story/域前缀）",
            )


def check_spec_layout(docs: list[Doc], cwd: Path, add: Callable[[str, str, int, str], None]) -> None:
    """Spec 目录镜像 requirements。"""
    for doc in docs:
        if doc.group != "spec" or doc.name == "README.md":
            continue
        parts = doc.parts
        if len(parts) != 4:
            add("docs-spec-mirror-layout", doc.rel, 1, "spec 未落镜像目录（应 epic-<kebab>/feature-<kebab>/，禁平铺）")
            continue
        epic, feature = parts[1], parts[2]
        if not EPIC_DIR.match(epic):
            add("docs-spec-mirror-layout", doc.rel, 1, f"epic 目录名非 epic-<kebab>：{epic}")
        if not FEATURE_DIR.match(feature):
            add("docs-spec-mirror-layout", doc.rel, 1, f"feature 目录名非 feature-<kebab>：{feature}")
        is_story_spec = bool(STORY_FILENAME.match(doc.name))
        is_baseline = doc.name == SPEC_BASELINE_NAME
        if not is_story_spec and not is_baseline:
            add("docs-spec-mirror-layout", doc.rel, 1, f"spec 文件名只能是 story-<标识>.md 或 _baseline.md：{doc.name}")
            continue
        docs_prefix = doc.rel[: len(doc.rel) - len(doc.rel_docs)]
        req_dir = f"{docs_prefix}requirements/{epic}/{feature}"
        if is_story_spec:
            req_story = f"{req_dir}/{doc.name}"
            if not (cwd / req_story).exists():
                add("docs-spec-mirror-layout", doc.rel, 1, f"缺同名需规：{req_story}")
            sources = [norm_path(source) for source in _read_string_list(doc.fm, "sources")]
            if norm_path(req_story) not in sources:
                add("docs-spec-mirror-layout", doc.rel, 1, f"sources 缺镜像需规路径：{req_story}")
            continue
        if not (cwd / req_dir).is_dir():
            add("docs-spec-mirror-layout", doc.rel, 1, f"缺镜像需规目录：{req_dir}/")


def _line_of_offset(text: str, offset: int) -> int:
    """字符偏移 → 行号（1-based）。"""
    return text.count("\n", 0, offset) + 1


# ---------------------------------------------------------------------------
# 豁免
# ---------------------------------------------------------------------------


def _deep_get(data: dict[str, Any], *keys: str) -> Any:
    """按路径取嵌套字典值。"""
    current: Any = data
    for key in keys:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def resolve_ignore(root: Path) -> dict[str, Any]:
    """读 nexusops.exemptions.ignore。"""
    nexus = load_project_config(root)
    raw = _deep_get(nexus, "exemptions", "ignore")
    entries: list[dict[str, Any]] = []
    if isinstance(raw, list):
        for item in raw:
            if not isinstance(item, dict):
                continue
            rule = item.get("rule")
            if not isinstance(rule, str) or not rule.strip():
                continue
            rule = rule.strip()
            if rule.startswith("repo-"):
                continue
            paths = item.get("paths")
            path_list = [p for p in paths if isinstance(p, str) and p.strip()] if isinstance(paths, list) else []
            entries.append(
                {"rule": rule, "paths": [p.strip().strip("/") for p in path_list], "reason": item.get("reason")}
            )
    return {"entries": entries, "base": root}


def apply_ignore(
    findings: list[dict[str, Any]], config: dict[str, Any], root: Path
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """按规则 + 路径 glob 豁免。"""
    entries = config.get("entries", [])
    if not entries:
        return findings, []
    kept: list[dict[str, Any]] = []
    exempted: list[dict[str, Any]] = []
    for finding in findings:
        rel = finding["file"]
        hit = False
        for entry in entries:
            if entry["rule"] != finding["ruleId"]:
                continue
            if not entry["paths"]:
                hit = True
                break
            if any(
                glob_match_globstar(rel, pattern)
                or (pattern.endswith("/**") and glob_match_globstar(rel, pattern[:-3]))
                for pattern in entry["paths"]
            ):
                hit = True
                break
        (exempted if hit else kept).append(finding)
    return kept, exempted


def resolve_tombstone_exemptions(root: Path) -> dict[str, Any]:
    """读墓碑句豁免（默认内置）。"""
    nexus = load_project_config(root)
    raw = _deep_get(nexus, "exemptions", "docs", "tombstone", "exempt_headings")
    headings = [item for item in raw if isinstance(item, str) and item.strip()] if isinstance(raw, list) else []
    headings = headings or DEFAULT_TOMBSTONE_HEADINGS
    skip = _deep_get(nexus, "exemptions", "docs", "tombstone", "skip_decisions_link")
    pattern = "^(?:" + "|".join(re.escape(item) for item in headings) + r")(?:[（(：:·\s]|$)"
    return {"heading": re.compile(pattern), "skip_decisions_link": skip if isinstance(skip, bool) else True}


# ---------------------------------------------------------------------------
# check 命令
# ---------------------------------------------------------------------------


def build_check_report(
    cwd: Path, docs_root: str, excludes: list[str], level: str | None, rules: list[str]
) -> dict[str, Any]:
    """构建 docs check 报告。"""
    root = cwd / docs_root
    findings: list[dict[str, Any]] = []
    rule_filter = set(rules) if rules else None

    def add(rule_id: str, file: str, line: int, message: str) -> None:
        rule = RULE_BY_ID.get(rule_id)
        if rule is None:
            return
        if level is not None and rule["severity"] != level:
            return
        if rule_filter is not None and rule_id not in rule_filter:
            return
        findings.append(
            {
                "ruleId": rule_id,
                "severity": rule["severity"],
                "file": norm_path(file),
                "line": max(1, line),
                "message": message,
            }
        )

    if not root.is_dir():
        raise FileNotFoundError(f"扫描根不存在：{docs_root}")
    check_top_level(root, docs_root, excludes, add)
    check_requirements_layout(root, docs_root, add)
    check_debt_layout(root, docs_root, add)

    docs: list[Doc] = []
    for full in scan_markdown(root):
        rel = norm_path(os.path.relpath(full, cwd))
        if is_excluded(rel, excludes, docs_root):
            continue
        try:
            text = full.read_text(encoding="utf-8")
        except OSError:
            continue
        docs.append(to_doc(full, rel, docs_root, text))

    story_ids: dict[str, str] = {}
    file_link_candidates: list[tuple[Doc, int, str, str, Path]] = []
    epic_status: dict[str, str | None] = {}
    scanning_rule_ledgers = os.path.basename(docs_root) == "rules"
    tombstone_exemptions = resolve_tombstone_exemptions(cwd)
    for doc in docs:
        if not scanning_rule_ledgers:
            check_prose(doc.rel, doc.text, add)
        if doc.group != "rules" and not scanning_rule_ledgers:
            check_tombstone(doc, add, tombstone_exemptions)
        if doc.group == "references":
            continue
        check_filenames(doc, add)
        check_header(doc, add)
        _validate_header_schema(doc, cwd, add)
        check_freshness(doc, add)
        check_adr(doc, add)
        check_sop(doc, add)
        check_modules(doc, root, docs_root, add)
        check_links(doc, add)
        file_link_candidates.extend(collect_file_links(doc, cwd, root))
        check_story(doc, story_ids, add)
        check_story_constraint_table(doc, epic_status, add)
    check_epic_rollup(docs, add)
    check_specs(docs, cwd, add)
    check_spec_layout(docs, cwd, add)

    ignored = git_ignored(cwd, [candidate[4] for candidate in file_link_candidates])
    for doc, line, display, target, resolved in file_link_candidates:
        if str(resolved) in ignored:
            continue
        add("docs-file-link", doc.rel, line, f"行内代码引用文件：{display}；改成 [`{display}`]({target})")

    # 去重 + 排序
    seen: set[tuple[str, str, int, str]] = set()
    deduped: list[dict[str, Any]] = []
    for finding in findings:
        key = (finding["ruleId"], finding["file"], finding["line"], finding["message"])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(finding)
    deduped.sort(key=lambda item: (item["file"], item["line"], item["ruleId"], item["message"]))

    ignore_config = resolve_ignore(cwd)
    kept, exempted = apply_ignore(deduped, ignore_config, cwd)
    return {
        "scanned": len(docs),
        "findings": kept,
        "exempted": exempted,
        "summary": {
            "ERROR": sum(1 for finding in kept if finding["severity"] == "ERROR"),
            "WARN": sum(1 for finding in kept if finding["severity"] == "WARN"),
        },
    }


def print_check_report(report: dict[str, Any], fmt: str) -> None:
    """输出 docs check 报告。"""
    if fmt == "json":
        print(json.dumps(report, ensure_ascii=False))
        return
    findings = report["findings"]
    for severity, title in (("ERROR", "必须修复"), ("WARN", "提醒")):
        group = [finding for finding in findings if finding["severity"] == severity]
        if not group:
            continue
        by_rule: dict[str, list[dict[str, Any]]] = {}
        for finding in group:
            by_rule.setdefault(finding["ruleId"], []).append(finding)
        for rule_id, items in by_rule.items():
            rule = RULE_BY_ID[rule_id]
            print(f"[{title}]  {rule['label']}（{len(items)} 处，规则 {rule_id}）——{rule['hint']}")
            for item in items:
                print(f"   - {item['file']}:{item['line']}  {item['message']}")
            print()
    exempted = report.get("exempted", [])
    suffix = f"；已豁免 {len(exempted)} 处" if exempted else ""
    print(
        f"docs check：扫描 {report['scanned']} 篇，必须修复 {report['summary']['ERROR']}"
        f" / 提醒 {report['summary']['WARN']}{suffix}"
    )


def cmd_check(args: argparse.Namespace) -> int:
    """执行 docs check。"""
    cwd = find_project_root(Path.cwd())
    docs_root = normalize_rel(args.docs_root)
    try:
        report = build_check_report(cwd, docs_root, args.exclude or [], args.level, args.rule or [])
    except FileNotFoundError as exc:
        print(f"docs check：{exc}", file=sys.stderr)
        return 1
    print_check_report(report, args.format)
    return 1 if report["summary"]["ERROR"] > 0 else 0


# ---------------------------------------------------------------------------
# index 命令
# ---------------------------------------------------------------------------


def _has_index_section(text: str) -> bool:
    """README 是否带 `## 索引` 段。"""
    return any(INDEX_HEADING.match(line) for line in text.split("\n"))


def _load_index_config(root: Path) -> dict[str, Any] | None:
    """读 knowledge.index 配置（enabled: true 才生效）。"""
    section = knowledge_section(root)
    if section.get("enabled") is not True:
        return None
    index = section.get("index")
    if not isinstance(index, dict):
        return None
    return {
        "group_descriptions": {
            key: value for key, value in (index.get("group_descriptions") or {}).items() if isinstance(value, str)
        }
        if isinstance(index.get("group_descriptions"), dict)
        else {},
        "dir_lines": {key: value for key, value in (index.get("dir_lines") or {}).items() if isinstance(value, list)}
        if isinstance(index.get("dir_lines"), dict)
        else {},
        "group_files": {
            key: value for key, value in (index.get("group_files") or {}).items() if isinstance(value, bool)
        }
        if isinstance(index.get("group_files"), dict)
        else {},
        "root_mode": "directories" if index.get("root_mode") == "directories" else "files",
        "references_whitelist": index.get("references_whitelist")
        if isinstance(index.get("references_whitelist"), list)
        else None,
    }


def _parse_doc(path: Path) -> dict[str, Any]:
    """解析文档 → 标题 / 简介 / 缺失类型。"""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        text = ""
    h1 = first_h1(text)
    fm = parse_frontmatter(text)
    if fm is not None:
        raw_desc = fm.get("description")
        desc = (
            "、".join(str(item) for item in raw_desc)
            if isinstance(raw_desc, list)
            else (raw_desc if isinstance(raw_desc, str) else "")
        )
        title = fm.get("title") if isinstance(fm.get("title"), str) and fm.get("title") else h1
        return {"title": title, "desc": desc, "missing": "desc" if desc == "" else None}
    if has_blockquote_meta(text):
        return {"title": h1, "desc": "", "missing": "desc"}
    return {"title": h1, "desc": "", "missing": "meta"}


def _has_markdown_files(root: Path) -> bool:
    """目录树内是否有 .md（有界探测）。"""
    visited = 0
    for current, dirs, files in os.walk(root):
        visited += 1
        if visited > 500:
            return False
        if any(name.endswith(".md") for name in files):
            return True
    return False


def _ordered_groups(cwd: Path, docs_root: str) -> list[str]:
    """标准组在前，其余含 md 的目录按名排序追加。"""
    root = cwd / docs_root
    extras: list[str] = []
    if root.is_dir():
        for entry in sorted(root.iterdir()):
            if (
                entry.is_dir()
                and not entry.name.startswith(".")
                and entry.name not in DEFAULT_GROUP_ORDER
                and _has_markdown_files(entry)
            ):
                extras.append(entry.name)
    return [*DEFAULT_GROUP_ORDER, *extras]


def _collect_group(cwd: Path, docs_root: str, group: str, config: dict[str, Any] | None) -> list[str]:
    """收集一个分组的收录文件（项目根相对路径）。"""
    group_dir = cwd / docs_root / group
    if not group_dir.is_dir():
        return []
    if group not in DEFAULT_GROUP_ORDER:
        return [norm_path(os.path.relpath(path, cwd / docs_root)) for path in scan_markdown(group_dir)]
    items: list[str] = []
    if group == "requirements":
        if (group_dir / "README.md").exists():
            items.append("requirements/README.md")
        for entry in sorted(group_dir.iterdir()):
            index_rel = f"requirements/{entry.name}/_index.md"
            if entry.name.startswith("epic-") and (cwd / docs_root / index_rel).exists():
                items.append(index_rel)
        return items
    if group == "references":
        whitelist = (config or {}).get("references_whitelist")
        for entry in sorted(group_dir.iterdir()):
            if not entry.name.endswith(".md") or not entry.is_file():
                continue
            if whitelist is not None and entry.name not in whitelist:
                continue
            items.append(f"references/{entry.name}")
        return items
    for entry in sorted(group_dir.iterdir()):
        if entry.name.endswith(".md") and entry.is_file():
            items.append(f"{group}/{entry.name}")
    return items


def _build_directory_lines(cwd: Path, docs_root: str, group: str, config: dict[str, Any] | None) -> list[str]:
    """目录 README 的索引行（链接相对该目录）。"""
    lines: list[str] = []
    for rel in _collect_group(cwd, docs_root, group, config):
        if rel == f"{group}/README.md":
            continue
        local_rel = rel[len(group) + 1 :] if rel.startswith(f"{group}/") else rel
        parsed = _parse_doc(cwd / docs_root / rel)
        title = parsed["title"] or local_rel
        desc = parsed["desc"]
        suffix = "" if desc == "" else f" —— {desc}"
        lines.append(f"- [{title}]({local_rel}){suffix}")
    return lines


def _readme_intro(path: Path) -> str | None:
    """读目录 README 首行非空 blockquote。"""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    for line in text.split("\n"):
        match = re.match(r"^>\s*(.+)$", line.strip())
        if match and match.group(1).strip():
            return match.group(1).strip()
    return None


def _build_lines(cwd: Path, docs_root: str, config: dict[str, Any] | None) -> dict[str, Any]:
    """构建根索引行 + 附带清单。"""
    lines: list[str] = []
    missing_meta: list[str] = []
    missing_desc: list[str] = []
    newest: float | None = None
    dir_mode = (config or {}).get("root_mode") == "directories"
    for group in _ordered_groups(cwd, docs_root):
        group_dir = cwd / docs_root / group
        dir_lines = (config or {}).get("dir_lines", {}).get(group, [])
        if not group_dir.is_dir() and not dir_lines:
            continue
        readme_rel = f"{group}/README.md"
        readme_path = cwd / docs_root / readme_rel
        has_readme = dir_mode and readme_path.is_file()
        link = readme_rel if has_readme else f"{group}/"
        intro = _readme_intro(readme_path) if has_readme else None
        description = (
            intro or (config or {}).get("group_descriptions", {}).get(group) or DEFAULT_GROUP_DESC.get(group, "")
        )
        lines.append(f"- [{group}/]({link}){'' if description == '' else f' —— {description}'}")
        lines.extend(dir_lines)
        if dir_mode or (config or {}).get("group_files", {}).get(group) is False:
            continue
        for rel in _collect_group(cwd, docs_root, group, config):
            parsed = _parse_doc(cwd / docs_root / rel)
            title = parsed["title"] or rel
            if parsed["missing"] == "meta":
                missing_meta.append(rel)
            elif parsed["missing"] == "desc":
                missing_desc.append(rel)
            try:
                mtime = (cwd / docs_root / rel).stat().st_mtime
                newest = mtime if newest is None or mtime > newest else newest
            except OSError:
                pass
            desc = parsed["desc"]
            suffix = "" if desc == "" else f" —— {desc}"
            lines.append(f"  - [{title}]({rel}){suffix}")
    import time

    return {
        "lines": lines,
        "missing_meta": missing_meta,
        "missing_desc": missing_desc,
        "newest_age_seconds": None if newest is None else max(0, int(time.time() - newest)),
    }


def _rewrite_index_section(text: str, new_lines: list[str]) -> str | None:
    """重写 `## 索引` 段（标题到下一个二级标题之间）。"""
    lines = re.sub(r"\n+$", "", text).split("\n")
    heads = [index for index, line in enumerate(lines) if INDEX_HEADING.match(line)]
    if not heads:
        return None
    if len(heads) > 1:
        return None
    start = heads[0]
    end = len(lines)
    for index in range(start + 1, len(lines)):
        if re.match(r"^##\s+", lines[index]):
            end = index
            break
    head = lines[: start + 1]
    tail = lines[end:]
    body = ["", *new_lines]
    merged = [*head, *body, "", *tail] if tail else [*head, *body]
    return "\n".join(merged) + "\n"


def _rewrite_readme(text: str, new_lines: list[str]) -> str | None:
    """重写 README 索引段（兼容标记对）。"""
    begin_count = text.count(INDEX_BEGIN_MARK)
    end_count = text.count(INDEX_END_MARK)
    if begin_count == 0 and end_count == 0:
        return _rewrite_index_section(text, new_lines)
    if begin_count != 1 or end_count != 1:
        return None
    begin = text.index(INDEX_BEGIN_MARK)
    end = text.index(INDEX_END_MARK)
    if end < begin:
        return None
    return text[: begin + len(INDEX_BEGIN_MARK)] + "\n" + "\n".join(new_lines) + "\n" + text[end:]


def cmd_index(args: argparse.Namespace) -> int:
    """执行 docs index。"""
    cwd = find_project_root(Path.cwd())
    docs_root = normalize_rel(args.docs_root)
    readme_path = cwd / docs_root / "README.md"
    try:
        readme = readme_path.read_text(encoding="utf-8")
    except OSError:
        print(f"docs index：读 {docs_root}/README.md 失败（文件不存在或不可读）", file=sys.stderr)
        return 1
    config = _load_index_config(cwd)
    built = _build_lines(cwd, docs_root, config)
    root_managed = INDEX_BEGIN_MARK in readme or _has_index_section(readme)
    targets: list[tuple[str, Path, str, list[str]]] = []
    if root_managed:
        targets.append((f"{docs_root}/README.md", readme_path, readme, built["lines"]))
    docs_dir = cwd / docs_root
    if docs_dir.is_dir():
        for entry in sorted(docs_dir.iterdir()):
            if not entry.is_dir() or entry.name.startswith("."):
                continue
            rel = f"{docs_root}/{entry.name}/README.md"
            path = cwd / rel
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            if INDEX_BEGIN_MARK not in text and INDEX_END_MARK not in text and not _has_index_section(text):
                continue
            targets.append((rel, path, text, _build_directory_lines(cwd, docs_root, entry.name, config)))
    drifted: list[tuple[str, Path, str]] = []
    for rel, path, text, lines in targets:
        rewritten = _rewrite_readme(text, lines)
        if rewritten is None:
            print("docs index：README 索引段定位异常（`## 索引` 应恰有 1 个或标记对各 1 个）", file=sys.stderr)
            return 1
        if rewritten != text:
            drifted.append((rel, path, rewritten))
    report = {
        "drift": bool(drifted),
        "lines": len(built["lines"]) if root_managed else 0,
        "readmes": len(targets) - (1 if root_managed else 0),
        "missingMeta": built["missing_meta"],
        "missingDesc": built["missing_desc"],
        "newestAgeSeconds": built["newest_age_seconds"],
    }
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False))
        return 1 if (drifted and args.check) else 0
    if not targets:
        print(f"docs index：未发现索引段（{docs_root}/README.md 与目录 README 均无 `## 索引` 或标记段），未改动")
        return 0
    if args.check:
        if not drifted:
            return 0
        for rel, _path, _rewritten in drifted:
            print(
                f"docs index：索引漂移——{rel} 与文档现状不一致（重新生成：python3 knowledge-docs.py index）",
                file=sys.stderr,
            )
        return 1
    if drifted:
        try:
            for _rel, path, rewritten in drifted:
                with path.open("w", encoding="utf-8", newline="\n") as handle:
                    handle.write(rewritten)
        except OSError as exc:
            print(f"docs index：写回索引失败：{exc}", file=sys.stderr)
            return 1
        names = "、".join(rel for rel, _path, _rewritten in drifted)
        print(f"docs index：已重写 {names}（根索引 {len(built['lines'])} 行）")
    else:
        print(f"docs index：索引已是最新（{len(built['lines'])} 行），未改动")
    if report["missingMeta"]:
        print("docs index：缺元数据清单（无 frontmatter 也无旧式文头，仅以首标题兜底）——请补文头：")
        for rel in report["missingMeta"]:
            print(f"  - {rel}")
    if report["missingDesc"]:
        print(
            f"docs index：简介待补清单（有元数据文头但无一句话简介）{len(report['missingDesc'])} 篇——不猜简介，交人补："
        )
        for rel in report["missingDesc"]:
            print(f"  - {rel}")
    return 0


# ---------------------------------------------------------------------------
# drift 命令
# ---------------------------------------------------------------------------


def _run_git(repo: Path, args: list[str], timeout: int = 60) -> tuple[bool, str]:
    """跑 git 命令，返回 (成功, stdout)。"""
    try:
        proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=timeout)
    except Exception:  # noqa: BLE001
        return False, ""
    return proc.returncode == 0, proc.stdout


def _diff_map(repo: Path, base: str) -> dict[str, str] | None:
    """Git diff --name-status <base>..HEAD → 路径 → 变更码。"""
    ok, stdout = _run_git(repo, ["diff", "--name-status", f"{base}..HEAD"])
    if not ok:
        return None
    changed: dict[str, str] = {}
    for line in stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        code = parts[0][:1] if parts[0] else ""
        if not code:
            continue
        for path in parts[1:]:
            if path:
                changed[norm_path(path)] = code
    return changed


def _load_freshness_excludes(root: Path) -> list[str]:
    """读 knowledge.freshness.exclude。"""
    section = knowledge_section(root)
    if section.get("enabled") is not True:
        return []
    freshness = section.get("freshness")
    if not isinstance(freshness, dict):
        return []
    raw = freshness.get("exclude")
    items = raw if isinstance(raw, list) else [raw] if isinstance(raw, str) else []
    return [item.strip() for item in items if isinstance(item, str) and item.strip()]


def _collect_doc_entries(repo: Path, docs_root: str, excludes: list[str]) -> dict[str, dict[str, Any]]:
    """收集文档协议字段。"""
    entries: dict[str, dict[str, Any]] = {}
    for full in scan_markdown(repo / docs_root):
        rel = norm_path(os.path.relpath(full, repo))
        if is_excluded(rel, excludes, docs_root):
            continue
        try:
            text = full.read_text(encoding="utf-8")
        except OSError:
            continue
        fm = parse_frontmatter(text) or {}
        meta = fm.get("metadata") if isinstance(fm.get("metadata"), dict) else fm
        raw_sources = meta.get("source_files")
        sources = (
            raw_sources if isinstance(raw_sources, list) else [raw_sources] if isinstance(raw_sources, str) else []
        )
        sources = [norm_path(item.strip()) for item in sources if isinstance(item, str) and item.strip()]
        entries[rel] = {
            "sources": sources,
            "anchor": _as_str(meta.get("anchor_commit")),
            "confirmed": _as_str(meta.get("confirmed")),
            "status": _as_str(meta.get("status")),
        }
    return entries


def cmd_drift(args: argparse.Namespace) -> int:
    """执行 docs drift。"""
    repo = find_project_root(Path.cwd())
    docs_root = normalize_rel(args.docs_root)
    ok, _ = _run_git(repo, ["rev-parse", "--git-dir"])
    if not ok:
        print(f"docs drift：{repo} 不是 git 仓库", file=sys.stderr)
        return 1
    excludes = [*_load_freshness_excludes(repo), *(args.exclude or [])]
    entries = _collect_doc_entries(repo, docs_root, excludes)
    managed = {doc: entry for doc, entry in entries.items() if entry["sources"]}
    base = args.base
    unified = _diff_map(repo, base) if base else None
    stale: list[dict[str, Any]] = []
    invalid: list[dict[str, Any]] = []
    diff_cache: dict[str, dict[str, str] | None] = {}
    for doc in sorted(managed):
        entry = managed[doc]
        if base:
            changed = unified
        elif entry["anchor"] is None:
            invalid.append(
                {"doc": doc, "anchor": None, "reason": "未设 anchor_commit，逐锚点模式无法比对 → 补锚点或改用 --base"}
            )
            continue
        else:
            anchor = entry["anchor"]
            if anchor not in diff_cache:
                exists, _ = _run_git(repo, ["cat-file", "-e", f"{anchor}^{{commit}}"])
                diff_cache[anchor] = _diff_map(repo, anchor) if exists else None
            changed = diff_cache[anchor]
        if changed is None:
            invalid.append({"doc": doc, "anchor": entry["anchor"], "reason": "git diff 失败"})
            continue
        for file in sorted(entry["sources"]):
            code = changed.get(file)
            if code is None:
                continue
            suggestion = {
                "M": "复核更新正文，刷新 confirmed 与 anchor_commit",
                "D": "依赖文件已删除：修订或废弃该文档",
                "A": "依赖文件新增：核对是否需补写本文",
                "R": "依赖路径已改名：更新 source_files",
                "C": "依赖路径已拷贝：核对 source_files 是否需补",
            }.get(code, "复核更新")
            if entry["confirmed"] is None:
                suggestion += "（AI 初稿未确认：重生成或删除均可）"
            stale.append(
                {"doc": doc, "file": file, "gitStatus": code, "suggestion": suggestion, "confirmed": entry["confirmed"]}
            )
    unmanaged = sorted(doc for doc in entries if doc not in managed)
    report = {
        "repo": str(repo),
        "baseMode": "per-anchor" if base is None else f"unified:{base}",
        "compared": None if base is None else f"{base}..HEAD",
        "scanned": len(managed),
        "stale": stale,
        "indirect": [],
        "invalidAnchor": invalid,
        "unmanaged": {
            "count": len(unmanaged),
            "reported": bool(args.report_unmanaged),
            "samples": unmanaged[:10] if args.report_unmanaged else [],
        },
        "notes": [],
    }
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False))
        return 0
    print(f"文档漂移报告  仓库={repo}  比对={report['compared'] or '—'}  已登记来源={report['scanned']} 篇")
    if stale:
        print(f"\n== 已过期（直接引用到它的代码改了，{len(stale)} 处）==")
        for item in stale:
            print(f"  {item['doc']}\n    {item['gitStatus']} {item['file']} → {item['suggestion']}")
    if invalid:
        print(f"\n== 链接锚点问题（{len(invalid)} 篇）==")
        for item in invalid:
            print(f"  {item['doc']}  anchor={item['anchor'] or '（未设）'}  {item['reason']}")
    if unmanaged:
        if args.report_unmanaged:
            print(f"\n== 未登记来源（{len(unmanaged)} 篇没有 source_files 字段，样例最多 10 篇）==")
            for doc in report["unmanaged"]["samples"]:
                print(f"  {doc}")
        else:
            print(
                f"\n[注] 另有 {len(unmanaged)} 篇文档没有登记来源文件（缺 source_files）；如需清单加 --report-unmanaged"
            )
    if not stale and not invalid and not unmanaged:
        print("\n没有发现过期；扫描范围里还没有登记来源的文档。")
    return 0


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------


def main(argv: list[str]) -> int:
    """解析子命令并分派。"""
    parser = argparse.ArgumentParser(prog="knowledge-docs.py", description="知识库文档工具（index / check / drift）")
    sub = parser.add_subparsers(dest="cmd", required=True)

    index = sub.add_parser("index", help="生成 docs/README.md 与目录 README 的索引段")
    index.add_argument("--check", action="store_true", help="只比对漂移（漂移退 1）")
    index.add_argument("--docs-root", default="docs", help="知识库根（默认 docs）")
    index.add_argument("-f", "--format", choices=("text", "json"), default="text", help="输出格式")

    check = sub.add_parser("check", help="知识库规范检查")
    check.add_argument("--docs-root", default="docs", help="知识库根（默认 docs）")
    check.add_argument("-f", "--format", choices=("text", "json"), default="text", help="输出格式")
    check.add_argument("--rule", action="append", default=[], help="只检查指定规则（可重复）")
    check.add_argument("--level", choices=("ERROR", "WARN"), help="只检查指定档位")
    check.add_argument("--exclude", action="append", default=[], help="排除路径 glob（可重复）")

    drift = sub.add_parser("drift", help="知识文档保鲜漂移")
    drift.add_argument("--base", help="统一比对基线 ref（缺省逐篇 anchor_commit）")
    drift.add_argument("--docs-root", default="docs", help="知识库根（默认 docs）")
    drift.add_argument("--report-unmanaged", action="store_true", help="列出未纳管清单")
    drift.add_argument("--exclude", action="append", default=[], help="排除路径 glob（可重复）")
    drift.add_argument("-f", "--format", choices=("text", "json"), default="text", help="输出格式")

    args = parser.parse_args(argv)
    if args.cmd == "index":
        return cmd_index(args)
    if args.cmd == "check":
        return cmd_check(args)
    return cmd_drift(args)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001 —— 工具脚本如实报错，给排查方向
        sys.stderr.write("knowledge-docs.py 执行失败：%s\n" % exc)
        sys.exit(2)
