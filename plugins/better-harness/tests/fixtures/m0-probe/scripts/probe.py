#!/usr/bin/env python3
"""Read-only M0 probe: report plugin-root script execution and working directory."""

from pathlib import Path

print("BH_M0_SCRIPT_20261221")
print(f"SCRIPT_PATH={Path(__file__).resolve()}")
print(f"WORKING_DIRECTORY={Path.cwd()}")
