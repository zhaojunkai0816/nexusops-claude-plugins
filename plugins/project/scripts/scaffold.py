#!/usr/bin/env python3
"""nexusops-scaffold —— 模板渲染 CLI（阶段一，随 project 插件分发）。

只做机械动作：拉模板源 → 解析变量 → 三道校验 → 渲染到临时目录 → 原子移入目标。
选栈/版本确认/冒烟失败判断属于 agent 的活，不在这里。

子命令：
  list    [--source SRC] [--json]
  info    <stack|item> [--source SRC] [--json]
  render  --stack java --parts backend [--parts ...] | --item NAME [--item ...]
          --project-name NAME [--group-id G] [--module-prefix P]
          [--set KEY=VALUE ...] --out DIR [--dry-run] [--source SRC]
          [--ref REF] [--sha256 SHA] [--no-manifest]
  verify  --dir DIR [--stack S] [--item NAME] [--source SRC] [--json]
  diff    --item NAME --dir DIR [--source SRC] [--json]
  update  --item NAME --dir DIR [--source SRC] [--prune] [--json]

依赖：Python 3.11+ + PyYAML（环境检查交 `/project-workspace`）。
模板仓 template.yaml 必须声明 version（semver）：渲染写入 .scaffold.json，diff/update 报告版本漂移。
模板目录里的 .git / __pycache__ / .venv / node_modules 等本机缓存默认不渲染。
渲染失败一律非零退出——不降级为凭记忆生成。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - 环境缺失时给明确指引
    sys.stderr.write("scaffold: 需要 PyYAML（pip install pyyaml）；环境体检运行 `/project-workspace`\n")
    sys.exit(3)

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
MANIFEST = ".scaffold.json"
PLUGIN_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCES = PLUGIN_ROOT / "skills" / "project-scaffold" / "references" / "scaffold-sources.yaml"
PROJECT_REPO_KEYS = ("REPO_NEXUSOPS_PROJECT_SCAFFOLD", "NEXUSOPS_SCAFFOLD_SOURCE")
TEMPLATE_REPO_KEYS = ("REPO_NEXUSOPS_TEMPLATE_LIBRARY", "NEXUSOPS_TEMPLATES_SOURCE")

# 模板目录里的本机缓存/工具目录不参与渲染（模板仓本地跑过测试会留下 __pycache__ 等）。
TEMPLATE_JUNK_PARTS = {
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".idea",
    ".vscode",
    "node_modules",
    "allure-results",
    "allure-report",
}
TEMPLATE_JUNK_NAMES = {".DS_Store"}
TEMPLATE_JUNK_SUFFIXES = {".pyc", ".pyo"}

IDENT_RULES = {
    "project_name": (re.compile(r"^[a-z][a-z0-9-]*$"), "小写字母开头，只含小写字母/数字/-"),
    "group_id": (re.compile(r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$"), "点分小写标识符（如 com.nexusops）"),
    "module_prefix": (re.compile(r"^[a-z][a-z0-9]*$"), "小写字母开头，只含小写字母/数字（Java 包段禁 -）"),
    "java_package": (re.compile(r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+$"), "点分小写标识符"),
    "db_name": (re.compile(r"^[a-z][a-z0-9_]*$"), "小写 snake_case"),
    "image_name": (re.compile(r"^[a-z0-9][a-z0-9._-]*$"), "小写镜像名"),
    "class_prefix": (re.compile(r"^[A-Z][A-Za-z0-9]*$"), "PascalCase"),
}

# 内置派生规则：key → 函数名 + 源变量。模板可在 template.yaml 的 derived 里覆盖。
DEFAULT_DERIVED = {
    "artifact_id": ("direct", "project_name"),
    "module_prefix": ("strip_suffix", "project_name:service|backend|server|app|api"),
    "java_package": ("template", "{{group_id}}.{{module_prefix}}"),
    "package_path": ("path", "java_package"),
    "image_name": ("template", "{{project_name}}"),
    "db_name": ("snake", "project_name"),
    "class_prefix": ("pascal", "project_name"),
}


class ScaffoldError(Exception):
    """可预期的用户错误：消息直达 stderr，退出码见 code。"""

    def __init__(self, message: str, code: int = 2):
        super().__init__(message)
        self.code = code


# --------------------------------------------------------------------------- #
# 基础工具
# --------------------------------------------------------------------------- #


def _say(msg: str = "") -> None:
    print(msg)


def _json_out(data) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True))


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")


def _snake(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")


def _pascal(value: str) -> str:
    parts = re.split(r"[^A-Za-z0-9]+", value.strip())
    return "".join(p[:1].upper() + p[1:] for p in parts if p) or "App"


def _strip_suffix(value: str, suffixes: str) -> str:
    base = value
    for suffix in suffixes.split("|"):
        suffix = suffix.strip()
        if suffix and base.endswith("-" + suffix) and len(base) > len(suffix) + 1:
            base = base[: -len(suffix) - 1]
            break
    return _slug(base)


def _normalize_path(value: str) -> str:
    return value.replace("\\", "/")


def _parse_key_value(raw: str, flag: str) -> tuple[str, str]:
    if "=" not in raw:
        raise ScaffoldError(f"{flag} 需要 KEY=VALUE 形式：{raw!r}")
    key, value = raw.split("=", 1)
    key = key.strip()
    if not key:
        raise ScaffoldError(f"{flag} 的 KEY 不能为空：{raw!r}")
    return key, value


def _read_project_local(start: Path) -> dict[str, str]:
    """从当前目录向上找机器私有配置：优先 project.local.yaml 的 nexusops.env，回退旧 project.local（KEY=value）。"""
    for base in [start, *start.parents]:
        yaml_candidate = base / "project.local.yaml"
        if yaml_candidate.is_file():
            try:
                data = yaml.safe_load(yaml_candidate.read_text(encoding="utf-8"))
            except (OSError, yaml.YAMLError):
                return {}
            env = (data.get("nexusops") or {}).get("env") if isinstance(data, dict) else None
            if not isinstance(env, dict):
                return {}
            return {str(key): str(value) for key, value in env.items() if isinstance(value, (str, int, float, bool))}
        legacy = base / "project.local"
        if legacy.is_file():
            values: dict[str, str] = {}
            try:
                for line in legacy.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, value = line.split("=", 1)
                    value = value.strip()
                    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                        value = value[1:-1]
                    values[key.strip()] = value
            except OSError:
                pass
            return values
    return {}


def _load_yaml(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ScaffoldError(f"读取 YAML 失败 {path}: {exc}", 3) from exc
    if not isinstance(data, dict):
        raise ScaffoldError(f"YAML 顶层必须是对象：{path}", 3)
    return data


def _safe_extract(archive: Path, dest: Path) -> Path:
    """解包归档并防路径逃逸；返回归档根目录。"""
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, "r:*") as tar:
        members = tar.getmembers()
        root_names = {m.name.split("/")[0] for m in members if m.name}
        for member in members:
            target = (dest / member.name).resolve()
            if not target.is_relative_to(dest.resolve()):
                raise ScaffoldError(f"归档成员路径逃逸：{member.name}", 3)
            if member.issym() or member.islnk():
                raise ScaffoldError(f"归档包含链接成员，拒绝解包：{member.name}", 3)
        if hasattr(tarfile, "data_filter"):
            tar.extractall(dest, filter="data")
        else:  # Python 3.11
            tar.extractall(dest)
    if len(root_names) == 1:
        only = dest / next(iter(root_names))
        if only.is_dir():
            return only
    return dest


# --------------------------------------------------------------------------- #
# 模板源
# --------------------------------------------------------------------------- #


def _load_sources_config() -> dict:
    if not DEFAULT_SOURCES.is_file():
        return {}
    data = _load_yaml(DEFAULT_SOURCES)
    return data.get("sources") or {}


def _resolve_source(
    explicit: str | None, ref: str | None, sha256: str | None, kind: str = "any", cwd: Path | None = None
) -> tuple[Path, dict]:
    """解析模板源，返回 (模板根目录, source_meta)。

    优先级：--source > 环境变量 > project.local.yaml 的 REPO_* > 插件 sources 配置。
    """
    cwd = cwd or Path.cwd()
    meta: dict = {"path": "", "ref": ref or "", "sha256": sha256 or "", "url": ""}

    raw = explicit or ""
    if not raw:
        for key in PROJECT_REPO_KEYS + TEMPLATE_REPO_KEYS:
            if os.environ.get(key):
                raw = os.environ[key]
                break
    if not raw:
        local = _read_project_local(cwd)
        for key in PROJECT_REPO_KEYS + TEMPLATE_REPO_KEYS:
            if local.get(key):
                raw = local[key]
                break
    if not raw:
        cfg = _load_sources_config()
        entry = {}
        if kind == "project":
            entry = cfg.get("project") or {}
        elif kind == "collection":
            entry = cfg.get("templates") or {}
        url = (entry.get("url") or "").strip()
        if url:
            raw = url
            meta["ref"] = meta["ref"] or str(entry.get("ref") or "")
            meta["sha256"] = meta["sha256"] or str(entry.get("sha256") or "")
    if not raw:
        raise ScaffoldError(
            "未找到模板源。用 --source 指定模板仓路径，或在项目 project.local.yaml 配 "
            "REPO_NEXUSOPS_PROJECT_SCAFFOLD / REPO_NEXUSOPS_TEMPLATE_LIBRARY；"
            "插件 sources 配置见 plugins/project/skills/project-scaffold/references/scaffold-sources.yaml",
            3,
        )

    raw = _normalize_path(raw)
    if raw.startswith(("http://", "https://")):
        return _fetch_remote(raw, meta)
    source_path = Path(raw).expanduser()
    if not source_path.exists():
        raise ScaffoldError(f"模板源不存在：{source_path}", 3)
    meta["path"] = str(source_path.resolve())
    if source_path.is_file():
        if source_path.suffix in (".gz", ".tgz") or source_path.name.endswith(".tar.gz"):
            if meta["sha256"] and _sha256_file(source_path) != meta["sha256"]:
                raise ScaffoldError(f"模板归档 sha256 不匹配：{source_path}", 3)
            tmp = Path(tempfile.mkdtemp(prefix="nexusops-scaffold-src-"))
            root = _safe_extract(source_path, tmp)
            meta["path"] = str(root.resolve())
            return root, meta
        raise ScaffoldError(f"不支持的模板源文件类型：{source_path}", 3)
    return source_path.resolve(), meta


def _fetch_remote(url: str, meta: dict) -> tuple[Path, dict]:
    """下载归档到 ~/.nexusops/cache，校验 sha256 后解包。"""
    repo = meta.get("ref") or "source"
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", url.rsplit("/", 2)[-2] if "/" in url else "source")
    cache_dir = Path.home() / ".nexusops" / "cache" / name
    cache_dir.mkdir(parents=True, exist_ok=True)
    archive = cache_dir / f"{repo or 'head'}.tar.gz"
    meta["url"] = url
    if not archive.is_file():
        token = os.environ.get("NEXUSOPS_SCAFFOLD_TOKEN") or os.environ.get("SCAFFOLD_SOURCE_TOKEN")
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as resp, archive.open("wb") as out:
                shutil.copyfileobj(resp, out)
        except Exception as exc:  # noqa: BLE001 - 网络错误统一转可读错误
            raise ScaffoldError(f"下载模板源失败：{url}（{exc}）", 3) from exc
    if meta.get("sha256") and _sha256_file(archive) != meta["sha256"]:
        raise ScaffoldError(f"模板归档 sha256 不匹配：{url}", 3)
    tmp = Path(tempfile.mkdtemp(prefix="nexusops-scaffold-src-"))
    root = _safe_extract(archive, tmp)
    meta["path"] = str(root.resolve())
    return root, meta


def _source_kind(root: Path, data: dict) -> str:
    kind = str(data.get("kind") or "")
    if kind in ("project", "collection"):
        return kind
    return "project" if "stacks" in data else "collection"


def _template_version(meta: dict, source_root: Path) -> str:
    """读取并校验模板仓 template.yaml 的 version（每仓一个 semver 真相源）。"""
    version = str(meta.get("version") or "").strip()
    if not version:
        raise ScaffoldError(
            f"模板源缺少 version（semver）：{source_root / 'template.yaml'}——模板仓需声明根键 version",
            3,
        )
    if not SEMVER.match(version):
        raise ScaffoldError(f"模板源 version 非法（需 semver）：{version}", 3)
    return version


# --------------------------------------------------------------------------- #
# 变量解析
# --------------------------------------------------------------------------- #


def _declared_vars(meta: dict, scope: dict | None = None) -> dict:
    declared: dict = {}
    for source in (meta.get("vars") or {}, (scope or {}).get("vars") or {}):
        for key, spec in source.items():
            if not isinstance(spec, dict):
                spec = {"required": False, "default": spec}
            declared[key] = dict(spec)
    return declared


def _derive_value(function: str, argument: str, values: dict) -> str:
    if function == "direct":
        return str(values.get(argument, ""))
    if function == "template":
        return _substitute(argument, values)
    if function == "slug":
        return _slug(str(values.get(argument, "")))
    if function == "snake":
        return _snake(str(values.get(argument, "")))
    if function == "pascal":
        return _pascal(str(values.get(argument, "")))
    if function == "path":
        return str(values.get(argument, "")).replace(".", "/")
    if function == "strip_suffix":
        var, _, suffixes = argument.partition(":")
        return _strip_suffix(str(values.get(var, "")), suffixes)
    raise ScaffoldError(f"未知派生函数：{function}")


def _item_vars(meta: dict, selected: list[tuple[str, dict]]) -> dict:
    """聚合所有选中条目的 vars 声明；同名冲突必须一致。"""
    merged: dict = {}
    for item_id, definition in selected:
        for key, spec in (definition.get("vars") or {}).items():
            spec = spec if isinstance(spec, dict) else {"default": spec}
            if key in merged and merged[key] != spec:
                raise ScaffoldError(f"条目变量声明冲突：{key}（{item_id}）")
            merged[key] = spec
    return merged


def _resolve_variables(meta: dict, scope: dict | None, provided: dict, baseline: dict) -> dict:
    declared = _declared_vars(meta, scope)
    allowed = set(declared) | set((meta.get("derived") or {})) | set(baseline)

    unknown = sorted(set(provided) - allowed)
    if unknown:
        raise ScaffoldError("提供了未声明的变量：" + ", ".join(unknown))

    values: dict = dict(baseline)

    # 1) 用户显式提供
    for key, value in provided.items():
        values[key] = value

    # 2) 声明变量的默认值 / 必填校验
    missing: list[str] = []
    for key, spec in declared.items():
        if key in values and str(values[key]) != "":
            continue
        if spec.get("derive"):
            continue
        if "default" in spec and spec["default"] is not None:
            values[key] = str(spec["default"])
        elif spec.get("required"):
            missing.append(key)
    if missing:
        raise ScaffoldError("缺少必填变量：" + ", ".join(sorted(missing)))

    # 3) 派生变量（支持派生依赖，做定点迭代）
    derived = dict(DEFAULT_DERIVED)
    for key, rule in (meta.get("derived") or {}).items():
        derived[key] = rule if isinstance(rule, tuple) else _parse_derived_rule(rule)
    for key, spec in declared.items():
        if key not in values and spec.get("derive"):
            derived[key] = _parse_derived_rule(str(spec["derive"]))

    explicit = set(meta.get("derived") or {}) | {key for key, spec in declared.items() if spec.get("derive")}
    pending = dict(derived)
    for _ in range(len(pending) + 2):
        progressed = False
        for key, (function, argument) in list(pending.items()):
            if key in values and str(values[key]) != "":
                pending.pop(key)
                progressed = True
                continue
            source_missing = False
            if function == "template" and PLACEHOLDER.search(argument):
                source_missing = any(name not in values for name in PLACEHOLDER.findall(argument))
            elif function in ("direct", "slug", "snake", "pascal", "path"):
                source_missing = argument not in values
            elif function == "strip_suffix":
                source_missing = argument.partition(":")[0] not in values
            if source_missing:
                if key not in explicit:
                    pending.pop(key)  # 未声明且源变量缺失：不参与本次渲染
                    progressed = True
                continue
            values[key] = _derive_value(function, argument, values)
            pending.pop(key)
            progressed = True
        if not pending or not progressed:
            break
    if pending:
        raise ScaffoldError("无法解析派生变量：" + ", ".join(sorted(pending)))

    # 4) 默认值中的占位符二次解析（如 app_name: "{{project_name}}"）
    for _ in range(4):
        changed = False
        for key, value in list(values.items()):
            if isinstance(value, str) and "{{" in value:
                try:
                    resolved = _substitute(value, values)
                except ScaffoldError:
                    continue
                if resolved != value:
                    values[key] = resolved
                    changed = True
        if not changed:
            break
    unresolved = [key for key, value in values.items() if isinstance(value, str) and "{{" in value]
    if unresolved:
        raise ScaffoldError("变量值仍含未解析占位符：" + ", ".join(sorted(unresolved)))

    # 5) 标识符合法性
    for key, (pattern, hint) in IDENT_RULES.items():
        if key in values and str(values[key]) and not pattern.match(str(values[key])):
            raise ScaffoldError(f"变量 {key}={values[key]!r} 非法（{hint}）")
    return values


def _parse_derived_rule(rule) -> tuple[str, str]:
    if isinstance(rule, (list, tuple)) and len(rule) == 2:
        return str(rule[0]), str(rule[1])
    if not isinstance(rule, str):
        raise ScaffoldError(f"derived 规则格式不支持：{rule!r}")
    if PLACEHOLDER.search(rule):
        return "template", rule
    if ":" in rule:
        function, argument = rule.split(":", 1)
        return function.strip(), argument
    return "direct", rule


def _substitute(text: str, values: dict) -> str:
    def repl(match: re.Match) -> str:
        key = match.group(1)
        if key not in values:
            raise ScaffoldError(f"模板引用了未声明变量 {{{{{key}}}}}")
        return str(values[key])

    return PLACEHOLDER.sub(repl, text)


def _check_unused(meta: dict, scope: dict | None, template_root: Path, used: set[str]) -> list[str]:
    declared = set(_declared_vars(meta, scope))
    return sorted(declared - used)


# --------------------------------------------------------------------------- #
# 渲染
# --------------------------------------------------------------------------- #


def _iter_template_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if set(rel.parts) & TEMPLATE_JUNK_PARTS:
            continue
        if rel.name in TEMPLATE_JUNK_NAMES or rel.suffix in TEMPLATE_JUNK_SUFFIXES:
            continue
        yield path


def _render_tree(src: Path, dest_root: Path, values: dict, item: str) -> dict[str, str]:
    """渲染 src 到 dest_root，返回 {相对路径: sha256}。"""
    files: dict[str, str] = {}
    used: set[str] = set()
    for src_file in _iter_template_files(src):
        rel = src_file.relative_to(src).as_posix()
        rendered_rel = _normalize_path(_substitute(rel, values))
        if any(name in values for name in PLACEHOLDER.findall(rel)):
            used.update(PLACEHOLDER.findall(rel))
        segments = [seg for seg in rendered_rel.split("/") if seg]
        for seg in segments:
            if seg in (".", "..") or any(ch in seg for ch in "\\ ") or seg == "":
                raise ScaffoldError(f"渲染后路径非法：{rendered_rel}")
        dest_file = (dest_root / rendered_rel).resolve()
        if not str(dest_file).startswith(str(dest_root.resolve()) + os.sep):
            raise ScaffoldError(f"渲染后路径越界：{rendered_rel}")
        raw = src_file.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            data = raw  # 二进制原样拷贝
        else:
            used.update(PLACEHOLDER.findall(text))
            data = _substitute(text, values).encode("utf-8")
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        dest_file.write_bytes(data)
        if os.access(src_file, os.X_OK):
            dest_file.chmod(dest_file.stat().st_mode | 0o111)
        files[rendered_rel] = _sha256_bytes(data)
    return files


def _scan_residuals(root: Path) -> list[str]:
    hits: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if PLACEHOLDER.search(text):
            hits.append(path.relative_to(root).as_posix())
    return hits


def _prepare_target(out: Path) -> dict:
    """校验目标目录：空目录 / 不存在的目录 / 已有 .scaffold.json 的项目可续渲。"""
    if not out.exists():
        return {}
    if not out.is_dir():
        raise ScaffoldError(f"输出路径已存在且不是目录：{out}")
    if not any(out.iterdir()):
        return {}
    manifest = out / MANIFEST
    if manifest.is_file():
        try:
            return json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ScaffoldError(f"读取 {MANIFEST} 失败：{exc}") from exc
    raise ScaffoldError(f"目标目录非空且无 {MANIFEST}，拒绝渲染：{out}")


def _check_no_conflicts(out: Path, files: dict[str, str]) -> None:
    if not out.exists():
        return
    conflicts = sorted(rel for rel in files if (out / rel).exists())
    if conflicts:
        raise ScaffoldError("目标路径已存在，拒绝覆盖：" + ", ".join(conflicts))


def _merge_into(temp: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for path in sorted(temp.rglob("*")):
        if path.is_dir():
            continue
        rel = path.relative_to(temp)
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(path), str(dest))
    shutil.rmtree(temp, ignore_errors=True)


def _load_baseline(meta: dict, stack_meta: dict | None, source_root: Path) -> dict:
    baseline: dict = {}
    candidates = []
    if meta.get("baseline"):
        candidates.append(meta["baseline"])
    if stack_meta and stack_meta.get("baseline"):
        candidates.append(stack_meta["baseline"])
    for rel in candidates:
        path = (source_root / rel).resolve()
        if not path.is_file():
            raise ScaffoldError(f"baseline 不存在：{path}", 3)
        data = _load_yaml(path)
        for key, value in data.items():
            if isinstance(value, (str, int, float, bool)):
                baseline[str(key)] = str(value)
            else:
                raise ScaffoldError(f"baseline 只支持扁平标量：{path} → {key}", 3)
    return baseline


def _select_parts(
    meta: dict, stack: str | None, parts: list[str] | None, items: list[str] | None
) -> tuple[dict, dict, dict]:
    """返回 (kind, stack_meta, [(item_id, definition)])。"""
    kind = _source_kind(Path("."), meta)
    if kind == "project":
        stacks = meta.get("stacks") or {}
        if not stack:
            raise ScaffoldError("项目模板库必须指定 --stack")
        if stack not in stacks:
            raise ScaffoldError(f"未知 stack：{stack}（可用：{', '.join(sorted(stacks))}）")
        stack_meta = stacks[stack] or {}
        available = stack_meta.get("parts") or {}
        selected = parts or sorted(available)
        selected_items = []
        for name in selected:
            if name not in available:
                raise ScaffoldError(f"stack {stack} 无部件：{name}（可用：{', '.join(sorted(available))}）")
            selected_items.append((f"{stack}:{name}", dict(available[name], _stack=stack_meta)))
        if stack_meta.get("common"):
            selected_items.insert(0, (f"{stack}:common", dict(stack_meta["common"], _stack=stack_meta)))
        return kind, stack_meta, selected_items
    available = meta.get("items") or {}
    selected = items or []
    if not selected:
        raise ScaffoldError("收录库必须指定 --item")
    selected_items = []
    for name in selected:
        if name not in available:
            raise ScaffoldError(f"未知条目：{name}（可用：{', '.join(sorted(available))}）")
        selected_items.append((name, dict(available[name], _stack=None)))
    return kind, {}, selected_items


def cmd_render(args) -> int:
    """渲染模板部件到目标目录（支持 dry-run / manifest 开关）；返回进程退出码。"""
    cwd = Path.cwd()
    kind_hint = "project" if args.stack else ("collection" if args.item else "any")
    source_root, source_meta = _resolve_source(args.source, args.ref, args.sha256, kind=kind_hint, cwd=cwd)
    meta = _load_yaml(source_root / "template.yaml")
    template_version = _template_version(meta, source_root)
    source_meta["version"] = template_version
    kind, stack_meta, selected = _select_parts(meta, args.stack, _split_parts(args.parts), args.item)
    merged_meta = dict(meta)
    merged_meta["vars"] = {**(meta.get("vars") or {}), **_item_vars(meta, selected)}

    provided: dict[str, str] = {}
    if args.project_name is not None:
        provided["project_name"] = args.project_name
    if args.group_id is not None:
        provided["group_id"] = args.group_id
    if args.module_prefix is not None:
        provided["module_prefix"] = args.module_prefix
    for raw in args.set or []:
        key, value = _parse_key_value(raw, "--set")
        provided[key] = value

    baseline = _load_baseline(meta, stack_meta, source_root)
    values = _resolve_variables(merged_meta, None, provided, baseline)

    out = Path(_normalize_path(args.out)).expanduser()
    _prepare_target(out)

    temp = Path(tempfile.mkdtemp(prefix="nexusops-scaffold-"))
    rendered_files: dict[str, str] = {}
    file_owner: dict[str, str] = {}
    try:
        for item_id, definition in selected:
            src = (source_root / str(definition.get("path") or "")).resolve()
            if not src.is_dir():
                raise ScaffoldError(f"条目 {item_id} 的模板目录不存在：{src}", 3)
            target = _normalize_path(_substitute(str(definition.get("target") or ""), values))
            target = target.strip("/")
            item_dest = (temp / target) if target else temp
            item_dest.mkdir(parents=True, exist_ok=True)
            item_values = dict(values)
            item_values.update(_resolve_scope(meta, definition, item_values))
            files = _render_tree(src, item_dest, item_values, item_id)
            for rel, digest in files.items():
                full_rel = f"{target}/{rel}" if target else rel
                if full_rel in rendered_files:
                    raise ScaffoldError(f"同一路径被多个部件写入：{full_rel}")
                rendered_files[full_rel] = digest
                file_owner[full_rel] = item_id
        residuals = _scan_residuals(temp)
        if residuals:
            raise ScaffoldError("渲染后仍有残留占位符：" + ", ".join(residuals))

        _check_no_conflicts(out, rendered_files)
        if args.dry_run:
            _say(f"模板源: {source_root}（{kind}@{template_version}）")
            _say(f"输出目录: {out}（dry-run 不落盘）")
            _say("")
            _say("变量：")
            for key in sorted(values):
                _say(f"  {key} = {values[key]}")
            _say("")
            _say("文件树：")
            for rel in sorted(rendered_files):
                _say(f"  {rel}  [{file_owner[rel]}]")
            return 0

        _merge_into(temp, out)
        temp = None  # 已移走
        if not args.no_manifest:
            _write_manifest(out, kind, source_meta, values, file_owner)
        _say(f"已渲染 {len(rendered_files)} 个文件 → {out}（模板 {kind}@{template_version}）")
        return 0
    finally:
        if temp is not None and temp.exists():
            shutil.rmtree(temp, ignore_errors=True)


def _split_parts(raw: str | None) -> list[str] | None:
    if not raw:
        return None
    return [part.strip() for part in raw.split(",") if part.strip()]


def _resolve_scope(meta: dict, definition: dict, values: dict) -> dict:
    """解析条目级独有变量（根变量与 baseline 已在 values 里）。"""
    extras = {k: v for k, v in (definition.get("vars") or {}).items() if k not in values}
    if not extras:
        return {}
    resolved = dict(values)
    for key, spec in extras.items():
        spec = spec if isinstance(spec, dict) else {"default": spec}
        if spec.get("derive"):
            function, argument = _parse_derived_rule(str(spec["derive"]))
            resolved[key] = _derive_value(function, argument, resolved)
        elif "default" in spec and spec["default"] is not None:
            resolved[key] = str(spec["default"])
        elif spec.get("required"):
            raise ScaffoldError(f"条目缺少必填变量：{key}")
    return {
        key: (
            _substitute(resolved[key], resolved)
            if isinstance(resolved[key], str) and "{{" in resolved[key]
            else resolved[key]
        )
        for key in extras
    }


# --------------------------------------------------------------------------- #
# manifest / diff / update
# --------------------------------------------------------------------------- #


def _write_manifest(out: Path, kind: str, source_meta: dict, values: dict, file_owner: dict) -> None:
    path = out / MANIFEST
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    data.setdefault("schema", 1)
    data.setdefault("sources", {})
    key = "project" if kind == "project" else "templates"
    data["sources"][key] = {
        "path": source_meta.get("path", ""),
        "ref": source_meta.get("ref", ""),
        "version": source_meta.get("version", ""),
        "sha256": source_meta.get("sha256", ""),
        "url": source_meta.get("url", ""),
    }
    data.setdefault("vars", {}).update({key: str(value) for key, value in values.items()})
    data["vars"] = dict(sorted(data["vars"].items()))
    files = data.setdefault("files", {})
    for rel, owner in sorted(file_owner.items()):
        files[rel] = {
            "item": owner,
            "sha256": _sha256_file(out / rel),
        }
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _load_manifest(directory: Path) -> dict:
    path = directory / MANIFEST
    if not path.is_file():
        raise ScaffoldError(
            f"未找到 {MANIFEST}：{directory}。"
            "存量项目请走 /ainmm:ainmm-update 对账，scaffold update 只服务模板初始化的项目",
            2,
        )
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ScaffoldError(f"读取 {MANIFEST} 失败：{exc}") from exc
    if not isinstance(data, dict):
        raise ScaffoldError(f"{MANIFEST} 顶层必须是对象")
    return data


def _render_item_to_temp(
    source_root: Path, item_id: str, item_definition: dict, values: dict, baseline: dict, meta: dict
) -> tuple[Path, dict]:
    temp = Path(tempfile.mkdtemp(prefix="nexusops-scaffold-diff-"))
    src = (source_root / str(item_definition.get("path") or "")).resolve()
    if not src.is_dir():
        raise ScaffoldError(f"条目 {item_id} 的模板目录不存在：{src}", 3)
    merged = dict(values)
    merged.update(_resolve_scope(meta, item_definition, merged))
    target = _normalize_path(_substitute(str(item_definition.get("target") or ""), merged))
    item_dest = (temp / target.strip("/")) if target.strip("/") else temp
    item_dest.mkdir(parents=True, exist_ok=True)
    files = _render_tree(src, item_dest, merged, item_id)
    prefix = target.strip("/")
    return temp, {f"{prefix}/{rel}" if prefix else rel: digest for rel, digest in files.items()}


def _find_item(meta: dict, item_id: str) -> tuple[dict, dict | None]:
    kind = _source_kind(Path("."), meta)
    if kind == "project":
        stack, _, name = item_id.partition(":")
        stacks = meta.get("stacks") or {}
        if not name or stack not in stacks:
            raise ScaffoldError(f"未知条目：{item_id}（格式 stack:part）")
        definition = (stacks[stack].get("parts") or {}).get(name)
        if definition is None:
            raise ScaffoldError(f"未知条目：{item_id}")
        return dict(definition), stacks[stack]
    definition = (meta.get("items") or {}).get(item_id)
    if definition is None:
        raise ScaffoldError(f"未知条目：{item_id}（可用：{', '.join(sorted(meta.get('items') or {}))}）")
    return dict(definition), None


def _diff_or_update(args, apply: bool) -> int:
    directory = Path(_normalize_path(args.dir)).expanduser()
    if not directory.is_dir():
        raise ScaffoldError(f"项目目录不存在：{directory}")
    manifest = _load_manifest(directory)
    source_key = "project" if ":" in args.item else "templates"
    recorded = (manifest.get("sources") or {}).get(source_key) or {}
    explicit = args.source or recorded.get("path") or recorded.get("url") or None
    source_root, source_meta = _resolve_source(
        explicit,
        recorded.get("ref") or None,
        recorded.get("sha256") or None,
        kind="any",
        cwd=directory,
    )
    meta = _load_yaml(source_root / "template.yaml")
    template_version = _template_version(meta, source_root)
    source_meta["version"] = template_version
    recorded_version = str(recorded.get("version") or "")
    definition, stack_meta = _find_item(meta, args.item)
    if apply and not definition.get("managed", False):
        raise ScaffoldError(f"条目 {args.item} 未标记 managed: true，禁止 update（项目骨架归项目所有）")

    baseline = _load_baseline(meta, stack_meta, source_root)
    values = {key: str(value) for key, value in (manifest.get("vars") or {}).items()}
    temp, new_files = _render_item_to_temp(source_root, args.item, definition, values, baseline, meta)
    try:
        residuals = _scan_residuals(temp)
        if residuals:
            raise ScaffoldError("渲染后仍有残留占位符：" + ", ".join(residuals))
        statuses: dict[str, str] = {}
        for rel, digest in sorted(new_files.items()):
            current = directory / rel
            recorded = (manifest.get("files") or {}).get(rel) or {}
            if not current.is_file():
                statuses[rel] = "added"
            elif recorded.get("sha256") and _sha256_file(current) != recorded.get("sha256"):
                statuses[rel] = "modified-in-project"
            elif _sha256_file(current) != digest:
                statuses[rel] = "changed-upstream"
            else:
                statuses[rel] = "unchanged"
        for rel in sorted(set((manifest.get("files") or {})) - set(new_files)):
            if manifest["files"][rel].get("item") == args.item:
                statuses[rel] = "removed-upstream"

        if not apply or args.json:
            payload = {
                "item": args.item,
                "source": source_meta,
                "recorded_version": recorded_version,
                "source_version": template_version,
                "files": statuses,
            }
            if args.json:
                _json_out(payload)
            else:
                _say(f"模板版本: {recorded_version or '未记录'} → {template_version}")
                for rel, status in sorted(statuses.items()):
                    _say(f"{status:20s} {rel}")
            return 0

        written = 0
        skipped: list[str] = []
        for rel, status in sorted(statuses.items()):
            if status in ("changed-upstream", "added"):
                if status == "added" and (directory / rel).exists():
                    skipped.append(rel)
                    continue
                shutil.copy2(temp / rel, directory / rel)
                manifest.setdefault("files", {})[rel] = {
                    "item": args.item,
                    "sha256": _sha256_file(directory / rel),
                }
                written += 1
            elif status == "removed-upstream" and args.prune:
                current = directory / rel
                if current.is_file() and _sha256_file(current) == manifest["files"][rel].get("sha256"):
                    current.unlink()
                else:
                    skipped.append(rel)
            elif status != "unchanged":
                skipped.append(rel)
        manifest.setdefault("sources", {})[source_key] = {
            "path": source_meta.get("path", ""),
            "ref": source_meta.get("ref", ""),
            "version": source_meta.get("version", ""),
            "sha256": source_meta.get("sha256", ""),
            "url": source_meta.get("url", ""),
        }
        (directory / MANIFEST).write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        _say(f"模板版本: {recorded_version or '未记录'} → {template_version}")
        _say(f"更新 {written} 个文件；跳过 {len(skipped)} 个（项目已改，不自动合并）")
        for rel in skipped:
            _say(f"  skipped: {rel}")
        return 0
    finally:
        shutil.rmtree(temp, ignore_errors=True)


def cmd_diff(args) -> int:
    """对比条目新版本与项目现状（只报告差异，不落盘）。"""
    return _diff_or_update(args, apply=False)


def cmd_update(args) -> int:
    """只覆盖项目未改动的文件（--prune 时删除上游已移除且项目未改的文件）。"""
    return _diff_or_update(args, apply=True)


# --------------------------------------------------------------------------- #
# list / info / verify
# --------------------------------------------------------------------------- #


def cmd_list(args) -> int:
    """列出模板源可用的 stack / 条目（--json 输出结构化清单）。"""
    source_root, _ = _resolve_source(args.source, None, None, kind="any", cwd=Path.cwd())
    meta = _load_yaml(source_root / "template.yaml")
    kind = _source_kind(source_root, meta)
    version = _template_version(meta, source_root)
    if args.json:
        if kind == "project":
            _json_out(
                {
                    "kind": kind,
                    "version": version,
                    "stacks": {
                        name: sorted((spec.get("parts") or {}).keys())
                        for name, spec in (meta.get("stacks") or {}).items()
                    },
                }
            )
        else:
            _json_out({"kind": kind, "version": version, "items": sorted((meta.get("items") or {}).keys())})
        return 0
    _say(f"模板源: {source_root}（{kind}@{version}）")
    if kind == "project":
        for stack, spec in sorted((meta.get("stacks") or {}).items()):
            _say(f"{stack}: {', '.join(sorted((spec.get('parts') or {}).keys()))}")
    else:
        for item in sorted((meta.get("items") or {}).keys()):
            _say(item)
    return 0


def cmd_info(args) -> int:
    """查看指定 stack / 条目的完整定义（--json 输出结构化详情）。"""
    source_root, _ = _resolve_source(args.source, None, None, kind="any", cwd=Path.cwd())
    meta = _load_yaml(source_root / "template.yaml")
    kind = _source_kind(source_root, meta)
    version = _template_version(meta, source_root)
    if kind == "project":
        stack = args.target
        spec = (meta.get("stacks") or {}).get(stack)
        if spec is None:
            raise ScaffoldError(f"未知 stack：{stack}")
        payload = {
            "kind": kind,
            "version": version,
            "stack": stack,
            "parts": spec.get("parts") or {},
            "vars": meta.get("vars") or {},
            "baseline": spec.get("baseline", ""),
        }
    else:
        item = (meta.get("items") or {}).get(args.target)
        if item is None:
            raise ScaffoldError(f"未知条目：{args.target}")
        payload = {
            "kind": kind,
            "version": version,
            "item": args.target,
            "definition": item,
            "vars": meta.get("vars") or {},
        }
    if args.json:
        _json_out(payload)
    else:
        _say(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


def cmd_verify(args) -> int:
    """校验目标目录：残留占位符扫描 + 可选冒烟检查；全绿 0，失败 5。"""
    directory = Path(_normalize_path(args.dir)).expanduser()
    if not directory.is_dir():
        raise ScaffoldError(f"目录不存在：{directory}")
    residuals = _scan_residuals(directory)
    results: list[dict] = []
    ok = True
    if residuals:
        ok = False
        results.append({"check": "residual-placeholders", "ok": False, "hits": residuals})
    source_version = ""
    if args.stack or args.item:
        source_root, _ = _resolve_source(args.source, None, None, kind="any", cwd=directory)
        meta = _load_yaml(source_root / "template.yaml")
        source_version = _template_version(meta, source_root)
        parts = args.item if args.stack else None
        items = args.item if not args.stack else None
        _, stack_meta, selected = _select_parts(meta, args.stack, parts, items)
        manifest_vars: dict = {}
        if (directory / MANIFEST).is_file():
            try:
                manifest_vars = json.loads((directory / MANIFEST).read_text(encoding="utf-8"))
                manifest_vars = manifest_vars.get("vars") or {}
            except (OSError, json.JSONDecodeError):
                manifest_vars = {}
        for item_id, definition in selected:
            for command in definition.get("smoke") or []:
                rendered = []
                for part in command:
                    text = str(part).replace("{out}", str(directory)).replace("{source}", str(source_root))
                    if "{{" in text and manifest_vars:
                        text = _substitute(text, manifest_vars)
                    rendered.append(text)
                proc = subprocess.run(rendered, cwd=directory, capture_output=True, text=True)
                passed = proc.returncode == 0
                ok = ok and passed
                results.append(
                    {
                        "check": "smoke",
                        "item": item_id,
                        "ok": passed,
                        "command": rendered,
                        "returncode": proc.returncode,
                        "stderr": proc.stderr[-2000:],
                    }
                )
    if args.json:
        _json_out({"ok": ok, "source_version": source_version, "results": results})
    else:
        if source_version:
            _say(f"模板源版本: {source_version}")
        for result in results:
            if result["check"] == "residual-placeholders":
                _say("残留占位符：" + ", ".join(result["hits"]))
            else:
                _say(("PASS" if result["ok"] else "FAIL") + " " + " ".join(result["command"]))
                if not result["ok"] and result.get("stderr"):
                    _say(result["stderr"].rstrip())
        if not results:
            _say("无残留占位符；未指定 --stack/--item，跳过冒烟")
    return 0 if ok else 5


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    """构建 argparse 解析器（list / info / render / verify / diff / update 子命令）。"""
    parser = argparse.ArgumentParser(prog="scaffold.py", description="NexusOps 模板渲染 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_source(p):
        p.add_argument("--source", help="模板源：本地目录 / 本地 .tar.gz / URL")
        p.add_argument("--ref", help="模板源 ref（缓存与 manifest 记录）")
        p.add_argument("--sha256", help="模板归档 sha256（配置了即校验）")

    p_list = sub.add_parser("list", help="列出可用 stack / 条目")
    add_source(p_list)
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(func=cmd_list)

    p_info = sub.add_parser("info", help="查看 stack / 条目详情")
    p_info.add_argument("target", help="stack 名或条目名")
    add_source(p_info)
    p_info.add_argument("--json", action="store_true")
    p_info.set_defaults(func=cmd_info)

    p_render = sub.add_parser("render", help="渲染模板到目标目录")
    add_source(p_render)
    p_render.add_argument("--stack")
    p_render.add_argument("--parts", help="逗号分隔的部件名；缺省渲染该 stack 全部部件")
    p_render.add_argument("--item", action="append", help="收录库条目名（可重复）")
    p_render.add_argument("--project-name")
    p_render.add_argument("--group-id")
    p_render.add_argument("--module-prefix")
    p_render.add_argument("--set", action="append", metavar="KEY=VALUE")
    p_render.add_argument("--out", required=True)
    p_render.add_argument("--dry-run", action="store_true")
    p_render.add_argument("--no-manifest", action="store_true")
    p_render.set_defaults(func=cmd_render)

    p_verify = sub.add_parser("verify", help="残留占位符 + 冒烟校验")
    add_source(p_verify)
    p_verify.add_argument("--dir", required=True)
    p_verify.add_argument("--stack")
    p_verify.add_argument("--item", action="append")
    p_verify.add_argument("--json", action="store_true")
    p_verify.set_defaults(func=cmd_verify)

    for name, func, text in (
        ("diff", cmd_diff, "对比条目新版本与项目现状"),
        ("update", cmd_update, "只覆盖未改动文件"),
    ):
        p = sub.add_parser(name, help=text)
        add_source(p)
        p.add_argument("--item", required=True)
        p.add_argument("--dir", required=True)
        p.add_argument("--json", action="store_true")
        if name == "update":
            p.add_argument("--prune", action="store_true", help="删除上游已移除且项目未改的文件")
        p.set_defaults(func=func)

    return parser


def main(argv: list[str] | None = None) -> int:
    """命令行入口：解析参数并分派子命令；ScaffoldError 转 stderr 与错误码。"""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ScaffoldError as exc:
        sys.stderr.write(f"scaffold: {exc}\n")
        return exc.code
    except KeyboardInterrupt:
        sys.stderr.write("scaffold: interrupted\n")
        return 130


if __name__ == "__main__":
    sys.exit(main())
