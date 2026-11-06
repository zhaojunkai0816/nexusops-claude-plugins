#!/usr/bin/env bash
# J10 行尾注释：// 应另起一行写在被注释语句上方（多行用 /* */）。
# 单遍 awk 实现：逐行剥字符串字面量后再匹配，避免 URL（http://）与文案里的 // 误报；
# 跟踪 Java 15+ 文本块（""" 对）状态，文本块内容行不查（块内容里的 // 示例文字不误报）。
# 性能：旧实现逐行 spawn sed+grep（2400 行 ≈ 4800 个进程，10.5s 逼近 hooks.json 15s timeout）；
# 单遍 awk 全文件一次扫完（<0.01s），千倍提速。
# 规则来源：java-comment-standard.md C8（编辑时投影；构建期权威门为 checkstyle-comments.xml 的 TrailingComment）。
set -uo pipefail
file="$1"
awk '
  BEGIN { intext = 0 }
  {
    # 文本块状态:行内 """ 出现奇数次则开启/闭合文本块
    cnt = gsub(/"""/, "&&")
    if (intext) {
      # 行起始在文本块内:整行是块内容不查;含奇数个 """ 则本行闭合块
      if (cnt % 2 == 1) intext = 0
      next
    }
    if (cnt % 2 == 1) {
      # 本行开启文本块:仅查开启点之前的部分
      idx = index($0, "\"\"\"")
      line = (idx > 1) ? substr($0, 1, idx - 1) : ""
      intext = 1
    } else {
      line = $0
    }
    # 剥普通字符串字面量(URL 里的 // 不误报)
    gsub(/"[^"]*"/, "", line)
    gsub(/\047[^\047]*\047/, "", line)
    if (line ~ /(;|[{}()])[[:space:]]*\/\//) {
      printf "%d\tJ10\t行尾注释：// 应另起一行写在被注释语句上方（多行用 /* */）\n", NR
    }
  }
' "$file" 2>/dev/null
exit 0
