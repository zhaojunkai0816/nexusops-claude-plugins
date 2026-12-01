#!/usr/bin/env bash
# autotest-lint-doctor.sh —— pytest/playwright lint 门禁引擎健康探测（SessionStart，Claude Code / ZCode 共用）。
#
# 兜底自身的兜底：lint 适配器在 nexusops-plugins CLI / Node 缺失时按 failureMode（open 默认）
# 静默放行——本探测在会话起点一次性告知「门禁空转」，避免用户误以为有检查。
# 已就绪静默 exit 0；缺依赖经 additionalContext 提示一次；永不阻塞、不写 stderr（失败静默红线）。
set -uo pipefail
# 24h 就绪缓存：CLI/node 可用性同机复用，避免每个栈 doctor 重复跑 env/node 探测。
doctor_cache="${HOME:-}/.nexusops/state/doctor-ready"
if [ -n "${HOME:-}" ] && [ -f "$doctor_cache" ] &&
  [ -n "$(find "$doctor_cache" -mmin -1440 -print -quit 2>/dev/null)" ]; then
  cached_bin="${NEXUSOPS_RULES_BIN:-nexusops-plugins}"
  if { command -v "$cached_bin" >/dev/null 2>&1 || command -v "${cached_bin}.cmd" >/dev/null 2>&1; } &&
    { command -v node >/dev/null 2>&1 || command -v node.exe >/dev/null 2>&1; }; then
    exit 0
  fi
fi

# 配置统一走 nexusops-plugins env（YAML 由 CLI 解析，bash 不解析 YAML）；CLI 缺失静默跳过。
rules_bin="${NEXUSOPS_RULES_BIN:-}"
[ -n "$rules_bin" ] || rules_bin="$(command -v nexusops-plugins 2>/dev/null || true)"
if [ -n "$rules_bin" ]; then
  eval "$("$rules_bin" env 2>/dev/null)" || true
  export NEXUSOPS_RULES_BIN="${NEXUSOPS_RULES_BIN:-$rules_bin}"
fi
bin="${NEXUSOPS_RULES_BIN:-nexusops-plugins}"
node_ok=0
for cand in node node.exe; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    node_ok=1
    break
  fi
done
# cli_ok 要求二进制能真跑起来（--version 探测）：存在但损坏的安装同样按缺失提示装机
cli_ok=0
for cli_cand in "$bin" "${bin}.cmd"; do
  if command -v "$cli_cand" >/dev/null 2>&1 && "$cli_cand" --version >/dev/null 2>&1; then
    cli_ok=1
    break
  fi
done
if [ "$cli_ok" = 1 ] && [ "$node_ok" = 1 ]; then
  if [ -n "${HOME:-}" ]; then
    mkdir -p "${HOME}/.nexusops/state" 2>/dev/null || true
    : > "${HOME}/.nexusops/state/doctor-ready" 2>/dev/null || true
  fi
  exit 0
fi
missing=""
if [ "$cli_ok" = 0 ]; then missing="nexusops-plugins CLI"; fi
if [ "$node_ok" = 0 ]; then
  if [ -n "$missing" ]; then missing="$missing 与 node"; else missing="node"; fi
fi
msg="自动化测试规范检查未启用：本机缺少或无法运行 ${missing}，本次会话会跳过 pytest / playwright 检查。安装：npm install -g @nexusops/plugins-cli（需 Node 24+），装完自动恢复；详见 PREREQUISITES.md。"
# JSON 转义再拼接：文案未来含引号/反斜杠也不会产出非法 JSON（非法 JSON 会在会话起点弹 hook error）
esc=${msg//\\/\\\\}
esc=${esc//\"/\\\"}
printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$esc"
exit 0