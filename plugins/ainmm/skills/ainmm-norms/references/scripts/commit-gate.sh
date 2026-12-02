#!/usr/bin/env bash
# 提交门禁薄入口（pre-commit）：规则实现在 nexusops-plugins CLI（`commit` 单一命令）。
# 缺省跑「凭据 security-credential-* + 提交纪律 commit-*」（扫暂存区）——敏感信息禁令的 staged-diff 面由 security-credential-* 兜底，
# 注释行一并命中；提交信息面由 commit-msg 的 check-ai-signature.sh（`commit --message-file`）覆盖。
# CLI 缺失时如实提示并放行（不因工具缺失卡住提交；按 PREREQUISITES.md 安装）。
#
# 接入方式：
#   前端（husky 管理）：.husky/pre-commit 加 `bash scripts/commit-gate.sh`
#   无 npm 仓库：.git/hooks/pre-commit 追加一行 `bash scripts/commit-gate.sh`
#
# 用法: commit-gate.sh（无参数；strict 拦截语义见 CLI --failure-mode）
set -uo pipefail
bin="${NEXUSOPS_RULES_BIN:-nexusops-plugins}"
if ! command -v "$bin" >/dev/null 2>&1; then
  echo "⚠ nexusops-plugins CLI 不可用，提交门禁已跳过（按 PREREQUISITES.md 安装，或设 NEXUSOPS_RULES_BIN）" >&2
  exit 0
fi

# docs 索引漂移兜底：会话内的自动刷新由 ainmm 插件 PostToolUse hook 负责，
# 这里拦删除（rm 不触发 hook）与人手改两类盲区。仅当 ainmm 插件根可定位
# （CLAUDE_PLUGIN_ROOT）且项目有 docs/README.md 生成段时生效；无知识库 /
# 无索引段一律放行（--check 对无索引段 exit 0）。
docs_tool="${CLAUDE_PLUGIN_ROOT:-}/scripts/knowledge-docs.py"
if [ -f "docs/README.md" ] && [ -f "$docs_tool" ]; then
  python_bin=""
  for candidate in python3 python py; do
    if command -v "$candidate" >/dev/null 2>&1 && "$candidate" --version >/dev/null 2>&1; then
      python_bin="$candidate"
      break
    fi
  done
  if [ -n "$python_bin" ] && ! "$python_bin" "$docs_tool" index --check >/dev/null 2>&1; then
    echo "✗ docs/README.md 索引与文档不一致：先跑 $python_bin \"$docs_tool\" index 刷新，再提交" >&2
    exit 1
  fi
fi

exec "$bin" commit
