#!/usr/bin/env bash
# crg-session-start.sh —— SessionStart hook：自动拉起 code-review-graph daemon
#
# daemon 是后台进程，重启电脑后会丢失（需手动 code-review-graph daemon start）。
# 本 hook 在每次会话开始时检查 daemon 状态，未运行则自动拉起，避免图谱停在旧版本。
#
# 通用脚本，不依赖仓库配置——daemon 的 watch config（各子仓库）持久化在
# ~/.code-review-graph/，daemon start 会按 watch config 重新拉起所有 watcher。
#
# 踩坑（见 known-bad-patterns.md / memory crg-daemon-cli-gotchas）：
# - daemon status 退出码恒为 0（不论是否运行），必须解析输出内容判断。
# - "not running" 也含 "running" 子串，须锚定 "^Daemon:\s+running" 格式。

set -uo pipefail

# daemon status 退出码恒为 0，必须解析输出内容判断
status_output=$(code-review-graph daemon status 2>&1)

if echo "$status_output" | grep -qE "^Daemon:\s+running"; then
  # 已在跑。子仓库是否都在 watch 列表的自检交给 /crg-doctor 命令做——
  # hook 本身保持绝对静默（不弹 stderr，不阻塞会话，符合失败静默红线）。
  exit 0
fi

# 未运行，尝试拉起（静默，失败也不阻塞会话）
code-review-graph daemon start >/dev/null 2>&1 || true

exit 0
