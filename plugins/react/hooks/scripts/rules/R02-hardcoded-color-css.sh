#!/usr/bin/env bash
# R02-hardcoded-color-css.sh —— css 硬编码色值(.css,**W 提醒档**,非红线)。
# 剥 /* */ 注释与 var(...) 兜底(项目语义 token var(--xxx) 是绑定层,合法),
# 再查 hex / rgb( / rgba(。token 定义行(--foo: #1677ff,绑定层本身)与 styles/ 目录豁免。
# 为什么 W 不是 B:色值合法场景多(项目未建 token 层/一次性品牌色),B 档强拦会逼出乱造 token——
# 走 additionalContext 提醒注入,Claude 知悉不强制修(同 R08 口径)。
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
    # token 定义行豁免(--foo: #1677ff 是绑定层本身,合法;同 R08 口径)
    if (line ~ /^[ \t]*--/) next
    # var(...) 兜底剥掉(含嵌套,匹配到第一个 ) 即可盖住内层 hex)
    gsub(/var\([^)]*\)/, "", line)
    if (line ~ /rgba?\(|#[0-9a-fA-F][0-9a-fA-F][0-9a-fA-F]([0-9a-fA-F]{3})?([^0-9a-fA-F]|$)/) {
      printf "%d\tR02\tcss 禁硬编码色值,走项目语义 token var(--xxx)\tW\n", NR
    }
  }
' "$file" 2>/dev/null || true
exit 0
