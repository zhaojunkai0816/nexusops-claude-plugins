#!/usr/bin/env bash
# J15 Controller 接口文档注解提醒（W 档）：@RestController 类缺 @Tag（文档无分组名）、
# 接口方法缺 @Operation(summary)（文档只剩方法签名，调用方读不懂）。
# 规则来源：java:java-api-doc skill 注解纪律。
# W 档理由：存量 Controller 未标注解面大（历史债），且修复路径明确但非红线——提醒不强拦，
# 命中走 hookSpecificOutput.additionalContext（知悉可酌情补），不 exit 2。
# 豁免：@Hidden 标注的类/方法不要求（不上文档）；类级 @RequestMapping 不查（类级映射非接口声明，避免误报）。
# 输出 4 列契约（第 4 列 W = 提醒档）。
set -uo pipefail
file="$1"
awk '
  { lines[NR] = $0 }
  END {
    is_ctrl = 0; ctrl_line = 0; has_tag = 0
    for (i = 1; i <= NR; i++) {
      if (lines[i] ~ /^[[:space:]]*@RestController/) { is_ctrl = 1; if (ctrl_line == 0) ctrl_line = i }
      if (lines[i] ~ /^[[:space:]]*@Tag([[:space:]]*$|\()/) has_tag = 1
    }
    if (!is_ctrl) exit
    # 类级 @Hidden（@RestController 邻近 ≤3 行）整类豁免
    class_hidden = 0
    for (i = ctrl_line - 3; i <= ctrl_line + 3; i++)
      if (i >= 1 && i <= NR && lines[i] ~ /^[[:space:]]*@Hidden/) class_hidden = 1
    if (class_hidden) exit
    if (!has_tag)
      printf "%d\tJ15\tController 建议补 @Tag(name)（文档分组名，见 java:java-api-doc）\tW\n", ctrl_line
    # 方法级：对方法级映射注解行双向扫注解块查 @Operation / @Hidden
    # ——@Operation 可在映射注解上方（常规序）也可在下方（工程里两种序都有），双向都查；
    # 向上 ≤6 行 / 向下 ≤4 行，遇方法签名（public/private/protected）即停不跨方法；
    # 窗口有限属故意（宁漏勿扰）：javadoc 过长把注解推出窗口则不报
    for (i = 1; i <= NR; i++) {
      if (lines[i] !~ /^[[:space:]]*@(Get|Post|Put|Delete|Patch)Mapping/) continue
      has_op = 0; hidden = 0
      for (j = i - 1; j >= i - 6 && j >= 1; j--) {
        if (lines[j] ~ /(^|[[:space:]])(public|private|protected)[[:space:]]/) break
        if (lines[j] ~ /^[[:space:]]*@Operation/) has_op = 1
        if (lines[j] ~ /^[[:space:]]*@Hidden/) hidden = 1
      }
      for (j = i + 1; j <= i + 4 && j <= NR; j++) {
        if (lines[j] ~ /(^|[[:space:]])(public|private|protected)[[:space:]]/) break
        if (lines[j] ~ /^[[:space:]]*@Operation/) has_op = 1
        if (lines[j] ~ /^[[:space:]]*@Hidden/) hidden = 1
      }
      if (has_op || hidden) continue
      printf "%d\tJ15\t接口方法建议补 @Operation(summary)（文档可读，见 java:java-api-doc）\tW\n", i
    }
  }' "$file" 2>/dev/null
exit 0
