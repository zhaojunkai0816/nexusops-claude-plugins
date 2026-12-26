#!/usr/bin/env python3
"""external_plugins/ 上游同步：list / check / update / diff（元数据见各插件 upstream.json）。

update 整目录替换并重放 replacements；exclude / include / flatten_files 是声明的机械裁剪；
四种形态（默认 skill 子目录 / skills_root 全家 / target 数据目录 / components 多组件）由 upstream.json 表达。
环境变量：NEXUSOPS_UPSTREAM_CLONE_TIMEOUT 覆盖克隆超时秒数（默认 300）。
"""

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXTERNAL_PLUGINS_DIR = REPO_ROOT / "external_plugins"
API_TIMEOUT = 15
CLONE_TIMEOUT = int(os.environ.get("NEXUSOPS_UPSTREAM_CLONE_TIMEOUT", "300"))


def discover(names=None):
    """收集 external_plugins/*/upstream.json，可按插件名过滤。返回 (插件目录, 元数据) 列表。"""
    names = set(names) if names else None
    found = []
    for meta_path in sorted(EXTERNAL_PLUGINS_DIR.glob("*/upstream.json")):
        plugin_dir = meta_path.parent
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
        if names and meta["name"] not in names:
            continue
        found.append((plugin_dir, meta))
    if names:
        missing = names - {m["name"] for _, m in found}
        if missing:
            sys.exit(f"错误：找不到这些收录插件（缺 upstream.json）：{', '.join(sorted(missing))}")
    return found


def api_json(url):
    """GET GitHub API 并返回解析后的 JSON；限流/不可达直接退出并给原因。"""
    headers = {"User-Agent": "nexusops-upstream-sync"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"  # 未认证 60 次/时易限流，配 token 提到 5000
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=API_TIMEOUT) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        if e.code == 403:
            sys.exit("错误：GitHub API 限流（403），稍后再试或配置 token")
        sys.exit(f"错误：GitHub API {e.code}：{url}")
    except urllib.error.URLError as e:
        sys.exit(f"错误：GitHub API 不可达：{e.reason}")


def upstream_latest_for_path(meta):
    """上游仓库里 upstream_path 子目录的最新 commit（check/update 都以它为准——

    上游其他文件变动不算"有更新"）。
    """
    url = (
        f"https://api.github.com/repos/{meta['upstream_repo']}/commits"
        f"?path={meta['upstream_path']}&sha={meta['upstream_ref']}&per_page=1"
    )
    commits = api_json(url)
    if not commits:
        sys.exit(f"错误：上游 {meta['upstream_path']} 查不到提交，检查 upstream_path/ref 是否写对")
    c = commits[0]
    return c["sha"], c["commit"]["committer"]["date"], c["commit"]["message"].splitlines()[0]


def upstream_head(meta):
    """取上游仓库 ref 的当前 HEAD commit sha。"""
    url = f"https://api.github.com/repos/{meta['upstream_repo']}/commits/{meta['upstream_ref']}"
    return api_json(url)["sha"]


def cmd_list():
    """列出全部收录插件（插件名 / 版本 / 上游仓库 / 子目录 / 收录日期与 SHA，不联网）。"""
    rows = []
    for plugin_dir, meta in discover():
        plugin_json = plugin_dir / ".claude-plugin" / "plugin.json"
        if plugin_json.exists():
            with open(plugin_json, encoding="utf-8") as f:
                version = json.load(f).get("version", "?")
        else:
            version = "缺plugin.json"
        rows.append(
            (
                meta["name"],
                version,
                meta["upstream_repo"],
                meta.get("upstream_path", ""),
                meta.get("vendored_date", "?"),
                meta.get("vendored_sha", "?")[:8],
            )
        )
    if not rows:
        print("（external_plugins/ 下还没有带 upstream.json 的收录插件）")
        return
    print(f"{'插件':<18}{'版本':<10}{'上游仓库':<40}{'上游子目录':<32}{'收录日期':<12}{'收录SHA':<10}")
    for r in rows:
        print(f"{r[0]:<18}{r[1]:<10}{r[2]:<40}{r[3]:<32}{r[4]:<12}{r[5]:<10}")


