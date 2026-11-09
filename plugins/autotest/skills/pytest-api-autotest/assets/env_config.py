# utils/env_config.py
"""多环境配置：defaults → 环境 → 本机覆盖 → ${VAR} 插值 → pydantic 校验。"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
ENV_FILE = CONFIG_DIR / "environments.yaml"
_VAR = re.compile(r"\$\{([A-Z0-9_]+)(?::-([^}]*))?\}")

KNOWN_CAPABILITIES = (
    "db_assertions",
    "write_ops",
    "e2e",
    "sms",
    "captcha_bypass",
    "file_upload",
)


class ConfigError(RuntimeError):
    """配置错误；conftest 捕获后 pytest.exit(returncode=2)。"""


class HttpConfig(BaseModel):
    """API 端点与请求行为配置。"""

    model_config = ConfigDict(extra="forbid")

    base_url: str = Field(min_length=1)
    timeout_seconds: float = Field(gt=0, default=10)
    retry: int = Field(ge=0, default=2)
    verify_tls: bool = True
    proxy: str | None = None
    headers: dict[str, str] = Field(default_factory=dict)


class WebConfig(BaseModel):
    """页面 E2E 入口配置。"""

    model_config = ConfigDict(extra="forbid")

    base_url: str | None = None
    timeout_ms: int = Field(gt=0, default=15_000)


class DbConnection(BaseModel):
    """单个数据库连接配置（只读断言用）。"""

    model_config = ConfigDict(extra="forbid")

    dsn: str = Field(min_length=1)
    read_only: bool = True
    timeout_seconds: float = Field(gt=0, default=5)


class DbConfig(BaseModel):
    """数据库连接集合。"""

    model_config = ConfigDict(extra="forbid")

    connections: dict[str, DbConnection] = Field(default_factory=dict)


class DataConfig(BaseModel):
    """数据域与基线数据配置。"""

    model_config = ConfigDict(extra="forbid")

    prefix: str = Field(min_length=1)
    tenant_id: str | None = None
    org_id: str | None = None
    baseline: dict[str, Any] = Field(default_factory=dict)
    cleanup: bool = True


class Account(BaseModel):
    """单个账号凭据（从环境变量注入）。"""

    model_config = ConfigDict(extra="forbid")

    username: str | None = None
    password: str | None = None
    token: str | None = None


class AuthConfig(BaseModel):
    """账号池与登录策略配置。"""

    model_config = ConfigDict(extra="forbid")

    strategy: str = "password"
    default_account: str | None = None
    accounts: dict[str, Account] = Field(default_factory=dict)


class ExternalService(BaseModel):
    """外部服务 / mock 服务配置。"""

    model_config = ConfigDict(extra="forbid")

    base_url: str | None = None
    mode: Literal["real", "mock", "sandbox"] = "real"
    options: dict[str, Any] = Field(default_factory=dict)


class Capabilities(BaseModel):
    """环境能力开关（测试门控）。"""

    model_config = ConfigDict(extra="forbid")

    db_assertions: bool = False
    write_ops: bool = True
    e2e: bool = False
    sms: bool = True
    captcha_bypass: bool = True
    file_upload: bool = True
    custom: dict[str, bool] = Field(default_factory=dict)

    def has(self, name: str) -> bool:
        """返回能力是否开启；未声明的能力直接报错。"""
        if name in self.custom:
            return self.custom[name]
        if name not in KNOWN_CAPABILITIES:
            raise KeyError(f"未声明的能力 {name!r}；自定义能力请加到 capabilities.custom")
        return bool(getattr(self, name))

    def enabled(self) -> list[str]:
        """返回当前开启的能力名列表（报告 / 日志用）。"""
        fixed = [name for name in KNOWN_CAPABILITIES if getattr(self, name)]
        return fixed + [name for name, value in self.custom.items() if value]


class LimitsConfig(BaseModel):
    """并发与限流配置。"""

    model_config = ConfigDict(extra="forbid")

    max_parallel: int = Field(ge=1, default=4)
    request_rate_per_second: float = Field(ge=0, default=0)


class EnvConfig(BaseModel):
    """单个环境的完整配置。"""

    model_config = ConfigDict(extra="forbid")

    name: str
    http: HttpConfig
    web: WebConfig = Field(default_factory=WebConfig)
    db: DbConfig = Field(default_factory=DbConfig)
    data: DataConfig
    auth: AuthConfig = Field(default_factory=AuthConfig)
    external: dict[str, ExternalService] = Field(default_factory=dict)
    capabilities: Capabilities = Field(default_factory=Capabilities)
    limits: LimitsConfig = Field(default_factory=LimitsConfig)

    @model_validator(mode="after")
    def _validate_cross(self) -> EnvConfig:
        if self.capabilities.e2e and not self.web.base_url:
            raise ValueError("capabilities.e2e=true 时必须配置 web.base_url")
        if self.capabilities.db_assertions and not self.db.connections:
            raise ValueError("capabilities.db_assertions=true 时必须配置 db.connections")
        if self.auth.default_account and self.auth.default_account not in self.auth.accounts:
            raise ValueError(f"auth.default_account={self.auth.default_account!r} 不在 accounts 中")
        return self


def _deep_merge(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in overlay.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def _interpolate(value: Any, missing: set[str]) -> Any:
    if isinstance(value, dict):
        return {key: _interpolate(item, missing) for key, item in value.items()}
    if isinstance(value, list):
        return [_interpolate(item, missing) for item in value]
    if not isinstance(value, str):
        return value

    def replace(match: re.Match[str]) -> str:
        name, default = match.group(1), match.group(2)
        current = os.getenv(name)
        if current:
            return current
        if default is not None:
            return default
        missing.add(name)
        return ""

    return _VAR.sub(replace, value)


def _load_yaml(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        raise ConfigError(f"无法读取 {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(f"{path} 顶层必须是映射")
    return data


def _single_env(env_name: str | None) -> EnvConfig:
    """无 environments.yaml 时的单环境回退：保持旧 APP_API_BASE_URL 用法。"""
    db_dsn = os.getenv("APP_DB_URL")
    return EnvConfig(
        name=env_name or os.getenv("TEST_ENV") or "local",
        http=HttpConfig(base_url=os.getenv("APP_API_BASE_URL") or "http://localhost:8080"),
        db=DbConfig(connections={"main": DbConnection(dsn=db_dsn)} if db_dsn else {}),
        data=DataConfig(prefix=os.getenv("APP_DATA_PREFIX") or "at_"),
        capabilities=Capabilities(db_assertions=bool(db_dsn)),
    )


def load_env_config(env_name: str | None = None) -> EnvConfig:
    """按环境名加载并校验配置；无 environments.yaml 时回退单环境。"""
    if not ENV_FILE.exists():
        return _single_env(env_name)

    raw = _load_yaml(ENV_FILE)
    environments = raw.get("environments") or {}
    if not isinstance(environments, dict) or not environments:
        raise ConfigError("config/environments.yaml 缺 environments")

    name = env_name or os.getenv("TEST_ENV") or raw.get("default") or "local"
    if name not in environments:
        raise ConfigError(f"未知环境 {name!r}；可选：{', '.join(sorted(environments))}")
    protected = raw.get("protected") or []
    if not isinstance(protected, list):
        raise ConfigError("protected 必须是列表")
    if name in protected and os.getenv("ALLOW_PROTECTED_ENV") != "1":
        raise ConfigError(f"{name} 是受保护环境；确认只读后设 ALLOW_PROTECTED_ENV=1 再跑")

    defaults = raw.get("defaults") or {}
    current = environments[name] or {}
    if not isinstance(defaults, dict) or not isinstance(current, dict):
        raise ConfigError("defaults 与环境块必须是映射")
    merged = _deep_merge(defaults, current)
    local_file = CONFIG_DIR / f"environments.{name}.local.yaml"
    if local_file.exists():
        merged = _deep_merge(merged, _load_yaml(local_file))
    merged["name"] = name

    missing: set[str] = set()
    merged = _interpolate(merged, missing)
    if missing:
        raise ConfigError(f"环境 {name!r} 缺少环境变量：{', '.join(sorted(missing))}")

    try:
        return EnvConfig.model_validate(merged)
    except ValidationError as exc:
        raise ConfigError(f"环境 {name!r} 配置不合法：\n{exc}") from exc
