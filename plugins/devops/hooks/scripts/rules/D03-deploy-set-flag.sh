#!/usr/bin/env bash
# D03-deploy-set-flag.sh —— 部署脚本缺 set -e fail-fast(B 红线档)。
# 部署脚本中途出错若不立刻退出,后续步骤会在坏状态下继续跑(半部署/删错容器/拿旧镜像当新版本起),
# 比直接失败危险得多。硬开头 set -euo pipefail。
# 范围:文件名 deploy*/build*/reset*/rollback* 开头,或路径含 /deploy/ 的 .sh(部署入口性质);
# 豁免 *lib*.sh / *common*.sh / _ 前缀(被 source 的公共库,set 标志由入口脚本统一定,库自带会串改调用方 shell)。
# 判定宽松:任何带 e 标志的 set(set -e / set -eo pipefail / set -euo pipefail)或 set -o errexit 都算过。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.sh) ;;
  *) exit 0 ;;
esac
base="$(basename "$file")"
case "$base" in
  *lib*.sh|*common*.sh|_*) exit 0 ;;
esac
in_scope=0
case "$base" in
  deploy*|build*|reset*|rollback*) in_scope=1 ;;
  *)
    case "$file" in
      */deploy/*) in_scope=1 ;;
    esac
    ;;
esac
[ "$in_scope" -eq 1 ] || exit 0

if ! grep -Eq '^[[:space:]]*set[[:space:]]+(-[a-zA-Z]*e|-[a-zA-Z]*[[:space:]]+-o[[:space:]]+errexit|-o[[:space:]]+errexit)' "$file" 2>/dev/null; then
  printf '1\tD03\t部署脚本缺 set -e(失败必须 fail-fast,推荐 set -euo pipefail):中途出错不立即退出会带着坏状态继续部署\tB\n'
fi
exit 0
