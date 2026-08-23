#!/usr/bin/env bash
# J02 JUnit4 import（spring-boot-starter-test 默认 JUnit 5 Jupiter，junit4 @Test 不被 surefire 执行）。
# 规则来源：java-pitfalls.md「junit4 死配置，实际用 JUnit 5」。
source "$(dirname "$0")/_lib.sh"
emit_hits "$1" J02 \
  'JUnit4 import：spring-boot-starter-test 默认 JUnit 5，须 org.junit.jupiter.*（junit4 @Test 不被 surefire 执行）' \
  'import[[:space:]]+(static[[:space:]]+)?org\.junit\.(Test|Before|After|BeforeClass|AfterClass|Ignore|Assert|runner|assert|matchers)\.'
exit 0
