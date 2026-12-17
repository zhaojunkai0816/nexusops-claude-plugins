#!/usr/bin/env python3
"""skill 措辞机检：description 硬门 + 正文讨论语汇。

判据出处（规范真相源，本脚本只做机械复验）：
  .claude/rules/known-bad-patterns.md 反模式八/十八/十九。

description（frontmatter）：
  - >1024 字符 → ERROR（agentskills.io 官方硬限）
  - 否定边界词（不用于/不要用于/禁止用于/不适用于/不要在/不要用来/严禁用于）→ WARN（语义启发式，反模式八，交评审判）
  - 归属路由（「归 X 管」「由 X 负责」）→ WARN（语义启发式，反模式八）
  - 工作流总结（第一步/Step N）→ WARN（启发式，描述里出现步骤字样多半在总结流程）
正文（SKILL.md + references，代码块外）：
  - 讨论语汇（暂缓/待定/待实测/预研/TBD/以后再说/后续再评估/另行讨论）→ ERROR
    （反模式十八：正文只写执行事实，讨论与路线落 docs/topics/）
  误报豁免：引号内内容不扫（借口引用/用户选项是纪律件本体）；「待定」仅在非复合词时
  命中（语义待定/风险待定是领域判定值，不是讨论语汇）。

用法：python3 plugins/component-authoring/scripts/skill-vocab-check.py [SKILL.md 或 skill 目录 ...]
  不传参数：在本仓扫全部自研插件 skills/*（收录插件整目录跳过）。
  传参数：只查指定 skill。
退出码：0 无 ERROR（WARN 只报不计败）；1 有 ERROR。
"""

import glob
import os
import re
import sys
from typing import List, Optional, Set, Tuple

DESC_MAX = 1024
NEGATIVE_WORDS = ["不用于", "不要用于", "禁止用于", "不适用于", "不要在", "不要用来", "严禁用于"]
ROUTE_RES = [re.compile(r"归\s*\S{1,16}管"), re.compile(r"由\s*\S{1,16}负责")]
WORKFLOW_RE = re.compile(r"第[一二三四五六七八九十1-9]步|Step\s*[1-9]", re.IGNORECASE)
# (词, 匹配正则)；待定加 CJK 左界防复合词（语义待定/风险待定）
VOCAB_RES = [
    ("暂缓", re.compile(r"暂缓")),
    ("待定", re.compile(r"(?<![一-鿿])待定")),
    ("待实测", re.compile(r"待实测")),
    ("预研", re.compile(r"预研")),
    ("TBD", re.compile(r"(?<![A-Za-z_])TBD(?![A-Za-z_])")),
    ("以后再说", re.compile(r"以后再说")),
    ("后续再评估", re.compile(r"后续再评估")),
    ("另行讨论", re.compile(r"另行讨论")),
]
QUOTE_RE = re.compile(r"「[^」]*」|《[^》]*》|\"[^\"]*\"|“[^”]*”|‘[^’]*’")

FM_RE = re.compile(r"^---\s*$")
DESC_RE = re.compile(r"^description:\s*(.*)$")


def find_plugins_dir() -> Optional[str]:
    """从脚本位置向上找本仓根（含 plugins/ 子目录）；随插件分发到消费项目时返回 None。"""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "plugins")):
            return os.path.join(d, "plugins")
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent
    return None


def extract_description(path: str) -> Optional[str]:
    """读 frontmatter 的 description 单行值（本仓 description 均单行引号串）；缺失返回 None。"""
    in_fm = False
    with open(path, encoding="utf-8", errors="ignore") as f:
        for raw in f:
            s = raw.rstrip("\n")
            if FM_RE.match(s):
                if in_fm:
                    break
                in_fm = True
                continue
            if in_fm:
                m = DESC_RE.match(s)
                if m:
                    v = m.group(1).strip()
                    return v.strip("\"'")
    return None


def body_vocab_hits(path: str) -> List[Tuple[int, str, str]]:
    """扫正文（代码块外）讨论语汇，返回 (行号, 词, 行片段)。"""
    hits = []
    in_fence = False
    in_fm = False
    with open(path, encoding="utf-8", errors="ignore") as f:
        for i, raw in enumerate(f, 1):
            s = raw.strip()
            if FM_RE.match(s):
                in_fm = not in_fm
                continue
            if in_fm:
                continue
            if s.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or not s:
                continue
            s = QUOTE_RE.sub("", s)
            for w, pat in VOCAB_RES:
                m = pat.search(s)
                if m:
                    hits.append((i, w, s[:50]))
                    break
    return hits


ENTRY_RE = re.compile(r"/[a-z][a-z0-9-]*:[a-z][a-z0-9-]+")
CROSS_RE = re.compile(r"(?<!/)([a-z][a-z0-9-]+):([a-z][a-z0-9-]+)")


def plugin_names() -> Set[str]:
    """本仓 plugins/ 下的插件名集合；本仓外返回空集。"""
    plugins_dir = find_plugins_dir()
    if not plugins_dir:
        return set()
    return {os.path.basename(path) for path in glob.glob(os.path.join(plugins_dir, "*")) if os.path.isdir(path)}


