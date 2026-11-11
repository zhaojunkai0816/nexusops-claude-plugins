#!/usr/bin/env bash
# doctor-env.sh —— SessionStart 环境体检入口（Claude Code / ZCode 共用）。
#
# 只做解释器解析链 + exec Node 适配器；CLI 调用与宿主协议互译全在 doctor-env.mjs。
# project.local 可配 NEXUSOPS_RULES_BIN（指定 CLI 绝对路径）与 AINMM_DOCTOR_ENV_ENABLED=0
# （关闭本体检）；Node 缺失静默 exit 0（失败静默红线）。
set -uo pipefail
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
root_dir="${CLAUDE_PROJECT_DIR:-${ZCODE_PROJECT_DIR:-$PWD}}"
if [ -f "$root_dir/project.local" ]; then
  set -a
  . "$root_dir/project.local" 2>/dev/null || true
  set +a
fi
case "${AINMM_DOCTOR_ENV_ENABLED:-1}" in
  0|false|FALSE) exit 0 ;;
esac
node_bin=""
for cand in node node.exe; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    node_bin="$cand"
    break
  fi
done
[ -n "$node_bin" ] || exit 0
exec "$node_bin" "${dir}/doctor-env.mjs"
