#!/usr/bin/env python3
"""ainmm-init 模板资产：列出 / 复制骨架 / 校验占位符残留（确定性验收，替代凭记忆重打骨架）。

模板存于本插件 skills/ainmm-init/references/templates/*.tmpl（AGENTS.md / project-workspace.md /
project.example.yaml）。生成类任务一律先 copy 再填占位符，最后 check 确认无 `<...>` 残留。

用法：
  python3 templates.py list
  python3 templates.py copy <模板名> <目标路径> [--force]
  python3 templates.py check <文件路径>
退出码：0 成功 / 无残留；1 有残留或目标已存在且未 --force；2 用法错误或模板缺失。
"""

import argparse
import os
import re
import sys

TPL_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "templates"))
# 占位符：尖括号内 1-60 字（先剥 HTML 注释，避免 <!-- ... --> 与注释里的尖括号误报）。
_COMMENT = re.compile(r"<!--.*?-->", re.S)
_PLACEHOLDER = re.compile(r"<[^<>\n]{1,60}>")


def _placeholders(body):
    """返回正文里未填的占位符列表（已剥 HTML 注释）。"""
    return _PLACEHOLDER.findall(_COMMENT.sub("", body))


def cmd_list():
    """列出模板目录下所有 .tmpl 模板名。"""
    if not os.path.isdir(TPL_DIR):
        sys.stderr.write("模板目录缺失：%s\n" % TPL_DIR)
        return 2
    for name in sorted(f for f in os.listdir(TPL_DIR) if f.endswith(".tmpl")):
        print(name)
    return 0


def cmd_copy(name, target, force):
    """把模板复制到 target（已存在且未 force 时拒绝），并报告待填占位符数。"""
    src = os.path.join(TPL_DIR, name)
    if not os.path.isfile(src):
        sys.stderr.write("模板不存在：%s（用 list 看可用模板）\n" % name)
        return 2
    if os.path.exists(target) and not force:
        sys.stderr.write("目标已存在：%s（确认覆盖加 --force）\n" % target)
        return 1
    with open(src, encoding="utf-8") as f:
        body = f.read()
    parent = os.path.dirname(os.path.abspath(target))
    os.makedirs(parent, exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(body)
    left = len(_placeholders(body))
    sys.stdout.write("已复制 %s → %s（%d 处占位符待填）\n" % (name, target, left))
    return 0


def cmd_check(path):
    """校验目标文件无 `<...>` 占位符残留（有残留退 1，列出前 20 处）。"""
    try:
        with open(path, encoding="utf-8") as f:
            body = f.read()
    except OSError as e:
        sys.stderr.write("读取失败：%s\n" % e)
        return 2
    hits = _placeholders(body)
    if hits:
        sys.stderr.write("仍有 %d 处占位符未填：\n" % len(hits))
        for h in hits[:20]:
            sys.stderr.write("  %s\n" % h)
        return 1
    sys.stdout.write("无占位符残留：%s\n" % path)
    return 0


def main(argv):
    """解析子命令并分派到 list / copy / check。"""
    ap = argparse.ArgumentParser(prog="templates.py", description="ainmm-init 模板资产工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="列出可用模板")
    cp = sub.add_parser("copy", help="复制模板到目标")
    cp.add_argument("name")
    cp.add_argument("target")
    cp.add_argument("--force", action="store_true", help="目标已存在时覆盖")
    ck = sub.add_parser("check", help="校验目标文件无占位符残留")
    ck.add_argument("path")
    ns = ap.parse_args(argv)
    if ns.cmd == "list":
        return cmd_list()
    if ns.cmd == "copy":
        return cmd_copy(ns.name, ns.target, ns.force)
    return cmd_check(ns.path)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001 —— 工具脚本如实报错，给排查方向
        sys.stderr.write("templates.py 执行失败：%s\n" % e)
        sys.exit(2)
