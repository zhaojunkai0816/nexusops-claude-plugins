#!/usr/bin/env bash
# J11 类级 @Validated：会让该类所有方法的 @RequestParam/@PathVariable 走 ConstraintViolationException
# （范围误伤、语义错位）；参数校验在方法参数级标 @Valid。
# 豁免：@Validated 挂 @ConfigurationProperties 配置类是 Spring 标准用法（配置属性校验），非违规。
# 规则来源：java-pitfalls.md「禁类级 @Validated」。
set -uo pipefail
file="$1"
awk '
  { lines[NR] = $0 }
  END {
    for (i = 1; i <= NR; i++) {
      if (lines[i] ~ /^[[:space:]]*@Validated[[:space:]]*$/) {
        is_config = 0
        for (j = i - 3; j <= i + 2; j++)
          if (j >= 1 && j <= NR && lines[j] ~ /@ConfigurationProperties/) is_config = 1
        if (is_config) continue
        for (j = i + 1; j <= i + 2; j++)
          if (j <= NR && lines[j] ~ /[[:space:]]class[[:space:]]/) { print i; break }
      }
    }
  }' "$file" 2>/dev/null | while IFS= read -r ln; do
  printf '%s\tJ11\t类级 @Validated：会让所有方法的 @RequestParam/@PathVariable 走 ConstraintViolationException（范围误伤）；校验在方法参数级标 @Valid\n' "$ln"
done
exit 0
