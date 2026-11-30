#!/usr/bin/env bash
# docs-index-refresh.sh —— 知识库索引自动刷新（PostToolUse，Edit|Write）。
# 写 / 改 <项目>/docs/ 下 markdown 后自动跑 knowledge-docs.py index 幂等刷新 README 索引段，
# 把「删/增文档后记得跑 index」从纪律句变机制。失败一律静默 exit 0（hook 红线，不阻塞 Claude）。
#
# 覆盖边界：删除走 Bash rm，本 hook 捕不到——提交点兜底在项目 git hook 的索引漂移检查。
set -uo pipefail

input="$(cat 2>/dev/null || true)"
[ -z "$input" ] && exit 0
# stdin JSON 的 Windows 反斜杠路径归一正斜杠后再取值
input="${input//\\//\/}"

# 提取顶层 cwd 与 tool_input.file_path（grep -o 抓字段值，不解析完整 JSON）
extract_str() {
  printf '%s' "$1" | grep -o "\"$2\"[[:space:]]*:[[:space:]]*\"[^\"]*\"" | head -1 | sed "s/^\"$2\"[[:space:]]*:[[:space:]]*\"//; s/\"$//"
}

root="$(extract_str "$input" cwd)"
file_path="$(extract_str "$input" file_path)"
[ -n "$root" ] && [ -n "$file_path" ] || exit 0

# 相对路径按 root 补全（Write/Edit 正常给绝对路径，防御分支）
case "$file_path" in
  /*) ;;
  *) file_path="$root/$file_path" ;;
esac

# 只处理 <root>/docs/ 下的 markdown
case "$file_path" in
  "$root"/docs/*.md) ;;
  *) exit 0 ;;
esac

# Python 解释器解析链（跳过 WindowsApps 商店 stub）
py=""
for candidate in python3 python py; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" --version >/dev/null 2>&1; then
    py="$candidate"
    break
  fi
done
[ -n "$py" ] || exit 0

script="${CLAUDE_PLUGIN_ROOT:-}/scripts/knowledge-docs.py"
[ -f "$script" ] || exit 0

cd "$root" 2>/dev/null || exit 0
"$py" "$script" index >/dev/null 2>&1 || true
exit 0
