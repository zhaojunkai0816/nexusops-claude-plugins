#!/usr/bin/env bash
# playwright-lint.sh —— autotest lint 手动 CLI 入口（规则包在本插件 rules/）。
#
# 用法：bash playwright-lint.sh <file|dir>...
# 退出码：0=干净或仅 W 提醒；1=有 B 红线或 CLI 不可用。
set -uo pipefail
bin="${NEXUSOPS_RULES_BIN:-nexusops-plugins}"
if ! command -v "$bin" >/dev/null 2>&1; then
  echo "nexusops-plugins CLI 不可用：按 PREREQUISITES.md 安装，或设 NEXUSOPS_RULES_BIN" >&2
  exit 1
fi
dir="$(cd "$(dirname "$0")" && pwd)"
exec "$bin" lint --stack playwright "$@"
