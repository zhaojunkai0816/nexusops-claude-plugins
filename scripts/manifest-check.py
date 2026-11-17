#!/usr/bin/env python3
"""marketplace.json ↔ plugins/*/.claude-plugin/plugin.json 一致性校验。

校验四项（防漂移硬约束，见 .claude/rules/plugin-development.md）：
  1. 每个插件 plugin.json 的 name/version/description 与 marketplace.json 对应项逐字一致
  2. marketplace 无僵尸条目（注册了但磁盘无插件目录/清单）
  3. 磁盘无漏注册插件（有 plugin.json 但 marketplace 未注册）
  4. 已用 userConfig 的插件，描述不得再声称凭据放 ~/.claude/.env（描述过期即报）

用法：python3 scripts/manifest-check.py   （仓库根执行）
退出码：0 全部一致；1 有问题（输出明细）。

背景：2026-10 曾因发版时盲替换版本字符串（pytest 0.6.0→0.7.0 连带改掉同为 0.6.0 的
react 条目）造成 react 版本漂移两版，此脚本就是发版后提交前的机械复验。
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKETPLACE = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
PLUGINS_DIR = os.path.join(ROOT, "plugins")


def main() -> int:
    """校验 plugin.json ↔ marketplace.json 一致性并输出明细；返回进程退出码（0 一致 / 1 有问题）。"""
    problems = []

    try:
        with open(MARKETPLACE, encoding="utf-8") as f:
            marketplace = json.load(f)
    except Exception as e:  # noqa: BLE001
        print(f"❌ marketplace.json 解析失败: {e}")
        return 1

    mk = {p["name"]: p for p in marketplace.get("plugins", [])}

    # 收集磁盘插件：目录名 -> plugin.json 内容
    on_disk = {}
    for d in sorted(os.listdir(PLUGINS_DIR)):
        pj_path = os.path.join(PLUGINS_DIR, d, ".claude-plugin", "plugin.json")
        if not os.path.isfile(pj_path):
            continue
        try:
            with open(pj_path, encoding="utf-8") as f:
                pj = json.load(f)
        except Exception as e:  # noqa: BLE001
            problems.append(f"[{d}] plugin.json 解析失败: {e}")
            continue
        on_disk[d] = pj
        name = pj.get("name", d)
        if name != d:
            problems.append(f"[{d}] plugin.json name={name!r} 与目录名不一致")
        entry = mk.get(name)
        if entry is None:
            problems.append(f"[{name}] 磁盘有 plugin.json 但 marketplace 未注册")
            continue
        if entry.get("source") != f"./plugins/{d}":
            problems.append(f"[{name}] source 应为 ./plugins/{d}，实际 {entry.get('source')!r}")
        for field in ("version", "description"):
            pv, mv = pj.get(field), entry.get(field)
            if pv != mv:
                problems.append(f"[{name}] {field} 漂移: plugin.json={pv!r} vs marketplace={mv!r}")
        # 描述过期：已用 userConfig 的插件不得再声称凭据放 ~/.claude/.env
        desc = pj.get("description") or ""
        if pj.get("userConfig") and ".claude/.env" in desc:
            problems.append(f"[{name}] 描述仍写 ~/.claude/.env，但插件已用 userConfig——改为 /config 面板/安全存储")

    # 僵尸条目：marketplace 注册但磁盘没有
    for name in mk:
        if name not in on_disk and not os.path.isdir(os.path.join(PLUGINS_DIR, name)):
            problems.append(f"[{name}] marketplace 注册但磁盘无 plugins/{name}/")

    if problems:
        print(f"❌ {len(problems)} 处不一致：")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"✅ {len(on_disk)} 个插件 plugin.json ↔ marketplace.json 逐字一致，无僵尸/漏注册条目")
    return 0


if __name__ == "__main__":
    sys.exit(main())
