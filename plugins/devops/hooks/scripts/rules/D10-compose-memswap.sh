#!/usr/bin/env bash
# D10-compose-memswap.sh —— service 有 mem_limit 无 memswap_limit(W 提醒档)。
# mem_limit 单配时容器内存吃紧仍可吃宿主(或 Docker Desktop VM)swap,表现为莫名的
# Exit 255 / 性能骤降,极难排查。惯例 memswap_limit 与 mem_limit 相等 = 禁 swap,
# 超限直接 OOM killed(现象明确好排查)。配套:redis --maxmemory 须小于 mem_limit,
# JVM -Xmx 须明显小于容器 limit(堆 + Metaspace + 线程栈 + 直接内存留余量)。
# 为什么 W 不是 B:个别环境有意放开 swap;且只是缺一路限制,补齐方式不止一种。
# 实现:与 D08 同款按 2 空格缩进切 service 块,逐 service 配对 mem_limit/memswap_limit
# (文件级 grep 会让任一服务配了 memswap 就全局静默,混合文件漏报)。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
base="$(basename "$file")"
case "$base" in
  *compose*.yml|*compose*.yaml) ;;
  *) exit 0 ;;
esac

awk '
  function flush_svc() {
    if (svc != "" && hasml && !hasms)
      printf "%d\tD10\tservice 「%s」有 mem_limit 无 memswap_limit——仍可吃 swap(莫名 Exit 255);建议 memswap_limit 与 mem_limit 相等(禁 swap)\tW\n", mlln, svc
  }
  BEGIN { svc = "" }
  /^  [A-Za-z_][A-Za-z0-9_-]*:[[:space:]]*(#.*)?$/ {
    flush_svc()
    svc = $0; sub(/:.*/, "", svc); sub(/^ +/, "", svc)
    hasml = 0; hasms = 0; mlln = NR
    next
  }
  {
    if (svc != "") {
      if ($0 ~ /^[[:space:]]+mem_limit:/) { hasml = 1; mlln = NR }
      if ($0 ~ /^[[:space:]]+memswap_limit:/) hasms = 1
    }
  }
  END { flush_svc() }
' "$file" 2>/dev/null || true
exit 0
