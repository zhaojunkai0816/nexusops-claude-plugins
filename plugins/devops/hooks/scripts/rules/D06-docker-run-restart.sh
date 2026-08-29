#!/usr/bin/env bash
# D06-docker-run-restart.sh —— docker run 缺 --restart(W 提醒档)。
# 宿主重启/Docker daemon 重启/容器进程崩溃后不自动拉起,docker 部署的常驻服务就静默死了;
# 惯例 --restart unless-stopped(手动 stop 的不拉起,崩溃/重启的拉起)。
# 为什么 W 不是 B:一次性任务容器(--rm 跑完即弃)不需要 restart;参数经数组/变量整包转发时
# --restart 定义在别处,静态查不到——豁免两类写法:行内引号花括号展开 "${...}"(数组转发惯例,
# 位置不限)与 ${VAR} 紧跟 docker run(整包);未加引号的 ${VAR} 在参数中段(如 -v ${DIR}:/data)照查。
# 续行(\ 结尾)先合并成逻辑行再判,防多行 docker run 把 --restart 写在续行上被误报。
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
    if ($0 ~ /^[ \t]*#/) next   # 注释行跳过(防「# docker run 参数说明」类注释误报)
    buf = (buf == "") ? $0 : buf " " $0
    if ($0 ~ /\\[ \t]*$/) { sub(/\\[ \t]*$/, "", buf); next }
    if (buf ~ /(^|[^a-zA-Z-])docker[ \t]+run[ \t]/ && buf !~ /--restart/ && buf !~ /--rm/ \
        && buf !~ /"\$\{|run[ \t]*[^"]\$\{/) {
      printf "%d\tD06\tdocker run 缺 --restart(宿主/daemon 重启或容器崩溃后不会自动拉起);常驻服务加 --restart unless-stopped,一次性容器(--rm/数组转发参数)可忽略\tW\n", NR
    }
    buf = ""
  }
' "$file" 2>/dev/null || true
exit 0
