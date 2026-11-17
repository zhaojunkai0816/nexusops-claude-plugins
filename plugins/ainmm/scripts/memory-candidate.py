#!/usr/bin/env python3
"""lifeguard 临终托管入册：把人确认过的草稿条目写成项目记忆候选条目。

被 plugins/ainmm/hooks/lifeguard.ts 经 $.process.run 调起（F2 [入册] 按钮，唯一记忆
写入通路——未经人勾选确认的条目绝不进入本脚本）。payload 双通道（stdin 优先，argv
--payload 兜底）：{"cwd": "<项目根>", "entries": [{"category", "attribution", "text"}]}。

行为（幂等，重跑不重复不覆盖）：
  每条写 <cwd>/.claude/memory/<yyyy-mm-dd>-<slug>.md——frontmatter 按 memory-convention
  （name / description / metadata.type: project + source: lifeguard-deathbed），正文首行
  标注「候选（lifeguard 临终托管，/ainmm:update 收编时人工复核）」；已存在同名文件跳过。
  幂等追加 <cwd>/MEMORY.md 索引行（缺文件则建）。

输出：stdout JSON {"written": <n>, "skipped": <m>}（调用方以此判成功）。
异常一律静默 exit 0（不报错、不阻塞——插件脚本失败静默红线）。
"""

import json
import os
import re
import sys
from datetime import date

INDEX_HEADER = "# Memory Index"
CANDIDATE_MARK = "候选（lifeguard 临终托管，/ainmm:update 收编时人工复核）"
SLUG_MAX = 48


def slugify(text):
    """条目文本 → kebab-case slug（保留小写字母数字与 CJK，其余归 -；空回退 lifeguard-note）"""
    s = re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "-", text.strip().lower())
    return s.strip("-")[:SLUG_MAX].strip("-") or "lifeguard-note"


def yaml_quote(s):
    """Description 进 frontmatter 的安全引号形（去换行、转义引号反斜杠）"""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def read_payload():
    """Stdin 优先（harness 写完即闭），空/不可读回退 argv --payload"""
    raw = ""
    try:
        if not sys.stdin.isatty():
            raw = sys.stdin.read()
    except Exception:
        raw = ""
    if not raw.strip():
        args = sys.argv[1:]
        if "--payload" in args:
            i = args.index("--payload")
            if i + 1 < len(args):
                raw = args[i + 1]
    return raw


def append_index(cwd, name, desc):
    """幂等追加根 MEMORY.md 索引行（缺文件建带头部的；已有该行跳过）"""
    idx = os.path.join(cwd, "MEMORY.md")
    line = "- [%s](.claude/memory/%s.md) — %s\n" % (name, name, desc)
    if os.path.exists(idx):
        with open(idx, "r", encoding="utf-8") as f:
            if line in f.read():
                return
        with open(idx, "a", encoding="utf-8") as f:
            f.write(line)
    else:
        with open(idx, "w", encoding="utf-8") as f:
            f.write(INDEX_HEADER + "\n\n" + line)


def main():
    """读 hook stdin 的 entries，按记忆类型落候选文件与索引（异常静默，不阻塞 Claude）。"""
    try:
        data = json.loads(read_payload() or "{}")
        cwd = data.get("cwd")
        entries = data.get("entries")
        if not isinstance(cwd, str) or not cwd.strip() or not isinstance(entries, list):
            return
        cwd = cwd.strip()
        mem_dir = os.path.join(cwd, ".claude", "memory")
        os.makedirs(mem_dir, exist_ok=True)
        today = date.today().isoformat()
        written = 0
        skipped = 0
        for e in entries:
            if not isinstance(e, dict):
                continue
            text = str(e.get("text") or "").strip()
            if not text:
                continue
            category = str(e.get("category") or "-").strip() or "-"
            attribution = "用户拍板" if e.get("attribution") == "user" else "Claude 代做"
            desc = text.replace("\n", " ").strip()
            name = "%s-%s" % (today, slugify(text))
            fpath = os.path.join(mem_dir, name + ".md")
            if os.path.exists(fpath):
                skipped += 1  # 幂等：同日同 slug 已在库（此前已入册），不覆盖
            else:
                content = (
                    "---\n"
                    "name: %s\n"
                    "description: %s\n"
                    "metadata:\n"
                    "  type: project\n"
                    "  source: lifeguard-deathbed\n"
                    "---\n"
                    "\n"
                    "%s\n"
                    "\n"
                    "%s（类别：%s；归属：%s）\n" % (name, yaml_quote(desc), CANDIDATE_MARK, text, category, attribution)
                )
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(content)
                written += 1
            append_index(cwd, name, desc)
        print(json.dumps({"written": written, "skipped": skipped}, ensure_ascii=False))
    except Exception:
        pass  # 静默红线：异常不报错不阻塞，exit 0


if __name__ == "__main__":
    main()
