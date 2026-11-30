#!/usr/bin/env python3
"""ainmm 观测采集 hook v3（项目级 → .claude/logs/observation 台账 + 全记录明细库），纯 Python 单文件。

架构：观测对象是「插件库的 skill 体系」（nexusops-plugins）。本 hook 把采集数据追加到
当前项目台账 .claude/logs/observation/events.log（目录 700 / 文件 600，整根 gitignore），
供 ainmm:ainmm-observation 对本项目出维护视角的报告（obs-report.py 确定性算指标）。

两层记录（v3，1.48.0）：
  1) 聚合台账 events.log——单行聚合口径（历史兼容，报告主数据源）；
  2) 全记录明细库 detail-<YYYYMM>.jsonl——prompt 明文 + 完整工具输入（Bash 命令与
     description、Edit/Write 的 old/new 等）+ err 标记 + 响应截断摘录（≤2000 字），按月分
     文件；行为序列模式挖掘、失败归因、意图回查用明细库，聚合指标仍走 events.log。
     AINMM_OBS_FULL=false 退回纯聚合（明细库停写）。

台账行格式：`时间戳 | event | sid(8位) | cwd | 载荷...`（载荷以 ' | ' 分列）。
台账比会话转录活得久（转录默认 30 天清理）——所以快照/意图分桶等上下文**在采集时落全**，
历史追溯只依赖台账自身，不依赖转录存在。

事件与载荷（聚合台账；v1.6.0 起
mod 事件并入同一台账）：
  session-start | source | host=<主机名> | plugins=<活跃插件快照 name@ver,...> |
      harness=<r:文件:字节,s:...> | head=<git 短 sha 或 ->
      —— plugins 从 ~/.claude/plugins/installed_plugins.json 读 user 级 + projectPath
         匹配当前 cwd 的 project 级（死 skill 指标的真分母）；读不到记 ?
      —— harness 是 Claude 会话真实加载的项目上下文资产清单（1.47.0 起，供 /ainmm:eval
         与 §5C 常驻成本榜）：r:=常驻（AGENTS.md/CLAUDE.md/.claude/rules/*.md，每会话
         无条件进上下文）、s:=按需（项目 .claude/skills/*/SKILL.md）；只记文件名与字节
         不记内容；跨工具文件（.cursor 等）不进 Claude 会话成本账，不在此记
      —— head 是会话起点 git 短 sha（非 git 仓/查询失败记 -），与 stop 的 head 配对即
         会话产出区间（报告 §5D 产出归因，1.48.0 起）
  prompt | sha256:<16位摘要> | len=N | dom=<domain,...>
      —— dom 是 prompt 在本地按 obs-domains.json 关键词匹配出的**领域分桶**（≤4 个）；
         明文进明细库（1.48.0 起），聚合行仍只落摘要与分桶（兼容历史口径）；
         宿主合成消息（后台任务回执 / 本地命令回显 / 斜杠命令展开）记
         prompt | synthetic | len=N，仍计轮次但不做分桶
  skill | <skill 全名，插件:skill>          （Skill 工具触发）
  agent | <subagent_type>                   （Agent/Task 工具调度——agile-dev 编排路径的消费形态）
  skill-read | <plugin:skill 或 skill>      （Read 直读了某 skill 目录下文件——references 消费/绕过 Skill 工具的信号）
  edit-post | <tool> | <文件路径> | err=<0|1|->    （Edit/Write/NotebookEdit/MultiEdit；
      err 从 tool_response 尽力判定，判不出记 -）
  bash-post | err=<0|1|-> | <命令截断160字符>       （Bash 调用——命令与 description 全文进明细库）
  tool-post | <工具名> | err=<0|1|->               （其余工具通用采集行——工具分布/失败率口径，1.48.0 起全工具）
  stop | head=<git 短 sha 或 ->              （回合结束；head 与 session-start 配对算会话产出）
  compact | trigger
  instructions-loaded | <file> | reason=<...> | globs=<...> | trigger=<...>   (InstructionsLoaded)
  session-end | reason=<...> | head=<git 短 sha 或 ->                 (SessionEnd)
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
  task-start | task=<id> | desc=<一句话> | src=delivery|auto | sid_full=<完整会话id> | head=<git 短 sha 或 ->
  task-end | task=<id> | src=delivery | head=<git 短 sha 或 ->
      —— 任务台账（v1.11.0）：src=delivery 交付链 marker 显式注册 / src=auto mod 兜底；
         sid_full 供报告侧精确回查原会话；head 由本脚本按 argv cwd 现查 git 补记
         （mod 侧零改动）——任务级产出区间（报告 §5A commit 列，1.48.0 起）
  outcome | result=<success|failure> | skills=<逗号清单> | memo=<一句话>   （1.70.0+，直调子命令）
      —— 任务收尾自报（self-improving SOP ⑧ 接线）：对本会话实际用过的知识/skill 报成败——
         收尾是唯一能诚实判断成败的时点；采集免闸门（遥测非落盘知识），漏报可容忍、
         任务中途不报；sid 取 CLAUDE_CODE_SESSION_ID；结果只认双值（多档分级是伪精度）。
         消费全 observe：报告 §4B 聚合 + disputed 存疑候选（failure ≥2 且 success=0
         且跨 ≥2 会话）+ failure 明细（负例反哺原料），处置走 update 提议-确认。
  （历史格式兼容：旧 session-start 无 host=/plugins=/head=、旧 prompt 无 dom=、旧 turn 无
  task=、旧 edit-post 无 err=、1.48.0 前无 bash-post/tool-post 行，obs-report.py 自动容错）

PostToolUse 采集面（1.48.0 起全工具）：hooks.json 不设 matcher——所有工具的 PostToolUse
都进本脚本；已知形态落专属行（edit-post / bash-post / skill-read），其余落通用 tool-post
行。PreToolUse 仍只挂 Skill|Agent|Task（消费形态快照），失败/结果信号统一在 post 侧取。

两种入口：
  stdin 模式（settings hook）：hook payload JSON 从 stdin 读，_build_line 提取聚合行、
      _write_detail 落明细库。
  --append 模式（mod）：argv = [etype, sid, cwd, 载荷...]，仅限 mod 事件白名单，
      与 stdin 模式共用 _prepare_log（轮转/权限）与开关检查——**台账单写入口**。

关闭开关（userConfig 面板——settings hook 进程环境注入 CLAUDE_PLUGIN_OPTION_*；
mod 侧由 register.ts 读 options 自行把关，--append 模式同读注入的 CLAUDE_PLUGIN_OPTION_*）：
  AINMM_OBS_ENABLED=false      关闭采集（默认开）
  AINMM_OBS_FULL=false         关闭全记录明细库（默认开）——退回纯聚合口径
  AINMM_OBS_TRACK_READS=false  关闭 Read 采集（默认开）——PostToolUse(Read) 每次 Read 都拉起
      本进程做路径过滤，虽异步不阻塞但重度阅读会话有 CPU 开销，介意可关，只损 skill-read 指标。

记录边界（1.48.0 全记录裁定）：聚合台账与明细库都在项目 .claude/logs/observation/ 下
（目录 700/文件 600，月分文件归档不删，整根 gitignore），**不进任何 git、不上传**；明细库含
prompt 明文与完整工具输入（采集即责任）；工具响应只落截断摘录（≤2000 字），不整份复制文件内容。
全程静默退出码 0，不阻塞 Claude、不弹 stderr。

轮转（1.48.0 起月分片归档）：events.log 超 10MB 时原子改名 .rotating、内容并入当月
events-<YYYYMM>.log（已存在则追加）、主文件清空续写——历史不再被下一代覆盖（旧 .1 单代
覆盖轮转废弃，历史 .1 文件照常可读；崩溃残留的 .rotating 文件报告侧 glob 同样并读）。
明细库天然按月分文件，无轮转。

已知局限（写进报告局限声明）：子代理（subagent）内部的 Skill 调用与 Read 是否触发 plugin
hook 未经验证——agile-dev 编排靠主会话的 agent 事件兜底可见；skill-read 只覆盖主会话
Read；err 判定是 tool_response 形状的尽力解析（判不出记 -，不猜）。

历史注记（v0.10.0 教训）：旧 bash 实现里 `python3 - <<'PY'` 的 heredoc 会占住 python 的 stdin，
hook 事件 JSON 丢失 → 日志恒空。纯 Python 单文件后 hook payload 直接从 sys.stdin 读，该陷阱
从结构上消失。
"""

