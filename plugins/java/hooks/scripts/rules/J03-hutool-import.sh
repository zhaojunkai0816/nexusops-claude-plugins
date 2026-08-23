#!/usr/bin/env bash
# J03 禁 hutool：字符串判空走 commons-lang3、集合判空走 Spring CollectionUtils（hutool 拉入 JWT/加密/HTTP 等无关能力）。
# 规则来源：java-pitfalls.md「禁用 hutool」。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J03 \
  '禁用 hutool：字符串判空用 commons-lang3 StringUtils、集合判空用 Spring CollectionUtils（hutool 拉入 JWT/加密/HTTP 等无关能力）' \
  'import[[:space:]]+(static[[:space:]]+)?cn\.hutool\.'
exit 0
