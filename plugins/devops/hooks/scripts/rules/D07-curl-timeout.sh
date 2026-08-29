#!/usr/bin/env bash
# D07-curl-timeout.sh —— curl 缺超时兜底(W 提醒档)。
# 部署脚本里的 curl(推镜像/回调/健康探测)对端无响应时会无限挂死,整个部署流程卡死
# (CI 里烧满 job 超时)。惯例带 --max-time(整体超时)或 --connect-timeout(连接超时)。
# 为什么 W 不是 B:有界轮询循环内(while + sleep + 计数上限)的探活 curl 已被外层兜底,
# 加不加 --max-time 影响小;且 -m 短参数等价写法多样,修复路径不唯一——提醒不强拦。
# 续行(\ 结尾)先合并成逻辑行再判,防多行 curl 命令误报。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.sh) ;;
  *) exit 0 ;;
esac

awk '
  {
    if ($0 ~ /^[ \t]*#/) next   # 注释行跳过(防「# curl 探活说明」类注释误报)
    buf = (buf == "") ? $0 : buf " " $0
    if ($0 ~ /\\[ \t]*$/) { sub(/\\[ \t]*$/, "", buf); next }
    if (buf ~ /(^|[^a-zA-Z0-9_.-])curl[ \t]/ && buf !~ /--max-time|--connect-timeout|-m[0-9[:space:]=]/) {
      printf "%d\tD07\tcurl 缺超时兜底(--max-time/--connect-timeout),对端无响应会挂死整个脚本;有界轮询循环内的探活 curl 可酌情\tW\n", NR
    }
    buf = ""
  }
' "$file" 2>/dev/null || true
exit 0