import argparse
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DOMAINS_FILE = os.path.join(SCRIPT_DIR, "obs-domains.json")
MOD_EVENTS = ("skill-prompt", "agent-spawn", "agent-offer", "turn", "task-start", "task-end")
RESP_TRUNC = 2000  # 明细库工具响应摘录上限（不整份复制文件内容）
_WORD_CHARS = set("abcdefghijklmnopqrstuvwxyz0123456789_")
# 合成 prompt（非真实用户输入）：同样触发 UserPromptSubmit，但不参与意图分桶。
# <task-notification>：后台子代理完成回执；<local-command-*>：! 前缀本地命令回显；
# <command-*>：斜杠命令展开；Caveat:：本地命令说明前缀。
_SYNTHETIC_PROMPT_PATTERNS = (
    re.compile(r"^<task-notification[\s>]"),
    re.compile(r"^<local-command-(stdout|stderr)>"),
    re.compile(r"^<command-(name|message|args)>"),
    re.compile(r"^Caveat:"),
)


def _is_synthetic_prompt(prompt):
    """是否为宿主合成的 user 消息（后台任务回执 / 本地命令回显 / 斜杠命令展开）。"""
    text = str(prompt or "").lstrip()
    return any(p.match(text) for p in _SYNTHETIC_PROMPT_PATTERNS)


