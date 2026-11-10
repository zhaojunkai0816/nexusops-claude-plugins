#!/usr/bin/env bash
# 校验 Maven 多模块版本一致性：任何 pom.xml 变更时触发。
# 解决「bump 漏跟」（父 pom 升版但子模块 parent ref / 父属性没跟）：
#   ① 子模块 <parent><version> 必须 == 同仓库内父 pom 自身 <version>（Maven 机制，绕不开）
#   ② 父 pom <properties> 里 <xxx.version> 属性必须 == 对应子模块自身 <version>（双真相源同步）
# 与 check-version-freeze.sh（「普通提交禁带版本字段变更」的冻结门禁）互补：
#   本脚本管字面版本布局下「bump 后跟全没有」（${revision} 锁步布局结构性不需要本脚本）。纯 pom 改动也能兜住。
# 见 verification-gates.md Gate 0 + versioning.md。
#
# 接入方式：
#   前端（husky 管理）：.husky/pre-commit 加 `bash scripts/check-pom-version-sync.sh`
#   无 npm 仓库：.git/hooks/pre-commit 追加一行 `bash scripts/check-pom-version-sync.sh`（文件可执行；
#     core.hooksPath 已设则加到该目录的 hook。.git/hooks 不进版本库，重克隆重跑一次接入即可）
#
# 依赖：python（python3 / python / py 任一在 PATH；Windows 无 python3 常名）。
set -uo pipefail

# 只要有任何 pom.xml 被 staged 就触发（不依赖产品代码改动）
git diff --cached --name-only 2>/dev/null | grep -qE '(^|/)pom\.xml$' || exit 0

# 解释器解析链 python3 → python → py，逐个 --version 探测（跳过 WindowsApps 商店 stub）
PY_BIN=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    PY_BIN="$cand"
    break
  fi
done
if [ -z "$PY_BIN" ]; then
  echo "❌ check-pom-version-sync: 未找到可用的 python（python3 / python / py）" >&2
  exit 1
fi

export PYTHONIOENCODING=utf-8
"$PY_BIN" - <<'PY'
import os, re, subprocess, sys
import xml.etree.ElementTree as ET

NS = "{http://maven.apache.org/POM/4.0.0}"

repo_root = subprocess.run(
    ["git", "rev-parse", "--show-toplevel"],
    capture_output=True, text=True, check=False
)
if repo_root.returncode != 0:
    sys.exit(0)  # 非 git 仓库，静默跳过
repo_root = repo_root.stdout.strip()
os.chdir(repo_root)

