#!/usr/bin/env python3
"""ainmm 观测报告生成器——确定性计算指标，skill（ainmm:ainmm-observation）只解释不计算。

为什么存在：指标计算是脆弱的数据操作（join/去重/分桶口径），由模型每次即兴发挥不可复现。
本脚本把口径钉死——两次运行同一窗口同一台账，数字必须一致；skill 负责 §6 反馈建议的解释。

用法：
  python3 obs-report.py [--ledger DIR_OR_PATH] [--since YYYY-MM-DD] [--until YYYY-MM-DD]
                        [--min-sample N] [--out FILE]

默认台账 ~/.claude/observation/（自动并读 events.log + events.log.1）；默认窗口最近 30 天；
--min-sample 低于该会话数的率值标「样本不足」（默认 20）。输出 markdown 到 stdout，--out 落盘。

指标口径（v2，与 references/observation.md §2 一致）：
  消费形态三类——skill（Skill 工具触发）/ skill-read（Read 直读 skill 目录文件）/
  agent（Agent/Task 调度）。同一 sid 同一 skill 同一秒只计一次（重试/重复加载去重）。
  死 skill 分母=时间窗内 session-start 落的插件快照并集（装了才算，未装不算）。
  漏触发候选=会话 prompt 命中某领域意图（dom 分桶）但该领域 skill 全窗零触发零直读。
  过度触发候选=skill 触发的那类会话里，既无该领域意图命中也无该领域扩展名编辑。
  率值一律带分母；分母 < min-sample 标样本不足，不下结论。

历史格式兼容：旧台账行（session-start 无 host=/plugins=、prompt 无 dom=）自动容错，
受影响会话计入 §0「数据覆盖」的 legacy 缺口，不混入新指标分母。
"""
import argparse
import collections
import datetime
import glob
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DOMAINS_FILE = os.path.join(SCRIPT_DIR, 'obs-domains.json')
DEFAULT_MIN_SAMPLE = 20


def parse_args():
    ap = argparse.ArgumentParser(description='ainmm 观测报告生成器（确定性指标计算）')
    ap.add_argument('--ledger', default=os.path.join(os.path.expanduser('~'), '.claude', 'observation'),
                    help='台账目录（含 events.log[.1]）或单个台账文件（默认 ~/.claude/observation）')
    ap.add_argument('--since', default=None, help='窗口起始 YYYY-MM-DD（默认最近 30 天）')
    ap.add_argument('--until', default=None, help='窗口结束 YYYY-MM-DD（默认今天）')
    ap.add_argument('--min-sample', type=int, default=DEFAULT_MIN_SAMPLE, help='率值的样本底线（默认 20）')
    ap.add_argument('--out', default=None, help='报告落盘路径（默认只打印 stdout）')
    return ap.parse_args()


def ledger_paths(ledger):
    if os.path.isfile(ledger):
        return [ledger]
    return sorted(glob.glob(os.path.join(ledger, 'events.log*')))


