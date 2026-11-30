#!/usr/bin/env python3
"""ainmm 观测报告生成器——确定性计算指标，skill（ainmm:ainmm-observation）只解释不计算。

为什么存在：指标计算是脆弱的数据操作（join/去重/分桶口径），由模型每次即兴发挥不可复现。
本脚本把口径钉死——两次运行同一窗口同一台账，数字必须一致；skill 负责 §6 反馈建议的解释。

用法：
  python3 obs-report.py [--ledger DIR_OR_PATH] [--since YYYY-MM-DD] [--until YYYY-MM-DD]
                        [--min-sample N] [--project CWD前缀] [--out FILE]

默认台账 <cwd>/.claude/logs/observation/（自动并读 events.log* 含月分片 events-<YYYYMM>.log
与轮转残留 .rotating）；默认窗口最近 30 天；
--min-sample 低于该会话数的率值标「样本不足」（默认 20）；--project 只看 cwd 以该前缀开头的
会话（项目过滤，全报告生效）。
输出 markdown 到 stdout，--out 落盘。

指标口径（v3，与 references/observation.md §2 一致）：
  消费形态三类——skill（Skill 工具触发）/ skill-read（Read 直读 skill 目录文件）/
  agent（Agent/Task 调度）。同一 sid 同一 skill 同一秒只计一次（重试/重复加载去重）。
  **mod 事件优先、快照兜底（v1.6.0 起）**：同会话有 skill-prompt/agent-spawn（mod 进程内
  事件）时，该会话的 skill/agent 快照行视为同一次消费的双记、不再计入；无 mod 行的
  会话（旧版 ainmm 或 Claude Code <v2.1.287）按快照口径计。token 维度（§5）只有
  mod turn 行，快照会话无此数据。
  上下文水位（§5，1.17.0 起）：水位 = turn 行的 ctx= 字段（末次响应瞬时上下文，采集侧
  turn.step 逐请求记忆、turn.complete 落行消费）——turn 的 in/cache 字段本身是逐响应求和
  （多请求 turn 放大 N 倍），不能当瞬时上下文用。会话水位 = max(ctx)；45%/55% 经验警戒线
  只对窗口已知模型（claude 系：含 [1m] 记 1M、否则 200K）判占比，窗口未知模型（glm 等）
  只列绝对值不判 %；ctx 理论 ≤ 窗口，超窗 = 该模型/路由的 usage 翻译口径存疑。
  死 skill 分母=时间窗内 session-start 落的插件快照并集（装了才算，未装不算）。
  漏触发候选=会话 prompt 命中某领域意图（dom 分桶）但该领域 skill 全窗零触发零直读。
  过度触发候选=skill 触发的那类会话里，既无该领域意图命中也无该领域扩展名编辑。
  率值一律带分母；分母 < min-sample 标样本不足，不下结论。
  全工具采集（1.48.0+）：PostToolUse 不设 matcher——Bash 落 bash-post（err + 命令截断）、
  其余非编辑工具落 tool-post、edit-post 附 err=；err 从 tool_response 尽力判定（判不出记
  -，不进失败分母）；明细库 detail-<YYYYMM>.jsonl 全记录 prompt 明文与完整工具输入
  （AINMM_OBS_FULL 可退回纯聚合）——报告仍只出聚合指标。
  产出归因（§5D，1.48.0+）：session-start/stop 各记 head=（git 短 sha，非仓记 -）；会话
  产出 = start..stop 区间 commit（现场 git 查询，仓库失联记缺失；区间含同期其他会话的
  commit）；任务级 commit 列同口径（task 行 head=）。
  模式候选（§5E）：obs-distill（Stop 触发，节流 1h）三类统计候选——命令反复失败 ≥3 /
  重复操作固化线索 ≥5 次跨 2 会话 / 工具异常率 ≥50% 且 ≥10 次；候选不自动落盘。
  注入预算（1.68.0+）：每段清单行数上限 --budget（默认 30，0 = 全量）——超限条目压一行
  保留线索（名称逗号连排或条数提示），防报告长清单撑爆消费方上下文。
  outcome 信号（§4B，1.70.0+）：任务收尾自报 success/failure（obs-capture.py outcome
  子命令）——per-skill 成败聚合 + disputed 存疑候选（failure ≥2 且 success=0 且跨 ≥2
  会话）+ failure 明细（负例反哺原料）；采集免闸门，消费全 observe。

历史格式兼容：旧台账行（session-start 无 host=/plugins=、prompt 无 dom=、turn 无 task=）自动容错，
受影响会话计入 §0「数据覆盖」的 legacy 缺口，不混入新指标分母；1.6.0 前的行没有
mod 事件（skill-prompt/agent-spawn/agent-offer/turn），相关段落自动降级为快照口径；
1.11.0 前的行没有任务事件（task-start/task-end），§5A/§5B 自动降级为空提示。
"""

import argparse
import collections
import datetime
import glob
import json
import os
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DOMAINS_FILE = os.path.join(SCRIPT_DIR, "obs-domains.json")
DEFAULT_MIN_SAMPLE = 20


def _project_root(base):
    """沿 base 上溯到 git 仓库根（子目录 cwd 不散落台账）；非 git / git 缺失回退 base。"""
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


BUDGET_DEFAULT = 30  # 注入预算：每段清单行数上限（--budget，0 = 全量），超限压行（§6 口径）


def parse_args():
    """解析报告参数（台账路径 / 时间窗 / 样本底线 / 注入预算 / 项目过滤 / 输出路径）。"""
    ap = argparse.ArgumentParser(description="ainmm 观测报告生成器（确定性指标计算）")
    ap.add_argument(
        "--ledger",
        default=os.path.join(_project_root(os.getcwd()), ".claude", "logs", "observation"),
        help="台账目录（含 events.log[.1]）或单个台账文件（默认 <cwd>/.claude/logs/observation）",
    )
    ap.add_argument("--since", default=None, help="窗口起始 YYYY-MM-DD（默认最近 30 天）")
    ap.add_argument("--until", default=None, help="窗口结束 YYYY-MM-DD（默认今天）")
    ap.add_argument("--min-sample", type=int, default=DEFAULT_MIN_SAMPLE, help="率值的样本底线（默认 20）")
    ap.add_argument("--budget", type=int, default=BUDGET_DEFAULT, help="每段清单行数上限（默认 30；0 = 全量不压行）")
    ap.add_argument("--project", default=None, help="只看 cwd 以该前缀开头的会话（项目过滤，全报告生效）")
    ap.add_argument("--out", default=None, help="报告落盘路径（默认只打印 stdout）")
    ap.add_argument(
        "--summary-json",
        action="store_true",
        help="只打印窗口内概览单行 JSON（sessions/skill_prompts/tok_in/tok_out），供面板取数",
    )
    return ap.parse_args()


def ledger_paths(ledger):
    """展开台账路径：单文件直接用；目录取 events.log* 与 events-*.log 月分片。"""
    if os.path.isfile(ledger):
        return [ledger]
    out = []
    for pat in ("events.log*", "events-*.log"):
        for p in sorted(glob.glob(os.path.join(ledger, pat))):
            if p not in out:
                out.append(p)
    return out


def _err_of(parts):
    """载荷列里的 err= 字段（0|1|-，缺省 -）。"""
    for p in parts:
        if p.startswith("err="):
            return p[4:]
    return "-"


