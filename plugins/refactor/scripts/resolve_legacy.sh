#!/usr/bin/env bash
# resolve_legacy.sh —— 老仓路径解析器（refactor 插件）
#
# 用法:
#   resolve_legacy.sh <KEY> <fallback仓库名> [项目根]
#
# 行为（与配置载体规范一致，见 nexusops-plugins 仓 .claude/rules/plugin-config.md）:
#   1. 环境变量 $KEY 非空且路径存在 → 输出该路径（绝对路径一行），exit 0
#   2. 读 <项目根>/project.local.yaml 的 nexusops.env.KEY（YAML 由 python3+pyyaml
#      解析，bash 不解析 YAML），路径存在 → 输出，exit 0
#   3. 旧载体回退：<项目根>/project.local 的 `KEY=path` 行（迁移期兼容），路径存在 → 输出
#   4. KEY 缺失/为空/路径不存在 → 回退 <项目根>/../<fallback仓库名>，存在 → 输出，exit 0
#   5. 都解析不到 → stderr 一行原因，exit 1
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

# 2) 机器私有配置 project.local.yaml 的 nexusops.env（YAML 由 python3+pyyaml 解析）
YAML_FILE="${ROOT}/project.local.yaml"
if [[ -f "$YAML_FILE" ]]; then
  py_bin=""
  for cand in python3 python py; do
    if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
      py_bin="$cand"
      break
    fi
  done
  if [[ -n "$py_bin" ]]; then
    val="$("$py_bin" - "$KEY" "$YAML_FILE" <<'PYEOF' 2>/dev/null || true
import sys

try:
    import yaml
except Exception:
    sys.exit(0)
try:
    with open(sys.argv[2], encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
except Exception:
    sys.exit(0)
nexusops = data.get("nexusops") if isinstance(data, dict) else None
env = nexusops.get("env") if isinstance(nexusops, dict) else None
if isinstance(env, dict) and sys.argv[1] in env:
    print(str(env[sys.argv[1]]))
PYEOF
)"
    val="${val//$'\r'/}"
    val="${val#"${val%%[![:space:]]*}"}"
    val="${val%"${val##*[![:space:]]}"}"
    if [[ -n "$val" ]]; then
      emit_if_dir "$val" "$YAML_FILE"
    fi
  fi
fi

# 3) 旧载体回退：project.local 的 KEY=path（KEY=value，迁移期兼容）
ENV_FILE="${ROOT}/project.local"
if [[ -f "$ENV_FILE" ]]; then
  while IFS= read -r line || [[ -n "$line" ]]; do
    line="${line%$'\r'}"
    [[ "$line" =~ ^[[:space:]]*# ]] && continue
    [[ -z "${line//[[:space:]]/}" ]] && continue
    if [[ "$line" =~ ^[[:space:]]*${KEY}[[:space:]]*=(.*)$ ]]; then
      val="${BASH_REMATCH[1]}"
      val="${val#"${val%%[![:space:]]*}"}"
      val="${val%"${val##*[![:space:]]}"}"
      # 去掉成对引号
      if [[ "$val" =~ ^\"(.*)\"$ ]] || [[ "$val" =~ ^\'(.*)\'$ ]]; then
        val="${BASH_REMATCH[1]}"
      fi
      if [[ -n "$val" ]]; then
        emit_if_dir "$val" "$ENV_FILE"
      fi
      break  # KEY 存在但值为空 → 落到回退
    fi
  done < "$ENV_FILE"
fi

# 4) 回退同级目录
CAND="${ROOT}/../${FALLBACK}"
if [[ -d "$CAND" ]]; then
  (cd "$CAND" && pwd)
  exit 0
fi

echo "resolve_legacy: ${KEY} 未配置，回退路径也不存在: ${CAND}" >&2
exit 1
