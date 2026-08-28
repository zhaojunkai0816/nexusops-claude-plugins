#!/usr/bin/env bash
# D08-compose-healthcheck.sh —— compose service 缺 healthcheck(W 提醒档)。
# 容器级 healthcheck 是健康门控地基:depends_on service_healthy、部署脚本 wait_healthy
# (docker inspect .State.Health.Status)读的都是它。没配的服务 Up ≠ 能服务。
# 为什么 W 不是 B:纯数据卷服务/init 一次性服务不需要探活;各中间件探活命令不一
# (postgres pg_isready / redis redis-cli ping / rocketmq bash /dev/tcp——镜像无 nc/curl 且
# dash 不支持 /dev/tcp,必须 bash -c)。修复路径因服务而异,提醒不强拦。
# 实现:按 2 空格缩进键切 service 块(嵌套键都 ≥4 空格),块内有 image/build 而无 healthcheck 即报。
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
    if (svc != "" && hasimg && !hashc)
      printf "%d\tD08\tservice 「%s」缺 healthcheck——健康门控(depends_on service_healthy/脚本 wait_healthy)依赖容器级探活;纯数据卷/init 服务可忽略\tW\n", ln, svc
  }
  BEGIN { svc = "" }
  # 2 空格缩进键 = service / 顶层命名卷 / 顶层网络 条目;image|build 有才视作 service
  /^  [A-Za-z_][A-Za-z0-9_-]*:[[:space:]]*(#.*)?$/ {
    flush_svc()
    svc = $0; sub(/:.*/, "", svc); sub(/^ +/, "", svc)
    hasimg = 0; hashc = 0; ln = NR
    next
  }
  {
    if (svc != "") {
      if ($0 ~ /^[[:space:]]+(image|build):/) hasimg = 1
      if ($0 ~ /^[[:space:]]+healthcheck:/) hashc = 1
    }
  }
  END { flush_svc() }
' "$file" 2>/dev/null || true
exit 0
