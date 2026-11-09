#!/usr/bin/env bash
# pytest-lint-hook.sh —— autotest 插件 PostToolUse hook 包装。
#
# Edit/Write 落盘 .py 后即时跑 lint,按规则档位分流(与 java/react/devops 同构,0.4.1 起):
#   - B 档红线违规 → 清单写 stderr + exit 2(PostToolUse 的 exit 2 把 stderr 反馈给 Claude 自行修复;
#     PostToolUse 本就无阻断能力,编辑已落盘,纯提示非阻塞)
#   - 仅 W 档提醒违规 → additionalContext JSON + exit 0(注入为工具结果旁的系统提醒,Claude 知悉
#     但不被强制修——给误报面大/依赖项目封装现状的规则用,如 allure 注解完备性、目录命名)
#   - 干净 / 非 .py 文件 / 脚本异常 / python 缺失 → 一律静默 exit 0(失败静默硬约束,绝不干扰 Claude)
#
# 依赖:python3/python/py 任一在 PATH(Windows 三者其一即可,全部缺失才静默退出),用于解析 stdin JSON、
#   P01 AST 规则、拼 additionalContext。lint 引擎与本脚本同目录,不依赖环境变量。
# 跨平台:Windows 下 stdin JSON 的 file_path 是反斜杠路径,统一归一为正斜杠(Git Bash 与 python 均接受)。
set -uo pipefail

script_dir="$(cd "$(dirname "$0" 2>/dev/null)" 2>/dev/null && pwd)" || exit 0
[ -f "${script_dir}/pytest-lint.sh" ] || exit 0

# 解释器解析链:python3(macOS/Linux 常名)→ python(Windows python.org 常名)→ py(Windows 启动器)
py_bin="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || command -v py 2>/dev/null)" || exit 0

input="$(cat 2>/dev/null)" || exit 0
[ -n "$input" ] || exit 0

file_path="$(printf '%s' "$input" | "$py_bin" -c '
import json, sys
try:
    d = json.load(sys.stdin)
    print(d.get("tool_input", {}).get("file_path", ""))
except Exception:
    pass
' 2>/dev/null)" || exit 0
[ -n "$file_path" ] || exit 0
file_path="${file_path//\\//}"   # Windows 反斜杠路径归一为正斜杠(Git Bash 与 python 均接受)

case "$file_path" in
  *.py) ;;
  *) exit 0 ;;
esac

rc=0
out="$(bash "${script_dir}/pytest-lint.sh" "$file_path" 2>/dev/null)" || rc=$?
[ -n "$out" ] || exit 0

# pytest-lint.sh 退出码 1 = 含 B 档红线;输出首列是档位(B/W),展示时剥掉
if [ "$rc" -eq 1 ]; then
  echo "autotest 插件 lint 发现红线(PostToolUse 自动检查,修复后无需重跑):" >&2
  printf '%s\n' "$out" | cut -f2- >&2
  exit 2
fi

# 仅 W 档提醒:additionalContext 注入(事实陈述措辞,不强制修),exit 0 不干扰
printf '%s\n' "$out" | cut -f2- | "$py_bin" -c '
import json, sys
ctx = "pytest lint 提醒(非红线,可酌情处理):\n" + sys.stdin.read().rstrip("\n")
print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "PostToolUse",
        "additionalContext": ctx
    }
}, ensure_ascii=False))
' 2>/dev/null || true
exit 0
