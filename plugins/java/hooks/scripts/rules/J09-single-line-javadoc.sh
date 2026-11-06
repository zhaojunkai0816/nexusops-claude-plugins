#!/usr/bin/env bash
# J09 单行 javadoc：javadoc 一律多行（/** 与 */ 各占一行），无论类/方法/字段；空 /** */ 不算。
# 规则来源：java-comment-standard.md C7（编辑时投影；构建期权威门为 checkstyle-comments.xml 的 SingleLineJavadoc + RegexpSinglelineJava）。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J09 \
  '单行 javadoc 违规：javadoc 一律多行（/** 与 */ 各占一行），无论类/方法/字段' \
  '^[[:space:]]*/\*\*[[:space:]]*[^[:space:]].*\*/[[:space:]]*$'
exit 0
