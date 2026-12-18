#!/usr/bin/env python3
"""
跨平台环境检测（Windows / macOS / Linux）。

检测内容：
  - 平台、Python、uv、Maven
  - JAVA_HOME 与可用 JDK 列表（含项目内 validation/tools、tools 目录）
  - 是否找到 Java 21+，并输出平台对应的 PATH 设置命令

用法：
  uv run --project <SKILL_DIR> <SCRIPT_DIR>/check_env.py

退出码：0 = 找到 Java 21+；1 = 未找到（报告仅供参考，不阻塞流程）
"""

import glob
import io
import os
import re
import shutil
import subprocess
import sys

# Force UTF-8 console output on Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8" and hasattr(sys.stdout, "buffer"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
if sys.stderr.encoding and sys.stderr.encoding.lower() != "utf-8" and hasattr(sys.stderr, "buffer"):
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")


def run(cmd) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {e}"


def find_jdk_candidates():
    homes = set()

    env_home = os.environ.get("JAVA_HOME")
    if env_home:
        homes.add(env_home)

    cwd = os.getcwd()
    scan_roots = [
        os.path.join(cwd, "validation", "tools"),
        os.path.join(cwd, "tools"),
        cwd,
    ]
    for base in scan_roots:
        for pattern in ("*/Contents/Home", "*/bin/java", "*/bin/java.exe"):
            for p in glob.glob(os.path.join(base, pattern)):
                if p.endswith(("bin/java", "bin/java.exe")):
                    homes.add(os.path.dirname(os.path.dirname(p)))
                else:
                    homes.add(p)

    if sys.platform == "darwin":
        out = run(["/usr/libexec/java_home", "-V"])
        for m in re.finditer(r"(/.*?\.jdk/Contents/Home)", out or ""):
            homes.add(m.group(1))
        for p in glob.glob("/Library/Java/JavaVirtualMachines/*/Contents/Home"):
            homes.add(p)
    elif sys.platform.startswith("win"):
        for base in ("C:/Program Files/Eclipse Adoptium", "C:/Program Files/Java",
                     os.path.expanduser("~/.jdks")):
            for p in glob.glob(os.path.join(base, "*")):
                homes.add(p)
    else:
        for p in glob.glob("/usr/lib/jvm/*"):
            homes.add(p)

    results = []
    for home in homes:
        home = home.replace("\\", "/")
        java = os.path.join(home, "bin", "java.exe" if sys.platform.startswith("win") else "java")
        if not os.path.isfile(java):
            continue
        version = "?"
        m = re.search(r'version "([^"]+)"', run([java, "-version"]))
        if m:
            version = m.group(1)
        results.append((home, version))
    return sorted(set(results))


def java_major(version: str) -> int:
    match = re.match(r"(?:1\.)?(\d+)", version or "")
    return int(match.group(1)) if match else 0


def main():
    print(f"[env] platform    : {sys.platform}")
    print(f"[env] python      : {sys.version.split()[0]} ({sys.executable})")

    uv = shutil.which("uv")
    print(f"[env] uv          : {uv if uv else 'NOT FOUND'}")
    mvn = shutil.which("mvn") or shutil.which("mvn.cmd")
    print(f"[env] maven       : {mvn if mvn else 'NOT FOUND'}")
    print(f"[env] JAVA_HOME   : {os.environ.get('JAVA_HOME', '(未设置)')}")

    jdks = find_jdk_candidates()
    print("[env] JDK 候选:")
    found21 = None
    best = None
    for home, version in jdks:
        major = java_major(version)
        is21 = major >= 21
        print(f"        {home}  ->  {version}{'  [21+]' if is21 else ''}")
        if is21 and not found21:
            found21 = home
        if best is None or major > best[1]:
            best = (home, major, version)

    print()
    if best:
        print(f"[env] Stage 4 编译 JDK：需 >= 原项目 java.version（Boot 3/4 至少 17）；"
              f"当前最高为 {best[2]} @ {best[0]}")
        print("       若项目 java.version 高于该版本，请提供对应 JDK，不要用低版本强行编译。")
        print()
    if found21:
        home = found21.replace("\\", "/")
        print("JDK 21+: FOUND")
        if sys.platform.startswith("win"):
            print(f'  PowerShell: $env:Path = "{home}\\bin;" + $env:Path')
            print(f'  CMD       : set PATH={home}\\bin;%PATH%')
        else:
            print(f'  export PATH="{home}/bin:$PATH"')
        sys.exit(0)

    print("JDK 21+: NOT FOUND")
    print("  安装建议：下载 Temurin 21（Windows zip/msi；macOS/Linux tar.gz），")
    print("  或解压到项目内 validation/tools/ 下（本脚本会自动检测）。")
    print("  Windows 也可使用 winget 安装 Temurin 21。")
    sys.exit(1)


if __name__ == "__main__":
    main()
