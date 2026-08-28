#!/usr/bin/env bash
# react-lint.sh —— react 插件静态红线检查总入口(跨项目通用,零项目依赖)。
#
# 架构:本入口只做「发现文件 → 过滤 → 逐规则跑 → 聚合输出」;
# 规则本体在 rules/ 下一规则一文件(R01-*.sh … R07-*.sh,文件名 = 规则码前缀,字典序即执行序),
# 新增规则 = 往 rules/ 丢一个遵循契约的脚本,本入口零改动。
# 规则契约:入参 <file>,命中输出 `<行号>\t<规则码>\t<提示>\t<档位>`(第 4 列档位:B=红线/W=提醒,缺省 B;
# 无命中无输出),恒 exit 0。
# 规则来源:skills/react-coding-method/references/react-pitfalls.md 的机械可查项;
# 语义类规则(组件拆分/状态选型/性能……)仍靠 skill,不在本脚本。
#
# 用法:
#   react-lint.sh <file>...     检查指定文件(.tsx/.ts/.css)
#   react-lint.sh <dir>...      递归检查目录(自动跳过 node_modules/.umi/dist 等)
# 退出码: 0=干净或仅提醒(W 档), 1=有红线(B 档)违规;
# 每条违规输出 `<档位>\tfile:line: [Rxx] 提示`(首列机器读档位,人看展示时剥掉)
set -uo pipefail

script_dir="$(cd "$(dirname "$0")" 2>/dev/null && pwd)" || exit 0
rules_dir="${script_dir}/rules"
[ -d "$rules_dir" ] || exit 0

# 单文件:跑全部规则(规则自带文件类型过滤),行内按行号排序后格式化输出
# 规则输出 <行号>\t<code>\t<msg>,pipefail 下无命中的规则退出码非零属正常,不传播
lint_file() {
  local file="$1" rule
  for rule in "${rules_dir}"/*.sh; do
    case "$rule" in
      */_*) continue ;;
    esac
    [ -f "$rule" ] || continue
    bash "$rule" "$file" 2>/dev/null || true
  done | sort -n | while IFS=$'\t' read -r line code msg sev; do
    [ -n "$sev" ] || sev=B
    printf '%s\t%s:%s: [%s] %s\n' "$sev" "$file" "$line" "$code" "$msg"
  done
  return 0
}

if [ $# -eq 0 ]; then
  echo "用法: react-lint.sh <file.tsx|.ts|.css|dir>..." >&2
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
        *.tsx|*.ts|*.css)
          case "$target" in
            */node_modules/*|*/.umi/*|*/.umi-production/*) continue ;;
          esac
          lint_file "$target"
          ;;
      esac
    elif [ -d "$target" ]; then
      while IFS= read -r -d '' f; do
        case "$f" in
          */.git/*|*/node_modules/*|*/.umi/*|*/.umi-production/*|*/dist/*|*/build/*|*/coverage/*|*/.idea/*|*/.code-review-graph/*|*/.vscode/*) continue ;;
        esac
        lint_file "$f"
      done < <(find "$target" \( -name '*.tsx' -o -name '*.ts' -o -name '*.css' \) -type f -print0 2>/dev/null)
    fi
  done
)" || true

if [ -n "$report" ]; then
  # 展示剥掉首列档位;有 B 档(红线)才 exit 1,仅 W 档(提醒)仍 exit 0
  printf '%s\n' "$report" | cut -f2-
  if printf '%s\n' "$report" | grep -q '^B' 2>/dev/null; then
    exit 1
  fi
fi
exit 0
