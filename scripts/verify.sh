#!/usr/bin/env bash
# verify.sh —— push / 发版前总检：一致性 + 测试 + 脚本语法 + 官方插件校验。
#
# 覆盖：
#   1. scripts/precommit-check.py   清单 + docs 索引/规范 + repo-lint
#   2. shell 脚本语法               git tracked 的 scripts / hooks / .githooks
#   3. scripts/test.sh              Node + Python 测试
#   4. claude plugin validate       自研插件（收录插件有 upstream.json 的跳过）
#      自研 mod 型另跑 claude plugin test
#   5. 组件机检                   agent-check + command-check（--changed 只门变更插件；全量口径全仓扫）
#
# 用法:
#   bash scripts/verify.sh                 全量自研插件
#   bash scripts/verify.sh --changed       只校验 git 变更涉及的插件
#   bash scripts/verify.sh --changed --base origin/dev
#   bash scripts/verify.sh --strict        官方校验带 --strict
#   bash scripts/verify.sh --skip-official 跳过官方 CLI 校验（无 claude 时可跑）
#   bash scripts/verify.sh -h              看用法
#
# 退出码: 0 全绿；1 任一失败；2 用法错误。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

usage() {
  cat <<'EOF'
用法: bash scripts/verify.sh [--all | --changed] [--base <ref>] [--strict] [--skip-official]

  --all             校验全部自研插件（默认）
  --changed         只校验 git 变更涉及的插件（基线默认 origin/master → master）
  --base <ref>      --changed 的比较基线
  --strict          官方校验带 --strict（警告也失败）
  --skip-official   跳过 claude plugin validate / test
  agent-check / command-check：--changed 只门变更插件的 agents 与 commands 目录，全量口径全仓扫
  -h, --help        看用法

退出码: 0 全绿；1 任一失败；2 用法错误。
EOF
}

scope="all"
base=""
strict=0
skip_official=0

while [ $# -gt 0 ]; do
  case "$1" in
    --all) scope="all"; shift ;;
    --changed) scope="changed"; shift ;;
    --base)
      [ $# -ge 2 ] || { echo "错误：--base 缺少 ref" >&2; exit 2; }
      base="$2"
      shift 2
      ;;
    --strict) strict=1; shift ;;
    --skip-official) skip_official=1; shift ;;
    -h | --help) usage; exit 0 ;;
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

collect_scripts() {
  local f name
  while IFS= read -r f; do
    case "$f" in
      plugins/*/*)
        name="${f#plugins/}"
        name="${name%%/*}"
        [ -f "plugins/$name/upstream.json" ] && continue
        ;;
    esac
    printf '%s\n' "$f"
  done < <(git ls-files 'scripts/*.sh' '.githooks/*' 'plugins/*/hooks/scripts/*.sh' 'plugins/*/scripts/*.sh' | sort -u)
}

check_script_syntax() {
  local f bad=0
  local files=()
  while IFS= read -r f; do files+=("$f"); done < <(collect_scripts)
  [ "${#files[@]}" -gt 0 ] || {
    echo "没有可检查的 shell 脚本"
    return 0
  }
  for f in "${files[@]}"; do
    if ! bash -n "$f"; then
      echo "[FAIL] 语法错误：$f" >&2
      bad=1
    fi
  done
  echo "已检查 ${#files[@]} 个 shell 脚本语法"
  return "$bad"
}

check_script_portability() {
  local f bad=0 checked=0
  local files=()
  local pattern='readlink[[:space:]]+-f|realpath[[:space:]]|stat[[:space:]]+-c|date[[:space:]]+-d|grep[[:space:]]+-P|xargs[[:space:]]+-r|mapfile|readarray|declare[[:space:]]+-A|\$\{[A-Za-z_][A-Za-z0-9_]*(,,|\^\^)\}'
  while IFS= read -r f; do files+=("$f"); done < <(collect_scripts)
  [ "${#files[@]}" -gt 0 ] || {
    echo "没有可检查的 shell 脚本"
    return 0
  }
  for f in "${files[@]}"; do
    # 本脚本正文包含检测模式自身，跳过自检避免误报。
    [ "$f" = "scripts/verify.sh" ] && continue
    checked=$((checked + 1))
    if grep -q $'\r' "$f"; then
      echo "[FAIL] CRLF：$f" >&2
      bad=1
    fi
    if grep -nE "$pattern" "$f"; then
      echo "[FAIL] 非跨平台写法：$f" >&2
      bad=1
    fi
  done
  echo "已检查 ${checked} 个 shell 脚本跨平台模式"
  return "$bad"
}

list_self_developed() {
  local dir name
  for dir in plugins/*/; do
    name="$(basename "$dir")"
    [ -f "$dir/upstream.json" ] && continue
    printf '%s\n' "$name"
  done
}

