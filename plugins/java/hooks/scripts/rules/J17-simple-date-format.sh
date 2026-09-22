#!/usr/bin/env bash
# J17 SimpleDateFormat 提醒（W 档）：new SimpleDateFormat 创建贵（格式器构建），
# 且提为共享字段复用还线程不安全（并发解析产出错值）——一律换 java.time：
# private static final DateTimeFormatter（线程安全可静态复用）。
# 规则来源：java:java-performance-coding skill P09（日期格式器静态常量复用）。
# W 档理由：局部每次 new 是「浪费但正确」，字段复用才是并发 bug，静态区分不了两种形态，
# 统一提醒换 DateTimeFormatter，不强拦。
# 输出 4 列契约（第 4 列 W = 提醒档）。
set -uo pipefail
file="$1"
awk '
  /new[[:space:]]+SimpleDateFormat[[:space:]]*\(/ {
    printf "%d\tJ17\tnew SimpleDateFormat 创建贵且提字段复用线程不安全，用 static final DateTimeFormatter（见 java:java-performance-coding P09）\tW\n", NR
  }' "$file" 2>/dev/null
exit 0
