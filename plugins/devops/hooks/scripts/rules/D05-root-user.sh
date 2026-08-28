#!/usr/bin/env bash
# D05-root-user.sh —— 应用镜像无 USER 指令(W 提醒档,root 运行)。
# 惯例:固定 UID/GID 1001 建 app 用户 + 末尾 USER app——最小权限,且挂载卷的属主预期可对齐
# (UID 漂移会导致卷上文件归属忽根忽 user)。
# 为什么 W 不是 B:个别镜像必须 root(如 apache/rocketmq 以非 root 用户跑但命名卷属主是 root,
# 写 store 全失败 crash-loop,compose 侧显式 user: root 是正解);基础镜像自带非 root 用户
# (如官方 nginx)时 Dockerfile 不写 USER 也合法。误报面大,提醒不强拦。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$(basename "$file")" in
  Dockerfile*) ;;
  *) exit 0 ;;
esac

if ! grep -Eq '^[[:space:]]*USER[[:space:]]+' "$file" 2>/dev/null; then
  printf '1\tD05\t无 USER 指令——应用镜像建议固定 UID/GID 1001 非 root 运行(rocketmq 等必须 root 属主卷的镜像属合法例外)\tW\n'
fi
exit 0
