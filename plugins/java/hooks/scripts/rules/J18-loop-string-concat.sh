#!/usr/bin/env bash
# J18 循环内字符串拼接提醒（W 档）：for/while 循环体内 `s += "…"` / `s = s + "…"`
# 形态的字符串拼接——每轮 new 新串全量拷贝，O(n²)；应循环外建 StringBuilder append。
# 规则来源：java:java-performance-coding skill P03（循环内拼接用 StringBuilder）。
# W 档理由：brace 平衡定位循环体属启发式（lambda/匿名类嵌套不追踪），宁漏勿扰提醒不强拦。
# 判定：命中行向上累计 brace 平衡找包含块起点，块起点上方 ≤4 行有 for/while 头才算循环体内。
# 豁免：注释行；单行 for（声明+拼接同行，brace 自闭合定位不到）属宁漏。
# 输出 4 列契约（第 4 列 W = 提醒档）。
set -uo pipefail
file="$1"
awk '
  {
    raw[NR] = $0
    # 剥字符串/字符字面量与注释，brace 计数不受其干扰
    l = $0
    gsub(/"[^"]*"/, "", l)
    gsub(/\x27[^\x27]*\x27/, "", l)
    sub(/\/\/.*/, "", l)
    opens[NR] = gsub(/\{/, "{", l)
    closes[NR] = gsub(/\}/, "}", l)
  }
  END {
    for (i = 1; i <= NR; i++) {
      # 只认右侧是字符串字面量的拼接（+= 数值不误报；+= 变量宁漏）
      if (raw[i] !~ /\+=[[:space:]]*"/ && raw[i] !~ /=[[:space:]]*[A-Za-z_][A-Za-z0-9_.]*[[:space:]]*\+[[:space:]]*"/) continue
      if (raw[i] ~ /^[[:space:]]*(\/\/|\*)/) continue
      # 找包含当前行的最内层块起点：向上累计 brace 平衡首次为正的行
      bal = 0; start = 0; j = i
      while (j >= 1) {
        bal += opens[j] - closes[j]
        if (bal > 0) { start = j; break }
        j--
      }
      if (!start) continue
      # 块起点自身或上方 ≤4 行有 for/while 头 → 循环体内
      for (k = start; k >= start - 4 && k >= 1; k--) {
        if (raw[k] ~ /^[[:space:]]*(for|while)[[:space:]]*\(/) {
          printf "%d\tJ18\t循环内字符串拼接建议用 StringBuilder（见 java:java-performance-coding P03）\tW\n", i
          break
        }
      }
    }
  }' "$file" 2>/dev/null
exit 0
