#!/usr/bin/env python3
"""提交前一致性总检——清单 + docs 索引 + docs 规范 + 仓库自检，任一漂移 exit 1。

跑四件事（都幂等、只读）：
  1. scripts/manifest-check.py        plugin.json ↔ marketplace.json 逐字一致、无僵尸/漏注册
  2. nexusops-rules docs index --check  docs/README.md 目录索引自动段与文档 frontmatter 一致
     （机制已收编独立 CLI nexusops-rules ≥ 0.14.0；原 scripts/gen-docs-index.py 退役）
  3. nexusops-rules docs check        docs 规范 D01–D18（目录/文头/链接/生命周期等）
  4. scripts/repo-lint.py             仓库自检 R1–R10（README 同步 / SKILL.md 与 rules 行数 /
     引用规范 / hooks.json 装配 / upstream.json 字段 / 禁词；B 红线 exit 1、W 仅提示）

CLI 解析顺序：NEXUSOPS_RULES_BIN（env / project.local）→ PATH 的 nexusops-rules →
同级仓 ../nexusops-rules-cli/dist/cli.js（本机开发兜底）。都不可用 → 如实报错 exit 1
（本仓贡献者工具，不适用 hook 静默红线）。

用法：python3 scripts/precommit-check.py
退出码：0 全绿；1 任一检查失败（输出各自诊断）。
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_project_local_key(key: str) -> str:
    """读项目根 project.local 的 KEY=value（只取该 KEY 的值；文件缺失/键缺失返回空）。"""
    path = os.path.join(ROOT, "project.local")
    if not os.path.isfile(path):
        return ""
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line.startswith(f"{key}="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        return ""
    return ""


def cli_version(cli: str) -> tuple:
    """读 CLI 版本号并解析为整数元组（解析失败返回空元组）。"""
    probe = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=30)
    text = (probe.stdout or "").strip().split()[-1] if probe.returncode == 0 else ""
    try:
        return tuple(int(part) for part in text.split("."))
    except ValueError:
        return ()


def resolve_cli(min_version: tuple = (0, 14, 0)) -> str:
    """解析满足最低版本要求的 nexusops-rules 可执行。

    显式指定（env / project.local KEY）→ 不满足即返回空（让主流程报升级指引）；
    否则按 PATH → 同级仓 dist 兜底的顺序取第一个满足最低版本的。
    """
    explicit = os.environ.get("NEXUSOPS_RULES_BIN") or load_project_local_key("NEXUSOPS_RULES_BIN")
    if explicit:
        return explicit if cli_version(explicit) >= min_version else ""
    candidates = ["nexusops-rules"]
    sibling = os.path.join(os.path.dirname(ROOT), "nexusops-rules-cli", "dist", "cli.js")
    if os.path.isfile(sibling):
        candidates.append(sibling)
    for candidate in candidates:
        if cli_version(candidate) >= min_version:
            return candidate
    return ""


def upgrade_hint(label: str, min_version: str) -> None:
    """输出 CLI 缺失/过旧的升级指引。"""
    explicit = os.environ.get("NEXUSOPS_RULES_BIN") or load_project_local_key("NEXUSOPS_RULES_BIN")
    if explicit:
        print(f"❌ {label}：{explicit} 版本过旧（需 nexusops-rules-cli ≥ {min_version}，请升级）")
    else:
        print(
            f"❌ {label}：找不到满足 nexusops-rules-cli ≥ {min_version} 的 CLI"
            "（按 PREREQUISITES.md 安装/升级，或设 NEXUSOPS_RULES_BIN）"
        )


def main() -> int:
    """依次跑清单 / docs 索引 / docs 规范 / 仓库自检；返回进程退出码（0 全绿 / 1 任一失败）。"""
    failed = []
    manifest = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "manifest-check.py")], cwd=ROOT)
    if manifest.returncode != 0:
        failed.append("清单一致性")

    cli = resolve_cli((0, 14, 0))
    if not cli:
        upgrade_hint("docs 索引一致性", "0.14.0")
        failed.append("docs 索引一致性")
    else:
        docs = subprocess.run([cli, "docs", "index", "--check"], cwd=ROOT)
        if docs.returncode != 0:
            failed.append("docs 索引一致性")

    cli_check = resolve_cli((2, 1, 0))
    if not cli_check:
        upgrade_hint("docs 规范检查", "2.1.0")
        failed.append("docs 规范检查")
    else:
        check = subprocess.run([cli_check, "docs", "check"], cwd=ROOT)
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
