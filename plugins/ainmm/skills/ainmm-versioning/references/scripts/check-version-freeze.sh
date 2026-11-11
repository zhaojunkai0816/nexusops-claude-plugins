#!/usr/bin/env bash
# 校验普通提交不携带版本字段变更——版本字段只由发版脚本改（Gate0，AI 时代版本模型）。
# 见 versioning.md「开发期（版本字段冻结）」：产物可追溯由构建身份承担（镜像 tag X.Y.Z-<sha> / CI 构建号），
# 版本号变更只允许出现在发版提交（chore(release): vX.Y.Z，发版脚本 --no-verify 打出）。
#
# 覆盖范围：package.json / manifest.json 顶层 "version" 字段、pom.xml <revision> 属性（${revision} 布局的自身版本）。
#   依赖版本变更（package.json 依赖行 / pom 依赖 <version>）不算版本字段变更，正常放行。
#   新建 / 删除 / 移动清单文件不算版本字段变更（初始脚手架建 package.json、退模块删清单、重组移动正常放行）——
#   只看已有文件的内容差异：新文件内容全是 + 行、删除文件全是 - 行，不区分会误判成改了版本号。
#   Maven 字面版本布局（无 ${revision}）属存量「改动即 bump」模式，用 bump 存在性门禁，不走本脚本。
#
# 接入方式：
#   前端（husky 管理）：.husky/pre-commit 加 `bash scripts/check-version-freeze.sh`
#   无 npm 仓库：.git/hooks/pre-commit 追加一行 `bash scripts/check-version-freeze.sh`（文件可执行；
#     core.hooksPath 已设则加到该目录的 hook。.git/hooks 不进版本库，重克隆重跑一次接入即可——
#     门禁逻辑本体在版本化的 scripts/，不进 .git/）
# 项目侧把本文件复制到 scripts/check-version-freeze.sh 即可。
set -euo pipefail

is_ver_file() { printf '%s\n' "$1" | grep -qE '(^|/)pom\.xml$|(^|/)package\.json$|(^|/)manifest\.json$'; }

# 收集版本文件路径：修改（M）取该路径；重命名（R）新旧路径都要（只传新路径 diff 会退化成整文件新增）。
# 新建（A）/ 删除（D）跳过——它们不构成版本字段变更。
ver_paths=()
while IFS=$'\t' read -r status p1 p2; do
  case "$status" in
    M) is_ver_file "$p1" && ver_paths+=("$p1") ;;
    R*) { is_ver_file "$p1" || is_ver_file "$p2"; } && ver_paths+=("$p1" "$p2") ;;
  esac
done < <(git diff --cached -M --name-status --diff-filter=AMR)

[ ${#ver_paths[@]} -eq 0 ] && exit 0

# 只认自身版本标识：package.json/manifest.json 顶层 "version": 行；pom <revision> 属性（${revision} 布局）。
# 依赖版本行（"pkg": "^1.2.3"、<dependency> 里 <version>）不匹配，正常放行。
hits=$(git diff --cached -M -- "${ver_paths[@]}" \
  | grep -E '^[+-][[:space:]]*"version"[[:space:]]*:|^[+-].*<revision>' || true)

[ -z "$hits" ] && exit 0

echo ""
echo "❌ 普通提交携带版本字段变更（版本字段只由发版脚本改）："
echo "$hits" | sed 's/^/   /'
echo ""
echo "   规则：开发期版本字段冻结，产物可追溯靠构建身份（X.Y.Z-<sha> / CI 构建号）；"
echo "   发版走发版脚本（chore(release) 提交 --no-verify 过本门禁）。详见项目 versioning.md。"
echo ""
exit 1
