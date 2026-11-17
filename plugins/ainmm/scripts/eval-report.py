#!/usr/bin/env python3
"""plugin eval 结果汇总（确定性报告：口径钉死，模型只解释）。

用法：
  python3 eval-report.py <result.json> [<result.json> ...] [--min-runs 3]

输入：`claude plugin eval --json` 产出的 aggregate-result.json（schemaVersion 1）。
输出（stdout）：逐套件摘要——逐 case 两臂均分 / Δ / 触发指示器命中 / 异常 run，
  套件聚合（overallScore / casesPassed / meanDelta / 成本 / 时长 / claude 版本），
  附机械判读标记（样本不足 / Δ≤0 候选 / 指示器全灭触发链路问题 / partial 原因）。
  判读只出确定性事实与罐头标记；解释与处置建议由模型/用户给。
退出码：0 正常汇总；1 输入不存在或 JSON 解析失败（工具脚本如实报错，不静默）。
"""

import argparse
import json
import sys

MIN_RUNS_DEFAULT = 3  # 低于此 per-arm run 数标「样本不足」，不下结论（对齐观测环样本底线口径）


def fmt_score(v):
    """分数格式化（None 显示 `-`，否则三位小数）。"""
    return "-" if v is None else f"{v:.3f}"


def summarize_run(run):
    """单个 run 的确定性事实：分数、异常、计分/指示器 grader 判定。"""
    graders = run.get("graders") or []
    scored_names = [g["name"] for g in graders if g.get("scored") and g.get("passed")]
    failed_names = [g["name"] for g in graders if g.get("scored") and not g.get("passed")]
    ind_pass = [g["name"] for g in graders if not g.get("scored") and g.get("passed")]
    return {
        "score": run.get("score"),
        "error": run.get("error"),
        "scored_pass": scored_names,
        "scored_fail": failed_names,
        "indicator_pass": ind_pass,
    }


def report_suite(path, min_runs):
    """汇总单个 aggregate-result.json 并打印确定性报告；返回进程退出码。"""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except FileNotFoundError:
        print(f"[错误] 文件不存在：{path}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as e:
        print(f"[错误] JSON 解析失败：{path}（{e}）", file=sys.stderr)
        return 1

    agg = d.get("aggregates") or {}
    suite = d.get("suite") or {}
    if isinstance(suite, dict):
        plugins = ",".join(f"{p.get('name')}@{p.get('version')}" for p in (suite.get("plugins") or [])) or "-"
        suite_line = f"{plugins} · 模型 {suite.get('modelOverride') or '-'} · ablation {suite.get('ablation') or '-'}"
    else:
        suite_line = str(suite)
    print(f"===== {path} =====")
    print(
        f"套件: {suite_line} · claude {d.get('claudeVersion', '-')} · "
        f"成本 ${d.get('costUsd', 0):.2f} · 时长 {d.get('durationSeconds', 0)}s · "
        f"partial={d.get('partial')}" + (f"（{d.get('partialReason')}）" if d.get("partial") else "")
    )
    print(
        f"聚合: overallScore={fmt_score(agg.get('overallScore'))} · "
        f"casesPassed={agg.get('casesPassed')}/{agg.get('casesTotal')} · "
        f"meanDelta={fmt_score(agg.get('meanDelta'))}"
    )

    for c in d.get("cases") or []:
        cagg = c.get("aggregates") or {}
        delta = cagg.get("delta")
        print(f"\n-- case: {c.get('name')} · runs/case={c.get('runsPerCase', '-')}")
        print(
            f"   WITH={fmt_score(cagg.get('score'))} · W/OUT={fmt_score(_arm_mean(c, 'without'))} · "
            f"Δ={'单臂无Δ' if delta is None else fmt_score(delta)}"
        )

        for arm in ("with", "without"):
            runs = [summarize_run(r) for r in (c.get("arms", {}).get(arm) or [])]
            if not runs:
                print(f"   [{arm} 臂] 无 run 数据")
                continue
            scores = [r["score"] for r in runs]
            errs = [r["error"] for r in runs if r.get("error")]
            print(
                f"   [{arm} 臂] {len(runs)} runs · 均分={fmt_score(sum(s or 0 for s in scores) / len(scores))}"
                + (f" · 异常 {len(errs)} run" if errs else "")
            )
            for i, r in enumerate(runs, 1):
                line = f"      run{i}: score={fmt_score(r['score'])}"
                if r["scored_pass"]:
                    line += f" · 计分过={','.join(r['scored_pass'])}"
                if r["scored_fail"]:
                    line += f" · 计分挂={','.join(r['scored_fail'])}"
                if r["indicator_pass"]:
                    line += f" · 指示器亮={','.join(r['indicator_pass'])}"
                print(line)

        # 机械判读标记（只出确定性事实）
        flags = []
        with_runs = c.get("arms", {}).get("with") or []
        without_runs = c.get("arms", {}).get("without") or []
        with_errs = sum(1 for r in with_runs if r.get("error"))
        without_errs = sum(1 for r in without_runs if r.get("error"))
        arm_all_err = None
        if with_runs and with_errs == len(with_runs):
            arm_all_err = "with"
        elif without_runs and without_errs == len(without_runs):
            arm_all_err = "without"
        if len(with_runs) < min_runs or (delta is not None and len(without_runs) < min_runs):
            flags.append(f"样本不足（任一臂 runs<{min_runs}，不下结论）")
        if arm_all_err:
            flags.append(f"Δ 无效：{arm_all_err} 臂全部 run 异常（测量失败——查 timeout/max_turns，非 skill 判决）")
        elif delta is not None and delta <= 0:
            flags.append("Δ≤0：下线/合并候选（连续两次重测确认，需用户确认）")
        if with_runs:
            has_ind = any(not g.get("scored") for r in with_runs for g in (r.get("graders") or []))
            ind_any = any(not g.get("scored") and g.get("passed") for r in with_runs for g in (r.get("graders") or []))
            if has_ind and not ind_any:
                flags.append("触发链路问题：指示器全灭（先修 description 触发词，再谈内容价值）")
        print(f"   判读标记: {'；'.join(flags) if flags else '无'}")
    print()
    return 0


def _arm_mean(case, arm):
    runs = case.get("arms", {}).get(arm) or []
    scores = [r.get("score") or 0 for r in runs]
    return sum(scores) / len(scores) if scores else None


def main():
    """命令行入口：逐个汇总 aggregate-result.json；返回进程退出码。"""
    ap = argparse.ArgumentParser(description="plugin eval 结果确定性汇总")
    ap.add_argument("results", nargs="+", help="aggregate-result.json 路径（可多个）")
    ap.add_argument(
        "--min-runs", type=int, default=MIN_RUNS_DEFAULT, help=f"样本底线（默认 {MIN_RUNS_DEFAULT}，低于标注样本不足）"
    )
    args = ap.parse_args()
    rc = 0
    for p in args.results:
        rc |= report_suite(p, args.min_runs)
    sys.exit(rc)


if __name__ == "__main__":
    main()
