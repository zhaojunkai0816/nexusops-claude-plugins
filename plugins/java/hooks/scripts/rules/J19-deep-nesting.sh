#!/usr/bin/env bash
# J19 控制流嵌套深度提醒（W 档）：if/for/while/switch/try 关键字行缩进 ≥20 列（4 空格缩进 = ≥5 层）
# ——深层嵌套是生成代码首要结构病灶，命中建议卫语句前置/提取降维/表驱动/状态机显式化。
# 规则来源：java:java-coding-style skill control-flow.md（三轴复杂度预算·嵌套深度轴，P0 ≥5 层）。
# W 档理由：缩进列数属启发式（非 4 空格缩进的项目漏判；lambda/链式调用缩进不计控制层），
# 且解析器/协议类本质状态机允许超深（豁免路径 = 状态机显式化 + 注释，见 control-flow.md 手法五），不强拦。
# 判定：只统计「前导空白后紧跟控制关键字」的行——注释行/字符串行/链式调用行不以关键字开头，天然豁免；
# 前导 tab 按 4 列折算。awk 不用用户函数（macOS bwk awk 用户函数进拼接表达式段崩溃坑）。
# 输出 4 列契约（第 4 列 W = 提醒档）。
set -uo pipefail
file="$1"
awk '
  {
    line = $0
    lead = ""
    while (length(line) > 0) {
      c = substr(line, 1, 1)
      if (c == " ") { lead = lead " "; line = substr(line, 2) }
      else if (c == "\t") { lead = lead "    "; line = substr(line, 2) }
      else break
    }
    if (length(lead) < 20) next
    if (line !~ /^(if|for|while|switch|try)([[:space:]]|\()/) next
    printf "%d\tJ19\t控制流嵌套 ≥5 层，建议卫语句/提取降维/表驱动/状态机显式化（查 java:java-coding-style control-flow.md）\tW\n", NR
  }' "$file" 2>/dev/null
exit 0
