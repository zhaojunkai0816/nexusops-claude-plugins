#!/usr/bin/env bash
# test.sh —— 本仓测试总入口：Node hook/mod 测试 + 自研插件 Python 脚本测试。
#
# 为什么有它：npm test 只跑 Node 测试，仓库脚本与 better-project / better-harness 的 Python 脚本测试没有聚合入口，
# 长期无人跑就会腐烂。收录插件（有 upstream.json）自带测试不纳入本仓门禁。
#
# 用法:
#   bash scripts/test.sh            全量：Node + Python
#   bash scripts/test.sh --node     只跑 Node 测试
#   bash scripts/test.sh --python   只跑 Python 测试
#   bash scripts/test.sh -- <参数>  透传给 node --test（如某个测试文件）
#   bash scripts/test.sh -h         看用法
#
# 退出码: 0 全绿；1 任一失败；2 用法错误。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

usage() {
  cat <<'EOF'
用法: bash scripts/test.sh [--node | --python] [-- <node 参数>]

  --node      只跑 Node 测试（plugins/*/hooks/tests、plugins/*/tests）
  --python    只跑 Python 脚本测试（仓库 scripts/tests + better-project / better-harness 插件）
  -- <参数>   透传给 node --test（如 plugins/guardian/tests/context-meter.test.ts）

默认全量。退出码: 0 全绿；1 任一失败；2 用法错误。
EOF
}

mode="all"
extra=()
while [ $# -gt 0 ]; do
  case "$1" in
    --node) mode="node"; shift ;;
    --python) mode="python"; shift ;;
    -h | --help) usage; exit 0 ;;
    --)
      shift
      extra=("$@")
      break
      ;;
    *)
      echo "未知参数：$1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

find_python() {
  local cand
  for cand in python3 python py; do
    if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
      printf '%s\n' "$cand"
      return 0
    fi
  done
  return 1
}

fail=0
run() {
  echo
  echo "== $*"
  if "$@"; then
    echo "[PASS] 通过"
  else
    echo "[FAIL] 失败：$*" >&2
    fail=1
  fi
}

run_node() {
  command -v node >/dev/null 2>&1 || {
    echo "[FAIL] node 不可用——先安装 Node.js ≥ 24" >&2
    fail=1
    return
  }
  local args=("plugins/*/hooks/tests/*.test.mjs" "plugins/*/tests/*.test.mjs")
  if [ "${#extra[@]}" -gt 0 ]; then
    args+=("${extra[@]}")
  fi
  run node --test "${args[@]}"
}

run_python() {
  local py
  py="$(find_python)" || {
    echo "[FAIL] python 不可用——先安装 Python 3.11+（python3 / python / py 任一）" >&2
    fail=1
    return
  }
  run "$py" -m unittest discover -s scripts/tests -p 'test_*.py'
  run "$py" -m unittest discover -s plugins/better-project/scripts/tests -p 'test_*.py'
  run "$py" -m unittest discover -s plugins/better-harness/scripts/component-check/tests -p 'test_*.py'
  run "$py" -m unittest discover -s plugins/agile-dev/scripts/tests -p 'test_*.py'
}

echo "测试根：$ROOT"
case "$mode" in
  node) run_node ;;
  python) run_python ;;
  all)
    run_node
    run_python
    ;;
esac

echo
if [ "$fail" -ne 0 ]; then
  echo "[FAIL] 测试未全绿——先修失败项，再跑 bash scripts/verify.sh" >&2
  exit 1
fi
echo "[PASS] 测试全绿"
