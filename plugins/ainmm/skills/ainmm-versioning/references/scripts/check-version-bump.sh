#!/usr/bin/env bash
# 存量模式版本门禁（无发版流水线）：产品代码改动必须同时 bump 版本 + 更新 CHANGELOG。
# 见 versioning.md「存量模式（无发版脚本）：AI 逐改动决定」。
# 有发版脚本/CI 流水线的项目不装本脚本，装 check-version-freeze.sh。
#
# 判定：
#   1. staged 里有产品代码（源码扩展名，排除测试与文档）
#   2. 且版本字段没有变更（package.json/manifest.json "version"、pom <revision>/<version>）
#      新建 / 删除 / 移动清单文件不算版本字段变更（初始脚手架建 package.json、退模块删清单正常不算 bump）
#   3. 且 CHANGELOG.md 没有变更
#   → 拦截（exit 1）
#
# 接入方式（同 check-version-freeze.sh）：
#   前端（husky）：.husky/pre-commit 加 `bash scripts/check-version-bump.sh`
#   无 npm 仓库：.git/hooks/pre-commit 追加一行 `bash scripts/check-version-bump.sh`
set -euo pipefail

staged=$(git diff --cached --name-only --diff-filter=ACMR)
[ -z "$staged" ] && exit 0

# 产品代码：源码扩展名，排除测试文件与文档
code=$(echo "$staged" \
  | grep -Ev '^(docs/|.*\.md$|.*\.rst$|.*\.txt$)' \
  | grep -Ei '\.(java|kt|kts|groovy|scala|py|go|rs|rb|php|cs|ts|tsx|js|jsx|mjs|cjs|vue|svelte|swift|m|c|cc|cpp|h|hpp)$' \
  | grep -Eiv '(^|/)(test|tests|__tests__|spec)(/|$)|\.(test|spec)\.' || true)
[ -z "$code" ] && exit 0

# 版本字段变更：只认已有版本文件的内容差异（修改 M / 重命名 R）——
# 新建 / 删除清单文件不算 bump（新文件内容全是 + 行、删除文件全是 - 行，
# 不区分会把「建清单」误当成已 bump 而放行）。重命名须新旧路径一起传给 git diff，否则退化成整文件新增。
is_ver_file() { printf '%s\n' "$1" | grep -qE '(^|/)(package\.json|manifest\.json|pom\.xml)$'; }

ver_paths=()
while IFS=$'\t' read -r status p1 p2; do
  case "$status" in
    M) is_ver_file "$p1" && ver_paths+=("$p1") ;;
    R*) { is_ver_file "$p1" || is_ver_file "$p2"; } && ver_paths+=("$p1" "$p2") ;;
  esac
done < <(git diff --cached -M --name-status --diff-filter=AMR)

version_hit=""
if [ ${#ver_paths[@]} -gt 0 ]; then
  version_hit=$(git diff --cached -M -- "${ver_paths[@]}" \
    | grep -E '^[+-][[:space:]]*"version"[[:space:]]*:|^[+-].*<(revision|version)>' || true)
fi

# CHANGELOG 变更
changelog_hit=$(echo "$staged" | grep -Ei '(^|/)CHANGELOG\.md$' || true)

if [ -n "$version_hit" ] || [ -n "$changelog_hit" ]; then
  exit 0
fi

echo ""
echo "❌ 产品代码有改动，但版本字段与 CHANGELOG 都没变（存量模式要求改动即 bump + 写 CHANGELOG）："
echo "$code" | sed 's/^/   代码: /'
echo ""
echo "   正确做法：跑 compute-release.py 确认 bump 位 → 改版本字段 → 按 changelog.md 写 CHANGELOG，"
echo "   三处变更放进同一个提交。详见项目 versioning.md「存量模式」。"
echo ""
exit 1
