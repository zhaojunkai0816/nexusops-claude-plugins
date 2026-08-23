#!/usr/bin/env bash
# java-lint.sh —— java 插件静态红线检查总入口（跨项目通用，零项目依赖）。
#
# 架构：本入口只做「发现文件 → 过滤 → 逐规则跑 → 聚合输出」；
# 规则本体在 rules/ 下一规则一文件（J01-*.sh … J14-*.sh，文件名 = 规则码前缀，字典序即执行序），
# 新增规则 = 往 rules/ 丢一个遵循契约的脚本，本入口零改动。
# 规则契约：入参 <file>，命中输出 `<行号>\t<规则码>\t<提示>`（无命中无输出），恒 exit 0。
# 规则来源：skills/java-coding-style/references/java-pitfalls.md + java-code-style.md 的机械可查项；
# 语义类规则（分层依赖/枚举 code+label/Snowflake 序列化等）仍靠 skill + CRG，不在本脚本。
#
# 用法:
#   java-lint.sh <file.java>...     检查指定文件
#   java-lint.sh <dir>...           递归检查目录（自动跳过 target/.git/generated-sources/build）
# 退出码: 0=干净（或无 .java 输入）, 1=有违规；违规清单输出到 stdout，格式 file:line: [Jxx] 提示
set -uo pipefail

script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
rules_dir="${script_dir}/rules"
[ -d "$rules_dir" ] || exit 0

# 单文件：跑全部规则，行内按行号排序后格式化输出
# 规则输出 <行号>\t<code>\t<msg>，pipefail 下无命中的规则退出码非零属正常，不传播
lint_file() {
  local file="$1" rule
  for rule in "${rules_dir}"/*.sh; do
    case "$rule" in
      */_*) continue ;;
    esac
    [ -f "$rule" ] || continue
    bash "$rule" "$file" 2>/dev/null || true
  done | sort -n | while IFS=$'\t' read -r line code msg; do
    printf '%s:%s: [%s] %s\n' "$file" "$line" "$code" "$msg"
  done
  return 0
}

if [ $# -eq 0 ]; then
  echo "用法: java-lint.sh <file.java|dir>..." >&2
  exit 0
fi

# 命令替换收集全部违规再统一输出/定退出码
report="$(
  for target in "$@"; do
    if [ ! -e "$target" ]; then
      continue
    fi
    if [ -f "$target" ]; then
      case "$target" in
        *.java)
          case "$target" in
            */target/*|*/generated-sources/*|*/build/*) continue ;;
          esac
          lint_file "$target"
          ;;
      esac
    elif [ -d "$target" ]; then
      while IFS= read -r -d '' f; do
        case "$f" in
          */.git/*|*/target/*|*/generated-sources/*|*/build/*|*/node_modules/*) continue ;;
        esac
        lint_file "$f"
      done < <(find "$target" -name '*.java' -type f -print0 2>/dev/null)
    fi
  done
)" || true

if [ -n "$report" ]; then
  printf '%s\n' "$report"
  exit 1
fi
exit 0