resolve_base() {
  if [ -n "$base" ]; then
    printf '%s\n' "$base"
    return 0
  fi
  local cand
  for cand in origin/master master; do
    if git rev-parse --verify --quiet "$cand" >/dev/null; then
      printf '%s\n' "$cand"
      return 0
    fi
  done
  return 1
}

list_changed() {
  local base_ref changed_files
  if ! base_ref="$(resolve_base)"; then
    echo "[WARN] 找不到比较基线（origin/master / master），改为全量校验" >&2
    list_self_developed
    return
  fi

  changed_files="$(
    {
      git diff --name-only "$base_ref"...HEAD 2>/dev/null || true
      git diff --name-only 2>/dev/null || true
      git diff --cached --name-only 2>/dev/null || true
      git ls-files --others --exclude-standard 2>/dev/null || true
    } | sort -u
  )"

  if printf '%s\n' "$changed_files" | grep -qx '.claude-plugin/marketplace.json'; then
    echo "[WARN] marketplace.json 有变更，改为全量校验" >&2
    list_self_developed
    return
  fi

  printf '%s\n' "$changed_files" |
    awk -F/ '$1 == "plugins" && NF > 1 { print $2 }' |
    sort -u |
    while IFS= read -r name; do
      [ -n "$name" ] || continue
      [ -f "plugins/$name/upstream.json" ] && continue
      printf '%s\n' "$name"
    done
}

check_component_rules() {
  local checker script name
  local -a targets=()
  if [ "$scope" = "changed" ]; then
    while IFS= read -r name; do
      [ -n "$name" ] && [ -d "plugins/$name" ] || continue
      [ -d "plugins/$name/agents" ] && targets+=("plugins/$name/agents")
      [ -d "plugins/$name/commands" ] && targets+=("plugins/$name/commands")
    done < <(list_changed)
    [ "${#targets[@]}" -gt 0 ] || {
      echo
      echo "没有 agents / commands 目录变更，跳过组件机检"
      return 0
    }
  fi

  for checker in agent-check command-check; do
    script="plugins/better-harness/scripts/component-check/$checker.py"
    if [ ! -f "$script" ]; then
      echo "[FAIL] 组件机检脚本缺失：$script" >&2
      fail=1
      continue
    fi
    echo
    echo "== $py $script"
    if ! "$py" "$script" "${targets[@]}"; then
      echo "[FAIL] 失败 ${checker}：ERROR 明细见上" >&2
      fail=1
    fi
  done
}

validate_one() {
  local name="$1"
  local -a args=(plugin validate "plugins/$name")
  if [ "$strict" -eq 1 ]; then
    args+=(--strict)
  fi

  echo
  echo "== claude ${args[*]}"
  if ! claude "${args[@]}"; then
    echo "[FAIL] 校验失败：$name" >&2
    fail=1
  fi

  if grep -q '"modules"' "plugins/$name/hooks/hooks.json" 2>/dev/null; then
    echo "== claude plugin test plugins/$name"
    if ! claude plugin test "plugins/$name"; then
      echo "[FAIL] mod 测试失败：$name" >&2
      fail=1
    fi
  fi
}

check_official() {
  if [ "$skip_official" -eq 1 ]; then
    echo
    echo "↷ 已按 --skip-official 跳过官方插件校验"
    return
  fi
  if ! command -v claude >/dev/null 2>&1; then
    echo "[FAIL] claude CLI 不可用——装 Claude Code 后重跑，或加 --skip-official 跳过官方校验" >&2
    fail=1
    return
  fi

  local -a plugins=()
  local name
  if [ "$scope" = "changed" ]; then
    while IFS= read -r name; do
      # master..HEAD 的删除提交会留下已不存在的插件路径，跳过（无目录无从校验）
      [ -n "$name" ] && [ -d "plugins/$name" ] && plugins+=("$name")
    done < <(list_changed)
  else
    while IFS= read -r name; do
      plugins+=("$name")
    done < <(list_self_developed)
  fi

  if [ "${#plugins[@]}" -eq 0 ]; then
    echo
    echo "没有需要官方校验的插件（--changed 范围为空）"
    return
  fi

  echo
  echo "官方校验范围（${#plugins[@]} 个自研插件）：${plugins[*]}"
  for name in "${plugins[@]}"; do
    validate_one "$name"
  done
}

echo "总检根：$ROOT"

py="$(find_python)" || {
  echo "[FAIL] python 不可用——先安装 Python 3.11+" >&2
  exit 1
}
run "$py" scripts/precommit-check.py
run bash scripts/test.sh
run check_script_syntax
run check_script_portability
check_component_rules
check_official

echo
if [ "$fail" -ne 0 ]; then
  echo "[FAIL] 总检未通过——先修失败项，再 push / 发版" >&2
  exit 1
fi
echo "[PASS] 总检全绿"
