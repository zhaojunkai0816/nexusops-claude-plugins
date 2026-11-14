#!/usr/bin/env python3
"""ainmm 观测采集 hook v2（插件级 → 全局台账），纯 Python 单文件。

架构：观测对象是「插件库的 skill 体系」（nexusops-plugins），不是某个项目——插件装到哪，
本 hook 就在哪个项目生效，数据统一追加到全局台账 ~/.claude/observation/events.log，
跨项目聚合后供 ainmm:ainmm-observation 出插件库维护视角的报告（obs-report.py 确定性算指标）。

台账行格式：`时间戳 | event | sid(8位) | cwd | 载荷...`（载荷以 ' | ' 分列）。
台账比会话转录活得久（转录默认 30 天清理）——所以快照/意图分桶等上下文**在采集时落全**，
历史追溯只依赖台账自身，不依赖转录存在。

事件与载荷（v2，0.14.0；v1.6.0 起 mod 事件并入同一台账）：
  session-start | source | host=<主机名> | plugins=<活跃插件快照 name@ver,...> | harness=<r:文件:字节,s:...>
      —— plugins 从 ~/.claude/plugins/installed_plugins.json 读 user 级 + projectPath
         匹配当前 cwd 的 project 级（死 skill 指标的真分母）；读不到记 ?
      —— harness 是 Claude 会话真实加载的项目上下文资产清单（1.47.0 起，供 /ainmm:eval
         与 §5C 常驻成本榜）：r:=常驻（AGENTS.md/CLAUDE.md/.claude/rules/*.md，每会话
         无条件进上下文）、s:=按需（项目 .claude/skills/*/SKILL.md）；只记文件名与字节
         不记内容；跨工具文件（.cursor 等）不进 Claude 会话成本账，不在此记
  prompt | sha256:<16位摘要> | len=N | dom=<domain,...>
      —— dom 是 prompt 在本地按 obs-domains.json 关键词匹配出的**领域分桶**（≤4 个），
         只落 domain 名不落明文（隐私红线不变，但补回「意图」信号——漏触发指标的依据）
  skill | <skill 全名，插件:skill>          （Skill 工具触发）
  agent | <subagent_type>                   （Agent/Task 工具调度——agile-dev 编排路径的消费形态）
  skill-read | <plugin:skill 或 skill>      （Read 直读了某 skill 目录下文件——references 消费/绕过 Skill 工具的信号）
  edit-post | <tool> | <文件路径>           （Edit/Write/NotebookEdit/MultiEdit 编辑成功）
  stop | （回合结束）     compact | trigger
  mod 进程内事件（v1.6.0，hooks/register.ts 经 process.run 以 --append 模式调起本脚本）：
  skill-prompt | <skill 全名> | src=<source> | plugin=<pluginName>
      —— skill 真实展开（settings hook 只能看 Skill 工具调用快照；展开含自动加载等路径）；
         src/plugin 来源字段需 Claude Code v2.1.299+，旧版记 -
  agent-spawn | <subagent_type> | model=<解析后模型>   （子代理真实启动，deny 不记）
  agent-offer | <type> | src=<source>    （类型被提供——死 agent 分母；mod 侧会话内同类型去重）
  turn | dur=<ms> | in=N | out=N | cache_r=N | cache_w=N | model=<模型> | agent=<类型或-> [| task=<id>]
      —— 每 turn token 用量（turn.complete 的 e.usage：逐响应求和 + 最后模型）；agent=-
         主循环，其余为 subagent 类型（agentId 经 agent-spawn 映射归型）；无 usage 不落行；
         会话有活跃任务（v1.11.0 起任务台账）时行尾追加 task=<活跃任务id>，无则不加
  task-start | task=<id> | desc=<一句话> | src=delivery|auto | sid_full=<完整会话id>
      —— 任务开始（v1.11.0 起项目任务台账）：src=delivery 交付链 marker 显式注册 /
         src=auto mod 兜底（agent.spawn 时无活跃任务）；sid_full 供报告侧精确回查原会话
  task-end | task=<id> | src=delivery
      —— 任务结项（v1.11.0 起，交付链 marker 显式；无 end 的任务由报告侧推导状态）
  （历史格式兼容：旧 session-start 无 host=/plugins=、旧 prompt 无 dom=、旧 turn 无 task=，
  obs-report.py 自动容错）

两种入口：
  stdin 模式（settings hook）：hook payload JSON 从 stdin 读，_build_line 提取。
  --append 模式（mod）：argv = [etype, sid, cwd, 载荷...]，仅限 mod 事件白名单，
      与 stdin 模式共用 _prepare_log（轮转/权限）与开关检查——**台账单写入口**。

关闭开关（userConfig 面板——settings hook 进程环境注入 CLAUDE_PLUGIN_OPTION_*；
mod 侧由 register.ts 读 options 自行把关，--append 模式同读注入的 CLAUDE_PLUGIN_OPTION_*）：
  AINMM_OBS_ENABLED=false      全局关闭（默认开）
  AINMM_OBS_TRACK_READS=false  关闭 Read 采集（默认开）——PostToolUse(Read) 每次 Read 都拉起
      本进程做路径过滤，虽异步不阻塞但重度阅读会话有 CPU 开销，介意可关，只损 skill-read 指标。

红线：全程静默退出码 0，不阻塞 Claude、不弹 stderr；只记聚合字段（skill 名/工具名/文件路径/
prompt sha256 摘要 + 领域分桶 + cwd），不记 prompt 明文、不记代码内容——采集即责任。

已知局限（写进报告局限声明）：子代理（subagent）内部的 Skill 调用与 Read 是否触发 plugin hook
未经验证——agile-dev 编排靠主会话的 agent 事件兜底可见；skill-read 只覆盖主会话 Read。

历史注记（v0.10.0 教训）：旧 bash 实现里 `python3 - <<'PY'` 的 heredoc 会占住 python 的 stdin，
hook 事件 JSON 丢失 → 日志恒空。纯 Python 单文件后 hook payload 直接从 sys.stdin 读，该陷阱
从结构上消失。
"""
import hashlib
import json
import os
import shutil
import socket
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DOMAINS_FILE = os.path.join(SCRIPT_DIR, 'obs-domains.json')
MOD_EVENTS = ('skill-prompt', 'agent-spawn', 'agent-offer', 'turn', 'task-start', 'task-end')
_WORD_CHARS = set('abcdefghijklmnopqrstuvwxyz0123456789_')


