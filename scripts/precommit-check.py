#!/usr/bin/env python3
"""提交前一致性总检——清单 + docs 索引，任一漂移 exit 1。

跑两件事（都幂等、只读）：
  1. scripts/manifest-check.py        plugin.json ↔ marketplace.json 逐字一致、无僵尸/漏注册
  2. scripts/gen-docs-index.py --check  docs/README.md 目录索引自动段与文档 frontmatter 一致

用法：python3 scripts/precommit-check.py
退出码：0 全绿；1 任一检查失败（输出各自诊断）。
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CHECKS = [
    ("清单一致性", [sys.executable, os.path.join(ROOT, "scripts", "manifest-check.py")]),
    ("docs 索引一致性", [sys.executable, os.path.join(ROOT, "scripts", "gen-docs-index.py"), "--check"]),
]


def main() -> int:
    failed = []
    for name, cmd in CHECKS:
        proc = subprocess.run(cmd, cwd=ROOT)
        if proc.returncode != 0:
            failed.append(name)
    if failed:
        print(f"\n❌ 提交前检查未通过：{'、'.join(failed)}")
        return 1
    print("\n✅ 提交前检查全绿（清单 + docs 索引）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
