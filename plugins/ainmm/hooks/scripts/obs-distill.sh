#!/usr/bin/env bash
# obs-distill.sh —— ainmm 观测模式提炼器 hook 包装（Stop 触发，节流在 python 侧）。
#
# 与 obs-capture.sh 同范式：hooks.json 无法在 Windows 解析 python3（该常名仅 macOS/Linux
# 有），统一以 python3 → python → py 解析链定位解释器再 exec obs-distill.py；逐个
# --version 探测跳过 WindowsApps 的 python 商店 stub（退出码非 0）；三者皆缺静默
# exit 0（失败静默硬约束）。无 stdin 依赖。
set -uo pipefail

# 1h 节流前置到 shell：Stop 每轮都触发，先看状态文件 mtime，命中则连 Python 都不起。
# find 缺失/不可用时继续往下走，Python 侧仍有同一节流兜底。状态文件落当前项目观测目录（锚定 git 项目根）。
obs_root="${PWD:-.}"
if command -v git >/dev/null 2>&1; then
  obs_top="$(git rev-parse --show-toplevel 2>/dev/null || true)"
  [ -n "$obs_top" ] && obs_root="$obs_top"
fi
obs_state="$obs_root/.claude/logs/observation/.distill-state"
if [ -n "${PWD:-}" ] && [ -f "$obs_state" ] &&
  [ -n "$(find "$obs_state" -mmin -60 -print -quit 2>/dev/null)" ]; then
  exit 0
fi

plugin_root="$(cd "$(dirname "$0" 2>/dev/null)/../.." 2>/dev/null && pwd)" || exit 0
target="${plugin_root}/scripts/obs-distill.py"
[ -f "$target" ] || exit 0

py_bin=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    py_bin="$cand"
    break
  fi
done
[ -n "$py_bin" ] || exit 0

export PYTHONIOENCODING=utf-8
exec "$py_bin" "$target" "$@"
