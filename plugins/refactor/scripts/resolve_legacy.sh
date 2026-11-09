#!/usr/bin/env bash
# resolve_legacy.sh —— 老仓路径解析器（refactor 插件）
#
# 用法:
#   resolve_legacy.sh <KEY> <fallback仓库名> [项目根]
#
# 行为（与团队 workspace.local 约定逐字一致）:
#   1. 读 <项目根>/workspace.local，找 `KEY=path` 行（跳过 # 注释行与空行），
#      KEY 非空且路径存在 → 输出该路径（绝对路径一行），exit 0
#   2. KEY 缺失/为空/路径不存在 → 回退 <项目根>/../<fallback仓库名>，存在 → 输出，exit 0
#   3. 都解析不到 → stderr 一行原因，exit 1
#
# workspace.local 格式约定: `KEY=path` 纯行，无引号、无行尾注释；KEY 命名
#   <前缀>_REPO_<仓库名大写>（如 PCX_REPO_PTY_PCX）；模板 workspace.local.example
#   （或 workspace.example）进 git，本体被 .gitignore 的 *.local 规则忽略。
#
# 退出码:
#   0 解析成功（stdout = 绝对路径一行）
#   1 参数缺失 / KEY 与回退都解析不到（stderr 带原因）
#   2 用法错误
#
# 本脚本是工具脚本（agent/命令主动调用、按结果决策），失败如实报错——
# 不适用 hook 的静默红线。
set -uo pipefail

KEY="${1:-}"
FALLBACK="${2:-}"
ROOT="${3:-$PWD}"

if [[ -z "$KEY" || -z "$FALLBACK" ]]; then
  echo "用法: resolve_legacy.sh <KEY> <fallback仓库名> [项目根]" >&2
  exit 2
fi

if [[ ! -d "$ROOT" ]]; then
  echo "resolve_legacy: 项目根不存在: $ROOT" >&2
  exit 1
fi

ENV_FILE="${ROOT}/workspace.local"

if [[ -f "$ENV_FILE" ]]; then
  while IFS= read -r line || [[ -n "$line" ]]; do
    line="${line%$'\r'}"
    # 跳过注释行与空行
    [[ "$line" =~ ^[[:space:]]*# ]] && continue
    [[ -z "${line//[[:space:]]/}" ]] && continue
    # 匹配 KEY= （KEY 为 SCREAMING_SNAKE，正则安全）
    if [[ "$line" =~ ^[[:space:]]*${KEY}[[:space:]]*=(.*)$ ]]; then
      val="${BASH_REMATCH[1]}"
      # 去两端空白（约定不写引号；写了引号按原样处理，路径不存在会如实报错）
      val="${val#"${val%%[![:space:]]*}"}"
      val="${val%"${val##*[![:space:]]}"}"
      if [[ -n "$val" ]]; then
        if [[ -d "$val" ]]; then
          (cd "$val" && pwd)
          exit 0
        fi
        echo "resolve_legacy: ${KEY} 指向的路径不存在: ${val}（检查 ${ENV_FILE}）" >&2
        exit 1
      fi
      # KEY 存在但值为空 → 落到回退逻辑
      break
    fi
  done < "$ENV_FILE"
fi

CAND="${ROOT}/../${FALLBACK}"
if [[ -d "$CAND" ]]; then
  (cd "$CAND" && pwd)
  exit 0
fi

echo "resolve_legacy: ${KEY} 未配置，回退路径也不存在: ${CAND}" >&2
exit 1
