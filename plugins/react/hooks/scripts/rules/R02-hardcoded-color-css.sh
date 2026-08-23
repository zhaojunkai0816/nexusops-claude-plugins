#!/usr/bin/env bash
# R02-hardcoded-color-css.sh —— css 硬编码色值(.css)。
# 先剥 /* */ 注释与 var(...) 兜底(var(--ant-*, 兜底) 是 antd 原生默认兜底,合法),
# 再查 hex / rgb( / rgba(。styles/ 目录(token 绑定层/全局样式)豁免——antd 原生默认值兜底集中在此。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.css) ;;
  *) exit 0 ;;
esac
case "$file" in
  */styles/*) exit 0 ;;
esac

awk '
  BEGIN { inc = 0 }
  {
    line = $0
    # 跨行注释:上一行未闭合的延续行直接跳过
    if (inc) {
      if (line ~ /\*\//) { sub(/^.*\*\//, "", line); inc = 0 } else { next }
    }
    # 单行注释剥掉
    gsub(/\/\*[^*]*\*\//, "", line)
    if (line ~ /\/\*/) { sub(/\/\*.*$/, "", line); inc = 1 }
    # var(...) 兜底剥掉(含嵌套,匹配到第一个 ) 即可盖住内层 hex)
    gsub(/var\([^)]*\)/, "", line)
    if (line ~ /rgba?\(|#[0-9a-fA-F][0-9a-fA-F][0-9a-fA-F]([0-9a-fA-F]{3})?([^0-9a-fA-F]|$)/) {
      printf "%d\tR02\tcss 禁硬编码色值,走语义 token var(--ant-*)\n", NR
    }
  }
' "$file" 2>/dev/null || true
exit 0