def git(args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    return r.stdout if r.returncode == 0 else ""

def tn(e):
    """元素本地名（剥掉 Maven XML namespace）。"""
    return e.tag[len(NS):] if e.tag.startswith(NS) else e.tag

def child(e, name):
    for c in e:
        if tn(c) == name:
            return c
    return None

def text_of(e, name):
    c = child(e, name)
    return c.text.strip() if (c is not None and c.text and c.text.strip()) else ""

def load_poms():
    """仓库内所有 tracked pom.xml 的 index 内容（= 将提交的状态）；未 tracked 回退工作区文件。"""
    poms = []
    for f in git(["ls-files"]).splitlines():
        if not f.endswith("pom.xml"):
            continue
        content = git(["show", ":" + f])
        if not content:
            try:
                content = open(f, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
        try:
            root = ET.fromstring(content)
        except ET.ParseError as exc:
            poms.append({"path": f, "error": "XML 解析失败（pom 本身损坏，mvn 也编不过）: %s" % exc})
            continue
        poms.append({"path": f, "root": root})
    return poms

def props_of(root):
    out = {}
    props = child(root, "properties")
    if props is None:
        return out
    for c in props:
        if c.text and c.text.strip():
            out[tn(c)] = c.text.strip()
    return out

def own_version(root):
    """模块自身 <version>（<parent> 外的第一个 <version>）。无显式版本（继承父）→ None。"""
    for c in root:
        if tn(c) == "version" and c.text and c.text.strip():
            return c.text.strip()
    return None

def parent_ref(root):
    par = child(root, "parent")
    if par is None:
        return None
    art, grp, ver = text_of(par, "artifactId"), text_of(par, "groupId"), text_of(par, "version")
    if not art or not ver:
        return None
    return {"artifactId": art, "groupId": grp, "version": ver}

def resolve(v, prop_maps):
    """解析一层 ${prop}：依次在给定属性表里找，找不到原样返回（该比较跳过）。"""
    m = re.fullmatch(r"\$\{([^}]+)\}", v)
    if m:
        for pm in prop_maps:
            if m.group(1) in pm:
                return pm[m.group(1)]
    return v

poms = load_poms()
# 全仓属性合并表（含 root <revision>，支持 CI-friendly `${revision}`）
global_props = {}
by_art = {}   # artifactId -> pom 摘要列表（groupId 可继承缺失，故按 artifactId 主键）
errors = []

for po in poms:
    if "error" in po:
        errors.append(po)
        continue
    global_props.update(props_of(po["root"]))

for po in poms:
    if "error" in po:
        continue
    root = po["root"]
    ov = own_version(root)
    by_art.setdefault(text_of(root, "artifactId"), []).append(
        {"path": po["path"], "group": text_of(root, "groupId"),
         "raw": ov, "props": props_of(root)}
    )

def group_ok(a, b):
    """groupId 匹配：任一方缺失（继承自外部父 pom）则不排除，两者都有且不同才排除。"""
    return (not a or not b) or a == b

for po in poms:
    if "error" in po:
        continue
    root = po["root"]
    props = props_of(root)

    # ① parent ref == 同仓库父 pom 自身版本
    pref = parent_ref(root)
    if pref:
        cands = [c for c in by_art.get(pref["artifactId"], [])
                 if group_ok(c["group"], pref["groupId"])]
        for cand in cands:
            if cand["raw"] is None:
                continue  # 父 pom 无显式版本（继承更上层），无法比对
            ref_v = resolve(pref["version"], [props, cand["props"], global_props])
            par_v = resolve(cand["raw"], [cand["props"], global_props])
            if ref_v and ref_v != par_v:
                errors.append(
                    "%s: <parent><version>%s</version> 与父 pom %s 自身版本 %s 不一致（父升版子模块 ref 没跟）"
                    % (po["path"], pref["version"], cand["path"], cand["raw"])
                )
            break

    # ② <xxx.version> 属性 == 同仓库对应模块自身版本
    for name, val in props.items():
        if not name.endswith(".version"):
            continue
        module_art = name[: -len(".version")]
        cands = [c for c in by_art.get(module_art, [])
                 if group_ok(c["group"], text_of(root, "groupId"))]
        for cand in cands:
            if cand["raw"] is None:
                continue
            val_v = resolve(val, [props, global_props])
            if val_v and val_v != resolve(cand["raw"], [cand["props"], global_props]):
                errors.append(
                    "%s: 属性 <properties><%s>%s</%s></properties> 与模块 %s 自身版本 %s 不一致（bump 漏同步属性）"
                    % (po["path"], name, val, name, cand["path"], cand["raw"])
                )
            break

if errors:
    print()
    print("❌ pom 版本不一致，禁止提交：")
    for e in errors:
        if "error" in e:
            print("   - %s: %s" % (e["path"], e["error"]))
        else:
            print("   - " + e)
    print()
    print("   规则：子模块 <parent><version>、父 pom <properties><xxx.version> 属性必须与模块自身 <version> 同步。")
    print("   修法：bump 用 `mvn versions:set -DnewVersion=X` 或一次性改齐；模块 <version> 推荐引用父属性（单真相源）。")
    print("   详见 versioning.md。")
    print()
    sys.exit(1)
PY
