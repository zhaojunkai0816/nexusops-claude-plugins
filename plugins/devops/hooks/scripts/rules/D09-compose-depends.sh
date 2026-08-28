#!/usr/bin/env bash
# D09-compose-depends.sh —— depends_on 缺 condition: service_healthy(W 提醒档)。
# depends_on 默认只保证「启动顺序」不保证「就绪」:上游进程起了但还没监听/没 healthy 时,
# 下游已开始连,启动竞态报连接拒绝。惯例上游配 healthcheck + 下游 depends_on condition: service_healthy。
# 为什么 W 不是 B:部分依赖确实只要顺序(纯文件初始化);跨 compose 项目的依赖本来就不能用
# depends_on(走 external network + 部署脚本健康门控);上游无 healthcheck 时先补 healthcheck 而非硬配。
# 实现:depends_on: 块内(缩进深于该行)扫到 service_healthy 即过,块结束(缩退/EOF)未扫到即报。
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
  function flush_dep() {
    if (indepon && !hcond)
      printf "%d\tD09\tdepends_on 只保证启动顺序不保证就绪,建议上游配 healthcheck + 此处 condition: service_healthy(纯顺序依赖可忽略)\tW\n", dln
    indepon = 0
  }
  {
    if (indepon) {
      if ($0 ~ /^[ \t]*($|#)/) next
      cur = match($0, /[^ \t]/)
      if (cur == 0 || (cur - 1) <= baseind) { flush_dep(); next }
      if ($0 ~ /service_healthy/) hcond = 1
    }
  }
  /^[ \t]*depends_on:/ {
    flush_dep()
    indepon = 1; hcond = 0; dln = NR
    baseind = match($0, /[^ \t]/) - 1
    next
  }
  END { flush_dep() }
' "$file" 2>/dev/null || true
exit 0