def cmd_check(names):
    """联网核对收录插件是否落后上游；有更新退出码 1，全部最新 0。"""
    outdated = 0
    for _plugin_dir, meta in discover(names):
        local_sha = meta.get("vendored_sha", "")
        latest_sha, latest_date, latest_msg = upstream_latest_for_path(meta)
        if local_sha == latest_sha:
            print(f"[PASS] {meta['name']}：已是上游最新（{latest_sha[:8]} {latest_date[:10]}）")
        else:
            outdated += 1
            print(f"↑ {meta['name']}：有更新")
            print(f"    本地  {local_sha[:8] or '（未记录）'}（{meta.get('vendored_date', '?')}）")
            print(f"    上游  {latest_sha[:8]}（{latest_date[:10]}）{latest_msg}")
            print(f"    执行：python3 scripts/sync-external-plugins.py update {meta['name']}")
    sys.exit(1 if outdated else 0)


def clone_upstream(meta):
    """浅克隆上游仓库到临时目录并校验 HEAD 与 GitHub API 一致；返回临时根路径。"""
    clone_url = meta["upstream_url"]
    tmp = Path(tempfile.mkdtemp(prefix="upstream-sync-"))
    clone_url = clone_url + ".git" if not clone_url.endswith(".git") else clone_url
    print(f"    克隆 {clone_url}")
    try:
        subprocess.run(
            ["git", "clone", "--depth", "1", "--branch", meta["upstream_ref"], clone_url, str(tmp)],
            check=True,
            capture_output=True,
            timeout=CLONE_TIMEOUT,
        )
    except subprocess.CalledProcessError as e:
        sys.exit(f"错误：克隆失败\n{e.stderr.decode(errors='replace').strip()}")
    except subprocess.TimeoutExpired:
        sys.exit("错误：克隆超时")
    # 权威校验：克隆到的 HEAD 必须与 GitHub API 一致（防缓存滞后/中间层篡改）
    head = subprocess.run(
        ["git", "-C", str(tmp), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    try:
        expect = upstream_head(meta)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)  # 校验失败也清理克隆副本
        raise
    if head != expect:
        shutil.rmtree(tmp, ignore_errors=True)
        sys.exit(f"错误：克隆 HEAD {head[:8]} 与 API 权威 HEAD {expect[:8]} 不一致，弃用本次克隆")
    return tmp


def glob_match(rel_posix, pattern):
    """支持 ** 跨目录的 glob 匹配（fnmatch 不认识 **，且 '**/*.md' 匹配不到顶层文件）。"""
    regex, i, n = [], 0, len(pattern)
    while i < n:
        c = pattern[i]
        if c == "*":
            if pattern[i : i + 2] == "**":
                regex.append(".*")
                i += 2
                if i < n and pattern[i] == "/":
                    i += 1  # '**/' 吞掉斜杠，使 '**/*.md' 也能匹配顶层文件
            else:
                regex.append("[^/]*")
                i += 1
        elif c == "?":
            regex.append("[^/]")
            i += 1
        else:
            regex.append(re.escape(c))
            i += 1
    return re.fullmatch("".join(regex), rel_posix) is not None


def replay_replacements(target: Path, replacements):
    """在替换后的目录里重放机械路径改写（幂等：改写后 find 串不再存在）。"""
    hit_files = set()
    for rep in replacements or []:
        pattern, find, replace = rep["glob"], rep["find"], rep["replace"]
        for f in target.rglob("*"):
            if not f.is_file() or not glob_match(f.relative_to(target).as_posix(), pattern):
                continue
            try:
                text = f.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue  # 二进制文件跳过
            if find in text:
                f.write_text(text.replace(find, replace), encoding="utf-8")
                hit_files.add(f.relative_to(target).as_posix())
    return sorted(hit_files)


def prune_excluded(target: Path, meta):
    """按声明的 exclude / include 规则裁剪文件（机械、可重放；清空目录一并移除）。

    exclude 删除匹配文件；声明 include 时只保留匹配文件（白名单，用于从大目录里
    只收少数子集）。update 落盘与 diff 的上游副本两侧同样应用，裁剪不算差异。
    """
    excludes = meta.get("exclude") or []
    includes = meta.get("include") or []
    removed = []
    for f in target.rglob("*"):
        if not f.is_file():
            continue
        rel = f.relative_to(target).as_posix()
        excluded = any(glob_match(rel, p) for p in excludes)
        not_included = bool(includes) and not any(glob_match(rel, p) for p in includes)
        if excluded or not_included:
            f.unlink()
            removed.append(rel)
    for d in sorted((p for p in target.rglob("*") if p.is_dir()), reverse=True):
        if not any(d.iterdir()):
            d.rmdir()
    return sorted(removed)


def flatten_files(target: Path, meta):
    """按声明的 flatten_files 把直接子目录里的同名单文件上提为 <子目录名>.<扩展名>

    （如 1win/DESIGN.md → 1win.md），并移除因此空掉的目录。update/diff 两侧对称应用。
    """
    names = meta.get("flatten_files") or []
    moved = []
    for subdir in sorted(p for p in target.iterdir() if p.is_dir()):
        for fname in names:
            src_file = subdir / fname
            if src_file.is_file():
                dest = target / f"{subdir.name}{src_file.suffix}"
                if dest.exists():
                    sys.exit(f"错误：flatten 冲突——{dest.relative_to(target)} 已存在")
                src_file.rename(dest)
                moved.append(dest.name)
        if subdir.is_dir() and not any(subdir.iterdir()):
            subdir.rmdir()
    return sorted(moved)


def local_target(plugin_dir, meta):
    """upstream_path 在本插件内的落点：默认 skills/<子目录名>（一插件一 skill）；

    skills_root: true 时为 skills/ 整目录（家族仓库全家收录）；
    target 声明时为插件自设目录（数据收录，如 presets/——update 只整目录替换该处，
    插件层 skills/、README 等自研内容不受影响）。
    """
    if meta.get("target"):
        return plugin_dir / meta["target"]
    if meta.get("skills_root"):
        return plugin_dir / "skills"
    return plugin_dir / "skills" / Path(meta["upstream_path"]).name


def upstream_targets(plugin_dir, meta):
    """返回 [(上游相对路径, 本地落点目录)] 列表。

    声明 components（{本地相对目录: 上游仓库内相对路径}）时按多组件同步，
    如 upstream_path=plugin + components={skills, agents}；copy_extra 落插件根。
    未声明时沿用既有单落点形态。
    """
    components = meta.get("components")
    if components:
        return [(src_rel, plugin_dir / local_rel) for local_rel, src_rel in components.items()]
    return [(meta["upstream_path"], local_target(plugin_dir, meta))]


def cmd_update(names):
    """拉上游整目录替换插件内落点并回写 upstream.json（vendored_sha / 日期等）。"""
    targets = discover([] if names == ["--all"] else names)
    if not targets:
        sys.exit("错误：没有指定要更新的插件（用 update <name>... 或 update --all）")
    for plugin_dir, meta in targets:
        print(f"== 更新 {meta['name']} ← {meta['upstream_repo']}")
        src_root = clone_upstream(meta)
        components = upstream_targets(plugin_dir, meta)
        extra_dest = plugin_dir if meta.get("components") else components[0][1]
        for src_rel, target in components:
            src = src_root / src_rel
            if not src.is_dir():
                shutil.rmtree(src_root, ignore_errors=True)
                sys.exit(f"错误：上游不存在 {src_rel}，检查 upstream.json")
            if target.exists():
                shutil.rmtree(target)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(src, target)
        for extra in meta.get("copy_extra", []):
            extra_src = src_root / extra
            if extra_src.is_file():
                shutil.copy2(extra_src, extra_dest / extra_src.name)

        pruned = []
        flattened = []
        changed = set()
        for _src_rel, target in components:
            pruned += prune_excluded(target, meta)
            flattened += flatten_files(target, meta)
            changed.update(replay_replacements(target, meta.get("replacements")))

        latest_sha, _, _ = upstream_latest_for_path(meta)
        meta["vendored_sha"] = latest_sha
        meta["vendored_date"] = datetime.date.today().isoformat()
        with open(plugin_dir / "upstream.json", "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
            f.write("\n")
        shutil.rmtree(src_root, ignore_errors=True)

        for _src_rel, target in components:
            files = sum(1 for _ in target.rglob("*") if _.is_file())
            where = target.relative_to(plugin_dir).as_posix() + "/"
            print(f"    [PASS] 整目录替换 {where}（{files} 个文件），记录上游 {latest_sha[:8]}")
        print(f"    [PASS] 路径改写命中：{', '.join(sorted(changed)) if changed else '（无）'}")
        if pruned:
            print(f"    [PASS] 裁剪（exclude/include）：{len(pruned)} 个文件（{pruned[0]} 等）")
        if flattened:
            print(f"    [PASS] flatten 上提：{len(flattened)} 个文件（{flattened[0]} 等）")

    validate_manifests()


def validate_manifests():
    """更新后自检：plugin.json 可解析 + 与 marketplace.json 注册项逐字一致（防漂移）。"""
    with open(REPO_ROOT / ".claude-plugin" / "marketplace.json", encoding="utf-8") as f:
        registry = {p["name"]: p for p in json.load(f)["plugins"]}
    for plugin_dir, _meta in discover():
        with open(plugin_dir / ".claude-plugin" / "plugin.json", encoding="utf-8") as f:
            plugin = json.load(f)
        name = plugin["name"]
        if name not in registry:
            print(f"    [WARN] {name} 未注册进 marketplace.json")
        elif plugin["version"] != registry[name]["version"] or plugin["description"] != registry[name]["description"]:
            print(f"    [WARN] {name} 的 version/description 与 marketplace.json 不一致，须逐字同步")
    print("[PASS] 清单自检完成")


def cmd_diff(names):
    """核对插件内容是否 = 上游原版 + 已声明改写（replacements 重放到上游副本再比对）。

    报差异即存在未登记的手改（下次 update 会冲掉）或上游已更新（该跑 update）。
    """
    bad = 0
    for plugin_dir, meta in discover(set(names) if names else None):
        components = upstream_targets(plugin_dir, meta)
        missing = [target for _src_rel, target in components if not target.is_dir()]
        if missing:
            print(f"[FAIL] {meta['name']}：缺 {missing[0].relative_to(plugin_dir)}/，先 update")
            bad += 1
            continue
        print(f"== 核对 {meta['name']}：内容 ?= 上游 {meta.get('vendored_sha', '?')[:8]} + 已声明改写")
        src_root = clone_upstream(meta)
        diffs = []
        for src_rel, target in components:
            src = src_root / src_rel
            if not meta.get("components"):
                for extra in meta.get("copy_extra", []):  # copy_extra 并进上游副本，不算差异
                    p = src_root / extra
                    if p.is_file():
                        shutil.copy2(p, src / p.name)
            prune_excluded(src, meta)  # exclude 对上游副本同样应用，剔除不算差异
            flatten_files(src, meta)  # flatten 同样对称应用，上提不算差异
            replay_replacements(src, meta.get("replacements"))
            result = subprocess.run(
                ["diff", "-rq", "-x", "__pycache__", "-x", ".DS_Store", str(src), str(target)],
                capture_output=True,
                text=True,
            )
            if result.returncode != 0:
                diffs.append(result.stdout)
        if meta.get("components"):
            for extra in meta.get("copy_extra", []):  # 多组件形态下 copy_extra 落插件根
                p = src_root / extra
                q = plugin_dir / p.name
                if p.is_file():
                    result = subprocess.run(["diff", "-q", str(p), str(q)], capture_output=True, text=True)
                    if result.returncode != 0:
                        diffs.append(result.stdout)
        if not diffs:
            print("    [PASS] 零差异")
        else:
            bad += 1
            print("    [FAIL] 有差异（未登记的手改，update 会冲掉；或上游已更新，跑 update）：")
            for line in "".join(diffs).splitlines():
                print("      " + line)
        shutil.rmtree(src_root, ignore_errors=True)
    sys.exit(1 if bad else 0)


def main():
    """命令行入口：解析 list / check / update / diff 子命令并分派。"""
    parser = argparse.ArgumentParser(description="第三方收录插件的上游同步工具")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="列出所有收录插件（不联网）")
    p_check = sub.add_parser("check", help="联网查上游是否有更新")
    p_check.add_argument("names", nargs="*", help="插件名，缺省查全部")
    p_update = sub.add_parser("update", help="拉上游整目录替换")
    p_update.add_argument("names", nargs="+", help="插件名，或 --all")
    p_diff = sub.add_parser("diff", help="核对内容 ?= 上游 + 已声明改写（查未登记手改）")
    p_diff.add_argument("names", nargs="*", help="插件名，缺省查全部")
    args = parser.parse_args()

    if args.cmd == "list":
        cmd_list()
    elif args.cmd == "check":
        cmd_check(set(args.names))
    elif args.cmd == "update":
        cmd_update(args.names)
    elif args.cmd == "diff":
        cmd_diff(args.names)


if __name__ == "__main__":
    main()
