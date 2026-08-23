#!/usr/bin/env bash
# J01 javax EE 包在 Spring Boot 3 已迁 jakarta，import javax.*（EE 部分）编译直接报错。
# 只匹配迁到 jakarta 的 EE 包；JDK 自带的 javax.crypto/sql/net 等不误报。
# 规则来源：java-pitfalls.md「javax → jakarta」。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J01 \
  'javax EE 包在 Spring Boot 3 已迁 jakarta（javax.validation/servlet/... → jakarta.*，编译直接报错）' \
  'import[[:space:]]+javax\.(validation|servlet|persistence|annotation|transaction|ejb|jms|mail|websocket|ws\.rs|el)\.'
exit 0
