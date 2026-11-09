#!/usr/bin/env bash
# R07-scoped-css-prefix.sh —— scoped css 类选择器缺项目命名空间前缀(.css,B 红线,须项目显式配置)。
# 类选择器须 <项目前缀>- 全拼(如 .<prefix>-table-host),防缩写前缀难检索、与 antd/Tailwind 类名撞车;
# .ant- 前缀是对 antd 的覆盖选择器,豁免。styles/ 目录(全局样式层)豁免。
# 前缀从项目根 .claude/react.yaml 的 css_prefix 读(Python pyyaml,遵循 plugin-config 规范:
# 解析失败/未配置一律静默跳过):
#   未配置 css_prefix → 本规则整条跳过(通用插件不硬编码项目前缀,装到任何项目零误拦);
#   配置了 css_prefix → 按该前缀 B 档强拦。
set -uo pipefail
file="${1:-}"
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0
case "$file" in
  *.css) ;;
  *) exit 0 ;;
esac
case "$file" in
  */styles/*) exit 0 ;;
esac

# 从文件目录向上找 .claude/react.yaml(最多 8 级),读 css_prefix
# 约束:前缀只允许字母数字连字符(防正则注入进下方 grep -vE);非法/缺失视同未配置
prefix=""
dir="$(dirname "$file")"
i=0
while [ "$i" -lt 8 ] && [ -n "$dir" ] && [ "$dir" != "/" ]; do
  if [ -f "$dir/.claude/react.yaml" ]; then
    # python 解释器解析链:python3(macOS/Linux)→ python/py(Windows);皆缺则解析空,视同未配置
    NU_PYTHON="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || command -v py 2>/dev/null)"
    prefix="$("$NU_PYTHON" - "$dir/.claude/react.yaml" <<'PYEOF' 2>/dev/null
import re, sys
try:
    import yaml
    c = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
    p = str((c or {}).get("css_prefix") or "").strip()
    print(p) if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", p) else sys.exit(1)
except Exception:
    sys.exit(1)
PYEOF
)" || prefix=""
    break
  fi
  dir="$(dirname "$dir")"
  i=$((i+1))
done
[ -n "$prefix" ] || exit 0   # 项目未配置 css_prefix → 不拦

grep -nE '^[[:space:]]*\.[A-Za-z][A-Za-z0-9_-]*' -- "$file" 2>/dev/null \
  | grep -vE "^[0-9]+:[[:space:]]*\.(${prefix}-|ant-)" \
  | while IFS= read -r hit; do
      printf '%s\t%s\t%s\n' "${hit%%:*}" "R07" "scoped css 类选择器须 ${prefix}- 前缀全拼(项目 .claude/react.yaml css_prefix 约定;.ant- 覆盖选择器豁免)"
    done
exit 0
