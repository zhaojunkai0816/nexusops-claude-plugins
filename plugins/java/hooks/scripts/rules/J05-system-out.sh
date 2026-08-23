#!/usr/bin/env bash
# J05 禁 System.out/err：调试输出走 log（SLF4J 门面）。
# 规则来源：java-logging「禁 System.out」。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J05 \
  '禁 System.out/err：走 log（SLF4J 门面），调试输出用 log.debug' \
  'System\.(out|err)\.print'
exit 0
