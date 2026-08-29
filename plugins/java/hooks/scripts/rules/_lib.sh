#!/usr/bin/env bash
# 规则共享助手（被 rules/J*.sh source，文件名 _ 前缀不参与入口自动发现）。
# 规则脚本契约：入参 <file>，命中输出 `<行号>\t<code>\t<提示>\t<档位>`（档位缺省 B；无命中无输出），恒 exit 0。
set -uo pipefail

# __strip_comments <file> —— 产「注释置空」临时文件：// 与 /* */ 的注释内容替换为空格，
# 行数与列位保持不变（grep -n 行号仍对得上原文件）。
# 目的：javadoc / 行注释里的避坑示例文字（如「不要用 e.printStackTrace()」）本身就是正确写法
# 的展示，不剥注释会被 J04/J05/J06 等规则持续误报，Claude 会困惑地去「修注释」。
# 剥离方向性：字符串里的 "//"（URL）会被误剥——只造成漏报不造成误报，方向安全。
__strip_comments() {
  local src="$1" out
  out="$(mktemp "${TMPDIR:-/tmp}/javalint.XXXXXX" 2>/dev/null)" || return 1
  # 注意:macOS 自带 bwk awk 在「用户函数出现在字符串拼接表达式」时已知段崩溃(rc 139),
  # 故全程不用用户函数,分段存临时变量后直接 gsub 置空。
  awk '
    BEGIN { inc = 0 }
    {
      line = $0
      if (inc) {
        # 跨行块注释延续行:整体置空;含闭合 */ 则闭合后保留
        if (match(line, /\*\//)) {
          pre = substr(line, 1, RSTART + 1)
          gsub(/[^[:space:]]/, " ", pre)
          line = pre substr(line, RSTART + RLENGTH)
          inc = 0
        } else {
          gsub(/[^[:space:]]/, " ", line)
          print line
          next
        }
      }
      # 行内成对/未闭合的块注释
      while (match(line, /\/\*/)) {
        head = substr(line, 1, RSTART - 1)
        rest = substr(line, RSTART)
        if (match(rest, /\*\//)) {
          seg = substr(rest, 1, RLENGTH)
          gsub(/[^[:space:]]/, " ", seg)
          line = head seg substr(rest, RLENGTH + 1)
        } else {
          gsub(/[^[:space:]]/, " ", rest)
          line = head rest
          inc = 1
          break
        }
      }
      # 行注释 // 起整段置空(字符串里的 // 已可能被上行误剥,漏报方向,可接受)
      cidx = index(line, "//")
      if (cidx > 0) {
        head = substr(line, 1, cidx - 1)
        tail = substr(line, cidx)
        gsub(/[^[:space:]]/, " ", tail)
        line = head tail
      }
      print line
    }
  ' "$src" > "$out" 2>/dev/null || { rm -f "$out"; return 1; }
  printf '%s' "$out"
}

# emit_hits <file> <code> <msg> <grep -E pattern> [sev]
# 单行 grep -E 型规则通用实现：逐命中输出行号 + 规则码 + 提示 + 档位（第 4 列缺省 B）。
# 先剥注释再 grep（__strip_comments），剥离失败退回原文件（助手故障不吞规则）。
emit_hits() {
  local file="$1" code="$2" msg="$3" pattern="$4" sev="${5:-B}" target stripped
  stripped="$(__strip_comments "$file")" && [ -f "$stripped" ] && target="$stripped" || target="$file"
  grep -nE "$pattern" -- "$target" 2>/dev/null | while IFS= read -r hit; do
    printf '%s\t%s\t%s\t%s\n' "${hit%%:*}" "$code" "$msg" "$sev"
  done
  [ "$target" = "$stripped" ] && rm -f "$stripped"
  return 0
}

# is_spring_boot2 <file> —— 探测 <file> 所属项目的 Spring Boot 大版本是否 2.x。
# 背景：J01（javax→jakarta）/ J02（junit4）在 Boot 3 是真红线（编译报错 / 测试不被执行），
# 但 Boot 2 存量项目里 javax.* 与 junit4 全是合法代码——skill 层明确「接手 Boot 2 老项目按老栈延续」，
# hook 层须与之一致，否则每个 import 亮红灯还诱导 Claude 改坏正确代码。
# 实现：从文件目录向上找构建文件（pom.xml / build.gradle*，最多 8 级），逐个读 Boot 版本签名：
#   - Maven：<spring-boot.version>x.y.z</...> 属性，或 spring-boot-starter-parent <parent> 块的 <version>
#   - Gradle：id "org.springframework.boot" version "x.y.z"
# 判定：任一构建文件声明 2.x → 返回 0（Boot 2，跳过规则）；声明 3.x 或找不到版本/构建文件 → 返回 1
# （保守拦——Boot 3 与无构建文件场景下 javax/junit4 都该拦，宁误报不漏报）。
is_spring_boot2() {
  local file="$1" dir cur
  dir="$(dirname "$file" 2>/dev/null)" || return 1
  local i
  for i in 1 2 3 4 5 6 7 8; do
    for cur in "$dir/pom.xml" "$dir/build.gradle" "$dir/build.gradle.kts"; do
      [ -f "$cur" ] || continue
      local ver=""
      case "$cur" in
        */pom.xml)
          # 属性式：<spring-boot.version>2.7.18</spring-boot.version>（含 .dependencies 变体）
          ver="$(grep -oE '<spring-boot(\.version|\.dependencies\.version)?>[0-9][^<]*' -- "$cur" 2>/dev/null | head -1 | sed 's/.*>//')"
          # parent 式：spring-boot-starter-parent 块内的 <version>
          if [ -z "$ver" ]; then
            ver="$(grep -A3 'spring-boot-starter-parent' -- "$cur" 2>/dev/null | grep -oE '<version>[0-9][^<]*' | head -1 | sed 's/<version>//')"
          fi
          ;;
        *)
          # Gradle 插件式：id 'org.springframework.boot' version '2.7.18'（引号可有可无、单双皆可）
          ver="$(grep -oE 'org\.springframework\.boot['"'"'\"[:space:]]*version['"'"'\"[:space:]]*[0-9][0-9.]*' -- "$cur" 2>/dev/null | head -1 | grep -oE '[0-9][0-9.]*')"
          ;;
      esac
      case "$ver" in
        2.*) return 0 ;;
        3.*) return 1 ;;
      esac
    done
    dir="$(dirname "$dir")"
    [ "$dir" = "/" ] && break
  done
  return 1
}
