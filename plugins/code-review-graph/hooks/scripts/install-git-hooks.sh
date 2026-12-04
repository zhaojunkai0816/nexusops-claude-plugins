#!/usr/bin/env bash
# install-git-hooks.sh —— CRG post-commit hook 安装器启动器。
#
# 逻辑在 ../../scripts/install-git-hooks.py（配置经 nexusops-plugins CLI 读取，
# 本脚本不解析 YAML）。此处只做解释器解析链：python3 → python → py，
# 逐个 --version 探测（跳过 WindowsApps 商店 stub）。
#
# 用法：bash install-git-hooks.sh [--yes] [--dry-run]
#   --yes      跳过确认（/code-review-graph:setup 非交互调用）
#   --dry-run  只列将安装的仓库，不落盘
#
# 退出码沿用安装器：0 成功 / 1 配置缺失、CLI 不可用或有仓库安装失败。

set -uo pipefail

dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" 2>/dev/null && pwd)" || exit 1
target="$dir/../../scripts/install-git-hooks.py"

if [ ! -f "$target" ]; then
  echo "找不到安装器：$target。插件安装不完整，重装插件后重试。"
  exit 1
fi

for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    exec "$cand" "$target" "$@"
  fi
done

echo "未找到 python（需 python3 / python / py 任一在 PATH）。"
exit 1