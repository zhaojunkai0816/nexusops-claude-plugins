#!/usr/bin/env bash
# crg-post-update.sh —— PostToolUse hook：读配置路由到对应仓库做 CRG 增量更新
#
# 读 .claude/code-review-graph.yaml 配置（纯 YAML，Python pyyaml 解析），按 mode 路由：
# - single：编辑文件在 repo_root 下 → update --repo <repo_root>
# - multi：编辑文件按路径前缀匹配 workspace_root/repos[i] → update 该子仓库
#
# 配置缺失 / disabled / 不命中 → 静默退出，不阻塞 Claude 编辑操作。
#
# 配置文件格式（.claude/code-review-graph.yaml，不进 git）：
#   enabled: true
#   mode: multi                          # single | multi
#   workspace_root: /path/to/workspace   # multi：repos 子目录父路径
#   repos:                               # multi：子目录名列表
#     - repo-a
#     - repo-b
#   repo_root: /path/to/repo             # single：唯一仓库根
#
# 用 Python pyyaml 解析（比 bash sed/awk 解析 YAML 稳，避免多行列表缩进坑）。

set -uo pipefail

# 配置文件路径（相对项目根，Claude 启动 cwd 是项目根）
CONFIG_FILE=".claude/code-review-graph.yaml"

# 配置文件不存在 → 未配置，静默退出
if [[ ! -f "$CONFIG_FILE" ]]; then
  exit 0
fi

# Python 解析 YAML：输出 "enabled|mode|workspace_root|repo_root"，repos 多行输出
# 任何异常（YAML 语法错、文件读不了）→ Python 静默退出 1 → bash 整体静默退出
PARSED=$(python3 -c "
import yaml, sys
try:
    c = yaml.safe_load(open('$CONFIG_FILE'))
except Exception:
    sys.exit(1)
if not c or c.get('enabled') is not True:
    sys.exit(1)
print(c.get('enabled', False))
print(c.get('mode', ''))
print(c.get('workspace_root', '') or '')
print(c.get('repo_root', '') or '')
for r in (c.get('repos') or []):
    print(r)
" 2>/dev/null) || exit 0

# 解析 Python 输出：前 4 行是标量，其后是 repos 列表
ENABLED=$(echo "$PARSED" | sed -n '1p')
MODE=$(echo "$PARSED" | sed -n '2p')
WORKSPACE_ROOT=$(echo "$PARSED" | sed -n '3p')
REPO_ROOT=$(echo "$PARSED" | sed -n '4p')
REPOS=$(echo "$PARSED" | sed -n '5,$p')

# enabled 校验（Python 已判，双保险）
if [[ "$ENABLED" != "True" ]]; then
  exit 0
fi

# 读 stdin（PostToolUse payload JSON）
input=$(cat)

# 校验 tool_name（matcher 已限 Edit|Write|MultiEdit，双保险）
tool_name=$(echo "$input" | jq -r '.tool_name // empty' 2>/dev/null)
if [[ "$tool_name" != "Edit" && "$tool_name" != "Write" && "$tool_name" != "MultiEdit" ]]; then
  exit 0
fi

# 取 file_path
file_path=$(echo "$input" | jq -r '.tool_input.file_path // empty' 2>/dev/null)
if [[ -z "$file_path" ]]; then
  exit 0
fi

# 按 mode 路由
matched_repo=""
if [[ "$MODE" == "single" ]]; then
  # 单仓库模式：校验 file_path 在 repo_root 下
  if [[ -n "$REPO_ROOT" && "$file_path" == "$REPO_ROOT"/* ]]; then
    matched_repo="${REPO_ROOT%/}"
  fi
elif [[ "$MODE" == "multi" ]]; then
  # 多仓库模式：拼 workspace_root + repos[i] 前缀匹配
  if [[ -n "$WORKSPACE_ROOT" ]]; then
    WORKSPACE_ROOT="${WORKSPACE_ROOT%/}"
    while IFS= read -r repo_name; do
      [[ -z "$repo_name" ]] && continue
      repo_prefix="${WORKSPACE_ROOT}/${repo_name}/"
      if [[ "$file_path" == "$repo_prefix"* ]]; then
        matched_repo="${WORKSPACE_ROOT}/${repo_name}"
        break
      fi
    done <<< "$REPOS"
  fi
fi

# 不命中 → 静默退出（交给 daemon 兜底）
if [[ -z "$matched_repo" ]]; then
  exit 0
fi

# 增量更新该仓库图谱。stderr 静默 + || true 兜底，绝不阻塞编辑操作
code-review-graph update --skip-flows --repo "$matched_repo" >/dev/null 2>&1 || true

exit 0