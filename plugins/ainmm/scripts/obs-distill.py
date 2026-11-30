#!/usr/bin/env python3
"""ainmm 观测模式提炼器（Stop 触发，确定性统计，1.48.0）。

为什么存在：学习事件提取若依赖模型会话内自觉执行（SOP 钩子），触发率不稳定——
本脚本把「重复模式检测」下沉到 hook 确定性层：Stop 时扫近 24h 聚合台账，检测三类
统计模式，产出候选清单落 .claude/logs/observation/distill-<YYYY-MM-DD>.md（当前项目），供
obs-report.py §5E 呈现——**只产候选不落记忆/规则**，确认与升维走既有判据
（重复操作 ≥3 次固化、用户确认）。

检测器（确定性，零模型）：
  A 命令反复失败：同 (cwd, 归一化命令) 的 bash-post err=1 近 24h ≥3 次 →
    环境问题/前置缺失候选（「每次都要人肉排一遍的错」）。
  B 重复操作固化线索：同 (cwd, 命令) err=0 ≥5 次且跨 ≥2 会话 → 固化 hook/skill 候选。
  C 工具异常率：某工具（bash-post/tool-post/edit-post 聚合）err=1 占比 ≥50% 且总数
    ≥10 → 工具使用姿势/环境异常候选。

语义分析（默认关，userConfig AINMM_OBS_SEMANTIC=1 开）：把统计候选摘要交 claude CLI
（haiku）单提示补语义候选——耗时/耗 token，默认关；失败静默丢弃（统计候选照常落盘）。

节流：state 文件记上次运行时间，间隔 <1h 直接退出（Stop 每回合都触发，重活限频）。
红线：全程静默退出 0；只读台账、只写 distill/state 文件——不写任何记忆/规则/git。
"""

import collections
import datetime
import glob
import os
import subprocess
import sys
import time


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


OBS_DIR = os.path.join(_project_root(os.getcwd()), ".claude", "logs", "observation")
THROTTLE_SEC = 3600
WINDOW_H = 24


def _env_flag(name, default):
    opt = os.environ.get("CLAUDE_PLUGIN_OPTION_" + name)
    if opt is not None and opt != "":
        return opt.lower() != "false"
    return default


def _load_events(since):
    rows = []
    paths = sorted(glob.glob(os.path.join(OBS_DIR, "events.log*")) + glob.glob(os.path.join(OBS_DIR, "events-*.log")))
    for path in paths:
        try:
            f = open(path, errors="replace")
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
                if ts >= since:
                    rows.append((ts, parts[1], parts[2], parts[3], parts[4:]))
    return rows


def _err_of(parts):
    for p in parts:
        if p.startswith("err="):
            return p[4:]
    return "-"


def _norm_cmd(cmd):
    return " ".join(str(cmd).split())[:120]


def detect(rows):
    """从台账行里确定性检出反复失败 / 重复操作 / 工具异常三类候选（带计数与时间窗过滤）。"""
    fails = collections.Counter()  # (cwd, cmd) -> err=1 次数
    oks = collections.Counter()  # (cwd, cmd) -> err=0 次数
    ok_sids = collections.defaultdict(set)
    last_fail = {}
    tool_total = collections.Counter()
    tool_err = collections.Counter()
    for ts, ev, sid, cwd, payload in rows:
        if ev == "bash-post":
            cmd = _norm_cmd(payload[1]) if len(payload) > 1 else ""
            err = _err_of(payload[:1])
            key = (cwd, cmd)
            if err == "1":
                fails[key] += 1
                last_fail[key] = ts
            elif err == "0":
                oks[key] += 1
                ok_sids[key].add(sid)
            tool_total["Bash"] += 1
            if err == "1":
                tool_err["Bash"] += 1
        elif ev == "tool-post":
            if payload:
                tool_total[payload[0]] += 1
                if _err_of(payload[1:]) == "1":
                    tool_err[payload[0]] += 1
        elif ev == "edit-post":
            tool = "edit(%s)" % payload[0] if payload else "edit"
            tool_total[tool] += 1
            if _err_of(payload[2:] if len(payload) > 2 else []) == "1":
                tool_err[tool] += 1
    cand_a = sorted(
        ((cwd, cmd, n, last_fail.get((cwd, cmd))) for (cwd, cmd), n in fails.items() if n >= 3), key=lambda x: -x[2]
    )
    cand_b = sorted(
        (
            (cwd, cmd, n, len(ok_sids[(cwd, cmd)]))
            for (cwd, cmd), n in oks.items()
            if n >= 5 and len(ok_sids[(cwd, cmd)]) >= 2
        ),
        key=lambda x: -x[2],
    )
    cand_c = sorted(
        (
            (t, tool_err[t], tool_total[t])
            for t in tool_total
            if tool_total[t] >= 10 and tool_err[t] * 2 >= tool_total[t]
        ),
        key=lambda x: -x[2],
    )
    return cand_a, cand_b, cand_c


