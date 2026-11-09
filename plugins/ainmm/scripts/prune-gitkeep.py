#!/usr/bin/env python3
"""prune-gitkeep.py —— 清理过期 .gitkeep（插件级 hook，全程静默）。

空目录占位 `.gitkeep` 只在目录为空时有意义；目录里已有文档后它就成了永远赖在
git 里的垃圾。本脚本在 SessionStart / Stop 扫项目 docs/、requirements/、
.autotest-loop/ 下的所有 `.gitkeep`——**目录已有 git 可见文件**（已跟踪，或未忽略
的未跟踪文件）即删除。

判定要点：只有被忽略的文件（如 coverage.db、.DS_Store）**不算**「已有内容」——
删掉 `.gitkeep` 会让目录从 git 消失，所以必须留。非 git 目录下看到除 `.gitkeep`
外的条目才删（系统垃圾文件除外）。

红线：静默、退出码恒 0、绝不阻塞 Claude；只删 `.gitkeep`，不动任何其它文件。
"""

import json
import os
import subprocess
import sys

SCOPE_DIRS = ("docs", "requirements", ".autotest-loop")
_JUNK = {".gitkeep", ".DS_Store", "Thumbs.db"}


def _hook_cwd():
    """hook payload 的 cwd 优先；无 stdin（手工执行）回退进程 cwd。"""
    try:
        if not sys.stdin.isatty():
            payload = json.load(sys.stdin)
            cwd = payload.get("cwd")
            if isinstance(cwd, str) and cwd:
                return cwd
    except Exception:
        pass
    return os.getcwd()


def _git(cwd, *args):
    try:
        proc = subprocess.run(
            ["git", "-C", cwd, *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
        return proc.returncode, proc.stdout
    except Exception:
        return 1, b""


def _dir_survives_without_gitkeep(keep_path):
    """删掉该 .gitkeep 后，目录是否仍有 git 可见内容（不会从 git 消失）。

    判据是**工作区实际存在**的已跟踪文件，或未忽略的未跟踪文件——git 索引里有、
    但工作区已删掉的路径不算（否则空目录会被误删占位）。空子目录也不算内容。
    """
    directory = os.path.dirname(keep_path)
    rc, _ = _git(directory, "rev-parse", "--git-dir")
    if rc != 0:
        # 非 git 目录：存在其它真实条目即可
        try:
            return any(name not in _JUNK for name in os.listdir(directory))
        except Exception:
            return False
    # 已跟踪 + 未忽略的未跟踪文件；忽略文件（运行期产物）不计
    rc, out = _git(
        directory, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "."
    )
    if rc != 0:
        return False
    for path in out.decode("utf-8", "replace").split("\0"):
        if not path or path == ".gitkeep":
            continue
        if os.path.lexists(os.path.join(directory, path)):
            return True
    return False


def _sweep(root):
    for name in SCOPE_DIRS:
        base = os.path.join(root, name)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d != ".git"]
            if ".gitkeep" not in filenames:
                continue
            keep_path = os.path.join(dirpath, ".gitkeep")
            if not _dir_survives_without_gitkeep(keep_path):
                continue
            try:
                os.remove(keep_path)
            except OSError:
                pass


def main():
    try:
        _sweep(_hook_cwd())
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
