#!/usr/bin/env python3
"""安全插件宿主 hook：健康探测（doctor-bin）+ 提交凭据门禁分发（commit）。

失败静默：缺 nexusops-host / node / 预检不命中一律 exit 0，不阻塞宿主。

用法（由 hooks.json 调用）：
  nexusops_host.py doctor-bin <label> <detail>
  nexusops_host.py commit <profile> <only> <push:0|1> [source]
"""

import json
import os
import re
import shutil
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HOOKS_DIR = os.path.dirname(SCRIPT_DIR)


def command_ready(candidate):
    """判断命令存在且 `--version` 退出码为 0。

    Args:
        candidate: 命令名或路径。

    Returns:
        可用返回 True。
    """
    if not candidate or not shutil.which(candidate):
        return False
    try:
        proc = subprocess.run(
            [candidate, "--version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return proc.returncode == 0


def host_state():
    """解析 nexusops-host 并探测 host 与 node 是否就绪。

    Returns:
        (host_bin, ready) 二元组。
    """
    host_bin = os.environ.get("NEXUSOPS_HOST_BIN") or shutil.which("nexusops-host") or ""
    node_ok = command_ready("node") or command_ready("node.exe")
    cli_ok = bool(host_bin) and (command_ready(host_bin) or command_ready(host_bin + ".cmd"))
    return host_bin, cli_ok and node_ok


def emit_doctor(label, detail):
    """输出会话起点提示（SessionStart additionalContext JSON）。

    Args:
        label: 检查名称。
        detail: 跳过内容说明。
    """
    message = (
        f"{label} 代码检查未启用：当前会话找不到 nexusops-host 或 node，本次会话跳过{detail}。"
        "若已安装，重开终端或重启 IDE 让 PATH 生效后自动恢复；"
        "未安装则先装 nexusops-host（Node 24+，随团队 CLI 分发）。"
    )
    output = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": message}}
    print(json.dumps(output, ensure_ascii=False))


def main(argv):
    """入口：按子命令分发。

    Args:
        argv: 命令行参数（不含脚本名）。

    Returns:
        进程退出码。
    """
    kind = argv[0] if argv else ""
    arg = lambda index: argv[index] if len(argv) > index else ""  # noqa: E731
    host_bin, ready = host_state()

    if kind == "doctor-bin":
        if not ready:
            emit_doctor(arg(1), arg(2) or "提交检查")
        return 0

    if kind != "commit":
        return 0

    profile, only, push, source = arg(1), arg(2), arg(3) or "0", arg(4)
    payload = sys.stdin.read()
    if not profile or not ready or not re.search(r'git[^"]*(commit|push)', payload):
        return 0
    args = ["commit", "--profile", os.path.join(HOOKS_DIR, profile), "--only", only]
    if push == "1":
        args.append("--push")
    if source:
        args.extend(["--source", source])
    try:
        proc = subprocess.run([host_bin, *args], input=payload, text=True)
    except (OSError, subprocess.SubprocessError):
        return 0
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
