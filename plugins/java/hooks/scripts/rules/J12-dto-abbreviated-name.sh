#!/usr/bin/env bash
# J12 DTO 命名禁缩写：XxxReq/XxxResp → XxxRequest/XxxResponse（web 层响应用 XxxVo 亦可）。
# 规则来源：java-code-style.md「DTO 全拼不缩写」。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J12 \
  'DTO 命名禁缩写：XxxReq/XxxResp → XxxRequest/XxxResponse（web 层响应用 XxxVo 亦可）' \
  '(class|record|interface|enum)[[:space:]]+[A-Za-z0-9_]+(Req|Resp)[^a-zA-Z0-9_]'
exit 0
