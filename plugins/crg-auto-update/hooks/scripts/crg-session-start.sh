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
  # 已在跑。额外自检：若项目配了 code-review-graph.yaml 但子仓库不在 daemon watch 列表，
  # 打印提示到 stderr（不阻塞会话，但让用户看见——避免"daemon 在跑却空覆盖"的静默坑）。
  CONFIG_FILE=".claude/code-review-graph.yaml"
  if [[ -f "$CONFIG_FILE" ]]; then
    # 解析配置的子仓库路径，比对 daemon status 的 watch 列表
    REPOS_JSON=$(python3 -c "
import yaml, sys
try:
    c = yaml.safe_load(open('$CONFIG_FILE'))
except Exception:
    sys.exit(1)
if not c or c.get('enabled') is not True:
    sys.exit(1)
ws = (c.get('workspace_root') or '').rstrip('/')
for r in (c.get('repos') or []):
    print(f'{ws}/{r}')
" 2>/dev/null)
    if [[ -n "$REPOS_JSON" ]]; then
      while IFS= read -r repo_path; do
        [[ -z "$repo_path" ]] && continue
        if ! echo "$status_output" | grep -qF "$repo_path"; then
          echo "[crg] daemon running but $repo_path not watched — run /crg-setup or /crg-doctor" >&2
        fi
      done <<< "$REPOS_JSON"
    fi
  fi
  exit 0
fi

# 未运行，尝试拉起（静默，失败也不阻塞会话）
code-review-graph daemon start >/dev/null 2>&1 || true

exit 0
