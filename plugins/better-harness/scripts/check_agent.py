#!/usr/bin/env python3
"""Check Agent markdown for deterministic frontmatter and obvious contract contradictions."""
from __future__ import annotations
import argparse
import importlib.util
import sys
from pathlib import Path

spec=importlib.util.spec_from_file_location("inspect_agent",Path(__file__).with_name("inspect_agent.py"))
inspect_agent=importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(inspect_agent)

def check(path: Path) -> list[str]:
    data = inspect_agent.inspect(path)
    issues = []
    if not data["name"]: issues.append("missing name")
    if not data["description"]: issues.append("missing description")
    issues.extend(data["frontmatter_errors"])
    signals = data["signals"]
    if signals["claims_read_only"] and signals["declares_write_tools"]:
        issues.append("read-only claim conflicts with declared write-capable tools")
    if signals["claims_read_only"] and signals["declares_shell_tool"]:
        issues.append("read-only claim needs manual review: shell tools may provide indirect write paths")
    return [f"{path}: {issue}" for issue in issues]

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    paths = list(inspect_agent.candidates(args.target))
    issues = [issue for path in paths for issue in check(path)]
    if issues:
        print("\n".join("ERROR: " + x for x in issues), file=sys.stderr)
        return 1
    print(f"OK: {len(paths)} Agent file(s); static checks only, host behavior not verified")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
