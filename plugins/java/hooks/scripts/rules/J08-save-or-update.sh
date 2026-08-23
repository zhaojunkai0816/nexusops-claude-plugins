#!/usr/bin/env bash
# J08 禁 saveOrUpdate：create(save/insert) 与 update(updateById) 全层拆开（混用致权限边界模糊、审计不清）。
# 规则来源：java-pitfalls.md「禁用 saveOrUpdate」。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J08 \
  '禁 saveOrUpdate：create(save/insert) 与 update(updateById) 拆开（混用致权限边界模糊、审计不清）' \
  '\.saveOrUpdate\('
exit 0
