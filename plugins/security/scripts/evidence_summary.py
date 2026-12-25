#!/usr/bin/env python3
"""证据台账核对（零依赖）。

解析 <workspace>/EVIDENCE.md 的 `| E... |` 表格，统计 observed/derived/inferred/claimed，
校验原始引用是否存在。--strict 在存在未升级的 claimed、缺失原始引用或非法枚举时 exit 2。

用法：
  python3 scripts/evidence_summary.py <workspace> [--strict] [--json]

退出码：0 无阻塞问题；2 strict 命中问题；1 文件/解析错误。
"""

import json
import os
import re
import sys

HELP = """用法: python3 scripts/evidence_summary.py <workspace> [--strict] [--json]

读取 <workspace>/EVIDENCE.md，统计证据等级并校验原始引用。
--strict：存在未升级的 claimed / 缺失原始引用 / 非法枚举时 exit 2。"""

LEVELS = {"observed", "derived", "inferred", "claimed"}
SOURCES = {
    "tool-output",
    "request-replay",
    "screenshot",
    "db-record",
    "operator-input",
    "subagent-report",
}
PATH_LIKE = re.compile(r"[\\/]|\.[a-z0-9]{2,6}$", re.IGNORECASE)
SEPARATOR = re.compile(r"^:?-{3,}:?$")
EV_ID = re.compile(r"^E\d{3,}$", re.IGNORECASE)


def split_row(line):
    """切分 markdown 表格行，列数不足 8 返回 None。

    Args:
        line: 待解析行。

    Returns:
        单元格列表或 None。
    """
    trimmed = line.strip()
    if not trimmed.startswith("|"):
        return None
    cells = [cell.strip() for cell in trimmed.lstrip("|").rstrip("|").split("|")]
    if len(cells) < 8:
        return None
    return cells


def is_separator(cells):
    """判断是否为表头分隔行。

    Args:
        cells: 单元格列表。

    Returns:
        全为 `---` 形态返回 True。
    """
    return all(SEPARATOR.match(cell) for cell in cells)


