#!/usr/bin/env python3
"""java lint 入口：组装规则注册表 + 调用通用引擎。

规则实现见 `rules_java.py`；引擎（路径过滤 / CLI / hook 协议）见 `lint_core.py`。
规则 ID 全局唯一：`java-<规则名>`；全局登记见 `docs/references/lint-rules.md`。
"""

from __future__ import annotations

import sys
from pathlib import Path

# 脚本目录加入 import 路径：lint.py 作为脚本运行时 Python 自动加，测试用 importlib 加载时需显式加。
sys.path.insert(0, str(Path(__file__).resolve().parent))

import lint_core  # noqa: E402  (需先设置 sys.path)
from rules_java import RULES  # noqa: E402

PLUGIN_LABEL = "java"


def main(argv: list[str]) -> int:
    """`--hook` 走 PostToolUse 协议，其余走 CLI。"""
    return lint_core.main(argv, RULES, PLUGIN_LABEL)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except SystemExit:
        raise
    except Exception:
        # open（默认）：失败静默硬约束，不阻塞模型；strict（project.local opt-in）：给明确原因后拦截。
        sys.exit(lint_core.infra_fail_exit(PLUGIN_LABEL))
