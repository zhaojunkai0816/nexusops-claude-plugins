#!/usr/bin/env bash
# obs-distill.sh —— 观测模式提炼入口（Stop 触发，节流在 shell + python 双侧）。
#
# Stop 每轮都触发：先看状态文件 mtime（1h 内直接退出，连解释器都不起）；命中后交给
# ainmm-hook.sh 的 python 解析链跑 obs-distill.py。缺依赖 / 任何失败静默 exit 0（失败静默红线）。
set -uo pipefail

# 1h 节流前置到 shell：状态文件落当前项目观测目录（锚定 git 项目根）。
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

dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
exec "$dir/ainmm-hook.sh" ../../scripts/obs-distill.py "$@"