def _sanitize(text):
    """台账分列符安全：换行/竖线会破坏行结构，替换掉。"""
    return str(text).replace('\r', ' ').replace('\n', ' ').replace('|', '/')


def _env_flag(name, default):
    """读配置开关：只认 userConfig 官方注入（CLAUDE_PLUGIN_OPTION_<KEY>）；未配置返回 default。"""
    opt = os.environ.get('CLAUDE_PLUGIN_OPTION_' + name)
    if opt is not None and opt != '':
        return opt.lower() != 'false'
    return default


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


def _kw_hit(text, kw):
    """ASCII 关键词做词边界匹配（java 不误命中 javascript、story 不误命中 history），中文子串匹配。"""
    k = kw.lower()
    if not kw.isascii():
        return k in text
    start = 0
    while True:
        i = text.find(k, start)
        if i < 0:
            return False
        before = text[i - 1] if i > 0 else ''
        j = i + len(k)
        after = text[j] if j < len(text) else ''
        if before not in _WORD_CHARS and after not in _WORD_CHARS:
            return True
        start = i + 1


def _match_domains(prompt):
    """prompt 本地匹配意图分桶（只返回 domain 名列表，不落明文）。"""
    try:
        with open(DOMAINS_FILE) as f:
            domains = json.load(f).get('domains', {})
    except Exception:
        return []
    low = prompt.lower()
    hits = []
    for dom, cfg in domains.items():
        for kw in (cfg or {}).get('kws', []):
            if _kw_hit(low, kw):
                hits.append(dom)
                break
    return hits[:4]


