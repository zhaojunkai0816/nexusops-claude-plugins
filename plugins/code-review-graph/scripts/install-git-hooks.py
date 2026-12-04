#!/usr/bin/env python3
"""install-git-hooks.py —— 把 CRG post-commit hook 装到配置内的各子仓库。

配置载体：project.yaml / project.local.yaml 的 nexusops.code_review_graph，由 nexusops-plugins
CLI 解析并深合并；本脚本不解析 YAML，只消费 `nexusops-plugins config code_review_graph -f json`。

字段语义（schema 真相源见仓库根 project.example.yaml）：
  enabled          true 才安装；缺省 / false = 未启用
  repos            子仓库目录名列表；非空 = 多仓模式
  workspace_root   多仓模式父路径，缺省 = project.yaml 所在目录
  repo_root        单仓模式仓库路径，缺省 = project.yaml 所在目录

行为：逐仓库校验 git 仓库 → 已有非本插件版本的 post-commit 先备份 → 覆盖安装并赋可执行位。
幂等：重复跑覆盖为最新版本，只碰配置内仓库，不动其他项目。

用法：
  python3 install-git-hooks.py            # 列清单，等 y/N 确认
  python3 install-git-hooks.py --yes      # 跳过确认（/code-review-graph:setup 非交互调用）
  python3 install-git-hooks.py --dry-run  # 只列清单不安装

退出码：0 成功或已无待装项；1 配置缺失 / CLI 不可用 / 有仓库安装失败。
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

CONFIG_KEY = "code_review_graph"
HOOK_MARKER = "code-review-graph update --skip-flows"


def cli_bin() -> str:
    """返回 nexusops-plugins CLI 可执行文件路径。

    Returns:
        环境变量 NEXUSOPS_RULES_BIN 指定值，否则 PATH 中的 nexusops-plugins；都没有则空串。
    """
    override = os.environ.get("NEXUSOPS_RULES_BIN", "").strip()
    if override:
        return override
    return shutil.which("nexusops-plugins") or ""


def find_project_root(start: Path) -> Path | None:
    """从起始目录向上找首个含 project.yaml 的目录。

    Args:
        start: 起始目录。

    Returns:
        项目根路径；到文件系统根仍未找到返回 None。
    """
    cur = start.resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "project.yaml").is_file():
            return candidate
    return None


def load_config(root: Path, bin_path: str) -> dict:
    """经 CLI 读取并深合并后的 CRG 配置。

    Args:
        root: 项目根（CLI 从此目录向上发现 project.yaml）。
        bin_path: nexusops-plugins 可执行文件路径。

    Returns:
        `nexusops.code_review_graph` 分节内容。

    Raises:
        RuntimeError: CLI 不可用、分节缺失或输出不是 JSON 对象。
    """
    if not bin_path:
        raise RuntimeError(
            "找不到 nexusops-plugins CLI。先安装团队 CLI（见项目 README），"
            "或在 project.local.yaml 的 nexusops.env 里设 NEXUSOPS_RULES_BIN 指向它。"
        )
    try:
        proc = subprocess.run(
            [bin_path, "config", CONFIG_KEY, "-f", "json"],
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=30,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(f"nexusops-plugins CLI 不可执行（{bin_path}）：{exc}") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("nexusops-plugins CLI 读取配置超时（30s），检查 CLI 是否卡住。") from exc

    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(
            "项目未配置 CRG。在 project.yaml 加一节再重跑：\n"
            "  nexusops:\n"
            "    code_review_graph:\n"
            "      enabled: true\n"
            "      repos: [<子仓库目录名>, ...]   # 单仓项目可省略，默认项目根\n"
            f"CLI 输出：{detail}"
        )

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"CLI 输出不是合法 JSON：{exc}；输出片段：{proc.stdout[:200]}") from exc
    if not isinstance(data, dict):
        raise RuntimeError(f"配置分节不是对象：{data!r}")
    return data


def resolve_targets(config: dict, root: Path) -> tuple[str, list[Path]]:
    """按配置解析要安装 hook 的仓库路径。

    Args:
        config: `nexusops.code_review_graph` 分节内容。
        root: 项目根，作为路径字段缺省值。

    Returns:
        模式（'multi' / 'single'）与仓库路径列表。

    Raises:
        RuntimeError: 配置字段类型不对。
    """
    repos = config.get("repos") or []
    if not isinstance(repos, list) or any(not isinstance(r, str) for r in repos):
        raise RuntimeError("repos 必须是字符串列表（子仓库目录名）。")

    if repos:
        workspace_root = config.get("workspace_root") or str(root)
        base = Path(str(workspace_root)).expanduser()
        return "multi", [base / name.strip("/") for name in repos if name.strip()]

    repo_root = config.get("repo_root") or str(root)
    return "single", [Path(str(repo_root)).expanduser()]


def is_our_hook(path: Path) -> bool:
    """判断已有 post-commit 是否本插件版本（内容含增量更新命令）。

    Args:
        path: post-commit 文件路径。

    Returns:
        是本插件版本返回 True；读不到按「不是」处理，走备份。
    """
    try:
        return HOOK_MARKER in path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False


def install(targets: list[Path], template: Path, assume_yes: bool, dry_run: bool) -> int:
    """装 hook 到各仓库，返回失败数。

    Args:
        targets: 目标仓库路径列表。
        template: hook 模板路径。
        assume_yes: True 跳过确认。
        dry_run: True 只列清单不安装。

    Returns:
        失败 / 跳过的仓库数。
    """
    print(f"将装 hook 到 {len(targets)} 个仓库：")
    for idx, repo in enumerate(targets, 1):
        hooks_dir = repo / ".git" / "hooks"
        if not hooks_dir.is_dir():
            print(f"  {idx}. {repo}（非 git 仓库，将跳过）")
        elif (hooks_dir / "post-commit").exists():
            print(f"  {idx}. {repo}（已有 post-commit，覆盖为本插件版本）")
        else:
            print(f"  {idx}. {repo}（新装）")
    print()

    if dry_run:
        print("dry-run：未安装任何 hook。")
        return 0

    if not assume_yes:
        if not sys.stdin.isatty():
            print("非交互终端，未安装。确认无误后去掉管道重跑，或加 --yes。")
            return 1
        answer = input(f"确认装 hook 到以上 {len(targets)} 个仓库？[y/N] ").strip().lower()
        if answer != "y":
            print("已取消，未安装任何 hook。")
            return 0

    ok = 0
    failed: list[str] = []
    for repo in targets:
        hooks_dir = repo / ".git" / "hooks"
        if not hooks_dir.is_dir():
            print(f"跳过 {repo}：不是 git 仓库（没有 .git/hooks）。")
            failed.append(str(repo))
            continue

        target = hooks_dir / "post-commit"
        if target.exists() and not is_our_hook(target):
            backup = target.with_name(f"post-commit.bak.{time.strftime('%Y%m%d%H%M%S')}")
            try:
                shutil.copy2(target, backup)
                print(f"已有自定义 post-commit，先备份为 {backup.name}。")
            except OSError as exc:
                print(f"跳过 {repo}：备份已有 post-commit 失败（{exc}），不覆盖。")
                failed.append(str(repo))
                continue

        try:
            shutil.copyfile(template, target)
            target.chmod(0o755)
        except OSError as exc:
            print(f"失败 {repo}：拷贝或赋权失败（{exc}）。")
            failed.append(str(repo))
            continue
        print(f"已装 {repo} -> {target}")
        ok += 1

    print()
    if failed:
        print(f"完成：成功 {ok}，失败/跳过 {len(failed)}。")
        for repo in failed:
            print(f"  - {repo}")
    else:
        print(f"完成：{ok} 个仓库全部装好，下一次提交即自动增量更新图谱。")
    return len(failed)


def main(argv: list[str] | None = None) -> int:
    """命令行入口。

    Args:
        argv: 参数列表，None 取 sys.argv[1:]。

    Returns:
        进程退出码。
    """
    parser = argparse.ArgumentParser(
        description="把 CRG post-commit hook 装到 project.yaml 的 nexusops.code_review_graph 配置的仓库。"
    )
    parser.add_argument("--yes", "-y", action="store_true", help="跳过确认，直接安装")
    parser.add_argument("--dry-run", action="store_true", help="只列将安装的仓库，不落盘")
    args = parser.parse_args(argv)

    try:
        root = find_project_root(Path.cwd())
        if root is None:
            raise RuntimeError(
                "当前目录向上找不到 project.yaml。在项目根建 project.yaml 并加 "
                "nexusops.code_review_graph 分节，再在项目根重跑本脚本。"
            )
        config = load_config(root, cli_bin())
        if config.get("enabled") is not True:
            raise RuntimeError("CRG 未启用。在 project.yaml 的 nexusops.code_review_graph.enabled 设 true 后重跑。")
        mode, targets = resolve_targets(config, root)
    except RuntimeError as exc:
        print(str(exc))
        return 1

    if not targets:
        print("配置里没有仓库，未安装任何 hook。在 nexusops.code_review_graph.repos 补仓库后重跑。")
        return 0

    template = Path(__file__).resolve().parent.parent / "hooks" / "scripts" / "crg-git-post-commit.sh"
    if not template.is_file():
        print(f"找不到 hook 模板：{template}。插件安装不完整，重装插件后重试。")
        return 1

    print(f"配置模式：{mode}（项目根 {root}）")
    failed = install(targets, template, args.yes, args.dry_run)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
