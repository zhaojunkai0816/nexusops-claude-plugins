#!/usr/bin/env bash
# J20 else-if 分支链提醒（W 档）：同一 if 链累计到 ≥5 分支（if + 4 个 `} else if`）
# ——分支链应表驱动化（Set/Map 查表）或提取，链越长漏改分支的风险面越大。
# 规则来源：java:java-coding-style skill control-flow.md（三轴复杂度预算·分支密度轴 + 手法三表驱动）。
# W 档理由：`} else if` 归属哪条链属启发式（链体语句与嵌套 if 会干扰归属），宁漏勿扰不强拦。
# 判定：行首新鲜 `if (` 视为新链起点重置计数；`} else if (` 行计数 +1；
# 裸行首 `else if (`（上一行是独立 `}` 的 Allman 收尾变体）同样计数；计到 5 报该行。
# 嵌套在链体内、语句行首的新鲜 if 会误重置计数 → 漏报方向，可接受。awk 不用用户函数。
# 输出 4 列契约（第 4 列 W = 提醒档）。
set -uo pipefail
file="$1"
awk '
  {
    line = $0
    sub(/\/\/.*/, "", line)
    gsub(/^[ \t]+/, "", line)
    if (line ~ /^if[[:space:]]*\(/) { chain = 1; bare = 0; next }
    if (line ~ /^\}[[:space:]]*else[[:space:]]*if[[:space:]]*\(/) {
      chain++
      if (chain >= 5) {
        printf "%d\tJ20\telse-if 链 ≥5 分支，建议表驱动/Set 查表替代（查 java:java-coding-style control-flow.md 手法三）\tW\n", NR
      }
      bare = 0
      next
    }
    if (bare == 1 && line ~ /^else[[:space:]]*if[[:space:]]*\(/) {
      chain++
      if (chain >= 5) {
        printf "%d\tJ20\telse-if 链 ≥5 分支，建议表驱动/Set 查表替代（查 java:java-coding-style control-flow.md 手法三）\tW\n", NR
      }
      bare = 0
      next
    }
    bare = (line ~ /^\}$/) ? 1 : 0
  }' "$file" 2>/dev/null
exit 0