def _semantic(cand_a, cand_b, cand_c):
    """AINMM_OBS_SEMANTIC=1 时：统计候选摘要交 claude CLI（haiku）补语义候选；失败静默。"""
    try:
        digest = "\n".join(
            ["反复失败: %s %s x%d" % (cwd, cmd, n) for cwd, cmd, n, _ts in cand_a[:10]]
            + ["重复操作: %s %s x%d" % (cwd, cmd, n) for cwd, cmd, n, _s in cand_b[:10]]
            + ["工具异常: %s %d/%d" % (t, e, tot) for t, e, tot in cand_c[:10]]
        )
        if not digest:
            return []
        prompt = (
            "以下是编程 agent 近 24h 的观测统计候选。每行输出一条「类别|一句话建议」格式的"
            "补充候选，最多 5 行，没有可复述价值的不输出。不要复述输入。\n" + digest
        )
        out = subprocess.run(
            ["claude", "-p", prompt, "--model", "claude-haiku-4-5-20251001"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        lines = [line.strip() for line in (out.stdout or "").splitlines() if line.strip()]
        return (
            [""]
            + ["## 语义候选（AINMM_OBS_SEMANTIC=1 时才有，haiku 生成）"]
            + ["- [语义] %s" % line for line in lines[:5]]
            if lines
            else []
        )
    except Exception:
        return []


def main():
    """蒸馏入口：节流检查 → 读台账 → 确定性候选（可选 haiku 语义候选）→ 追加蒸馏文件。"""
    state = os.path.join(OBS_DIR, ".distill-state")
    now = time.time()
    try:
        with open(state) as f:
            if now - float((f.read() or "0").strip() or 0) < THROTTLE_SEC:
                return
    except (OSError, ValueError):
        pass
    if not _env_flag("AINMM_OBS_ENABLED", True):
        return
    since = datetime.datetime.now() - datetime.timedelta(hours=WINDOW_H)
    cand_a, cand_b, cand_c = detect(_load_events(since))
    out = ["# 观测模式候选（%s 生成；确定性统计，近 24h 台账）" % time.strftime("%Y-%m-%d %H:%M")]
    if not (cand_a or cand_b or cand_c):
        out.append("")
        out.append("（近 24h 无命中检测器的模式）")
    for cwd, cmd, n, ts in cand_a:
        out.append(
            "- [反复失败] %s · `%s` ×%d（最近 %s）——环境/前置问题候选"
            % (cwd, cmd, n, ts.strftime("%m-%d %H:%M") if ts else "-")
        )
    for cwd, cmd, n, sids in cand_b:
        out.append(
            "- [固化线索] %s · `%s` ×%d 次 / %d 会话——固化 hook/skill 候选"
            "（按 ≥3 次升维判据确认）" % (cwd, cmd, n, sids)
        )
    for t, e, tot in cand_c:
        out.append("- [工具异常率] `%s` err %d/%d——使用姿势或环境异常候选" % (t, e, tot))
    if _env_flag("AINMM_OBS_SEMANTIC", False):
        out.extend(_semantic(cand_a, cand_b, cand_c))
    os.makedirs(OBS_DIR, exist_ok=True)
    distill_path = os.path.join(OBS_DIR, "distill-%s.md" % time.strftime("%Y-%m-%d"))
    with open(distill_path, "w") as f:
        f.write("\n".join(out) + "\n")
    try:
        os.chmod(distill_path, 0o600)  # 含命令摘录，与台账同权限
    except OSError:
        pass
    with open(state, "w") as f:
        f.write(str(int(now)))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # hook 红线：任何失败静默退出
    sys.exit(0)
