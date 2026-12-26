#!/usr/bin/env bash
# Impeccable 设计检测 hook 适配层。
# 上游在 hook 内首次运行会下载引擎，违反本仓库「hook 失败静默、不阻塞」红线；
# 这里先做本地预检：引擎已缓存才运行，缺失时静默跳过。任何失败一律 exit 0。
set -uo pipefail

root="${CLAUDE_PLUGIN_ROOT:-}"
[[ -n "$root" ]] || exit 0
skill="$root/skills/impeccable"
version="$(tr -d '[:space:]' < "$skill/scripts/VERSION" 2>/dev/null)" || exit 0
[[ -n "$version" ]] || exit 0

case "$(uname -s 2>/dev/null || echo unknown)" in
  Darwin) os=darwin ;;
  Linux) os=linux ;;
  MINGW*|MSYS*|CYGWIN*|Windows_NT) os=windows ;;
  *) exit 0 ;;
esac
case "$(uname -m 2>/dev/null || echo unknown)" in
  arm64|aarch64) arch=arm64 ;;
  x86_64|amd64) arch=x64 ;;
  *) exit 0 ;;
esac
exe=""
[[ "$os" == windows ]] && exe=".exe"

bin=""
if [[ -n "${IMPECCABLE_BIN:-}" && -x "${IMPECCABLE_BIN}" ]]; then
  bin="$IMPECCABLE_BIN"
fi
if [[ -z "$bin" ]]; then
  sibling="$skill/scripts/bin/$os-$arch/impeccable$exe"
  [[ -x "$sibling" ]] && bin="$sibling"
fi
if [[ -z "$bin" ]]; then
  cache_root="${IMPECCABLE_HOME:-${HOME:-/nonexistent}/.impeccable}"
  cached="$cache_root/bin/$version/impeccable$exe"
  [[ -x "$cached" ]] && bin="$cached"
fi

# 引擎未缓存：静默跳过，等用户手动跑一次 skill 预热；绝不在 hook 里下载。
[[ -n "$bin" ]] || exit 0

out="$(IMPECCABLE_HOOK_HARNESS=claude IMPECCABLE_SKILL_DIR="$skill" IMPECCABLE_SELF="$skill/scripts/impeccable" \
  "$bin" hook 2>/dev/null || true)"
# 只透传上下文注入形态的输出；JSON 含顶层 decision / continue 字段的丢弃——
# Stop 事件上若引擎吐 decision:block 会让 Claude 空转续轮，宁丢一条设计提示也不放行一个停止环。
# 无发现的扫描结果不注入：重复的「没有机检问题」会给模型「方向已通过」的假信号。
case "$out" in
  *'"decision"'*|*'"continue"'*) ;;
  '') ;;
  *'No deterministic design-quality issues'*) ;;
  *) printf '%s\n' "$out" ;;
esac
exit 0
