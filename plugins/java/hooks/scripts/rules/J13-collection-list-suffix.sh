#!/usr/bin/env bash
# J13 集合变量命名禁 xxxList/xxxSet 后缀：用复数名词（tenants/members）。
# 规则来源：java-code-style.md「集合复数」。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J13 \
  '集合变量命名禁 xxxList/xxxSet：用复数名词（tenants/members）' \
  '(List|Set|Collection)<[^>]+>[[:space:]]+[a-zA-Z_][a-zA-Z0-9_]*(List|Set)([^a-zA-Z0-9_]|$)'
exit 0
