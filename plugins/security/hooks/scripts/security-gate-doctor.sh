#!/usr/bin/env bash
# security-gate-doctor.sh —— Git 门禁引擎健康探测（SessionStart，Claude Code / ZCode 共用）。
#
# 兜底自身的兜底：git-gate 适配器在 nexusops-rules CLI / Node 缺失时按 failureMode（open 默认）
# 静默放行——本探测在会话起点一次性告知「Git 门禁空转」，避免用户误以为提交/推送有检查。
# 已就绪静默 exit 0；缺依赖经 additionalContext 提示一次；永不阻塞、不写 stderr（失败静默红线）。
set -uo pipefail
# 24h 就绪缓存：CLI/node 可用性同机复用，避免每个栈 doctor 重复跑 env/node 探测。
doctor_cache="${HOME:-}/.nexusops/state/doctor-ready"
if [ -n "${HOME:-}" ] && [ -f "$doctor_cache" ] &&
  [ -n "$(find "$doctor_cache" -mmin -1440 -print -quit 2>/dev/null)" ]; then
  cached_bin="${NEXUSOPS_RULES_BIN:-nexusops-rules}"
  if { command -v "$cached_bin" >/dev/null 2>&1 || command -v "${cached_bin}.cmd" >/dev/null 2>&1; } &&
    { command -v node >/dev/null 2>&1 || command -v node.exe >/dev/null 2>&1; }; then
    exit 0
  fi
fi

# 配置统一走 nexusops-rules env（YAML 由 CLI 解析，bash 不解析 YAML）；CLI 缺失静默跳过。
rules_bin="${NEXUSOPS_RULES_BIN:-}"
[ -n "$rules_bin" ] || rules_bin="$(command -v nexusops-rules 2>/dev/null || true)"
if [ -n "$rules_bin" ]; then
  eval "$("$rules_bin" env 2>/dev/null)" || true
  export NEXUSOPS_RULES_BIN="${NEXUSOPS_RULES_BIN:-$rules_bin}"
fi
bin="${NEXUSOPS_RULES_BIN:-nexusops-rules}"
node_ok=0
for cand in node node.exe; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    node_ok=1
    break
  fi
done
cli_ok=0
if command -v "$bin" >/dev/null 2>&1 || command -v "${bin}.cmd" >/dev/null 2>&1; then
  cli_ok=1
fi
if [ "$cli_ok" = 1 ] && [ "$node_ok" = 1 ]; then
  if [ -n "${HOME:-}" ]; then
    mkdir -p "${HOME}/.nexusops/state" 2>/dev/null || true
    : > "${HOME}/.nexusops/state/doctor-ready" 2>/dev/null || true
  fi
  exit 0
fi
missing=""
if [ "$cli_ok" = 0 ]; then missing="nexusops-rules CLI"; fi
if [ "$node_ok" = 0 ]; then
  if [ -n "$missing" ]; then missing="$missing 与 node"; else missing="node"; fi
fi
msg="security Git 门禁未就绪（缺 ${missing}）：git commit/push 凭据扫描（security-credential-* 规则组）与受保护分支推送策略（push-protected-branch）将静默跳过，修复后自动恢复。安装 npm install -g nexusops-rules-cli（Node ≥ 24），体检 nexusops-rules doctor commit；详见 PREREQUISITES.md。"
printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$msg"
exit 0