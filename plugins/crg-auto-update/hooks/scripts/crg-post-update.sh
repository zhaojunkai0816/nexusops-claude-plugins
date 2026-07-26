#!/usr/bin/env bash
# crg-post-update.sh —— PostToolUse hook：读配置路由到对应仓库做 CRG 增量更新
#
# 读 .claude/crg-auto-update.local.md 配置（YAML frontmatter），按 mode 路由：
# - single：编辑文件在 repo_root 下 → update --repo <repo_root>
# - multi：编辑文件按路径前缀匹配 workspace_root/repos[i] → update 该子仓库
#
# 配置缺失 / disabled / 不命中 → 静默退出，不阻塞 Claude 编辑操作。
#
# 配置文件格式（.claude/crg-auto-update.local.md，不进 git）：
#   ---
#   enabled: true
#   mode: multi                          # single | multi
#   workspace_root: /path/to/workspace   # multi：repos 子目录父路径
#   repos:                               # multi：子目录名列表（多行 YAML）
#     - repo-a
#     - repo-b
#   repo_root: /path/to/repo             # single：唯一仓库根
#   ---

set -uo pipefail

# 配置文件路径（相对项目根，Claude 启动 cwd 是项目根）
SETTINGS_FILE=".claude/crg-auto-update.local.md"

# 配置文件不存在 → 未配置，静默退出
if [[ ! -f "$SETTINGS_FILE" ]]; then
  exit 0
fi

# 解析 YAML frontmatter（--- 之间）
FRONTMATTER=$(sed -n '/^---$/,/^---$/{ /^---$/d; p; }' "$SETTINGS_FILE")

# enabled 字段：非 true 则静默退出
ENABLED=$(echo "$FRONTMATTER" | grep '^enabled:' | sed 's/enabled: *//' | sed 's/^"\(.*\)"$/\1/')
if [[ "$ENABLED" != "true" ]]; then
  exit 0
fi

# mode 字段
MODE=$(echo "$FRONTMATTER" | grep '^mode:' | sed 's/mode: *//' | sed 's/^"\(.*\)"$/\1/')

# 读 stdin（PostToolUse payload JSON）
input=$(cat)

# 校验 tool_name（matcher 已限 Edit|Write，双保险）
tool_name=$(echo "$input" | jq -r '.tool_name // empty' 2>/dev/null)
if [[ "$tool_name" != "Edit" && "$tool_name" != "Write" ]]; then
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
  # 单仓库模式：取 repo_root，校验 file_path 在其下
  REPO_ROOT=$(echo "$FRONTMATTER" | grep '^repo_root:' | sed 's/repo_root: *//' | sed 's/^"\(.*\)"$/\1/')
  if [[ -n "$REPO_ROOT" && "$file_path" == "$REPO_ROOT"/* ]]; then
    matched_repo="${REPO_ROOT%/}"
  fi
elif [[ "$MODE" == "multi" ]]; then
  # 多仓库模式：取 workspace_root + repos 列表，拼前缀匹配
  WORKSPACE_ROOT=$(echo "$FRONTMATTER" | grep '^workspace_root:' | sed 's/workspace_root: *//' | sed 's/^"\(.*\)"$/\1/')
  # 解析多行 YAML 列表（repos: 下以 "- " 开头的行）
  if [[ -n "$WORKSPACE_ROOT" ]]; then
    WORKSPACE_ROOT="${WORKSPACE_ROOT%/}"
    while IFS= read -r repo_name; do
      [[ -z "$repo_name" ]] && continue
      repo_prefix="${WORKSPACE_ROOT}/${repo_name}/"
      if [[ "$file_path" == "$repo_prefix"* ]]; then
        matched_repo="${WORKSPACE_ROOT}/${repo_name}"
        break
      fi
    done < <(echo "$FRONTMATTER" | awk '/^repos:[[:space:]]*$/{f=1;next} f&&/^[[:space:]]+- /{gsub(/^[[:space:]]+- /,"");gsub(/[[:space:]]*$/,"");print;next} f&&/^[^[:space:]]/{f=0}')
  fi
fi

# 不命中 → 静默退出（交给 daemon 兜底）
if [[ -z "$matched_repo" ]]; then
  exit 0
fi

# 增量更新该仓库图谱。stderr 静默 + || true 兜底，绝不阻塞编辑操作
code-review-graph update --skip-flows --repo "$matched_repo" >/dev/null 2>&1 || true

exit 0