def load_events(paths):
    """读全部台账文件为 (ts, event, sid, cwd, payload) 列表并按时间升序。"""
    events = []
    for p in paths:
        try:
            f = open(p, errors="replace")
        except OSError:
            continue
        with f:
            for raw in f:
                parts = [x.strip() for x in raw.split("|")]
                if len(parts) < 4 or not parts[2]:
                    continue
                try:
                    ts = datetime.datetime.strptime(parts[0][:19], "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    continue
                events.append((ts, parts[1], parts[2], parts[3], parts[4:]))
    events.sort(key=lambda e: e[0])
    return events


def load_domains():
    """读本地意图分桶关键词表（obs-domains.json）；缺失/损坏返回空字典。"""
    try:
        with open(DOMAINS_FILE) as f:
            return json.load(f).get("domains", {})
    except Exception:
        return {}


def ext_of(path):
    """取文件扩展名（小写，不含点）；无扩展名返回空串。"""
    return path.rsplit(".", 1)[-1].lower() if "." in os.path.basename(path) else ""


class Session:
    """单会话聚合槽位（事件按 sid 归并后的计数器与快照）。"""

    __slots__ = (
        "first",
        "cwd",
        "prompts",
        "doms",
        "skills",
        "reads",
        "agents",
        "edits",
        "has_dom_data",
        "snapshot",
        "skill_prompts",
        "agent_spawns",
        "agent_offers",
        "turns",
        "has_mod",
        "harness",
        "has_harness",
        "head_start",
        "head_end",
        "bash_total",
        "bash_fail",
        "tool_total",
        "tool_err",
        "outcomes",
    )

    def __init__(self):
        self.first = None
        self.cwd = ""
        self.prompts = 0
        self.doms = set()  # prompt 意图分桶并集
        self.skills = []  # [(秒级ts, skill名)]，报告前去重
        self.reads = set()  # skill-read 名
        self.agents = []  # [(秒级ts, subagent_type)]
        self.edits = collections.Counter()  # 扩展名 -> 次数
        self.has_dom_data = False
        self.snapshot = None  # plugins= 快照（list 或 None）
        # —— mod 事件（v1.6.0+）——
        self.skill_prompts = []  # [(秒级ts, skill名, src, plugin)]
        self.agent_spawns = []  # [(秒级ts, subagent_type)]
        self.agent_offers = set()  # 类型集合（mod 侧已会话内去重）
        self.turns = []  # [{dur,in,out,cache_r,cache_w,model,agent}]
        self.has_mod = False
        # —— harness 快照（v1.47.0+；session-start harness= 键）——
        self.harness = None  # ['r:文件:字节'|'s:skills/名:字节', ...] 或 None（旧会话无此键；'-' 空资产记 []）
        self.has_harness = False
        # —— 全工具采集 + 产出归因（v1.48.0+）——
        self.head_start = None  # session-start head=（首个）
        self.head_end = None  # stop head=（末个）
        self.bash_total = collections.Counter()  # 归一化命令 -> 次数
        self.bash_fail = collections.Counter()  # 归一化命令 -> err=1 次数
        self.tool_total = collections.Counter()  # 工具名（含 edit(...)/Bash）-> 次数
        self.tool_err = collections.Counter()  # 工具名 -> err=1 次数
        # —— outcome 信号（v1.70.0+；收尾自报）——
        self.outcomes = []  # [{result,skills,memo,ts,sid,cwd}]


def build_sessions(events, since, until):
    """按 sid 归并窗口内事件为会话对象，并拆出项目任务台账的 start/end 行。"""
    sessions = collections.defaultdict(Session)
    tasks = {"starts": [], "ends": []}  # 项目任务台账行（1.11.0+；任务表/三维透视的派生源）
    for ts, ev, sid, cwd, payload in events:
        if ts < since or ts > until:
            continue
        s = sessions[sid]
        if s.first is None:
            s.first, s.cwd = ts, cwd
        if ev == "prompt":
            s.prompts += 1
            for part in payload:
                if part.startswith("dom="):
                    s.has_dom_data = True
                    doms = part[4:]
                    if doms and doms != "-":
                        s.doms.update(doms.split(","))
        elif ev == "skill":
            if payload:
                s.skills.append((int(ts.timestamp()), payload[0]))
        elif ev == "skill-read":
            if payload:
                s.reads.add(payload[0])
        elif ev == "agent":
            if payload:
                s.agents.append((int(ts.timestamp()), payload[0]))
        elif ev == "edit-post":
            if len(payload) >= 2:
                e = ext_of(payload[1])
                if e:
                    s.edits[e] += 1
            tool = "edit(%s)" % payload[0] if payload else "edit"
            s.tool_total[tool] += 1
            if _err_of(payload[2:] if len(payload) > 2 else []) == "1":
                s.tool_err[tool] += 1
        elif ev == "bash-post":
            cmd = " ".join((payload[1] if len(payload) > 1 else "").split())[:120]
            err = _err_of(payload[:1])
            s.bash_total[cmd] += 1
            if err == "1":
                s.bash_fail[cmd] += 1
            s.tool_total["Bash"] += 1
            if err == "1":
                s.tool_err["Bash"] += 1
        elif ev == "tool-post":
            if payload:
                s.tool_total[payload[0]] += 1
                if _err_of(payload[1:]) == "1":
                    s.tool_err[payload[0]] += 1
        elif ev == "stop":
            for part in payload:
                if part.startswith("head="):
                    s.head_end = part[5:]
        elif ev == "session-start":
            for part in payload:
                if part.startswith("plugins="):
                    snap = part[8:]
                    s.snapshot = [] if snap in ("-", "?") else snap.split(",")
                elif part.startswith("harness="):
                    hv = part[8:]
                    s.harness = [] if hv in ("-", "?") else hv.split(",")
                    s.has_harness = True
                elif part.startswith("head=") and s.head_start is None:
                    s.head_start = part[5:]
        elif ev == "skill-prompt":
            if payload:
                src = next((p[4:] for p in payload[1:] if p.startswith("src=")), "-")
                plugin = next((p[7:] for p in payload[1:] if p.startswith("plugin=")), "-")
                s.skill_prompts.append((int(ts.timestamp()), payload[0], src, plugin))
                s.has_mod = True
        elif ev == "agent-spawn":
            if payload:
                s.agent_spawns.append((int(ts.timestamp()), payload[0]))
                s.has_mod = True
        elif ev == "agent-offer":
            if payload:
                s.agent_offers.add(payload[0])
                s.has_mod = True
        elif ev == "turn":
            d = {}
            for part in payload:
                if "=" in part:
                    k, v = part.split("=", 1)
                    if k in ("dur", "in", "out", "cache_r", "cache_w", "ctx"):
                        try:
                            d[k] = int(v)
                        except ValueError:
                            pass
                    elif k in ("model", "agent", "task"):
                        d[k] = v
            if "in" in d and "out" in d:  # 完整行才计（缺核心字段的历史/残行跳过）
                s.turns.append(d)
                s.has_mod = True
        elif ev == "task-start":
            d = _kv_payload(payload, ("task", "desc", "src", "sid_full", "head"))
            if "task" in d:
                d.update(ts=ts, sid=sid, cwd=cwd)
                tasks["starts"].append(d)
                s.has_mod = True
        elif ev == "task-end":
            d = _kv_payload(payload, ("task", "src", "head"))
            if "task" in d:
                d.update(ts=ts, sid=sid, cwd=cwd)
                tasks["ends"].append(d)
                s.has_mod = True
        elif ev == "outcome":
            d = _kv_payload(payload, ("result", "skills", "memo"))
            if d.get("result") in ("success", "failure"):
                d.update(ts=ts, sid=sid, cwd=cwd)
                s.outcomes.append(d)
    return sessions, tasks


def _kv_payload(payload, keys):
    """key=value 载荷列提取（只取 keys 内的键；无 task 的残行丢弃——残缺如实不入表）。"""
    d = {}
    for part in payload:
        if "=" in part:
            k, v = part.split("=", 1)
            if k in keys:
                d[k] = v
    return d


def dedup(pairs):
    """同 (秒, 名) 只计一次——重试/重复加载去重。"""
    seen, out = set(), []
    for ts, name in pairs:
        key = (ts, name)
        if key in seen:
            continue
        seen.add(key)
        out.append(name)
    return out


def effective_skills(s):
    """该会话的 skill 消费名列表（mod skill-prompt 优先，快照兜底）。"""
    if s.skill_prompts:
        return dedup([(t, n) for t, n, _, _ in s.skill_prompts]), True
    return dedup(s.skills), False


def effective_agents(s):
    """该会话的 agent 调度名列表（mod agent-spawn 优先，快照兜底）。"""
    if s.agent_spawns:
        return dedup(s.agent_spawns), True
    return dedup(s.agents), False


def session_label(s):
    """会话展示标签：MM-DD + cwd 末段目录名。"""
    return s.first.strftime("%m-%d") + " " + s.cwd.replace("\\", "/").rsplit("/", 1)[-1]


def _git_log_lines(cwd, a, b, oneline=True):
    """现场查 a..b 区间 commit（产出归因）；参数缺失/仓库失联/失败返回 None。"""
    if not a or not b or a in ("-", "") or b in ("-", "") or a == b:
        return None
    try:
        args = (["git", "-C", cwd, "log", "--oneline"] if oneline else ["git", "-C", cwd, "rev-list", "--count"]) + [
            "%s..%s" % (a, b)
        ]
        out = subprocess.run(args, capture_output=True, text=True, timeout=3)
        if out.returncode != 0:
            return None
        if oneline:
            return [line for line in (out.stdout or "").splitlines() if line.strip()]
        v = (out.stdout or "").strip()
        return int(v) if v.isdigit() else None
    except Exception:
        return None


def skill_domain(skill_name, domains):
    """Skill 名归属的意图领域（按 obs-domains.json 前缀）；无归属返回 None。"""
    for dom, cfg in domains.items():
        for prefix in (cfg or {}).get("skills", []):
            if skill_name.startswith(prefix):
                return dom
    return None


def enumerate_installed_skills(plugins_json_path, plugin_names):
    """从 installed_plugins.json 的 installPath 枚举各插件的 skill 目录名。"""
    try:
        with open(plugins_json_path) as f:
            data = json.load(f)
    except Exception:
        return None
    out = {}
    for key, installs in (data.get("plugins") or {}).items():
        name = key.split("@", 1)[0]
        if name not in plugin_names:
            continue
        for inst in installs or []:
            skills_dir = os.path.join(str(inst.get("installPath") or ""), "skills")
            try:
                entries = [d for d in os.listdir(skills_dir) if os.path.isfile(os.path.join(skills_dir, d, "SKILL.md"))]
            except OSError:
                continue
            out.setdefault(name, set()).update(entries)
    return out


def budget_split(items, budget):
    """注入预算降级：返回（预算内条目, 超限条目）；budget<=0 视为全量不降级。"""
    if not budget or budget <= 0:
        return items, []
    return items[:budget], items[budget:]


def rest_hint(rest, render=None, tail=""):
    """超限条目压行提示：render 给出时名称逗号连排保留线索，否则只报条数。"""
    if not rest:
        return None
    names = ("：" + "、".join(render(x) for x in rest)) if render else ""
    return "（其余 %d 项压行%s——`--budget 0` 看全量%s）" % (len(rest), names, tail)


def is_disputed(success, failure, n_sessions):
    """Disputed 存疑候选判据：failure ≥2 且 success=0 且跨 ≥2 会话——只列清单不自动处置。"""
    return failure >= 2 and success == 0 and n_sessions >= 2


def fmt_markdown(sessions, domains, args, window_desc, coverage, tasks):
    """生成完整 markdown 报告（聚合 / 死 skill / 漏触发 / 任务台账 / 成本 / 模式候选 / 口径备忘）。"""
    lines = []
    add = lines.append

    # ---------- 聚合（mod 事件优先、快照兜底）----------
    all_sessions = list(sessions.values())
    n_sessions = len(all_sessions)
    skill_counts = collections.Counter()
    skill_sess = collections.defaultdict(set)
    skill_mod = collections.defaultdict(set)  # name -> 用 mod 口径计数的会话
    read_counts = collections.Counter()
    agent_counts = collections.Counter()
    agent_mod = collections.defaultdict(set)
    for sid, s in sessions.items():
        names, via_mod = effective_skills(s)
        for name in names:
            skill_counts[name] += 1
            skill_sess[name].add(sid)
            if via_mod:
                skill_mod[name].add(sid)
        for r in s.reads:
            read_counts[r] += 1
        agents, agent_via_mod = effective_agents(s)
        for name in agents:
            agent_counts[name] += 1
            if agent_via_mod:
                agent_mod[name].add(sid)

    # ---------- §0 ----------
    add("# Skill 使用观测报告（%s）" % window_desc)
    add("")
    add("> 生成：`obs-report.py`（确定性口径）｜样本底线：分母 <%d 标「样本不足」" % args.min_sample)
    add("")
    add("## §0 数据来源与覆盖")
    add("")
    add("- 台账：`.claude/logs/observation/events.log`（含轮转 .1）；窗口内 **%d 个会话**。" % n_sessions)
    if coverage["hosts"]:
        add("- 主机：%s（多主机数据混聚时各仓状态以本机为准）" % "、".join(sorted(coverage["hosts"])))
    add(
        "- 插件快照覆盖：%d/%d 会话（%.0f%%）——无快照的会话是旧格式（0.14.0 前采集），不进死 skill 分母。"
        % (coverage["snap_sessions"], n_sessions, coverage["snap_pct"])
    )
    add(
        "- 意图分桶覆盖：%d/%d 会话有 dom 数据——无 dom 的会话不进漏触发/过度触发分母。"
        % (coverage["dom_sessions"], n_sessions)
    )
    add(
        "- mod 采集覆盖：%d/%d 会话——skill 真实展开/agent 真实启动/每 turn token（ainmm ≥1.6.0 "
        "且 Claude Code v2.1.287+，重启后新会话起算）。无 mod 的会话 skill/agent 计数回退"
        "快照口径，无 token 数据（§5）。" % (coverage["mod_sessions"], n_sessions)
    )
    add(
        "- 已知局限：子代理内部 Skill/Read 是否入账未验证（agent 调度在主会话可见）；"
        "意图判定是关键词近似——是候选信号不是结论；1.48.0 起 prompt 明文与完整工具输入"
        "另落明细库 detail-<YYYYMM>.jsonl（本报告仍只出聚合指标）。"
    )
    add("")

    # ---------- §1 消费总览 ----------
    add("## §1 消费总览（skill 展开/触发 · references 直读 · agent 调度）")
    add("")
    if skill_counts or read_counts or agent_counts:

        def skill_form(name):
            mods, tot = len(skill_mod.get(name) or ()), len(skill_sess.get(name) or ())
            if mods == 0:
                return "Skill 工具"
            return "Skill 展开（mod）" if mods == tot else "Skill 展开+快照"

        def agent_form(name):
            # agent_mod 按会话记，无会话集（agent_counts 是次口径）——有任一 mod 会话即标
            return "agent 启动（mod）" if agent_mod.get(name) else "agent 调度"

        add("| 消费形态 | 对象 | 次数 | 参与会话数 |")
        add("| --- | --- | --- | --- |")
        skill_rows, skill_rest = budget_split(list(skill_counts.most_common()), args.budget)
        for name, c in skill_rows:
            add("| %s | `%s` | %d | %d |" % (skill_form(name), name, c, len(skill_sess[name])))
        read_rows, read_rest = budget_split(list(read_counts.most_common()), args.budget)
        for name, c in read_rows:
            add("| references 直读 | `%s` | %d | - |" % (name, c))
        agent_rows, agent_rest = budget_split(list(agent_counts.most_common()), args.budget)
        for name, c in agent_rows:
            add("| %s | `%s` | %d | - |" % (agent_form(name), name, c))
        for rest in (skill_rest, read_rest, agent_rest):
            if rest:
                add(rest_hint(rest, lambda kv: "`%s`" % kv[0]))
        add("")
        # agent 分母小表（mod agent-offer：被提供 vs 真实启动——死 agent 信号）
        offer_sess = collections.Counter()
        for s in sessions.values():
            for t in s.agent_offers:
                offer_sess[t] += 1
        if offer_sess:
            add("| agent 类型 | 被提供会话数（offer） | 启动次数 |")
            add("| --- | --- | --- |")
            offer_rows, offer_rest = budget_split(
                sorted(offer_sess.items(), key=lambda kv: (-kv[1], kv[0])), args.budget
            )
            for t, n in offer_rows:
                add("| `%s` | %d | %d |" % (t, n, agent_counts.get(t, 0)))
            if offer_rest:
                add(rest_hint(offer_rest, lambda kv: "`%s`" % kv[0]))
            add("")
            add("> offer 多、启动少 = 「被提供但没被调度」的候选（类比死 skill）；先排除「场景少见/近期才装」。")
            add("")
    else:
        add("（窗口内无任何 skill 消费记录）")
    add("")

    # ---------- §2 死 skill ----------
    add("## §2 死 skill（分母=窗口内插件快照并集，装了才算）")
    add("")
    snap_plugins = coverage["snap_plugins"]
    if not snap_plugins:
        add("（窗口内无插件快照数据——0.14.0 前的旧格式，从升级后第一个完整月再看本节）")
    else:
        plugins_json = os.path.join(os.path.expanduser("~"), ".claude", "plugins", "installed_plugins.json")
        installed = enumerate_installed_skills(plugins_json, snap_plugins)
        if installed is None:
            add("（无法读 %s 枚举 skill 清单）" % plugins_json)
        else:
            dead = []
            for plugin in sorted(installed):
                for sk in sorted(installed[plugin]):
                    full = "%s:%s" % (plugin, sk)
                    if full not in skill_counts and full not in read_counts:
                        dead.append(full)
            if dead:
                add("快照并集 %d 插件中，装了且零触发零直读的 skill：" % len(snap_plugins))
                add("")
                dead_kept, dead_rest = budget_split(dead, args.budget)
                for d in dead_kept:
                    add("- `%s`" % d)
                if dead_rest:
                    add("")
                    add(rest_hint(dead_rest, lambda d: "`%s`" % d))
                add("")
                add("> 零触发 ≠ 该下线：先核对是否「近期才装/场景少见」，合并下线需用户确认。")
            else:
                add("快照并集 %d 插件内无零触发零直读的 skill。" % len(snap_plugins))
    add("")

    # ---------- §3 漏触发候选 ----------
    add("## §3 漏触发候选（prompt 命中领域意图，但该领域 skill 零触发零直读）")
    add("")
    dom_miss = collections.defaultdict(list)  # dom -> [(session)]
    dom_intent_sess = collections.defaultdict(set)
    for sid, s in sessions.items():
        if not s.has_dom_data:
            continue
        eff_skills, _ = effective_skills(s)
        for dom in s.doms:
            dom_intent_sess[dom].add(sid)
            cfg = domains.get(dom) or {}
            prefixes = cfg.get("skills", [])
            fired = any(any(n.startswith(p) for p in prefixes) for n in eff_skills)
            read = any(any(n.startswith(p) for p in prefixes) for n in s.reads)
            if not fired and not read:
                dom_miss[dom].append(s)
    if dom_intent_sess:
        add("| 领域 | 意图会话数 | 零触发会话数 | 占比 | 判读 |")
        add("| --- | --- | --- | --- | --- |")
        dom_rows, dom_rest = budget_split(sorted(dom_intent_sess, key=lambda d: -len(dom_intent_sess[d])), args.budget)
        for dom in dom_rows:
            n_int, misses = len(dom_intent_sess[dom]), dom_miss[dom]
            pct = "%.0f%%" % (100.0 * len(misses) / n_int)
            verdict = "样本不足" if n_int < args.min_sample else ("需关注" if len(misses) * 2 >= n_int else "健康区间")
            add("| %s | %d | %d | %s | %s |" % (dom, n_int, len(misses), pct, verdict))
        if dom_rest:
            add(rest_hint(dom_rest, lambda d: d))
        add("")
        # 明细（预算内全列、超限压行；重复会话合并）
        detail = []
        shown = set()
        for dom in sorted(dom_miss, key=lambda d: -len(dom_miss[d])):
            for s in dom_miss[dom]:
                key = (s.first, dom)
                if key in shown:
                    continue
                shown.add(key)
                exts = (domains.get(dom) or {}).get("exts", [])
                had_edit = any(s.edits.get(e) for e in exts)
                detail.append(
                    "- %s `%s`：%s 意图，未触发%s"
                    % (
                        session_label(s),
                        s.first.strftime("%H:%M"),
                        dom,
                        "，且有相关类型编辑（漏触发嫌疑更重）"
                        if had_edit
                        else "，无相关编辑（可能小问小改不需要 skill）",
                    )
                )
        detail_kept, detail_rest = budget_split(detail, args.budget)
        for line in detail_kept:
            add(line)
        if detail_rest:
            add(rest_hint(detail_rest))
        add("")
        add(
            "> 判据：**意图命中 + 相关编辑 + 零触发** 才是重嫌疑；只意图命中可能只是随口一问。"
            "命中项去翻对应 skill 的 description 边界与触发词。"
        )
    else:
        add("（窗口内无意图分桶数据——0.14.0 前的旧格式）")
    add("")

    # ---------- §4 过度触发候选 ----------
    add("## §4 过度触发候选（触发了，但该会话无此领域意图也无相关编辑）")
    add("")
    over = collections.defaultdict(lambda: [0, 0])  # skill -> [候选数, 总触发会话数]
    for sid, s in sessions.items():
        fired, _ = effective_skills(s)
        if not fired or not s.has_dom_data:
            continue
        for name in fired:
            dom = skill_domain(name, domains)
            if dom is None:
                continue
            over[name][1] += 1
            cfg = domains.get(dom) or {}
            has_intent = dom in s.doms
            has_edit = any(s.edits.get(e) for e in cfg.get("exts", []))
            if not has_intent and not has_edit:
                over[name][0] += 1
    # 无领域归属的 skill 单列（无法判定，如实说明）
    unknown = {n for n in skill_counts if skill_domain(n, domains) is None}
    if over:
        add("| skill | 触发会话数 | 双无会话数 | 占比 | 判读 |")
        add("| --- | --- | --- | --- | --- |")
        over_rows, over_rest = budget_split(sorted(over.items(), key=lambda kv: -kv[1][0]), args.budget)
        for name, (cand, tot) in over_rows:
            pct = "%.0f%%" % (100.0 * cand / tot)
            verdict = (
                "样本不足" if tot < args.min_sample else ("需关注（边界太宽信号）" if cand * 2 >= tot else "正常区间")
            )
            add("| `%s` | %d | %d | %s | %s |" % (name, tot, cand, pct, verdict))
        if over_rest:
            add(rest_hint(over_rest, lambda kv: "`%s`" % kv[0]))
        add("")
    else:
        add("（窗口内暂无可判定的过度触发数据）")
    if unknown:
        add(
            "无法判定（不在 obs-domains.json 领域表内，双无判据不适用）：%s"
            % "、".join("`%s`" % u for u in sorted(unknown))
        )
    add("")

    # ---------- §4B outcome 信号（任务成败反馈，收尾自报，1.70.0+）----------
    add("## §4B outcome 信号（任务成败反馈——收尾自报，漏报可容忍）")
    add("")
    all_outcomes = [o for s in sessions.values() for o in s.outcomes]
    if not all_outcomes:
        add("（窗口内无 outcome 事件——self-improving 收尾自报（1.70.0+）才有本节数据，冷启动期属预期）")
        add("")
    else:
        n_ok = sum(1 for o in all_outcomes if o["result"] == "success")
        n_bad = len(all_outcomes) - n_ok
        out_sess = {o["sid"] for o in all_outcomes}
        add(
            "窗口 outcome：%d success / %d failure（%d 个会话收尾自报；只报实际用过的知识，漏报不惩罚）"
            % (n_ok, n_bad, len(out_sess))
        )
        add("")
        skill_out = collections.defaultdict(lambda: [0, 0, set()])  # skill -> [success, failure, sids]
        memo_fail = []
        for o in all_outcomes:
            ok = o["result"] == "success"
            for name in [x for x in (o.get("skills") or "").split(",") if x]:
                row = skill_out[name]
                row[0 if ok else 1] += 1
                row[2].add(o["sid"])
            if not ok:
                memo_fail.append(o)
        if skill_out:
            add("| 知识/skill | success | failure | 覆盖会话 | 判读 |")
            add("| --- | --- | --- | --- | --- |")
            ranked = sorted(skill_out.items(), key=lambda kv: (-kv[1][1], -kv[1][0], kv[0]))
            out_kept, out_rest = budget_split(ranked, args.budget)
            for name, (sc, fc, sids) in out_kept:
                if is_disputed(sc, fc, len(sids)):
                    verdict = "**存疑候选**"
                elif sc + fc < args.min_sample:
                    verdict = "样本不足"
                else:
                    verdict = "-"
                add("| `%s` | %d | %d | %d | %s |" % (name, sc, fc, len(sids), verdict))
            if out_rest:
                add(rest_hint(out_rest, lambda kv: "`%s`" % kv[0]))
            add("")
            add(
                "> 判读「存疑候选」= failure ≥2 且 success=0 且跨 ≥2 会话（disputed 判据）；"
                "只列清单，处置走 `/ainmm:update` 降权/停用对账（observe，用户确认）。"
            )
            add("")
        if memo_fail:
            add("failure 明细（负例反哺原料——沉淀/蒸馏时先看这里规避）：")
            add("")
            fail_kept, fail_rest = budget_split(sorted(memo_fail, key=lambda o: o["ts"], reverse=True), args.budget)
            for o in fail_kept:
                memo = (o.get("memo") or "-").split("\n")[0][:120]
                add(
                    "- %s `%s` · %s"
                    % (
                        o["ts"].strftime("%m-%d %H:%M"),
                        (o.get("skills") or "-").replace(",", "`、`"),
                        memo,
                    )
                )
            if fail_rest:
                add(rest_hint(fail_rest))
            add("")

    # ---------- §5 Token 成本（mod turn 事件）----------
    add("## §5 Token 成本（每 turn，mod 采集）")
    add("")
    turn_sessions = [s for s in sessions.values() if s.turns]
    if not turn_sessions:
        add("（窗口内无 turn 数据——mod 采集（ainmm ≥1.6.0 且 Claude Code v2.1.287+，重启后新会话）才有本节）")
    else:

        def fmt_n(v):
            return "{:,}".format(v)

        def agg(items, key):
            return fmt_n(sum(t[key] for t in items))

        all_turns = [(s, t) for s in turn_sessions for t in s.turns]
        n_turns = len(all_turns)
        add("| 会话数 | turn 数 | input | output | cache 读 | cache 写 |")
        add("| --- | --- | --- | --- | --- | --- |")
        add(
            "| %d | %d | %s | %s | %s | %s |"
            % (
                len(turn_sessions),
                n_turns,
                agg([t for _s, t in all_turns], "in"),
                agg([t for _s, t in all_turns], "out"),
                agg([t for _s, t in all_turns], "cache_r"),
                agg([t for _s, t in all_turns], "cache_w"),
            )
        )
        add("")
        # 归属拆分：主循环 / 各 subagent 类型（输入 token 占比——成本大头定位）
        by_agent = collections.defaultdict(lambda: [0, 0, 0])  # 归属 -> [turns, in, out]
        for _s, t in all_turns:
            a = t.get("agent", "-")
            by_agent[a][0] += 1
            by_agent[a][1] += t["in"]
            by_agent[a][2] += t["out"]
        tot_in = sum(v[1] for v in by_agent.values())
        add("| 归属 | turns | input | output | input 占比 |")
        add("| --- | --- | --- | --- | --- |")
        ordered = sorted(  # 主循环置顶，其余按 input 降序（同值按名稳定）
            ((k, v) for k, v in by_agent.items() if k != "-"), key=lambda kv: (-kv[1][1], kv[0])
        )
        if "-" in by_agent:
            ordered.insert(0, ("-", by_agent["-"]))
        agent_kept, agent_rest = budget_split(ordered, args.budget)
        for a, (n, i, o) in agent_kept:
            label = "主循环" if a == "-" else ("未知 agentId" if a == "?" else "`%s`" % a)
            pct = "%.0f%%" % (100.0 * i / tot_in) if tot_in else "-"
            add("| %s | %d | %s | %s | %s |" % (label, n, fmt_n(i), fmt_n(o), pct))
        if agent_rest:
            add(rest_hint(agent_rest))
        add("")
        # 模型分布
        by_model = collections.defaultdict(lambda: [0, 0, 0])
        for _s, t in all_turns:
            by_model[t.get("model", "?")][0] += 1
            by_model[t.get("model", "?")][1] += t["in"]
            by_model[t.get("model", "?")][2] += t["out"]
        if by_model:
            add("| 模型 | turns | input | output |")
            add("| --- | --- | --- | --- |")
            model_rows, model_rest = budget_split(sorted(by_model.items(), key=lambda kv: -kv[1][1]), args.budget)
            for m, (n, i, o) in model_rows:
                add("| `%s` | %d | %s | %s |" % (m, n, fmt_n(i), fmt_n(o)))
            if model_rest:
                add(rest_hint(model_rest, lambda kv: "`%s`" % kv[0]))
            add("")
        # 成本 top 会话（input+output 降序）
        add("成本 top 会话（按 input+output）：")
        add("")
        add("| 会话 | turns | input | output |")
        add("| --- | --- | --- | --- |")
        ranked = sorted(turn_sessions, key=lambda s: -sum(t["in"] + t["out"] for t in s.turns))
        ranked_kept, ranked_rest = budget_split(ranked, args.budget)
        for s in ranked_kept:
            i, o = sum(t["in"] for t in s.turns), sum(t["out"] for t in s.turns)
            add("| %s | %d | %s | %s |" % (session_label(s), len(s.turns), fmt_n(i), fmt_n(o)))
        if ranked_rest:
            add(rest_hint(ranked_rest, session_label))
        add("")
        # 上下文水位（会话级峰值）：ctx = 末次响应瞬时上下文（1.17.0 采集，模型无关）。
        # in/cache 字段是逐响应求和（多请求 turn 放大 N 倍），不能当瞬时水位用——教训见
        # observation.md §0.3。窗口已知模型（claude 系）判 45%/55%；窗口未知只列绝对值。
        levels_known, levels_unknown = [], []
        no_ctx_sessions = 0
        for s in turn_sessions:
            ctx_turns = [t for t in s.turns if "ctx" in t]
            if not ctx_turns:
                no_ctx_sessions += 1
                continue
            peak_t = max(ctx_turns, key=lambda t: t["ctx"])
            peak, model = peak_t["ctx"], peak_t.get("model", "?")
            m = (model or "").lower()
            win = (1000000 if "[1m]" in m else 200000) if "claude" in m else None
            target = levels_known if win is not None else levels_unknown
            target.append(((peak / win) if win else 0.0, s, peak, model, win))
        hot = [x for x in levels_known if x[0] > 0.55]
        warm = [x for x in levels_known if 0.45 < x[0] <= 0.55]
        add("上下文水位（ctx = 末次响应瞬时上下文；警戒线 45%~55% 经验值，窗口已知模型才判占比）：")
        add("")
        if not levels_known and not levels_unknown:
            add("（窗口内无可算会话：turn 行均无 ctx 字段——1.17.0 前采集或零响应中断，等新数据积累）")
            add("")
        else:
            add(
                "峰值 >55%%：**%d/%d 会话**（窗口已知模型中，「该开会话/该压缩」候选信号）；45%%~55%%：+%d 个。"
                % (len(hot), len(levels_known), len(warm))
            )
            add("")
            rows = sorted(levels_known, key=lambda x: (-x[0], -x[2])) + sorted(levels_unknown, key=lambda x: -x[2])
            shown_all = [x for x in rows if x[4] is None or x[0] > 0.45]  # 窗口已知只列超警戒线；窗口未知列绝对值
            shown, shown_rest = budget_split(shown_all, args.budget)
            add("| 会话 | 水位峰值（ctx） | 模型 | 近似窗口 | 占窗口 |")
            add("| --- | --- | --- | --- | --- |")
            for ratio, s, peak, model, win in shown:
                pct = ("%.0f%%" % (ratio * 100.0)) if win else "-（窗口未知，不判占比）"
                add(
                    "| %s | %s | `%s` | %s | %s |"
                    % (session_label(s), fmt_n(peak), model, fmt_n(win) if win else "-", pct)
                )
            if shown_rest:
                add(rest_hint(shown_rest, lambda x: session_label(x[1])))
            add("")
            notes = []
            if no_ctx_sessions:
                notes.append("%d 个会话的 turn 行无 ctx（1.17.0 前采集或零响应中断），不进水位" % no_ctx_sessions)
            if any(x[0] > 1.0 for x in levels_known):
                notes.append(
                    "存在 ctx 超近似窗口的会话——ctx 理论 ≤ 窗口，超窗说明该模型/路由的 "
                    "usage 翻译口径存疑，数字仅作绝对量参考"
                )
            if notes:
                add("> " + "；".join(notes) + "。")
                add("")
        add("> token 数据只有 mod 会话（§0 mod 覆盖率）；快照会话的 turn 不在本节分母——跨口径环比需等 mod 覆盖率上来。")
        add("")

    # ---------- §5A 项目任务台账（task-start/task-end，报告侧派生视图）----------
    add("## §5A 项目任务台账（v1.11.0 起 task-start/task-end，报告侧派生）")
    add("")
    starts, ends = tasks["starts"], tasks["ends"]
    if not starts and not ends:
        add(
            "（窗口内无任务台账数据——ainmm ≥1.11.0 且 Claude Code v2.1.287+，重启后新会话起算；"
            "交付链显式注册经 `ainmm-task-register` marker，无注册会话派子代理后记 auto 兜底任务）"
        )
        add("")
    else:
        now = datetime.datetime.now()
        starts_by_sid = collections.defaultdict(list)
        for st in starts:
            starts_by_sid[st["sid"]].append(st)
        tok_by_task = collections.defaultdict(lambda: [0, 0])  # task -> [input, output]
        assoc_by_cwd = collections.defaultdict(int)  # cwd -> 关联 turn token（入+出）
        unassoc_by_cwd = collections.defaultdict(int)  # cwd -> 未关联 turn token（入+出）
        for s in sessions.values():
            for t in s.turns:
                if "task" in t:
                    b = tok_by_task[t["task"]]
                    b[0] += t["in"]
                    b[1] += t["out"]
                    assoc_by_cwd[s.cwd] += t["in"] + t["out"]
                else:
                    unassoc_by_cwd[s.cwd] += t["in"] + t["out"]

        def dur_words(st):
            """状态二元组：end 配对优先 > 同 sid 后续 start 取代 > 超 24h 自动结项 > active。"""
            later = [x["ts"] for x in starts_by_sid.get(st["sid"], []) if x["ts"] > st["ts"]]
            next_start = min(later) if later else None
            end_ts = None
            for e in ends:
                if (
                    e["sid"] == st["sid"]
                    and e["task"] == st["task"]
                    and e["ts"] >= st["ts"]
                    and (next_start is None or e["ts"] < next_start)
                ):
                    end_ts = e["ts"] if end_ts is None else min(end_ts, e["ts"])
            if end_ts is not None:
                return "closed", end_ts
            if next_start is not None:
                return "superseded", next_start
            if (now - st["ts"]).total_seconds() > 24 * 3600:
                return "auto-closed", None
            return "active", None

        def fmt_dur(sec):
            if sec is None or sec < 0:
                return "-"
            if sec < 3600:
                return "%dm" % round(sec / 60)
            if sec < 48 * 3600:
                return "%.1fh" % (sec / 3600)
            return "%.1fd" % (sec / 86400)

        def token_words(task):
            b = tok_by_task.get(task)
            return "{:,}".format(b[0] + b[1]) if b else "-"  # 无关联 turn 如实标 -，不编 0

        def commits_words(st):
            """任务产出：start head..end head 区间 commit 数（1.48.0+；无 head 配对记 -）。"""
            h0 = st.get("head")
            h1 = None
            if h0:
                for e in ends:
                    if e["sid"] == st["sid"] and e["task"] == st["task"] and e["ts"] >= st["ts"] and e.get("head"):
                        h1 = e["head"]
                        break
            n = _git_log_lines(st["cwd"], h0, h1, oneline=False) if h0 and h1 else None
            return str(n) if n is not None else "-"

        # 按项目分组汇总（cwd → 任务/状态计数 + 关联与未关联 token）
        add("项目汇总（cwd 前缀 %s）：" % ("过滤：%s" % args.project if args.project else "全量"))
        add("")
        add(
            "| 项目（cwd） | 任务数 | closed | active | superseded | auto-closed | 关联 token（入+出） | 未关联 token |"
        )
        add("| --- | --- | --- | --- | --- | --- | --- | --- |")
        cwd_rows = {}
        for st in starts:
            row = cwd_rows.setdefault(st["cwd"], [0, 0, 0, 0, 0, 0])
            row[0] += 1
            status, _ = dur_words(st)
            row[["closed", "active", "superseded", "auto-closed"].index(status) + 1] += 1
        for cwd, row in sorted(cwd_rows.items()):
            add(
                "| %s | %d | %d | %d | %d | %d | %s | %s |"
                % (
                    cwd,
                    row[0],
                    row[1],
                    row[2],
                    row[3],
                    row[4],
                    "{:,}".format(assoc_by_cwd.get(cwd, 0)),
                    "{:,}".format(unassoc_by_cwd[cwd]) if unassoc_by_cwd.get(cwd) else "-",
                )
            )
        add("")
        # 任务清单（最新在前；时长口径见 §6）
        add(
            "任务清单（状态推导：closed=有 end；superseded=同会话后续另有 start；"
            "auto-closed=无 end 且首行距今 >24h；其余 active）："
        )
        add("")
        add("| 任务 | 描述 | 来源 | 状态 | 开始 | 时长 | token（入+出） | commit | 会话线索 |")
        add("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        task_rows, task_rest = budget_split(sorted(starts, key=lambda x: x["ts"], reverse=True), args.budget)
        for st in task_rows:
            status, until = dur_words(st)
            dur = ((until or now) - st["ts"]).total_seconds()
            clue = st.get("sid_full") or "%s（仅短前缀）" % st["sid"]
            add(
                "| `%s` | %s | %s | %s | %s | %s | %s | %s | `%s` |"
                % (
                    st["task"],
                    st.get("desc", "-") or "-",
                    st.get("src", "-") or "-",
                    status,
                    st["ts"].strftime("%m-%d %H:%M"),
                    fmt_dur(dur),
                    token_words(st["task"]),
                    commits_words(st),
                    clue,
                )
            )
        if task_rest:
            add(rest_hint(task_rest, lambda st: "`%s`" % st["task"]))
        add("")
        add(
            "> 报告是台账的派生视图：auto-closed/superseded 只是标注，不回头改台账（台账只追加）；"
            "token 列按窗口内 turn 行 `task=` 键 join，无关联 turn 如实标 -；"
            "会话线索 sid_full 精确回查、8 位 sid 列兜底前缀。"
        )
        add("")

    # ---------- §5B token 三维透视（项目 × 任务 × 代理）----------
    add("## §5B token 三维透视（cwd × task × agent，turn 行 task= 键 join）")
    add("")
    d3 = collections.defaultdict(lambda: [0, 0, 0])  # (cwd, task, agent) -> [turns, in, out]
    for s in sessions.values():
        for t in s.turns:
            row = d3[(s.cwd, t.get("task") or "（未关联）", t.get("agent", "-"))]
            row[0] += 1
            row[1] += t["in"]
            row[2] += t["out"]
    if not d3:
        add("（窗口内无 turn 数据——mod 采集（ainmm ≥1.6.0 且 Claude Code v2.1.287+）才有本节）")
        add("")
    else:
        add("| 项目（cwd） | 任务 | 代理 | turns | input | output |")
        add("| --- | --- | --- | --- | --- | --- |")
        all_rows = sorted(d3.items(), key=lambda kv: (-kv[1][1], kv[0]))
        d3_rows, d3_rest = budget_split(all_rows, args.budget)
        for (cwd, task, agent), (n, i, o) in d3_rows:
            add(
                "| %s | %s | %s | %d | %s | %s |"
                % (
                    cwd,
                    "`%s`" % task if task != "（未关联）" else task,
                    "`%s`" % agent if agent not in ("-", "?") else ("主循环" if agent == "-" else "未知 agentId"),
                    n,
                    "{:,}".format(i),
                    "{:,}".format(o),
                )
            )
        if d3_rest:
            add("")
            add(rest_hint(d3_rest, tail="——过滤某项目用 --project 前缀"))
        add("")
        add("> 「未关联」= turn 发生时会话无活跃任务（宁缺毋滥不猜归属）；无 task= 键的旧行同样归此桶。")
        add("")

    # ---------- §5C 项目 harness 常驻成本榜（session-start harness=，1.47.0+）----------
    add("## §5C 项目 harness 常驻成本榜（session-start harness 快照）")
    add("")
    hs_sessions = [s for s in sessions.values() if s.has_harness]
    if not hs_sessions:
        add(
            "（窗口内无 harness 快照数据——ainmm ≥1.47.0 且重启后的会话才采集；"
            "成本盘点可先用 /ainmm:eval 的发现式盘点，无需等台账）"
        )
        add("")
    else:
        res = {}  # (cwd, 资产名) -> [字节数(窗口内最大), 暴露会话数]——r:=常驻
        ondemand = {}  # (cwd, skill 名) -> 潜在字节——s:=按需
        for s in hs_sessions:
            for item in s.harness or []:
                try:
                    kind, name, size = item.rsplit(":", 2)
                    size = int(size)
                except ValueError:
                    continue
                if kind == "r":
                    row = res.setdefault((s.cwd, name), [size, 0])
                    row[0] = max(row[0], size)
                    row[1] += 1
                elif kind == "s":
                    ondemand[(s.cwd, name)] = max(ondemand.get((s.cwd, name), 0), size)
        add(
            "> 口径：r:=常驻资产（AGENTS.md/CLAUDE.md/`.claude/rules/*.md`，每会话无条件进上下文，"
            "累计暴露=字节×出现会话数）；s:=项目 skills（触发才进上下文，只列潜在体积）。"
            "字节数取窗口内最大值（保守）。只记 Claude 会话真实加载面——跨工具文件"
            "（`.cursor` 等）不进本账（发现式盘点归 `/ainmm:eval`）。"
        )
        add("")
        if res:
            add("| 项目（cwd） | 常驻资产 | 字节 | 暴露会话数 | 累计暴露（字节×会话） |")
            add("| --- | --- | --- | --- | --- |")
            res_rows, res_rest = budget_split(
                sorted(res.items(), key=lambda kv: (-kv[1][0] * kv[1][1], kv[0])), args.budget
            )
            for (cwd, name), (size, n) in res_rows:
                add("| %s | `%s` | %s | %d | %s |" % (cwd, name, "{:,}".format(size), n, "{:,}".format(size * n)))
            if res_rest:
                add(rest_hint(res_rest, lambda kv: "`%s`" % kv[0][1]))
            add("")
            add(
                "> 高累计暴露 + §2/§3 零使用证据 + update 陈旧 → `/ainmm:eval` 高嫌疑抽检候选"
                "（rules 无真 A/B，走代理信号；处置需用户确认）。"
            )
        else:
            add("（窗口内会话均无常驻 harness 资产——AGENTS.md/CLAUDE.md/`.claude/rules` 均不存在）")
        if ondemand:
            add("")
            add("| 项目（cwd） | 项目 skill（按需） | 潜在字节 |")
            add("| --- | --- | --- |")
            od_rows, od_rest = budget_split(sorted(ondemand.items(), key=lambda kv: (-kv[1], kv[0])), args.budget)
            for (cwd, name), size in od_rows:
                add("| %s | `%s` | %s |" % (cwd, name, "{:,}".format(size)))
            if od_rest:
                add(rest_hint(od_rest, lambda kv: "`%s`" % kv[0][1]))
        add("")
        add(
            "（harness 快照覆盖率：%d/%d 会话——1.47.0 前的旧会话无此字段，不在本节分母）"
            % (len(hs_sessions), len(sessions))
        )
    add("")

    # ---------- §5D 会话产出归因（head 快照，1.48.0+）----------
    add("## §5D 会话产出归因（session-start/stop 的 head= 配对）")
    add("")
    head_sessions = [s for s in sessions.values() if s.head_start and s.head_end]
    if not head_sessions:
        add("（窗口内无 head 快照对——ainmm ≥1.48.0 且重启后的会话才采集）")
        add("")
    else:
        moved, uncommitted = [], 0
        for s in sorted(head_sessions, key=lambda x: x.first, reverse=True):
            if s.head_start == s.head_end:
                if sum(s.edits.values()):
                    uncommitted += 1
                continue
            commits = _git_log_lines(s.cwd, s.head_start, s.head_end)
            if commits:
                moved.append((s, commits))
        if moved:
            add("| 会话 | 产出 commits | 区间首条 |")
            add("| --- | --- | --- |")
            moved_kept, moved_rest = budget_split(moved, args.budget)
            for s, commits in moved_kept:
                add("| %s | %d | `%s` |" % (session_label(s), len(commits), commits[0][:60]))
            if moved_rest:
                add(rest_hint(moved_rest, lambda sc: session_label(sc[0])))
            add("")
        else:
            add("（窗口内 head 有变化的会话 0 个——产出为空或区间查询不可达）")
            add("")
        if uncommitted:
            add("> %d 个会话有编辑但 head 无变化——未提交/仅探索线索，非定论。" % uncommitted)
        add(
            "> 口径：head 区间 `git log start..end` 现场查询（仓库仍在本地才可算，失联记缺失）；"
            "区间含同期其他会话的 commit，非纯本会话产出；任务级精确归因看 §5A commit 列。"
        )
        add("")

    # ---------- §5E 工具失败与模式候选（err 标记 + obs-distill，1.48.0+）----------
    add("## §5E 工具失败与模式候选（bash-post/tool-post err + distill 候选）")
    add("")
    tool_rows = collections.defaultdict(lambda: [0, 0])
    bash_fail_rows = collections.defaultdict(lambda: [0, set()])
    for _sid, s in sessions.items():
        for t, n in s.tool_total.items():
            tool_rows[t][0] += n
            tool_rows[t][1] += s.tool_err.get(t, 0)
        for cmd, n in s.bash_fail.items():
            row = bash_fail_rows[(s.cwd, cmd)]
            row[0] += n
            row[1].add(_sid)
    if tool_rows:
        add("| 工具 | 调用数 | err=1 | 占比 |")
        add("| --- | --- | --- | --- |")
        tool_kept, tool_rest = budget_split(sorted(tool_rows.items(), key=lambda kv: -kv[1][0]), args.budget)
        for t, (tot, err) in tool_kept:
            add("| `%s` | %d | %d | %.0f%% |" % (t, tot, err, (100.0 * err / tot) if tot else 0.0))
        if tool_rest:
            add(rest_hint(tool_rest, lambda kv: "`%s`" % kv[0]))
        add("")
        add("> err=-（响应形状未知）不进失败分母；err 判定口径见 §6。")
        add("")
    if bash_fail_rows:
        add("反复失败命令 top（同 (项目, 命令) 的 err=1 计数）：")
        add("")
        bash_kept, bash_rest = budget_split(sorted(bash_fail_rows.items(), key=lambda kv: -kv[1][0]), args.budget)
        for (cwd, cmd), (n, sids) in bash_kept:
            add(
                "- %s · `%s` ×%d / %d 会话"
                % (cwd.replace("\\", "/").rsplit("/", 1)[-1] or cwd, cmd or "(空命令)", n, len(sids))
            )
        if bash_rest:
            add(rest_hint(bash_rest))
        add("")
    add("模式候选（obs-distill Stop 统计提炼器，节流 1h/次；只产候选不自动落盘，确认走既有升维判据）：")
    add("")
    ledger = getattr(args, "ledger", None) or os.path.join(os.getcwd(), ".claude", "logs", "observation")
    ledger_dir = ledger if os.path.isdir(ledger) else (os.path.dirname(ledger) or ".")
    distill_files = sorted(glob.glob(os.path.join(ledger_dir, "distill-*.md")))
    if distill_files:
        try:
            with open(distill_files[-1], errors="replace") as f:
                cands = [line.rstrip() for line in f if line.lstrip().startswith("- ")]
            add("> 源：%s（%d 条候选）" % (os.path.basename(distill_files[-1]), len(cands)))
            add("")
            cand_kept, cand_rest = budget_split(cands, args.budget)
            for line in cand_kept:
                add(line)
            if cand_rest:
                add(rest_hint(cand_rest))
        except OSError:
            add("（最新 distill 文件读取失败）")
    else:
        add("（暂无——提炼器 1.48.0 起、Stop 节流产出，需新数据积累）")
    add("")

    # ---------- §6 口径备忘 ----------
    add("## §6 口径备忘")
    add("")
    add(
        "- 同一秒同 skill 重试去重；references 直读按「会话内出现过」计（同名去重）；"
        "edit-pre（历史事件）不参与计算；sid 取前 8 位，冲突概率忽略。"
    )
    add(
        "- mod 事件优先、快照兜底：同会话有 skill-prompt/agent-spawn 时，该会话的 "
        "skill/agent 快照行不计（视为同一次消费的双记）；跨窗口混排时形态列标「展开+快照」。"
    )
    add(
        "- turn 行只记有 usage 的 turn（零响应即中断不落行）；agent= 由 agent-spawn 的 "
        "agentId→类型映射推出，映射缺失记 ?（mod 重载窗口）；agent-offer 会话内同类型只计一次。"
    )
    add(
        "- 任务台账（§5A/§5B，1.11.0+）：状态=有 end 记 closed / 同会话后续另有 start 记 "
        "superseded（隐式取代）/ 无 end 且首行距今 >24h 记 auto-closed（报告侧标注不改台账）/ "
        "其余 active；时长= start→end（closed）、start→被取代时点（superseded）、"
        "start→now（active 与 auto-closed）；token 按 turn 行 `task=` 键 join（窗口内跨会话同任务合并）；"
        "turn 无 task= 键（无活跃任务或 1.11.0 前旧行）归「未关联」，不猜归属。"
    )
    add("- 率值只是信号：处置永远回到 description 两段式边界（该触发/不该触发）与人工确认，不自动改。")
    add(
        "- 上下文水位（§5）：水位 = turn 行 ctx= 字段（末次响应瞬时上下文，1.17.0 起采集）"
        "——turn 的 in/cache 字段是逐响应求和（多请求 turn 放大 N 倍），不能当瞬时上下文用；"
        "会话水位 = max(ctx)；45%~55% 经验警戒线只对窗口已知模型（claude 系：含 [1m] 记 1M、"
        "否则 200K）判占比，窗口未知模型只列绝对值不判 %；ctx 理论 ≤ 窗口，超窗 = usage 翻译口径存疑。"
    )
    add(
        "- harness 快照（§5C，1.47.0+）：session-start `harness=` 键（r:=常驻 "
        "AGENTS.md/CLAUDE.md/`.claude/rules/*.md`；s:=项目 skills 潜在体积）；"
        "字节数取窗口内最大值（保守）；累计暴露=字节×出现会话数（常驻资产每会话进上下文的近似口径）；"
        "跨工具文件（`.cursor` 等）不进 Claude 会话成本账，不在本节。"
    )
    add(
        "- 全工具采集（1.48.0+）：PostToolUse 不设 matcher——Bash 落 bash-post（err + 命令截断 160 字）、"
        "其余非编辑工具落 tool-post、edit-post 附 err=；err 从 tool_response 尽力判定"
        "（判不出记 -，不进失败分母）；明细库 detail-<YYYYMM>.jsonl 全记录 prompt 明文与完整工具输入"
        "（AINMM_OBS_FULL=false 退回纯聚合），报告只出聚合指标。"
    )
    add(
        "- 产出归因（§5D/§5A commit 列，1.48.0+）：head= 是采集时点的 git 短 sha（非仓/失败记 -）；"
        "会话/任务产出 = start..end 区间 commit（现场 git 查询，仓库失联记 -；"
        "区间含同期其他会话的 commit，非纯本会话产出）。"
    )
    add(
        "- 模式候选（§5E）：obs-distill（Stop 触发、节流 1h、AINMM_OBS_ENABLED 关则停）"
        "三类统计候选——命令反复失败 ≥3 / 固化线索 ≥5 次跨 2 会话 / 工具异常率 ≥50% 且 ≥10 次；"
        "语义分析默认关（AINMM_OBS_SEMANTIC=1 开，haiku 单提示）；候选不自动落盘。"
    )
    add(
        "- 注入预算（1.68.0+）：每段清单行数上限 `--budget`（默认 30，0 = 全量），"
        "超限条目压一行保留线索（名称逗号连排或条数提示）——防报告长清单撑爆消费方上下文。"
    )
    add(
        "- outcome 信号（§4B，1.70.0+）：任务收尾自报 success/failure（obs-capture.py outcome 子命令，"
        "sid 取 CLAUDE_CODE_SESSION_ID）；采集免闸门（遥测非落盘知识），漏报可容忍、任务中途不报；"
        "存疑候选判据 failure ≥2 且 success=0 且跨 ≥2 会话，消费全 observe——处置走 update 提议-确认。"
    )
    add("")
    add("## §7 反馈建议")
    add("")
    add(
        "（由 ainmm:ainmm-observation 结合 §1-§6 解释补写：调哪个 description / 哪个 skill 合并下线 / "
        "分级如何调 / 成本大头在哪些 agent·模型·会话、哪些会话上下文水位超 45%~55% 警戒线；"
        "每条建议标注依据的指标行，并标「需用户确认」。）"
    )
    add("")
    return "\n".join(lines)


def main():
    """命令行入口：读台账 → 建会话 → 生成 markdown（stdout 或 --out 落盘）；--summary-json 只出单行概览 JSON。"""
    args = parse_args()
    until = datetime.datetime.combine(
        datetime.date.fromisoformat(args.until) if args.until else datetime.date.today(), datetime.time.max
    )
    if args.since:
        since = datetime.datetime.combine(datetime.date.fromisoformat(args.since), datetime.time.min)
    else:
        since = datetime.datetime.combine(until.date() - datetime.timedelta(days=30), datetime.time.min)
    events = load_events(ledger_paths(args.ledger))
    if args.project:
        events = [e for e in events if e[3].startswith(args.project)]
    if args.summary_json:
        sessions, _tasks = build_sessions(events, since, until)
        tok_in = tok_out = 0
        for s in sessions.values():
            for t in s.turns:
                tok_in += t["in"]
                tok_out += t["out"]
        skill_prompts = sum(1 for e in events if e[1] == "skill-prompt" and since <= e[0] <= until)
        print(
            json.dumps(
                {
                    "sessions": len(sessions),
                    "skill_prompts": skill_prompts,
                    "tok_in": tok_in,
                    "tok_out": tok_out,
                }
            )
        )
        return
    sessions, tasks = build_sessions(events, since, until)
    domains = load_domains()

    coverage = {"hosts": set(), "snap_sessions": 0, "dom_sessions": 0, "snap_plugins": set(), "mod_sessions": 0}
    for s in sessions.values():
        if s.snapshot is not None:
            coverage["snap_sessions"] += 1
            for p in s.snapshot:
                coverage["snap_plugins"].add(p.split("@", 1)[0])
        if s.has_dom_data:
            coverage["dom_sessions"] += 1
        if s.has_mod:
            coverage["mod_sessions"] += 1
    coverage["snap_pct"] = (100.0 * coverage["snap_sessions"] / len(sessions)) if sessions else 0.0
    # host 从原始事件里取（session-start 载荷）
    for ts, ev, sid, cwd, payload in events:
        if since <= ts <= until and ev == "session-start":
            for part in payload:
                if part.startswith("host="):
                    coverage["hosts"].add(part[5:])

    window_desc = "%s ~ %s" % (since.date(), until.date())
    if args.project:
        window_desc = "项目 %s · %s" % (args.project, window_desc)
    md = fmt_markdown(sessions, domains, args, window_desc, coverage, tasks)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w") as f:
            f.write(md)
        print("报告已写入 %s" % args.out, file=sys.stderr)
    else:
        print(md)


if __name__ == "__main__":
    main()