def load_events(paths):
    events = []
    for p in paths:
        try:
            f = open(p, errors='replace')
        except OSError:
            continue
        with f:
            for raw in f:
                parts = [x.strip() for x in raw.split('|')]
                if len(parts) < 4 or not parts[2]:
                    continue
                try:
                    ts = datetime.datetime.strptime(parts[0][:19], '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    continue
                events.append((ts, parts[1], parts[2], parts[3], parts[4:]))
    events.sort(key=lambda e: e[0])
    return events


def load_domains():
    try:
        with open(DOMAINS_FILE) as f:
            return json.load(f).get('domains', {})
    except Exception:
        return {}


def ext_of(path):
    return path.rsplit('.', 1)[-1].lower() if '.' in os.path.basename(path) else ''


class Session:
    __slots__ = ('first', 'cwd', 'prompts', 'doms', 'skills', 'reads', 'agents',
                 'edits', 'has_dom_data', 'snapshot')

    def __init__(self):
        self.first = None
        self.cwd = ''
        self.prompts = 0
        self.doms = set()        # prompt 意图分桶并集
        self.skills = []         # [(秒级ts, skill名)]，报告前去重
        self.reads = set()       # skill-read 名
        self.agents = []         # [(秒级ts, subagent_type)]
        self.edits = collections.Counter()  # 扩展名 -> 次数
        self.has_dom_data = False
        self.snapshot = None     # plugins= 快照（list 或 None）


def build_sessions(events, since, until):
    sessions = collections.defaultdict(Session)
    for ts, ev, sid, cwd, payload in events:
        if ts < since or ts > until:
            continue
        s = sessions[sid]
        if s.first is None:
            s.first, s.cwd = ts, cwd
        if ev == 'prompt':
            s.prompts += 1
            for part in payload:
                if part.startswith('dom='):
                    s.has_dom_data = True
                    doms = part[4:]
                    if doms and doms != '-':
                        s.doms.update(doms.split(','))
        elif ev == 'skill':
            if payload:
                s.skills.append((int(ts.timestamp()), payload[0]))
        elif ev == 'skill-read':
            if payload:
                s.reads.add(payload[0])
        elif ev == 'agent':
            if payload:
                s.agents.append((int(ts.timestamp()), payload[0]))
        elif ev == 'edit-post':
            if len(payload) >= 2:
                e = ext_of(payload[1])
                if e:
                    s.edits[e] += 1
        elif ev == 'session-start':
            for part in payload:
                if part.startswith('plugins='):
                    snap = part[8:]
                    s.snapshot = [] if snap in ('-', '?') else snap.split(',')
    return sessions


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


def session_label(s):
    return s.first.strftime('%m-%d') + ' ' + s.cwd.rsplit('/', 1)[-1]


def skill_domain(skill_name, domains):
    """skill 名归属的意图领域（按 obs-domains.json 前缀）；无归属返回 None。"""
    for dom, cfg in domains.items():
        for prefix in (cfg or {}).get('skills', []):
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
    for key, installs in (data.get('plugins') or {}).items():
        name = key.split('@', 1)[0]
        if name not in plugin_names:
            continue
        for inst in installs or []:
            skills_dir = os.path.join(str(inst.get('installPath') or ''), 'skills')
            try:
                entries = [d for d in os.listdir(skills_dir)
                           if os.path.isfile(os.path.join(skills_dir, d, 'SKILL.md'))]
            except OSError:
                continue
            out.setdefault(name, set()).update(entries)
    return out


def fmt_markdown(sessions, domains, args, window_desc, coverage):
    lines = []
    add = lines.append

    # ---------- 聚合 ----------
    all_sessions = list(sessions.values())
    n_sessions = len(all_sessions)
    skill_counts = collections.Counter()
    skill_sess = collections.defaultdict(set)
    read_counts = collections.Counter()
    agent_counts = collections.Counter()
    for sid, s in sessions.items():
        for name in dedup(s.skills):
            skill_counts[name] += 1
            skill_sess[name].add(sid)
        for r in s.reads:
            read_counts[r] += 1
        for name in dedup(s.agents):
            agent_counts[name] += 1

    # ---------- §0 ----------
    add('# Skill 使用观测报告（%s）' % window_desc)
    add('')
    add('> 生成：`obs-report.py`（确定性口径）｜样本底线：分母 <%d 标「样本不足」' % args.min_sample)
    add('')
    add('## §0 数据来源与覆盖')
    add('')
    add('- 台账：`~/.claude/observation/events.log`（含轮转 .1）；窗口内 **%d 个会话**。' % n_sessions)
    if coverage['hosts']:
        add('- 主机：%s（多主机数据混聚时各仓状态以本机为准）' % '、'.join(sorted(coverage['hosts'])))
    add('- 插件快照覆盖：%d/%d 会话（%.0f%%）——无快照的会话是旧格式（0.14.0 前采集），不进死 skill 分母。'
        % (coverage['snap_sessions'], n_sessions, coverage['snap_pct']))
    add('- 意图分桶覆盖：%d/%d 会话有 dom 数据——无 dom 的会话不进漏触发/过度触发分母。'
        % (coverage['dom_sessions'], n_sessions))
    add('- 已知局限：子代理内部 Skill/Read 是否入账未验证（agent 调度在主会话可见）；'
        'prompt 只落领域标签与摘要，意图判定是关键词近似——是候选信号不是结论。')
    add('')

    # ---------- §1 消费总览 ----------
    add('## §1 消费总览（skill 触发 / references 直读 / agent 调度）')
    add('')
    if skill_counts or read_counts or agent_counts:
        add('| 消费形态 | 对象 | 次数 | 参与会话数 |')
        add('| --- | --- | --- | --- |')
        for name, c in skill_counts.most_common():
            add('| Skill 工具 | `%s` | %d | %d |' % (name, c, len(skill_sess[name])))
        for name, c in read_counts.most_common():
            add('| references 直读 | `%s` | %d | - |' % (name, c))
        for name, c in agent_counts.most_common():
            add('| agent 调度 | `%s` | %d | - |' % (name, c))
    else:
        add('（窗口内无任何 skill 消费记录）')
    add('')

    # ---------- §2 死 skill ----------
    add('## §2 死 skill（分母=窗口内插件快照并集，装了才算）')
    add('')
    snap_plugins = coverage['snap_plugins']
    if not snap_plugins:
        add('（窗口内无插件快照数据——0.14.0 前的旧格式，从升级后第一个完整月再看本节）')
    else:
        plugins_json = os.path.join(os.path.expanduser('~'), '.claude', 'plugins', 'installed_plugins.json')
        installed = enumerate_installed_skills(plugins_json, snap_plugins)
        if installed is None:
            add('（无法读 %s 枚举 skill 清单）' % plugins_json)
        else:
            dead = []
            for plugin in sorted(installed):
                for sk in sorted(installed[plugin]):
                    full = '%s:%s' % (plugin, sk)
                    if full not in skill_counts and full not in read_counts:
                        dead.append(full)
            if dead:
                add('快照并集 %d 插件中，装了且零触发零直读的 skill：' % len(snap_plugins))
                add('')
                for d in dead:
                    add('- `%s`' % d)
                add('')
                add('> 零触发 ≠ 该下线：先核对是否「近期才装/场景少见」，合并下线需用户确认。')
            else:
                add('快照并集 %d 插件内无零触发零直读的 skill。' % len(snap_plugins))
    add('')

    # ---------- §3 漏触发候选 ----------
    add('## §3 漏触发候选（prompt 命中领域意图，但该领域 skill 零触发零直读）')
    add('')
    dom_miss = collections.defaultdict(list)   # dom -> [(session)]
    dom_intent_sess = collections.defaultdict(set)
    for sid, s in sessions.items():
        if not s.has_dom_data:
            continue
        for dom in s.doms:
            dom_intent_sess[dom].add(sid)
            cfg = domains.get(dom) or {}
            prefixes = cfg.get('skills', [])
            fired = any(any(n.startswith(p) for p in prefixes) for n in dedup(s.skills))
            read = any(any(n.startswith(p) for p in prefixes) for n in s.reads)
            if not fired and not read:
                dom_miss[dom].append(s)
    if dom_intent_sess:
        add('| 领域 | 意图会话数 | 零触发会话数 | 占比 | 判读 |')
        add('| --- | --- | --- | --- | --- |')
        for dom in sorted(dom_intent_sess, key=lambda d: -len(dom_intent_sess[d])):
            n_int, misses = len(dom_intent_sess[dom]), dom_miss[dom]
            pct = '%.0f%%' % (100.0 * len(misses) / n_int)
            verdict = '样本不足' if n_int < args.min_sample else ('需关注' if len(misses) * 2 >= n_int else '健康区间')
            add('| %s | %d | %d | %s | %s |' % (dom, n_int, len(misses), pct, verdict))
        add('')
        # 明细（最多 15 行，重复会话合并）
        shown = set()
        n_shown = 0
        for dom in sorted(dom_miss, key=lambda d: -len(dom_miss[d])):
            for s in dom_miss[dom]:
                key = (s.first, dom)
                if key in shown:
                    continue
                shown.add(key)
                exts = (domains.get(dom) or {}).get('exts', [])
                had_edit = any(s.edits.get(e) for e in exts)
                add('- %s `%s`：%s 意图，未触发%s' % (
                    session_label(s), s.first.strftime('%H:%M'), dom,
                    '，且有相关类型编辑（漏触发嫌疑更重）' if had_edit else '，无相关编辑（可能小问小改不需要 skill）'))
                n_shown += 1
                if n_shown >= 15:
                    break
            if n_shown >= 15:
                break
        add('')
        add('> 判据：**意图命中 + 相关编辑 + 零触发** 才是重嫌疑；只意图命中可能只是随口一问。'
            '命中项去翻对应 skill 的 description 边界与触发词。')
    else:
        add('（窗口内无意图分桶数据——0.14.0 前的旧格式）')
    add('')

    # ---------- §4 过度触发候选 ----------
    add('## §4 过度触发候选（触发了，但该会话无此领域意图也无相关编辑）')
    add('')
    over = collections.defaultdict(lambda: [0, 0])  # skill -> [候选数, 总触发会话数]
    for sid, s in sessions.items():
        fired = dedup(s.skills)
        if not fired or not s.has_dom_data:
            continue
        for name in fired:
            dom = skill_domain(name, domains)
            if dom is None:
                continue
            over[name][1] += 1
            cfg = domains.get(dom) or {}
            has_intent = dom in s.doms
            has_edit = any(s.edits.get(e) for e in cfg.get('exts', []))
            if not has_intent and not has_edit:
                over[name][0] += 1
    # 无领域归属的 skill 单列（无法判定，如实说明）
    unknown = {n for n in skill_counts if skill_domain(n, domains) is None}
    if over:
        add('| skill | 触发会话数 | 双无会话数 | 占比 | 判读 |')
        add('| --- | --- | --- | --- | --- |')
        for name, (cand, tot) in sorted(over.items(), key=lambda kv: -kv[1][0]):
            pct = '%.0f%%' % (100.0 * cand / tot)
            verdict = '样本不足' if tot < args.min_sample else ('需关注（边界太宽信号）' if cand * 2 >= tot else '正常区间')
            add('| `%s` | %d | %d | %s | %s |' % (name, tot, cand, pct, verdict))
        add('')
    else:
        add('（窗口内暂无可判定的过度触发数据）')
    if unknown:
        add('无法判定（不在 obs-domains.json 领域表内，双无判据不适用）：%s'
            % '、'.join('`%s`' % u for u in sorted(unknown)))
    add('')

    # ---------- §5 口径备忘 ----------
    add('## §5 口径备忘')
    add('')
    add('- 同一秒同 skill 重试去重；references 直读按「会话内出现过」计（同名去重）；edit-pre（历史事件）不参与计算；sid 取前 8 位，冲突概率忽略。')
    add('- 率值只是信号：处置永远回到 description 两段式边界（该触发/不该触发）与人工确认，不自动改。')
    add('')
    add('## §6 反馈建议')
    add('')
    add('（由 ainmm:ainmm-observation 结合 §1-§5 解释补写：调哪个 description / 哪个 skill 合并下线 / '
        '分级如何调；每条建议标注依据的指标行，并标「需用户确认」。）')
    add('')
    return '\n'.join(lines)


def main():
    args = parse_args()
    until = datetime.datetime.combine(
        datetime.date.fromisoformat(args.until) if args.until else datetime.date.today(),
        datetime.time.max)
    if args.since:
        since = datetime.datetime.combine(datetime.date.fromisoformat(args.since), datetime.time.min)
    else:
        since = datetime.datetime.combine(until.date() - datetime.timedelta(days=30), datetime.time.min)
    events = load_events(ledger_paths(args.ledger))
    sessions = build_sessions(events, since, until)
    domains = load_domains()

    coverage = {'hosts': set(), 'snap_sessions': 0, 'dom_sessions': 0, 'snap_plugins': set()}
    for s in sessions.values():
        if s.snapshot is not None:
            coverage['snap_sessions'] += 1
            for p in s.snapshot:
                coverage['snap_plugins'].add(p.split('@', 1)[0])
        if s.has_dom_data:
            coverage['dom_sessions'] += 1
    coverage['snap_pct'] = (100.0 * coverage['snap_sessions'] / len(sessions)) if sessions else 0.0
    # host 从原始事件里取（session-start 载荷）
    for ts, ev, sid, cwd, payload in events:
        if since <= ts <= until and ev == 'session-start':
            for part in payload:
                if part.startswith('host='):
                    coverage['hosts'].add(part[5:])

    window_desc = '%s ~ %s' % (since.date(), until.date())
    md = fmt_markdown(sessions, domains, args, window_desc, coverage)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, 'w') as f:
            f.write(md)
        print('报告已写入 %s' % args.out, file=sys.stderr)
    else:
        print(md)


if __name__ == '__main__':
    main()
