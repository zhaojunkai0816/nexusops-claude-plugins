#!/usr/bin/env bash
# playwright-stop-review.sh —— autotest Stop 收尾复查入口（Claude Code / ZCode 共用）。
#
# 只做解释器解析链 + exec Node 适配器；宿主协议互译与 CLI 调用全在 autotest-cli-hook.mjs。
# nexusops-plugins env 提供（project.yaml/project.local.yaml 的 nexusops.env） PLAYWRIGHT_LINT_FAILURE_MODE 等机器私有配置；Node 缺失静默 exit 0（失败静默红线）。
set -uo pipefail

# Stop 早退：本轮没有本栈相关扩展名的改动时，不启动 env/node/CLI。
# git 不可用或非 git 仓库时继续走原链路（保持原行为）。
if changed="$(git -C "$PWD" status --porcelain 2>/dev/null)"; then
  printf '%s\n' "$changed" | grep -Eq '\.(ts|tsx|js|jsx|mjs|cjs)($|")' || exit 0
fi
dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
# 配置统一走 nexusops-plugins env（YAML 由 CLI 解析，bash 不解析 YAML）；CLI 缺失静默跳过。
rules_bin="${NEXUSOPS_RULES_BIN:-}"
[ -n "$rules_bin" ] || rules_bin="$(command -v nexusops-plugins 2>/dev/null || true)"
if [ -n "$rules_bin" ]; then
  # set -a：env 输出是 KEY='value' 赋值（无 export），不自动导出的话 Node 引擎读不到配置
  set -a
  eval "$("$rules_bin" env 2>/dev/null)" || true
  set +a
  export NEXUSOPS_RULES_BIN="${NEXUSOPS_RULES_BIN:-$rules_bin}"
fi
node_bin=""
for cand in node node.exe; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    node_bin="$cand"
    break
  fi
done
[ -n "$node_bin" ] || exit 0
exec "$node_bin" "${dir}/autotest-cli-hook.mjs" stop playwright
