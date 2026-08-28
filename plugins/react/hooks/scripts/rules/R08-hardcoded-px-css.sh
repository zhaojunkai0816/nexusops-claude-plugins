#!/usr/bin/env bash
# R08-hardcoded-px-css.sh —— css 布局尺寸硬编码 px(.css,**W 提醒档**,非红线)。
# 白名单属性法:只查布局间距/尺寸/字号/圆角(padding/margin/inset/gap/width/height/inset
# 系列/top/right/bottom/left/font-size/border-radius),`^` 或 `;{}` 后锚定
# (@media (min-width:…) 条件、background url(data:svg 含 px) 不误报)。
# 剥 /* */ 注释(跨行延续行跳过,同 R02);豁免:token 定义行(`--x-h: 320px` 是绑定层本身)、
# 1px/0px(边框惯例/零值)、styles/ 目录(同 R02/R07);box-shadow 偏移不在白名单(shadow token 体系各项目不一)。
# 为什么 W 不是 B:px 合法场景多(1px 边框/阴影偏移/媒体查询)、token 体系未必有对应值,
# 强拦会逼出乱造 token——走 additionalContext 提醒注入,Claude 知悉不强制修。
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
    # token 定义行豁免(--foo: 320px 是绑定层本身,合法)
    if (line ~ /^[ \t]*--/) next
    # 白名单属性:布局间距/尺寸/字号/圆角;^ 或 ;{} 后锚定(可跨空白,.foo { padding: 12px } 单行规则也命中)
    if (match(line, /(^|[;{}])[ \t]*((min|max)-(width|height)|(padding|margin|inset|gap)(-[a-z-]+)?|top|right|bottom|left|font-size|border-radius)[ \t]*:/)) {
      s = substr(line, RSTART + RLENGTH)
      while (match(s, /[0-9]+(\.[0-9]+)?px/)) {
        num = substr(s, RSTART, RLENGTH)
        sub(/px$/, "", num)
        # 1px 边框惯例、0px 零值豁免,其余命中即报(每行一条)
        if (num + 0 != 1 && num + 0 != 0) {
          printf "%d\tR08\tcss 布局尺寸硬编码 px,优先走 spacing/尺寸 token(1px 边框豁免;提醒档不强制)\tW\n", NR
          break
        }
        s = substr(s, RSTART + RLENGTH)
      }
    }
  }
' "$file" 2>/dev/null || true
exit 0
