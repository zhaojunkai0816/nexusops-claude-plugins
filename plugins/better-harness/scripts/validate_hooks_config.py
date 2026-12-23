#!/usr/bin/env python3
"""对 Claude Code Hooks JSON 执行保守的结构检查；不验证宿主语义。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def validate(path: Path) -> list[str]:
    """检查 hooks.json 的结构并返回错误列表。"""
    errors = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [f"{path}: file not found"]
    except json.JSONDecodeError as exc:
        return [f"{path}: invalid JSON at line {exc.lineno}: {exc.msg}"]
    hooks = data.get("hooks") if isinstance(data, dict) else None
    if not isinstance(hooks, dict):
        return [f"{path}: top-level hooks must be an object"]
    for event, groups in hooks.items():
        if not isinstance(event, str) or not event:
            errors.append(f"{path}: event names must be non-empty strings")
        if not isinstance(groups, list):
            errors.append(f"{path}: {event}: event value must be an array")
            continue
        for gi, group in enumerate(groups):
            label = f"{event}[{gi}]"
            if not isinstance(group, dict):
                errors.append(f"{path}: {label}: matcher group must be an object")
                continue
            if "matcher" in group and not isinstance(group["matcher"], str):
                errors.append(f"{path}: {label}: matcher must be a string")
            handlers = group.get("hooks")
            if not isinstance(handlers, list) or not handlers:
                errors.append(f"{path}: {label}: hooks must be a non-empty array")
                continue
            for hi, handler in enumerate(handlers):
                hlabel = f"{label}.hooks[{hi}]"
                if not isinstance(handler, dict):
                    errors.append(f"{path}: {hlabel}: handler must be an object")
                    continue
                if handler.get("type") not in {"command", "prompt", "agent", "http", "mcp_tool"}:
                    errors.append(f"{path}: {hlabel}: unsupported or missing handler type")
                if "timeout" in handler and (type(handler["timeout"]) is not int or handler["timeout"] <= 0):
                    errors.append(f"{path}: {hlabel}: timeout must be a positive integer")
                for field in ("command", "prompt", "url", "tool_name"):
                    if field in handler and not isinstance(handler[field], str):
                        errors.append(f"{path}: {hlabel}: {field} must be a string")
    return errors


def main() -> int:
    """运行 hooks 配置结构检查并返回退出码。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    errors = validate(args.config)
    if errors:
        print("\n".join("错误： " + e for e in errors), file=sys.stderr)
        return 1
    print(f"通过：{args.config} 的 hooks 对象结构合理；事件语义和运行时行为仍未验证")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