def _active_plugins(cwd):
    """当前 cwd 活跃的插件快照（user 级 + projectPath 前缀匹配的 project 级），name@ver 逗号串。"""
    try:
        path = os.path.join(os.path.expanduser('~'), '.claude', 'plugins', 'installed_plugins.json')
        with open(path) as f:
            data = json.load(f)
    except Exception:
        return '?'
    out = []
    for key, installs in (data.get('plugins') or {}).items():
        name = key.split('@', 1)[0]
        for inst in installs or []:
            scope = inst.get('scope')
            if scope == 'user' or (scope == 'project' and cwd.startswith(str(inst.get('projectPath') or '\x00'))):
                out.append('%s@%s' % (name, inst.get('version', '?')))
                break
    return ','.join(sorted(out)) if out else '-'


def _harness_snapshot(cwd):
    """Claude 会话真实加载的项目 harness 清单（文件名:字节，无内容）——报告侧算每会话
    常驻上下文成本（/ainmm:eval rules 代理信号之一）。只记本会话真进上下文的面：
    r:=常驻（顶层 AGENTS.md/CLAUDE.md + .claude/rules/*.md，无条件加载）、s:=按需
    （项目 .claude/skills/*/SKILL.md，触发才进上下文）。跨工具文件（.cursor 等）不进
    Claude 会话成本账，不在此记（发现式盘点归 /ainmm:eval 命令层）。"""
    out = []
    try:
        for name in ('AGENTS.md', 'CLAUDE.md'):
            p = os.path.join(cwd, name)
            if os.path.isfile(p):
                out.append('r:%s:%d' % (name, os.path.getsize(p)))
        rules_dir = os.path.join(cwd, '.claude', 'rules')
        if os.path.isdir(rules_dir):
            for fn in sorted(os.listdir(rules_dir)):
                p = os.path.join(rules_dir, fn)
                if fn.endswith('.md') and os.path.isfile(p):
                    out.append('r:rules/%s:%d' % (fn, os.path.getsize(p)))
        skills_dir = os.path.join(cwd, '.claude', 'skills')
        if os.path.isdir(skills_dir):
            for d in sorted(os.listdir(skills_dir)):
                p = os.path.join(skills_dir, d, 'SKILL.md')
                if os.path.isfile(p):
                    out.append('s:skills/%s:%d' % (d, os.path.getsize(p)))
    except Exception:
        return '-'
    return ','.join(out) if out else '-'


def _known_plugins():
    """已装插件名集合（installed_plugins.json），skill-read 路径归plugin 用的比对基准。"""
    try:
        path = os.path.join(os.path.expanduser('~'), '.claude', 'plugins', 'installed_plugins.json')
        with open(path) as f:
            data = json.load(f)
        return {key.split('@', 1)[0] for key in (data.get('plugins') or {})}
    except Exception:
        return set()


def _skill_from_path(path, known):
    """从被 Read 的文件路径提取 plugin:skill / skill；不在任何 skills/ 目录下返回 None。

    路径形态多样（插件缓存 <插件>/<版本>/skills/、仓库检出 plugins/<插件>/skills/、
    本地 .claude/skills/<skill>/），纯位置启发式会把临近目录误当插件名——
    所以取 skills/ 前最多两段，与已知插件名集合比对，命中才算 plugin。
    """
    # Windows 的 hook payload 用反斜杠，先归一为正斜杠再按段匹配。
    segs = str(path).replace('\\', '/').split('/')
    try:
        i = segs.index('skills')
    except ValueError:
        return None
    if i + 1 >= len(segs) or not segs[i + 1]:
        return None
    skill = segs[i + 1]
    for cand in reversed(segs[max(0, i - 2):i]):  # 近者优先
        if cand and cand in known:
            return '%s:%s' % (cand, skill)
    return skill


