#!/usr/bin/env python3
"""检查 Agent Markdown 的 frontmatter 结构及明显的契约矛盾。"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("inspect_agent", Path(__file__).with_name("inspect_agent.py"))
inspect_agent = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(inspect_agent)


def check(path: Path) -> list[str]:
    """检查单个 Agent 文件的结构与只读声明冲突。"""
    data = inspect_agent.inspect(path)
    issues = []
    if not data["name"]:
        issues.append("缺少 name 字段")
    if not data["description"]:
        issues.append("缺少 description 字段")
    issues.extend(data["frontmatter_errors"])
    signals = data["signals"]
    if signals["claims_read_only"] and signals["declares_write_tools"]:
        issues.append("只读声明与已声明的可写工具冲突")
    if signals["claims_read_only"] and signals["declares_shell_tool"]:
        issues.append("只读声明需要人工复核：Shell 工具可能提供间接写入路径")
    return [f"{path}: {issue}" for issue in issues]


def main() -> int:
    """运行 Agent 结构检查并返回退出码。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    paths = list(inspect_agent.candidates(args.target))
    issues = [issue for path in paths for issue in check(path)]
    if issues:
        print("\n".join("错误： " + x for x in issues), file=sys.stderr)
        return 1
    print(f"通过：共检查 {len(paths)} 个 Agent 文件；仅完成静态检查，尚未验证宿主行为")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
