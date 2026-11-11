#!/usr/bin/env bash
# 校验 commit message 无 AI 署名 trailer（规范禁止，见 ainmm-norms references/general.md「commit 禁 AI 署名」）。
# 规则实现（身份关键词清单唯一维护点）在 nexusops-rules CLI：
#   `nexusops-rules commit --message-file "$1" --fix`——先剥自动注入的 Co-Authored-By，再拦残留署名。
# 本脚本只是 commit-msg 钩子的薄入口：CLI 缺失时如实提示并放行（不因工具缺失卡住提交）。
#
# 接入方式：
#   前端（husky 管理）：.husky/commit-msg 加 `bash scripts/check-ai-signature.sh "$1"`
#   无 npm 仓库：.git/hooks/commit-msg 追加一行 `bash scripts/check-ai-signature.sh "$1"`
#
# 用法: check-ai-signature.sh <commit-msg 文件>
set -uo pipefail
msg_file="${1:?用法: check-ai-signature.sh <commit-msg 文件>}"
bin="${NEXUSOPS_RULES_BIN:-nexusops-rules}"
if ! command -v "$bin" >/dev/null 2>&1; then
  echo "⚠ nexusops-rules CLI 不可用，AI 署名检查已跳过（按 PREREQUISITES.md 安装，或设 NEXUSOPS_RULES_BIN）" >&2
  exit 0
fi
exec "$bin" commit --message-file "$msg_file" --fix
