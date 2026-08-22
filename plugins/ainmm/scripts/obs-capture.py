#!/usr/bin/env python3
"""ainmm 观测采集 hook（插件级 → 全局台账），纯 Python 单文件。

架构：观测对象是「插件库的 skill 体系」（nexusops-plugins），不是某个项目——插件装到哪，
本 hook 就在哪个项目生效，数据统一追加到全局台账 ~/.claude/observation/events.log，
跨项目聚合后供 ainmm:ainmm-observation 出插件库维护视角的报告（死 skill/绕过/过度触发/频率）。

台账：~/.claude/observation/events.log（目录 700 / 文件 600，不进任何 git；>10MB 轮转切 .1 保留一代）。
关闭：~/.claude/.env 里 AINMM_OBS_ENABLED=false → 静默退出（默认开，不配即采集）。
红线：全程静默退出码 0，不阻塞 Claude、不弹 stderr；只记聚合字段（skill 名/工具名/文件路径/
prompt sha256 摘要 + cwd），不记 prompt 明文、不记代码内容——采集即责任。

历史注记（v0.10.0 教训）：旧 bash 实现里 `python3 - <<'PY'` 的 heredoc 会占住 python 的 stdin，
hook 事件 JSON 丢失 → 日志恒空，只能先 cat 进变量再经 env 传。纯 Python 单文件后 hook payload
直接从 sys.stdin 读，该陷阱从结构上消失。
"""
import json
import os
import sys
import time
import hashlib


def _enabled():
    """总开关：~/.claude/.env 的 AINMM_OBS_ENABLED=false 关闭（默认开）。只解析 KEY=VALUE 行，不 source。"""
    try:
        path = os.path.join(os.path.expanduser('~'), '.claude', '.env')
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line.startswith('AINMM_OBS_ENABLED='):
                    val = line.split('=', 1)[1].strip().strip('"\'')
                    return val != 'false'
    except Exception:
        pass
    return True


def _prepare_log():
    """建目录（700）+ 轮转（>10MB 切 .1）。返回台账路径，失败返回 None。"""
    obs_dir = os.path.join(os.path.expanduser('~'), '.claude', 'observation')
    log = os.path.join(obs_dir, 'events.log')
    os.makedirs(obs_dir, exist_ok=True)
    os.chmod(obs_dir, 0o700)
    try:
        if os.path.getsize(log) > 10 * 1024 * 1024:
            os.replace(log, log + '.1')
    except OSError:
        pass  # 台账还不存在等，正常
    return log


def _build_line(data):
    """从 hook payload 提取一行台账记录（脱敏）。不认识的事件返回 None。"""
    ts = time.strftime('%Y-%m-%d %H:%M:%S')
    ev = data.get('hook_event_name', '')
    sid = (data.get('session_id') or '')[:8]
    cwd = data.get('cwd') or ''

    def line(etype, *parts):
        return f"{ts} | {etype} | {sid} | {cwd} | " + ' | '.join(str(p) for p in parts)

    if ev in ('PreToolUse', 'PostToolUse'):
        tool = data.get('tool_name', '')
        ti = data.get('tool_input') or {}
        phase = 'edit-pre' if ev == 'PreToolUse' else 'edit-post'
        if tool == 'Skill':
            # 只记 skill 名（插件:skill 全名），不记参数/内容
            return line('skill', ti.get('skill', ''))
        if tool in ('Edit', 'Write', 'NotebookEdit'):
            # 只记目标文件路径，不记内容；Pre/Post 分记（区分「想编辑」与「编辑成功」）
            path = ti.get('file_path') or ti.get('notebook_path') or ''
            return line(phase, tool, path)
        return None
    if ev == 'UserPromptSubmit':
        prompt = data.get('prompt', '')
        # 隐私：只记 sha256 摘要 + 长度，不记明文
        digest = hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16]
        return line('prompt', f'sha256:{digest}', f'len={len(prompt)}')
    if ev == 'SessionStart':
        return line('session-start', data.get('source', ''))
    if ev == 'Stop':
        return line('stop')
    if ev == 'PreCompact':
        return line('compact', data.get('trigger', ''))
    return None


def main():
    if not _enabled():
        return
    raw = sys.stdin.read()
    if not raw.strip():
        return
    try:
        data = json.loads(raw)
    except Exception:
        return
    out = _build_line(data)
    if not out:
        return
    log = _prepare_log()
    # O_CREAT 时即设 600，不依赖 umask
    fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, 'a') as f:
        f.write(out + '\n')


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass  # hook 红线：任何失败静默退出
    sys.exit(0)
