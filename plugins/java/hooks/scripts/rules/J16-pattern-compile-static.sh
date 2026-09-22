#!/usr/bin/env bash
# J16 Pattern 未静态化提醒（W 档）：Pattern.compile 出现在非 static final 字段声明处
# （方法体内每次编译、实例字段每实例一份），应提 private static final 预编译一次。
# 规则来源：java:java-performance-coding skill P33（Pattern 预编译静态化）。
# W 档理由：存量代码面大且局部预编译复用也是合法形态，提醒不强拦，
# 命中走 hookSpecificOutput.additionalContext，不 exit 2。
# 豁免：static final 声明行；跨行字段初始化（Pattern.compile 续行向上 ≤3 行内有
# static final 声明、且未跨过完整语句边界 `;`/`{`/`}`）。
# 输出 4 列契约（第 4 列 W = 提醒档）。
set -uo pipefail
file="$1"
awk '
  { lines[NR] = $0 }
  END {
    for (i = 1; i <= NR; i++) {
      if (lines[i] !~ /Pattern\.compile\(/) continue
      # 同行就是 static final 声明（private/public/protected 可选前缀）
      if (lines[i] ~ /^[[:space:]]*((private|public|protected)[[:space:]]+)?static[[:space:]]+final/) continue
      # 跨行字段初始化：向上 ≤3 行找 static final 声明，遇完整语句边界（; { } 结尾）即停
      exempt = 0
      for (j = i - 1; j >= i - 3 && j >= 1; j--) {
        if (lines[j] ~ /static[[:space:]]+final/) { exempt = 1; break }
        if (lines[j] ~ /[;{}][[:space:]]*$/) break
      }
      if (exempt) continue
      printf "%d\tJ16\tPattern.compile 建议提为 private static final 预编译（见 java:java-performance-coding P33）\tW\n", i
    }
  }' "$file" 2>/dev/null
exit 0
