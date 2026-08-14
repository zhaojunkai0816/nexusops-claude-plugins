#!/usr/bin/env bash
# ainmm 观测 hook 采集脚本（参考实现）
# 由 /ainmm:init 默认复制到项目 .claude/observation/scripts/，并注册进项目 .claude/settings.json。
# 职责：把 Claude Code 事件脱敏追加到 .claude/observation/logs/<type>.log——只记聚合字段（skill 名/工具名/文件路径/prompt 摘要），
#       不记 prompt 明文、不记代码内容。隐私红线：采集即责任。
# 约束：全程静默 exit 0，不阻塞 Claude（hook 红线）。依赖 python3（JSON 解析）。
#
# 注意（v0.10.0 修复）：Claude Code hook 把事件 JSON 经 stdin 传给脚本（docs: 「Claude Code 将事件数据作为 JSON 传递到脚本的 stdin」）。
# 旧版 `python3 - <<'PY'` 的 heredoc 会覆盖 python3 的 stdin（脚本源码占满 stdin），payload 丢失 → json.load 读空 → 静默 exit 0 → 日志恒空（自循环无声空转）。
# 修法：先 `payload="$(cat)"` 把 stdin 完整读进变量，再经环境变量 PAYLOAD 传给 python（argv 有长度上限、env 更稳）。
set -uo pipefail

# 脚本位于 <proj>/.claude/observation/scripts/obs-capture.sh → 上溯三级到项目根，不依赖 cwd
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)" || exit 0
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)" || exit 0
LOG_DIR="$PROJECT_ROOT/.claude/observation/logs"
mkdir -p "$LOG_DIR" 2>/dev/null || exit 0

# 先把 hook payload 从 stdin 完整读进变量（不阻塞，读到 EOF；空则无事可记）
payload="$(cat)" || exit 0
[ -n "$payload" ] || exit 0

PAYLOAD="$payload" python3 - "$LOG_DIR" <<'PY'
import json, os, sys, time, hashlib
log_dir = sys.argv[1]
try:
    data = json.loads(os.environ['PAYLOAD'])
except Exception:
    sys.exit(0)

ts = time.strftime('%Y-%m-%d %H:%M:%S')
ev = data.get('hook_event_name', 'unknown')
sid = (data.get('session_id') or '')[:8]

def line(*parts):
    return f"{ts} | {ev} | {sid} | " + " | ".join(str(p) for p in parts)

def write(logtype, content):
    try:
        with open(f"{log_dir}/{logtype}.log", 'a') as f:
            f.write(content + "\n")
    except Exception:
        pass

if ev in ('PreToolUse', 'PostToolUse'):
    tool = data.get('tool_name', '')
    ti = data.get('tool_input', {}) or {}
    if tool == 'Skill':
        # 只记 skill 名，不记参数/内容
        write('skill-usage', line(tool, ti.get('skill', '')))
    elif tool in ('Edit', 'Write', 'NotebookEdit'):
        # 只记目标文件路径，不记内容
        path = ti.get('file_path') or ti.get('notebook_path') or ''
        write('edits', line(tool, path))
    else:
        write('skill-usage', line(tool, 'tool-call'))
elif ev == 'UserPromptSubmit':
    prompt = data.get('prompt', '')
    # 隐私：只记 sha256 摘要 + 长度，不记明文
    write('prompts', line('sha256', hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16], f"len={len(prompt)}"))
elif ev == 'SessionStart':
    write('skill-usage', line('session', 'start'))
elif ev == 'Stop':
    write('commit-snapshot', line('session', 'stop', data.get('stop_hook_reason', '')))
elif ev == 'PreCompact':
    write('commit-snapshot', line('compact', 'context_size', data.get('context_size', '')))
sys.exit(0)
PY
exit 0
