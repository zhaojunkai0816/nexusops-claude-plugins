#!/usr/bin/env python3
"""从 Conventional Commits 推导下一个版本，并按 CHANGELOG 归类输出提交清单。

版本号是算出来的，不是写出来的：AI 跑本脚本拿 next version 与分组提交，
再按 changelog.md 翻译成用户语言。脚本只输出计划，不写任何文件。

用法（项目根执行）：
  python3 scripts/compute-release.py                    # 上一个 tag..HEAD
  python3 scripts/compute-release.py --base <ref>       # 指定区间起点（不含）
  python3 scripts/compute-release.py --current 1.2.3    # 无 tag 时指定当前版本
  python3 scripts/compute-release.py --format json      # 机器可读

退出码：0 已输出推导结果（含「无驱动版本提交」）；2 git/参数错误。
"""
import argparse
import json
import re
import subprocess
import sys

SEP = "\x1f"
REC = "\x1e"

CONV = re.compile(
    r"^(?P<type>[A-Za-z][A-Za-z0-9_-]*)(?:\((?P<scope>[^()]*)\))?(?P<bang>!)?:[ \t]*(?P<subject>.+)$"
)
BREAK = re.compile(r"(?im)^BREAKING[ -]CHANGE:")
TAG_VER = re.compile(r"^v?(\d+\.\d+\.\d+)$")

LEVEL_ORDER = {"none": 0, "patch": 1, "minor": 2, "major": 3}
CATEGORY = {
    "feat": "feat",
    "fix": "fix",
    "perf": "perf",
}
CATEGORY_TITLE = {
    "breaking": "💥 破坏性变更",
    "feat": "✨ 新功能",
    "fix": "🐛 修复",
    "perf": "⚡ 优化",
}


def git(args):
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace"
    )


def latest_tag():
    r = git(["describe", "--tags", "--abbrev=0", "--match", "v[0-9]*"])
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def read_commits(base):
    fmt = f"--pretty=format:%H{SEP}%s{SEP}%b{REC}"
    args = ["log", "--no-merges", fmt]
    if base:
        args.append(f"{base}..HEAD")
    r = git(args)
    if r.returncode != 0:
        return None, r.stderr.strip()
    commits = []
    for record in r.stdout.split(REC):
        record = record.strip("\n")
        if not record:
            continue
        parts = record.split(SEP)
        if len(parts) < 2:
            continue
        sha, subject = parts[0], parts[1]
        body = SEP.join(parts[2:]) if len(parts) > 2 else ""
        commits.append({"hash": sha, "short": sha[:7], "subject": subject, "body": body})
    return commits, None


def parse_commit(commit):
    subject = commit["subject"]
    if subject.startswith("chore(release):"):
        return {"kind": "noise"}
    m = CONV.match(subject)
    if not m:
        return {"kind": "unclassified"}
    ctype = m.group("type").lower()
    scope = m.group("scope")
    bang = bool(m.group("bang"))
    desc = m.group("subject")
    breaking = bang or bool(BREAK.search(commit["body"] or ""))
    if breaking:
        return {
            "kind": "commit",
            "level": "major",
            "category": "breaking",
            "type": ctype,
            "scope": scope,
            "desc": desc,
            "subject": subject,
            "short": commit["short"],
        }
    if ctype not in CATEGORY:
        return {"kind": "noise"}
    category = CATEGORY[ctype]
    return {
        "kind": "commit",
        "level": "minor" if category == "feat" else "patch",
        "category": category,
        "type": ctype,
        "scope": scope,
        "desc": desc,
        "subject": subject,
        "short": commit["short"],
    }


def bump_version(current, level):
    major, minor, patch = (int(x) for x in current.split("."))
    if level == "major":
        return f"{major + 1}.0.0"
    if level == "minor":
        return f"{major}.{minor + 1}.0"
    if level == "patch":
        return f"{major}.{minor}.{patch + 1}"
    return current


def main():
    ap = argparse.ArgumentParser(description="从 Conventional Commits 推导下一个版本")
    ap.add_argument("--base", help="区间起点（不含），默认上一个 v* tag")
    ap.add_argument("--current", help="当前版本，默认从 --base/最近 tag 读取，否则 0.0.0")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    args = ap.parse_args()

    base = args.base or latest_tag()
    commits, err = read_commits(base)
    if commits is None:
        print(f"git log 失败：{err}", file=sys.stderr)
        return 2

    if args.current:
        current = args.current
    elif base and TAG_VER.match(base):
        current = TAG_VER.match(base).group(1)
    else:
        current = "0.0.0"

    grouped = {"breaking": [], "feat": [], "fix": [], "perf": []}
    unclassified = []
    noise_count = 0
    level = "none"
    reasons = []

    for commit in commits:
        parsed = parse_commit(commit)
        if parsed["kind"] == "noise":
            noise_count += 1
            continue
        if parsed["kind"] == "unclassified":
            unclassified.append({"short": commit["short"], "subject": commit["subject"]})
            continue
        grouped[parsed["category"]].append(
            {k: parsed[k] for k in ("short", "type", "scope", "desc", "subject")}
        )
        if LEVEL_ORDER[parsed["level"]] > LEVEL_ORDER[level]:
            level = parsed["level"]
        if parsed["category"] == "breaking":
            reasons.append("BREAKING")
        else:
            reasons.append(parsed["type"])

    counts = {}
    for reason in reasons:
        counts[reason] = counts.get(reason, 0) + 1
    reason_text = "，".join(f"{k}×{v}" for k, v in counts.items()) or "无驱动版本提交"
    next_version = bump_version(current, level)
    range_text = f"{base}..HEAD" if base else "全部历史..HEAD"

    if args.format == "json":
        print(
            json.dumps(
                {
                    "base": base,
                    "range": range_text,
                    "current_version": current,
                    "bump": level,
                    "next_version": next_version,
                    "reason": reason_text,
                    "commits": grouped,
                    "noise_count": noise_count,
                    "unclassified": unclassified,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    print(f"范围: {range_text}（{len(commits)} 个提交，跳过 {noise_count} 个不驱动版本的提交）")
    print(f"当前版本: {current}")
    print(f"建议版本: {next_version}（{level}）")
    print(f"依据: {reason_text}")
    if level == "none":
        print("提示: 本区间没有 feat/fix/perf/BREAKING 提交，无需发版。")
    print()
    for category in ("breaking", "feat", "fix", "perf"):
        items = grouped[category]
        if not items:
            continue
        print(CATEGORY_TITLE[category])
        for item in items:
            print(f"  - {item['short']} {item['subject']}")
        print()
    if unclassified:
        print("未识别 Conventional Commits 格式（不驱动版本，需人工判断是否含破坏性变更）:")
        for item in unclassified:
            print(f"  - {item['short']} {item['subject']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
