#!/usr/bin/env bash
# J04 禁 e.printStackTrace()：走 stderr 不经日志框架（无 traceId/级别/不落文件/无法聚合）。
# 规则来源：java-logging「禁 printStackTrace」。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J04 \
  '禁 e.printStackTrace()：用 log.error("xxx 失败", e)（printStackTrace 走 stderr 无 traceId 无法聚合）' \
  '\.printStackTrace\(\)'
exit 0
