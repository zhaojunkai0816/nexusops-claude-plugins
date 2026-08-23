#!/usr/bin/env bash
# J10 行尾注释：// 应另起一行写在被注释语句上方（多行用 /* */）。
# 逐行剥掉字符串字面量后再匹配，避免 URL（http://）与文案里的 // 误报。
# 规则来源：java-code-style.md「禁行尾注释」。
set -uo pipefail
file="$1"
n=0
while IFS= read -r line || [ -n "$line" ]; do
  n=$((n + 1))
  stripped=$(printf '%s' "$line" | sed -e 's/"[^"]*"//g' -e "s/'[^']*'//g")
  if printf '%s' "$stripped" | grep -qE '(;|[{}()])[[:space:]]*//'; then
    printf '%s\tJ10\t行尾注释：// 应另起一行写在被注释语句上方（多行用 /* */）\n' "$n"
  fi
done < "$file"
exit 0
