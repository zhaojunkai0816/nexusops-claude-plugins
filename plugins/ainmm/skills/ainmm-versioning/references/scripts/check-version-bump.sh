#!/usr/bin/env bash
# 存量模式版本门禁（无发版流水线）：产品代码改动必须同时 bump 版本 + 更新 CHANGELOG。
# 见 versioning.md「存量模式（无发版脚本）：AI 逐改动决定」。
# 有发版脚本/CI 流水线的项目不装本脚本，装 check-version-freeze.sh。
#
# 判定：
#   1. staged 里有产品代码（源码扩展名，排除测试与文档）
#   2. 版本声明有变更（满足任一）：
#      - 已有清单文件（M/R）的 version 字段有差异；
#      - 新增清单文件（A）——初始脚手架建立版本声明，视为首次 bump（否则建 package.json 会被误拦）。
#   3. CHANGELOG.md 有变更
#   → 1 命中后，2 与 3 必须**同时**满足才放行；缺一即拦截（exit 1）。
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

is_ver_file() { printf '%s\n' "$1" | grep -qE '(^|/)(package\.json|manifest\.json|pom\.xml)$'; }

# 版本声明判定：
#   - A（新增清单）：视为首次版本声明，version_ok=1（初始脚手架不误拦）
#   - M/R（已有清单）：只认内容里 version 字段的差异；重命名须新旧路径一起 diff
version_ok=0
ver_paths=()
while IFS=$'\t' read -r status p1 p2; do
  case "$status" in
    A)
      if is_ver_file "$p1"; then version_ok=1; fi
      ;;
    M)
      if is_ver_file "$p1"; then ver_paths+=("$p1"); fi
      ;;
    R*)
      if is_ver_file "$p1" || is_ver_file "$p2"; then ver_paths+=("$p1" "$p2"); fi
      ;;
  esac
done < <(git diff --cached -M --name-status --diff-filter=AMR)

if [ ${#ver_paths[@]} -gt 0 ]; then
  version_hit=$(git diff --cached -M -- "${ver_paths[@]}" \
    | grep -E '^[+-][[:space:]]*"version"[[:space:]]*:|^[+-].*<(revision|version)>' || true)
  if [ -n "$version_hit" ]; then
    version_ok=1
  fi
fi

# CHANGELOG 变更
changelog_hit=$(echo "$staged" | grep -Ei '(^|/)CHANGELOG\.md$' || true)

# 严格模式：版本声明与 CHANGELOG 必须同时满足
if [ "$version_ok" -eq 1 ] && [ -n "$changelog_hit" ]; then
  exit 0
fi

echo ""
echo "❌ 产品代码有改动，但版本声明与 CHANGELOG 未同时更新（存量模式要求两者一起，缺一即拦）："
echo "$code" | sed 's/^/   代码: /'
if [ "$version_ok" -ne 1 ]; then
  echo "   缺: 版本字段变更（package.json/manifest.json 顶层 \"version\"，或 pom <revision>）"
fi
if [ -z "$changelog_hit" ]; then
  echo "   缺: CHANGELOG.md 更新"
fi
echo ""
echo "   正确做法：跑 compute-release.py 确认 bump 位 → 改版本字段 → 按 changelog.md 写 CHANGELOG，"
echo "   三处变更放进同一个提交。详见项目 versioning.md「存量模式」。"
echo ""
exit 1