def _sanitize(text):
    """台账分列符安全：换行/竖线会破坏行结构，替换掉。"""
    return str(text).replace("\r", " ").replace("\n", " ").replace("|", "/")


def _env_flag(name, default):
    """读配置开关：只认 userConfig 官方注入（CLAUDE_PLUGIN_OPTION_<KEY>）；未配置返回 default。"""
    opt = os.environ.get("CLAUDE_PLUGIN_OPTION_" + name)
    if opt is not None and opt != "":
        return opt.lower() != "false"
    return default


def _project_root(cwd=None):
    """项目根：沿 cwd 上溯到 git 仓库根（子目录 cwd 不把 .claude/logs 散落到子目录）；非 git / git 缺失回退 cwd。"""
    base = cwd or os.getcwd()
    try:
        out = subprocess.run(
            ["git", "-C", base, "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            timeout=2,
        )
        top = out.stdout.strip()
        if out.returncode == 0 and top:
            return top
    except Exception:
        pass
    return base


def _obs_dir(cwd=None):
    """项目级观测台账目录 <项目根>/.claude/logs/observation（子目录 cwd 上溯到 git 根）。"""
    return os.path.join(_project_root(cwd), ".claude", "logs", "observation")


def _prepare_log(cwd=None):
    """建目录（700）+ 轮转（>10MB 原子改名后并入当月 events-<YYYYMM>.log 归档，主文件清空

    续写）。月分片保留全部历史（1.48.0 起废弃 .1 单代覆盖）；崩溃残留的 .rotating 文件
    报告侧 glob 照常并读，不丢数据。返回台账路径，失败返回 None。
    """
    obs_dir = _obs_dir(cwd)
    log = os.path.join(obs_dir, "events.log")
    os.makedirs(obs_dir, exist_ok=True)
    try:
        os.chmod(obs_dir, 0o700)  # Windows 上 chmod 受限，失败不阻塞采集
    except OSError:
        pass
    try:
        if os.path.getsize(log) > 10 * 1024 * 1024:
            tmp = log + ".rotating"
            os.replace(log, tmp)  # 原子腾空主文件，并发写不丢
            monthly = os.path.join(obs_dir, "events-%s.log" % time.strftime("%Y%m"))
            fd = os.open(monthly, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                with open(tmp, "rb") as f:
                    while True:
                        chunk = f.read(1 << 20)
                        if not chunk:
                            break
                        os.write(fd, chunk)
            finally:
                os.close(fd)
            os.remove(tmp)
    except OSError:
        pass  # 台账还不存在/竞态等，正常
    return log


def _git_head(cwd):
    """Cwd 的 git 短 sha（产出归因用，1.48.0）；非 git 仓/失败记 -，绝不抛错。"""
    if not cwd or not os.path.isdir(cwd):
        return "-"
    try:
        out = subprocess.run(
            ["git", "-C", cwd, "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=2
        )
        if out.returncode == 0:
            return out.stdout.strip()[:12] or "-"
    except Exception:
        pass
    return "-"


def _tool_err(data):
    """PostToolUse 失败标记（尽力判定）：tool_response 里 is_error/isError/error/interrupted

    等键取真值；键存在但为假值记 0；形状未知/缺失记 '-'，不猜（不进失败分母）。
    """
    tr = data.get("tool_response")
    if not isinstance(tr, dict):
        return "-"
    for key in ("is_error", "isError", "error", "interrupted"):
        v = tr.get(key)
        if v:
            return "1"
    if any(k in tr for k in ("is_error", "isError", "error", "interrupted")):
        return "0"
    return "-"


def _trunc(text, n):
    text = str(text)
    return text if len(text) <= n else text[:n] + "…(+%d字符)" % (len(text) - n)


def _write_detail(data):
    """全记录明细库（1.48.0）：prompt 明文 / 完整工具输入 / err / 响应截断摘录 →

    detail-<YYYYMM>.jsonl（按月分文件，0600）。调用方已过 AINMM_OBS_FULL 开关。
    """
    ev = data.get("hook_event_name", "")
    rec = {
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "sid": (data.get("session_id") or "")[:8],
        "cwd": data.get("cwd") or "",
        "event": {"UserPromptSubmit": "prompt", "PostToolUse": "tool-post"}.get(ev, ev),
    }
    if ev == "UserPromptSubmit":
        rec["prompt"] = data.get("prompt") or ""
        if _is_synthetic_prompt(rec["prompt"]):
            rec["synthetic"] = True
    elif ev == "PostToolUse":
        rec["tool"] = data.get("tool_name", "")
        rec["input"] = data.get("tool_input") or {}
        rec["err"] = _tool_err(data)
        tr = data.get("tool_response")
        if isinstance(tr, dict):
            tr = {k: tr[k] for k in ("stdout", "stderr", "error", "type", "content") if k in tr}
        rec["resp"] = _trunc(json.dumps(tr, ensure_ascii=False), RESP_TRUNC) if tr is not None else ""
    else:
        return
    obs_dir = _obs_dir(data.get("cwd"))
    os.makedirs(obs_dir, exist_ok=True)
    path = os.path.join(obs_dir, "detail-%s.jsonl" % time.strftime("%Y%m"))
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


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
        before = text[i - 1] if i > 0 else ""
        j = i + len(k)
        after = text[j] if j < len(text) else ""
        if before not in _WORD_CHARS and after not in _WORD_CHARS:
            return True
        start = i + 1


def _match_domains(prompt):
    """Prompt 本地匹配意图分桶（只返回 domain 名列表，不落明文）。"""
    try:
        with open(DOMAINS_FILE) as f:
            domains = json.load(f).get("domains", {})
    except Exception:
        return []
    low = prompt.lower()
    hits = []
    for dom, cfg in domains.items():
        for kw in (cfg or {}).get("kws", []):
            if _kw_hit(low, kw):
                hits.append(dom)
                break
    return hits[:4]


def _active_plugins(cwd):
    """当前 cwd 活跃的插件快照（user 级 + projectPath 前缀匹配的 project 级），name@ver 逗号串。"""
    try:
        path = os.path.join(os.path.expanduser("~"), ".claude", "plugins", "installed_plugins.json")
        with open(path) as f:
            data = json.load(f)
    except Exception:
        return "?"
    out = []
    for key, installs in (data.get("plugins") or {}).items():
        name = key.split("@", 1)[0]
        for inst in installs or []:
            scope = inst.get("scope")
            if scope == "user" or (scope == "project" and cwd.startswith(str(inst.get("projectPath") or "\x00"))):
                out.append("%s@%s" % (name, inst.get("version", "?")))
                break
    return ",".join(sorted(out)) if out else "-"


def _harness_snapshot(cwd):
    """Claude 会话真实加载的项目 harness 清单（文件名:字节，无内容）——报告侧算每会话

    常驻上下文成本（/ainmm:eval rules 代理信号之一）。只记本会话真进上下文的面：
    r:=常驻（顶层 AGENTS.md/CLAUDE.md + .claude/rules/*.md，无条件加载）、s:=按需
    （项目 .claude/skills/*/SKILL.md，触发才进上下文）。跨工具文件（.cursor 等）不进
    Claude 会话成本账，不在此记（发现式盘点归 /ainmm:eval 命令层）。
    """
    out = []
    try:
        for name in ("AGENTS.md", "CLAUDE.md"):
            p = os.path.join(cwd, name)
            if os.path.isfile(p):
                out.append("r:%s:%d" % (name, os.path.getsize(p)))
        rules_dir = os.path.join(cwd, ".claude", "rules")
        if os.path.isdir(rules_dir):
            for fn in sorted(os.listdir(rules_dir)):
                p = os.path.join(rules_dir, fn)
                if fn.endswith(".md") and os.path.isfile(p):
                    out.append("r:rules/%s:%d" % (fn, os.path.getsize(p)))
        skills_dir = os.path.join(cwd, ".claude", "skills")
        if os.path.isdir(skills_dir):
            for d in sorted(os.listdir(skills_dir)):
                p = os.path.join(skills_dir, d, "SKILL.md")
                if os.path.isfile(p):
                    out.append("s:skills/%s:%d" % (d, os.path.getsize(p)))
    except Exception:
        return "-"
    return ",".join(out) if out else "-"


def _known_plugins():
    """已装插件名集合（installed_plugins.json），skill-read 路径归plugin 用的比对基准。"""
    try:
        path = os.path.join(os.path.expanduser("~"), ".claude", "plugins", "installed_plugins.json")
        with open(path) as f:
            data = json.load(f)
        return {key.split("@", 1)[0] for key in (data.get("plugins") or {})}
    except Exception:
        return set()


def _skill_from_path(path, known):
    """从被 Read 的文件路径提取 plugin:skill / skill；不在任何 skills/ 目录下返回 None。

    路径形态多样（插件缓存 <插件>/<版本>/skills/、仓库检出 plugins/<插件>/skills/、
    本地 .claude/skills/<skill>/），纯位置启发式会把临近目录误当插件名——
    所以取 skills/ 前最多两段，与已知插件名集合比对，命中才算 plugin。
    """
    # Windows 的 hook payload 用反斜杠，先归一为正斜杠再按段匹配。
    segs = str(path).replace("\\", "/").split("/")
    try:
        i = segs.index("skills")
    except ValueError:
        return None
    if i + 1 >= len(segs) or not segs[i + 1]:
        return None
    skill = segs[i + 1]
    for cand in reversed(segs[max(0, i - 2) : i]):  # 近者优先
        if cand and cand in known:
            return "%s:%s" % (cand, skill)
    return skill


def _build_line(data):
    """从 hook payload 提取一行台账记录（脱敏）。不认识的事件返回 None。"""
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    ev = data.get("hook_event_name", "")
    sid = (data.get("session_id") or "")[:8]
    cwd = data.get("cwd") or ""

    def line(etype, *parts):
        return "%s | %s | %s | %s | " % (ts, etype, sid, cwd) + " | ".join(str(p) for p in parts)

    if ev in ("PreToolUse", "PostToolUse"):
        tool = data.get("tool_name", "")
        ti = data.get("tool_input") or {}
        if ev == "PreToolUse":
            if tool == "Skill":
                # 只记 skill 名（插件:skill 全名），不记参数/内容
                return line("skill", ti.get("skill", ""))
            if tool in ("Agent", "Task"):
                # 编排调度（agile-dev 角色 agent 等），只记 subagent_type
                return line("agent", ti.get("subagent_type", ""))
            return None
        # PostToolUse
        if tool in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
            # 记目标文件路径与结果标记（old/new 全文在明细库）
            path = ti.get("file_path") or ti.get("notebook_path") or ""
            return line("edit-post", tool, path, "err=" + _tool_err(data))
        if tool == "Bash":
            # 命令截断进聚合行（description/全文在明细库）
            cmd = _sanitize(_trunc(ti.get("command") or "", 160))
            return line("bash-post", "err=" + _tool_err(data), cmd)
        if tool == "Read":
            path = ti.get("file_path") or ""
            if "/skills/" not in path.replace("\\", "/"):
                return line("tool-post", tool, "err=" + _tool_err(data))
            name = _skill_from_path(path, _known_plugins())
            return line("skill-read", name) if name else line("tool-post", tool, "err=" + _tool_err(data))
        return line("tool-post", tool, "err=" + _tool_err(data))
    if ev == "UserPromptSubmit":
        prompt = data.get("prompt", "")
        if _is_synthetic_prompt(prompt):
            # 合成消息仍算一轮输入，但不做意图分桶：否则 <task-notification> 等正文会污染 domain 统计
            return line("prompt", "synthetic", "len=%d" % len(prompt))
        # 隐私：只记 sha256 摘要 + 长度 + 领域分桶，不记明文
        digest = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16]
        doms = ",".join(_match_domains(prompt)) or "-"
        return line("prompt", "sha256:" + digest, "len=%d" % len(prompt), "dom=" + doms)
    if ev == "InstructionsLoaded":
        globs = data.get("globs") or []
        if isinstance(globs, list):
            globs = ",".join(str(g) for g in globs)
        return line(
            "instructions-loaded",
            _sanitize(data.get("file_path", "")),
            "reason=" + _sanitize(data.get("load_reason", "")),
            "globs=" + (_sanitize(globs) if globs else "-"),
            "trigger=" + _sanitize(data.get("trigger_file_path", "") or "-"),
        )
    if ev == "SessionStart":
        try:
            host = socket.gethostname().split(".", 1)[0]
        except Exception:
            host = "?"
        return line(
            "session-start",
            data.get("source", ""),
            "host=" + host,
            "plugins=" + _active_plugins(cwd),
            "harness=" + _harness_snapshot(cwd),
            "head=" + _git_head(cwd),
        )
    if ev == "Stop":
        return line("stop", "head=" + _git_head(cwd))
    if ev == "PreCompact":
        return line("compact", data.get("trigger", ""))
    if ev == "SessionEnd":
        return line(
            "session-end",
            "reason=" + _sanitize(data.get("reason", "")),
            "head=" + _git_head(cwd),
        )
    return None


def append_mod_line(argv):
    """Mod 采集入口：argv = [etype, sid, cwd, 载荷...]，仅限白名单事件。

    与 stdin 模式共用 _prepare_log（轮转/权限）——台账单写入口；非法事件静默丢弃。
    """
    if len(argv) < 3 or argv[0] not in MOD_EVENTS:
        return
    etype = _sanitize(argv[0])
    sid = _sanitize(argv[1])[:8]
    cwd = _sanitize(argv[2])
    parts = [_sanitize(p) for p in argv[3:]]
    if etype in ("task-start", "task-end"):
        # 任务级产出区间锚点（mod 侧零改动，此处按 cwd 现查 git 补记）
        parts.append("head=" + _git_head(cwd))
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = "%s | %s | %s | %s" % (ts, etype, sid, cwd)
    if parts:
        line += " | " + " | ".join(parts)
    log = _prepare_log(cwd)
    fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a") as f:
        f.write(line + "\n")


def capture_outcome(argv):
    """Agent 收尾自报 outcome（1.70.0+，直写项目文本台账）。

    argv: <success|failure> [--skills 逗号清单] [--memo 一句话原因]
    sid 取 CLAUDE_CODE_SESSION_ID（无则 -）；AINMM_OBS_ENABLED=false 静默跳过；
    结果只认双值，非法用法 argparse 如实报 usage 退 2（agent 直调场景，非 hook 静默语境）。
    """
    if not _env_flag("AINMM_OBS_ENABLED", True):
        return
    ap = argparse.ArgumentParser(prog="obs-capture.py outcome", description="任务收尾 outcome 自报（遥测）")
    ap.add_argument("result", choices=("success", "failure"), help="任务结果双值（不做多档分级——伪精度）")
    ap.add_argument("--skills", default="", help="本会话实际用过的知识/skill（逗号分隔全名，只报真用过的）")
    ap.add_argument("--memo", default="", help="一句话原因——failure 的原因最有价值（负例反哺原料）")
    ns = ap.parse_args(argv)
    sid = _sanitize(os.environ.get("CLAUDE_CODE_SESSION_ID", "-"))[:8] or "-"
    cwd = os.getcwd()
    skills = _sanitize(ns.skills)[:300]
    memo = _sanitize(ns.memo)[:200]
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = "%s | outcome | %s | %s | result=%s | skills=%s | memo=%s" % (ts, sid, cwd, ns.result, skills, memo)
    log = _prepare_log()
    if not log:
        return
    fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a") as f:
        f.write(line + "\n")
    sys.stderr.write("outcome 已记录：%s（%d 个知识）\n" % (ns.result, len([x for x in skills.split(",") if x])))


def main():
    """观测 hook 入口：outcome 直调 → 读 stdin → 按事件口径落项目聚合台账与明细库；异常静默。"""
    if len(sys.argv) > 1 and sys.argv[1] == "outcome":
        capture_outcome(sys.argv[2:])
        return
    if not _env_flag("AINMM_OBS_ENABLED", True):
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--append":
        append_mod_line(sys.argv[2:])
        return
    track_reads = _env_flag("AINMM_OBS_TRACK_READS", True)
    raw = sys.stdin.read()
    if not raw.strip():
        return
    try:
        data = json.loads(raw)
    except Exception:
        return
    if not track_reads and data.get("tool_name") == "Read":
        return
    if _env_flag("AINMM_OBS_FULL", True) and data.get("hook_event_name") in ("UserPromptSubmit", "PostToolUse"):
        _write_detail(data)
    out = _build_line(data)
    if not out:
        return
    log = _prepare_log(data.get("cwd"))
    # O_CREAT 时即设 600，不依赖 umask
    fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a") as f:
        f.write(out + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # hook 红线：任何失败静默退出
    sys.exit(0)