def summarize(workspace):
    """解析 EVIDENCE.md 证据台账：统计四级证据数量并逐条校验等级/来源/原始引用。

    Args:
        workspace: 证据台账所在工作区目录（内含 EVIDENCE.md）。

    Returns:
        汇总结果 dict：ok/counts/rows/issues/blocking_issue_count/exit_code。
    """
    file = os.path.join(workspace, "EVIDENCE.md")
    if not os.path.exists(file):
        return {"ok": False, "error": f"找不到证据台账: {file}", "exit_code": 1}
    try:
        with open(file, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        return {"ok": False, "error": f"读取失败: {error}", "exit_code": 1}

    rows = []
    issues = []
    counts = {"observed": 0, "derived": 0, "inferred": 0, "claimed": 0, "total": 0}

    for line in text.splitlines():
        cells = split_row(line)
        if not cells or is_separator(cells):
            continue
        if not EV_ID.match(cells[0]):
            continue
        ev_id, phase, operation, result, level, source, limitations = cells[:7]
        raw_ref = cells[7]
        support = cells[8] if len(cells) > 8 else ""
        row = {
            "ev_id": ev_id,
            "phase": phase,
            "operation": operation,
            "result": result,
            "level": level,
            "source": source,
            "limitations": limitations,
            "raw_ref": raw_ref,
            "support": support,
        }
        rows.append(row)
        counts["total"] += 1

        if level not in LEVELS:
            issues.append(
                {
                    "ev_id": ev_id,
                    "kind": "invalid_level",
                    "message": f'非法等级 "{level}"（允许 observed/derived/inferred/claimed）',
                }
            )
        else:
            counts[level] += 1
            if level == "claimed":
                issues.append(
                    {
                        "ev_id": ev_id,
                        "kind": "unverified_claim",
                        "message": "claimed 未升级为 observed；报告前必须核实或明确标未核实",
                    }
                )
        if source not in SOURCES:
            issues.append(
                {"ev_id": ev_id, "kind": "invalid_source", "message": f'非法来源 "{source}"'}
            )
        if not raw_ref or raw_ref == "-":
            issues.append(
                {
                    "ev_id": ev_id,
                    "kind": "missing_raw_ref",
                    "message": "缺少原始引用（不能为空或 -）",
                }
            )
        elif PATH_LIKE.search(raw_ref) and not re.match(r"^subagent:", raw_ref, re.IGNORECASE):
            target = raw_ref if os.path.isabs(raw_ref) else os.path.join(workspace, raw_ref)
            try:
                if not os.path.exists(target) or not os.path.isfile(target):
                    issues.append(
                        {
                            "ev_id": ev_id,
                            "kind": "raw_ref_not_found",
                            "message": f"原始引用不存在: {raw_ref}",
                        }
                    )
            except OSError:
                issues.append(
                    {
                        "ev_id": ev_id,
                        "kind": "raw_ref_not_found",
                        "message": f"原始引用不可读: {raw_ref}",
                    }
                )

    if counts["total"] == 0:
        issues.append(
            {
                "ev_id": "-",
                "kind": "empty_ledger",
                "message": "证据台账没有 E 开头的行；确认表格格式与 ev_id",
            }
        )

    return {
        "ok": True,
        "workspace": workspace,
        "file": file,
        "counts": counts,
        "rows": rows,
        "issues": issues,
        "blocking_issue_count": len(issues),
        "exit_code": 0,
    }


def render_human(summary):
    """汇总结果渲染为人读文本（含分级统计与问题处理指引）。

    Args:
        summary: summarize() 返回的汇总对象。

    Returns:
        终端可读报告文本。
    """
    if not summary["ok"]:
        return summary["error"]
    counts = summary["counts"]
    lines = [
        "== 证据台账核对 ==",
        f"工作区: {summary['workspace']}",
        f"证据条数: {counts['total']}（observed {counts['observed']} / derived {counts['derived']} / "
        f"inferred {counts['inferred']} / claimed {counts['claimed']}）",
        f"未闭环: claimed {counts['claimed']} / inferred {counts['inferred']}",
        "",
    ]
    if not summary["issues"]:
        lines.append("[PASS] 无问题：没有未升级的 claimed，原始引用齐全。")
    else:
        lines.append(f"[WARN] 发现 {len(summary['issues'])} 个问题：")
        for issue in summary["issues"]:
            lines.append(f"  - [{issue['ev_id']}] {issue['kind']}: {issue['message']}")
        lines.append("")
        lines.append(
            "处理：claimed 必须亲自复现后另记 observed 证据并注明支撑 ID；缺失引用补落 runs/ 文件；"
            "inferred 在报告中标注。"
        )
    return "\n".join(lines)


def parse_args(argv=None):
    """解析命令行参数（首个非选项参数为 workspace）。

    Args:
        argv: 参数列表。

    Returns:
        选项 dict：workspace/strict/json/help。
    """
    options = {"workspace": "", "strict": False, "json": False, "help": False}
    for arg in argv or []:
        if arg == "--strict":
            options["strict"] = True
        elif arg == "--json":
            options["json"] = True
        elif arg in ("--help", "-h"):
            options["help"] = True
        elif not arg.startswith("-") and not options["workspace"]:
            options["workspace"] = arg
    return options


def main(argv=None):
    """入口。

    Args:
        argv: 参数列表。

    Returns:
        退出码。
    """
    options = parse_args(sys.argv[1:] if argv is None else argv)
    if options["help"] or not options["workspace"]:
        print(HELP)
        return 1 if not options["workspace"] else 0
    summary = summarize(options["workspace"])
    exit_code = summary["exit_code"]
    if options["strict"] and summary["ok"] and summary["issues"]:
        exit_code = 2
    if options["json"]:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(render_human(summary))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
