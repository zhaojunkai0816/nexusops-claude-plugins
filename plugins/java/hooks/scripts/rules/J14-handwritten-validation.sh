#!/usr/bin/env bash
# J14 手写防御性校验：① @Pattern 手写手机号/身份证正则（易漏边界——身份证校验码/手机号第二位）；
# ② Arrays.asList(...).contains(...) 手写枚举校验（新增枚举值要改多处）。
# 用项目校验注解（如 @Phone/@IdCard/@EnumValue），邮箱用内置 @Email。
# 规则来源：java-pitfalls.md「禁手写防御性校验」。
set -uo pipefail
file="$1"
msg='手写防御性校验：用项目校验注解（@Phone/@IdCard/@EnumValue 等，邮箱用内置 @Email），手写正则/contains 易漏边界且难维护'
# ① @Pattern 行内含手机号/身份证特征片段
grep -nE '@Pattern' -- "$file" 2>/dev/null | grep -E '1\[3-9\]|d\{17\}|d\{9\}|\^\[1-9\]' \
  | while IFS= read -r hit; do
    printf '%s\tJ14\t%s\n' "${hit%%:*}" "$msg"
  done
# ② 手写枚举 contains 校验
grep -nE 'Arrays\.asList\([^)]*\)\.contains\(' -- "$file" 2>/dev/null \
  | while IFS= read -r hit; do
    printf '%s\tJ14\t%s\n' "${hit%%:*}" "$msg"
  done
exit 0
