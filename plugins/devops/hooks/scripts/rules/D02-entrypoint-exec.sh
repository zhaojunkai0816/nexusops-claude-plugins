#!/usr/bin/env bash
# D02-entrypoint-exec.sh —— ENTRYPOINT 收不到 SIGTERM(B 红线档)。
# 两种写法都算:
#   ①shell 形式 ENTRYPOINT java -jar app.jar(隐式 /bin/sh -c 包一层,java 不是 PID 1)
#   ②JSON 数组 ENTRYPOINT ["sh","-c","java …"] 但命令缺 exec(sh 仍是 PID 1)
# docker stop 发的 SIGTERM 只有 PID 1 收得到;收不到 → 等 10s 超时后 SIGKILL 硬杀,
# 优雅停机(Spring 优雅下线/连接排空)全失效。
# 正确:ENTRYPOINT ["sh","-c","exec java … $JAVA_OPTS -jar app.jar"](exec 让 java 取代 sh 成 PID 1);
# 不需要变量展开时直接 ENTRYPOINT ["java","-jar","app.jar"]。
# 已知盲区:ENTRYPOINT JSON 跨多行时按行扫不到(宁漏勿扰,人工 review 补)。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$(basename "$file")" in
  Dockerfile*) ;;
  *) exit 0 ;;
esac

awk '
  /^[[:space:]]*ENTRYPOINT/ {
    if ($0 !~ /\[/)
      printf "%d\tD02\tENTRYPOINT 用 shell 形式,收不到 docker stop 的 SIGTERM;改 JSON 数组形式(需变量展开时 sh -c 内命令前加 exec)\tB\n", NR
    else if ($0 ~ /sh/ && $0 ~ /-c/ && $0 !~ /exec/)
      printf "%d\tD02\tENTRYPOINT sh -c 缺 exec,sh 仍是 PID 1 收不到 SIGTERM;命令前加 exec(让 java/nginx 取代 sh)\tB\n", NR
  }
' "$file" 2>/dev/null || true
exit 0
