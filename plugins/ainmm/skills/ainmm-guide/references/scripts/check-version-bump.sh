#!/usr/bin/env bash
# 校验产品代码改动时是否同步 staged CHANGELOG + 版本文件。
# 见 verification-gates.md Gate 0：feat/fix/refactor/perf 必须 bump 版本 + 写 CHANGELOG。
#
# 接入方式：
#   前端（husky）：.husky/pre-commit 加 `bash scripts/check-version-bump.sh`
#   后端（无 npm）：.githooks/pre-commit + `git config core.hooksPath .githooks`
#
# 项目侧把本文件复制到 scripts/check-version-bump.sh 即可。
set -euo pipefail

staged=$(git diff --cached --name-only)

# 是否有产品代码改动（server: src/main/*.java；react: src/*.ts/tsx 排除 test/spec/d.ts）
# 正则用 (^|/) 适配 Maven 多模块（路径如 nexusops-xxx-web/src/main/...）
product=$(echo "$staged" | grep -E '(^|/)src/main/.*\.(java|kt)$|(^|/)src/.*\.(ts|tsx)$' | grep -vE '\.(test|spec)\.(ts|tsx)$|\.d\.ts$' || true)

[ -z "$product" ] && exit 0

# 检查 CHANGELOG.md 是否 staged
echo "$staged" | grep -qx 'CHANGELOG.md' || {
  echo ""
  echo "❌ 产品代码已改动，但 CHANGELOG.md 未暂存"
  echo "   规则：feat/fix/refactor/perf 必须 bump 版本 + 写 CHANGELOG（同一次提交）"
  echo "   详见项目 versioning.md"
  echo ""
  exit 1
}

# 检查版本文件是否 staged（pom.xml 或 package.json）
echo "$staged" | grep -qE '(^|/)pom\.xml$|^package\.json$' || {
  echo ""
  echo "❌ 产品代码已改动，但版本文件（pom.xml/package.json）未暂存"
  echo "   规则：feat/fix/refactor/perf 必须 bump 版本（同一次提交）"
  echo "   详见项目 versioning.md"
  echo ""
  exit 1
}
