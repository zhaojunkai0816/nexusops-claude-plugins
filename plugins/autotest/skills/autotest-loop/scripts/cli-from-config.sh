#!/usr/bin/env bash
# 读被测仓 .autotest-loop/config.yaml，拼 nexusops-autotest-loop-cli 子命令。
# 用法（在被测仓根）:
#   <插件>/skills/autotest-loop/scripts/cli-from-config.sh store
#   <插件>/skills/autotest-loop/scripts/cli-from-config.sh analyze [--top 10]
#   <插件>/skills/autotest-loop/scripts/cli-from-config.sh suggest [--top 5]
#   <插件>/skills/autotest-loop/scripts/cli-from-config.sh archive analyze|suggest   # 把 stdout 写入 rounds/
# 额外 CLI 参数原样追加；可用环境变量覆盖:
#   AUTOTEST_LOOP_LABEL  AUTOTEST_LOOP_EXEC  AUTOTEST_LOOP_DB  AUTOTEST_LOOP_BIN
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PLUGIN_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"   # scripts → skill → skills → 插件根
ROOT="${AUTOTEST_LOOP_ROOT:-.}"
ROOT="$(cd "$ROOT" && pwd)"
CFG="$ROOT/.autotest-loop/config.yaml"

# 绝对路径判定：POSIX（/...）与 Windows 盘符（C:\... / C:/...）都算绝对
is_abs_path() {
  [[ "$1" == /* || "$1" =~ ^[A-Za-z]:[\\/] ]]
}

if [[ ! -f "$CFG" ]]; then
  echo "缺少 $CFG — 先跑: $SCRIPT_DIR/init-autotest-loop.sh $ROOT" >&2
  exit 1
fi

# 极简 YAML：只认本脚手架 schema（单行标量 + classfiles 列表）
cfg_scalar() {
  local key="$1"
  awk -v k="$key" '
    $0 ~ "^"k":" {
      sub("^[^:]+:[[:space:]]*", "")
      sub("[[:space:]]+#.*$", "")
      gsub(/^["'\'']|["'\'']$/, "")
      print
      exit
    }
  ' "$CFG"
}

cfg_classfiles() {
  awk '
    /^classfiles:[[:space:]]*$/ { p=1; next }
    p && /^[^[:space:]#-]/ { exit }
    p && /^[[:space:]]*-[[:space:]]*/ {
      sub(/^[[:space:]]*-[[:space:]]*/, "")
      sub("[[:space:]]+#.*$", "")
      gsub(/^["'\'']|["'\'']$/, "")
      if (length($0)) print
    }
  ' "$CFG"
}

CLI_BIN="${AUTOTEST_LOOP_BIN:-}"
if [[ -z "$CLI_BIN" ]]; then
  if [[ -x "$PLUGIN_ROOT/bin/nexusops-autotest-loop-cli" ]]; then
    CLI_BIN="$PLUGIN_ROOT/bin/nexusops-autotest-loop-cli"
  elif command -v nexusops-autotest-loop-cli >/dev/null 2>&1; then
    CLI_BIN="$(command -v nexusops-autotest-loop-cli)"
  else
    echo "找不到 nexusops-autotest-loop-cli — 设 AUTOTEST_LOOP_BIN 或检查 autotest 插件安装" >&2
    exit 1
  fi
fi

DB="${AUTOTEST_LOOP_DB:-$(cfg_scalar db)}"
LABEL="${AUTOTEST_LOOP_LABEL:-$(cfg_scalar label)}"
EXEC="${AUTOTEST_LOOP_EXEC:-$(cfg_scalar exec)}"
is_abs_path "$DB" || DB="$ROOT/$DB"
is_abs_path "$EXEC" || EXEC="$ROOT/$EXEC"

CMD="${1:-}"
shift || true

archive_out() {
  local kind="$1"
  local day
  day="$(date +%Y-%m-%d)"
  local out="$ROOT/.autotest-loop/rounds/${day}-${LABEL}-${kind}.json"
  mkdir -p "$(dirname "$out")"
  cat >"$out"
  echo "wrote $out" >&2
}

case "$CMD" in
  store)
    CF_ARGS=()
    while IFS= read -r d; do
      is_abs_path "$d" || d="$ROOT/$d"
      if [[ -d "$d" ]]; then
        CF_ARGS+=(--classfiles "$d")
      else
        echo "warn: classfiles 不存在，跳过: $d" >&2
      fi
    done < <(cfg_classfiles)
    if [[ ! -f "$EXEC" ]]; then
      echo "缺少 exec: $EXEC（改 config.yaml 或先跑测）" >&2
      exit 1
    fi
    if [[ ${#CF_ARGS[@]} -eq 0 ]]; then
      echo "没有任何可用 classfiles" >&2
      exit 1
    fi
    exec "$CLI_BIN" store "$EXEC" "${CF_ARGS[@]}" --label "$LABEL" --db "$DB" "$@"
    ;;
  analyze|suggest|history|trend)
    exec "$CLI_BIN" "$CMD" --label "$LABEL" --db "$DB" "$@"
    ;;
  show|diff)
    # show/diff 参数因命令而异，只注入 --db；label 由调用方传
    exec "$CLI_BIN" "$CMD" --db "$DB" "$@"
    ;;
  archive)
    KIND="${1:-}"
    shift || true
    case "$KIND" in
      analyze|suggest)
        "$CLI_BIN" "$KIND" --label "$LABEL" --db "$DB" --format json "$@" | archive_out "$KIND"
        ;;
      *)
        echo "usage: $0 archive analyze|suggest [--top N]" >&2
        exit 2
        ;;
    esac
    ;;
  "")
    echo "usage: $0 store|analyze|suggest|show|diff|history|trend|archive …" >&2
    exit 2
    ;;
  *)
    echo "未知子命令: $CMD" >&2
    exit 2
    ;;
esac
