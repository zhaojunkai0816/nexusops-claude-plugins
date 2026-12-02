#!/usr/bin/env python3
"""提交前一致性总检——清单 + docs 索引 + docs 规范 + 仓库自检，任一漂移 exit 1。

跑四件事（都幂等、只读）：
  1. scripts/manifest-check.py        plugin.json ↔ marketplace.json 逐字一致、无僵尸/漏注册
  2. nexusops-knowledge docs index --check  docs/README.md 索引自动段与文档 frontmatter 一致
     （团队 CLI nexusops-knowledge；NEXUSOPS_KNOWLEDGE_BIN 可覆盖）
  3. nexusops-knowledge docs check          docs-* 规则组（目录/文头/链接/生命周期等）
  4. scripts/repo-lint.py             repo-* 规则组（README 同步 / SKILL.md 与 rules 行数 /
     引用规范 / hooks.json 装配 / upstream.json 字段 / 禁词；B 红线 exit 1、W 仅提示）

用法：python3 scripts/precommit-check.py
退出码：0 全绿；1 任一检查失败（输出各自诊断）。
"""

import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def knowledge_bin() -> str | None:
    """定位 nexusops-knowledge CLI（NEXUSOPS_KNOWLEDGE_BIN 优先）。"""
    explicit = os.environ.get("NEXUSOPS_KNOWLEDGE_BIN")
    if explicit:
        return explicit
    return shutil.which("nexusops-knowledge")


def main() -> int:
    """依次跑清单 / docs 索引 / docs 规范 / 仓库自检；返回进程退出码（0 全绿 / 1 任一失败）。"""
    failed = []
    manifest = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "manifest-check.py")], cwd=ROOT)
    if manifest.returncode != 0:
        failed.append("清单一致性")

    docs_tool = knowledge_bin()
    if docs_tool is None:
        print("缺 nexusops-knowledge CLI（需 ≥ 0.1.0，含 docs 命令）——按 PREREQUISITES.md 安装", file=sys.stderr)
        failed.append("docs 索引一致性")
    else:
        docs = subprocess.run([docs_tool, "docs", "index", "--check"], cwd=ROOT)
        if docs.returncode != 0:
            failed.append("docs 索引一致性")

        check = subprocess.run([docs_tool, "docs", "check"], cwd=ROOT)
        if check.returncode != 0:
            failed.append("docs 规范检查")

    repo_lint = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "repo-lint.py")], cwd=ROOT)
    if repo_lint.returncode != 0:
        failed.append("仓库自检")

    if failed:
        print(f"\n❌ 提交前检查未通过：{'、'.join(failed)}")
        return 1
    print("\n✅ 提交前检查全绿（清单 + docs 索引 + docs 规范 + 仓库自检）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