def reference_hits(path: str, names: Set[str]) -> List[Tuple[int, str, str]]:
    """扫正文（代码块外）命令入口与跨 skill 引用，返回 (行号, 类型, token)。"""
    hits = []
    in_fence = False
    in_fm = False
    with open(path, encoding="utf-8", errors="ignore") as f:
        for i, raw in enumerate(f, 1):
            s = raw.strip()
            if FM_RE.match(s):
                in_fm = not in_fm
                continue
            if in_fm:
                continue
            if s.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or not s:
                continue
            s = QUOTE_RE.sub("", s)
            for m in ENTRY_RE.finditer(s):
                hits.append((i, "command-entry", m.group(0)))
            for m in CROSS_RE.finditer(s):
                if m.group(1) in names:
                    hits.append((i, "cross-skill", m.group(0)))
    return hits


def check_skill(skill_dir: str, skill_name: str) -> Tuple[List[str], List[str]]:
    """检查单个 skill 的 description 与正文语汇，返回 (errors, warnings)。"""
    skill_md = os.path.join(skill_dir, "SKILL.md")
    errors = []
    warnings = []
    desc = extract_description(skill_md)
    if desc is not None:
        if len(desc) > DESC_MAX:
            errors.append(f"description {len(desc)} 字符（>官方硬限 {DESC_MAX}）")
        for w in NEGATIVE_WORDS:
            if w in desc:
                warnings.append(f"description 含否定边界词「{w}」（反模式八：否定边界放正文）")
        for r in ROUTE_RES:
            m = r.search(desc)
            if m:
                warnings.append(f"description 疑似归属路由「{m.group(0)}」（反模式八：路由放编排层）")
        if WORKFLOW_RE.search(desc):
            warnings.append("description 疑似工作流总结（出现步骤字样；反模式十九：只写触发）")
    refs = sorted(glob.glob(os.path.join(skill_dir, "references", "**", "*.md"), recursive=True))
    names = plugin_names()
    for md in [skill_md] + refs:
        for ln, w, frag in body_vocab_hits(md):
            errors.append(f"讨论语汇「{w}」（{os.path.relpath(md)}:{ln}）：{frag}…")
        for ln, kind, token in reference_hits(md, names):
            label = "command 入口引用" if kind == "command-entry" else "跨 skill 引用"
            warnings.append(f"{label}「{token}」（{os.path.relpath(md)}:{ln}）")
    if errors or warnings:
        print(f"{'[FAIL]' if errors else '[WARN]'} {skill_name}")
        for e in errors:
            print(f"    ERROR {e}")
        for w in warnings:
            print(f"    WARN  {w}")
    else:
        print(f"[PASS] {skill_name}")
    return errors, warnings


def collect_skill_dirs(plugins_dir: str) -> List[str]:
    """收集全部自研插件 skill 目录（有 SKILL.md 的目录；收录插件跳过）。"""
    dirs = []
    for d in sorted(os.listdir(plugins_dir)):
        if os.path.isfile(os.path.join(plugins_dir, d, "upstream.json")):
            continue
        dirs.extend(sorted(glob.glob(os.path.join(plugins_dir, d, "skills", "*"))))
    return [x for x in dirs if os.path.isfile(os.path.join(x, "SKILL.md"))]


def resolve_targets(args: List[str], plugins_dir: Optional[str]) -> List[str]:
    """把命令行参数解析为 skill 目录列表；无参数时回全量。

    参数可以是 SKILL.md 文件、skill 目录（直含 SKILL.md）或其父目录（递归收集）。
    """
    if not args:
        if not plugins_dir:
            return []
        return collect_skill_dirs(plugins_dir)
    dirs = []
    for a in args:
        p = os.path.abspath(a)
        if os.path.isfile(p) and a.endswith("SKILL.md"):
            dirs.append(os.path.dirname(p))
        elif os.path.isfile(os.path.join(p, "SKILL.md")):
            dirs.append(p)
        elif os.path.isdir(p):
            found = [
                os.path.join(r, d)
                for r, ds, _ in os.walk(p)
                for d in ds
                if os.path.isfile(os.path.join(r, d, "SKILL.md"))
            ]
            if found:
                dirs.extend(sorted(set(found)))
            else:
                print(f"跳过（目录下无 SKILL.md）：{a}")
        else:
            print(f"跳过（非 skill 目录/SKILL.md）：{a}")
    return list(dict.fromkeys(dirs))


def main() -> int:
    """跑措辞检查；返回 0（无 ERROR）/ 1（有 ERROR）。"""
    plugins_dir = find_plugins_dir()
    targets = resolve_targets(sys.argv[1:], plugins_dir)
    if not targets:
        print("未找到待检 skill（本仓外使用请传 SKILL.md 路径或 skill 目录）")
        return 1
    total_err = 0
    total_warn = 0
    for t in targets:
        errs, warns = check_skill(t, os.path.basename(t.rstrip("/")))
        total_err += len(errs)
        total_warn += len(warns)
    if total_err:
        print(f"\n[FAIL] {len(targets)} skill：{total_err} ERROR / {total_warn} WARN")
        print("    判据见 known-bad-patterns 八/十八/十九")
        return 1
    print(f"\n[PASS] {len(targets)} 个 skill 措辞全部达标（{total_warn} 处 WARN）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
