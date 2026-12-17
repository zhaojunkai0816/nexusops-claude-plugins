#!/usr/bin/env bash
# resolve_legacy.sh —— 老仓路径解析器（refactor 插件）
#
# 用法:
#   resolve_legacy.sh <KEY> <fallback仓库名> [项目根]
#
# 行为（与配置载体规范一致，见 nexusops-plugins 仓 .claude/rules/plugin-development.md）:
#   1. 环境变量 $KEY 非空且路径存在 → 输出该路径（绝对路径一行），exit 0
#   2. 读 <项目根>/project.local.yaml 的 nexusops.env.KEY（统一由 nexusops-plugins CLI
#      解析，bash 不解析 YAML），路径存在 → 输出，exit 0
#   3. KEY 缺失/为空/路径不存在 → 回退 <项目根>/../<fallback仓库名>，存在 → 输出，exit 0
#   4. 都解析不到 → stderr 一行原因，exit 1
#
# 约定: 机器私有配置收口 project.local.yaml（nexusops.env 分节 KEY→value，gitignore；
#   模板 project.example.yaml 进 git）。KEY 命名 REPO_<仓库名大写>（如 REPO_PTY_PCX），
#   不加组织/品牌前缀。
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

emit_if_dir() {
  local val="$1" source="$2"
  [[ -n "$val" ]] || return 1
  if [[ -d "$val" ]]; then
    (cd "$val" && pwd)
    exit 0
  fi
  echo "resolve_legacy: ${KEY} 指向的路径不存在: ${val}（检查 ${source}）" >&2
  exit 1
}

# 1) 环境变量（agent 在 Bash 里 eval "$(nexusops-plugins env)" 后天然可用）
if [[ -n "${!KEY:-}" ]]; then
  emit_if_dir "${!KEY}" "环境变量 ${KEY}"
fi

# 2) 机器私有配置 project.local.yaml 的 nexusops.env（统一由 CLI 解析 YAML）
cli_bin="${NEXUSOPS_RULES_BIN:-nexusops-plugins}"
if command -v "$cli_bin" >/dev/null 2>&1 || [[ -x "$cli_bin" ]]; then
  val="$(cd "$ROOT" && "$cli_bin" config "env.${KEY}" 2>/dev/null || true)"
  val="${val//$'\r'/}"
  val="${val#"${val%%[![:space:]]*}"}"
  val="${val%"${val##*[![:space:]]}"}"
  if [[ -n "$val" ]]; then
    emit_if_dir "$val" "project.local.yaml（nexusops.env.${KEY}）"
  fi
fi

# 3) 回退同级目录
CAND="${ROOT}/../${FALLBACK}"
if [[ -d "$CAND" ]]; then
  (cd "$CAND" && pwd)
  exit 0
fi

echo "resolve_legacy: ${KEY} 未配置，回退路径也不存在: ${CAND}" >&2
exit 1