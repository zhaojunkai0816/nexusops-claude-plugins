#!/usr/bin/env bash
# J02 JUnit4 import（spring-boot-starter-test 默认 JUnit 5 Jupiter，junit4 @Test 不被 surefire 执行）。
# Spring Boot 2 存量项目跳过（junit4 在 Boot 2 常见且合法，vintage 在跑）——is_spring_boot2 探测。
# 规则来源：java-pitfalls.md「junit4 死配置，实际用 JUnit 5」。
source "$(dirname "$0")/_lib.sh"
is_spring_boot2 "$1" && exit 0
emit_hits "$1" J02 \
  'JUnit4 import：spring-boot-starter-test 默认 JUnit 5，须 org.junit.jupiter.*（junit4 @Test 不被 surefire 执行）' \
  'import[[:space:]]+(static[[:space:]]+)?org\.junit\.(Test|Before|After|BeforeClass|AfterClass|Ignore|Assert|runner|assert|matchers)\.'
exit 0
