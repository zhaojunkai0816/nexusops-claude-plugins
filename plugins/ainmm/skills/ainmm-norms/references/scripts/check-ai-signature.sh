#!/usr/bin/env bash
# 校验 commit message 无 AI 署名 trailer（规范禁止，见 ainmm-norms references/general.md「commit 禁 AI 署名」）。
# LLM 遵守规范是第一道防线，本脚本是提交前兜底——Cursor 等环境会在 git commit 时自动注入 Co-Authored-By，
# 脚本先剥掉主流 AI 身份的 trailer 再检查，保证落库 message 无 AI 署名。
# AI 身份关键词清单只在此处维护，各仓库 commit-msg hook 薄调用本脚本。
#
# 与 check-version-freeze.sh / check-pom-version-sync.sh（pre-commit）不同，本脚本挂 commit-msg hook
# （只有 commit-msg 拿得到 commit message 文件路径）。
#
# 接入方式：
#   前端（husky 管理）：.husky/commit-msg 加 `bash scripts/check-ai-signature.sh "$1"`
#   无 npm 仓库：.git/hooks/commit-msg 追加一行 `bash scripts/check-ai-signature.sh "$1"`（文件可执行；
#     core.hooksPath 已设则加到该目录的 hook。.git/hooks 不进版本库，重克隆重跑一次接入即可）
#
# 版本文件自动识别：无（纯文本检查，跨栈通用）
# 项目侧把本文件复制到 scripts/check-ai-signature.sh 即可。
#
# 用法: check-ai-signature.sh <commit-msg 文件>
set -euo pipefail

msg_file="${1:?用法: check-ai-signature.sh <commit-msg 文件>}"

# 剥掉自动注入的 AI Co-Authored-By trailer。用临时文件代替 sed -i（BSD/GNU sed 的 -i 语法不兼容：
# BSD 要 `sed -i ''`、GNU 要 `sed -i`，写死任一端在另一端都报错）。
tmp_file="$(mktemp)" || exit 1
trap 'rm -f "$tmp_file"' EXIT
sed -E '/^[[:space:]]*[Cc]o-[Aa]uthored-[Bb]y:[[:space:]]*(Cursor|Claude|Copilot|Codex)[[:space:]]*</d' "$msg_file" > "$tmp_file"
cat "$tmp_file" > "$msg_file"

# 已知 AI 编程工具的署名身份（小写子串匹配，覆盖主流 bot 邮箱/名称）
ai_identity='claude|anthropic|cursor|copilot|codex|openai|chatgpt|gemini|devin|aider|cline|windsurf|kilo|codeium|sourcegraph|grok|deepseek|qwen|kimi|trae'

if grep -inE "^[[:space:]]*co-authored-by:.*(${ai_identity})" "$msg_file" >/dev/null; then
  echo "❌ commit message 含 AI 署名 trailer（Co-Authored-By <AI 身份>），规范禁止，请删除后重提" >&2
  exit 1
fi

if grep -inE 'generated[ -]?with|generated-by:|🤖' "$msg_file" >/dev/null; then
  echo "❌ commit message 含 AI 署名标记（Generated with / Generated-by / 🤖），规范禁止，请删除后重提" >&2
  exit 1
fi