def _build_line(data):
    """从 hook payload 提取一行台账记录（脱敏）。不认识的事件返回 None。"""
    ts = time.strftime('%Y-%m-%d %H:%M:%S')
    ev = data.get('hook_event_name', '')
    sid = (data.get('session_id') or '')[:8]
    cwd = data.get('cwd') or ''

    def line(etype, *parts):
        return '%s | %s | %s | %s | ' % (ts, etype, sid, cwd) + ' | '.join(str(p) for p in parts)

    if ev in ('PreToolUse', 'PostToolUse'):
        tool = data.get('tool_name', '')
        ti = data.get('tool_input') or {}
        if ev == 'PreToolUse':
            if tool == 'Skill':
                # 只记 skill 名（插件:skill 全名），不记参数/内容
                return line('skill', ti.get('skill', ''))
            if tool in ('Agent', 'Task'):
                # 编排调度（agile-dev 角色 agent 等），只记 subagent_type
                return line('agent', ti.get('subagent_type', ''))
            return None
        # PostToolUse
        if tool in ('Edit', 'Write', 'NotebookEdit', 'MultiEdit'):
            # 只记目标文件路径，不记内容（PostToolUse 即编辑成功）
            path = ti.get('file_path') or ti.get('notebook_path') or ''
            return line('edit-post', tool, path)
        if tool == 'Read':
            path = ti.get('file_path') or ''
            if '/skills/' not in path.replace('\\', '/'):
                return None
            name = _skill_from_path(path, _known_plugins())
            return line('skill-read', name) if name else None
        return None
    if ev == 'UserPromptSubmit':
        prompt = data.get('prompt', '')
        # 隐私：只记 sha256 摘要 + 长度 + 领域分桶，不记明文
        digest = hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16]
        doms = ','.join(_match_domains(prompt)) or '-'
        return line('prompt', 'sha256:' + digest, 'len=%d' % len(prompt), 'dom=' + doms)
    if ev == 'SessionStart':
        try:
            host = socket.gethostname().split('.', 1)[0]
        except Exception:
            host = '?'
        return line('session-start', data.get('source', ''),
                    'host=' + host, 'plugins=' + _active_plugins(cwd),
                    'harness=' + _harness_snapshot(cwd))
    if ev == 'Stop':
        return line('stop')
    if ev == 'PreCompact':
        return line('compact', data.get('trigger', ''))
    return None


def append_mod_line(argv):
    """mod 采集入口：argv = [etype, sid, cwd, 载荷...]，仅限白名单事件。

    与 stdin 模式共用 _prepare_log（轮转/权限）——台账单写入口；非法事件静默丢弃。
    """
    if len(argv) < 3 or argv[0] not in MOD_EVENTS:
        return
    etype = _sanitize(argv[0])
    sid = _sanitize(argv[1])[:8]
    cwd = _sanitize(argv[2])
    parts = [_sanitize(p) for p in argv[3:]]
    ts = time.strftime('%Y-%m-%d %H:%M:%S')
    line = '%s | %s | %s | %s' % (ts, etype, sid, cwd)
    if parts:
        line += ' | ' + ' | '.join(parts)
    log = _prepare_log()
    fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, 'a') as f:
        f.write(line + '\n')


def _forward_cli():
    """装了独立观测 CLI（nexusops-obs 在 PATH）则整进程转发，未装静默回退本脚本文本台账。

    转发目标 `nexusops-obs capture [--append ETYPE SID CWD 载荷...]` 与本项目脚本同参，
    stdin/argv 原样透传；SQLite 台账（~/.claude/observation/observation.db）由 CLI 自建自写。
    独立 CLI 仓库：nexusops-plugins-ainmm-observation（capture/import/report/query/export/dashboard）。
    """
    exe = shutil.which('nexusops-obs')
    if exe:
        os.execv(exe, [exe, 'capture'] + sys.argv[1:])


def main():
    _forward_cli()
    if not _env_flag('AINMM_OBS_ENABLED', True):
        return
    if len(sys.argv) > 1 and sys.argv[1] == '--append':
        append_mod_line(sys.argv[2:])
        return
    track_reads = _env_flag('AINMM_OBS_TRACK_READS', True)
    raw = sys.stdin.read()
    if not raw.strip():
        return
    try:
        data = json.loads(raw)
    except Exception:
        return
    if not track_reads and data.get('tool_name') == 'Read':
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
