#!/usr/bin/env bash
# J06 日志禁字符串拼接：用 {} 占位符；异常对象作最后一个参数，禁拼 + e / + e.getMessage()（丢堆栈且禁用级别仍白拼接）。
# 规则来源：java-logging「占位符，禁字符串拼接」+「异常对象必须作为最后一个参数」。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J06 \
  '日志禁字符串拼接：用 {} 占位符；异常对象作最后一个参数（log.error("msg: {}", x, e)），禁拼 + e / + e.getMessage()（丢堆栈且禁用级别仍白拼接）' \
  'log\.(info|warn|error|debug|trace)\(.*"[^"]*"[[:space:]]*\+'
exit 0
