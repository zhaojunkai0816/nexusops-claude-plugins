#!/usr/bin/env bash
# jacoco 插件 — 在本机 TestLedger server 上冒烟本地覆盖率闭环
set -euo pipefail

PLUGIN_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CLI="$PLUGIN_ROOT/bin/nexusops-jacoco"
SERVER_ROOT="${1:-$HOME/Code/nexusops-test-ledger/nexusops-test-ledger-server}"
EXEC="$SERVER_ROOT/nexusops-test-ledger-server-self-coverage/target/unit-merged.exec"
DB="$SERVER_ROOT/.nexusops-jacoco/plugin-smoke.db"
LABEL="plugin-smoke-$(date +%Y%m%d%H%M%S)"

CLASSFILES=(
  "$SERVER_ROOT/nexusops-test-ledger-server-domain/target/classes"
  "$SERVER_ROOT/nexusops-test-ledger-server-biz/target/classes"
  "$SERVER_ROOT/nexusops-test-ledger-server-infrastructure/target/classes"
  "$SERVER_ROOT/nexusops-test-ledger-server-web/target/classes"
)

echo "== plugin CLI: $CLI"
"$CLI" --version

if [ ! -f "$EXEC" ]; then
  echo "缺少 $EXEC — 请先在 server 仓跑会产生 unit-merged.exec 的测试/聚合" >&2
  exit 1
fi

CF_ARGS=()
for d in "${CLASSFILES[@]}"; do
  if [ -d "$d" ]; then
    CF_ARGS+=(--classfiles "$d")
  fi
done
if [ ${#CF_ARGS[@]} -eq 0 ]; then
  echo "没有任何 target/classes — 请先 mvn compile/test" >&2
  exit 1
fi

mkdir -p "$(dirname "$DB")"
rm -f "$DB"

echo "== store → $LABEL"
"$CLI" store "$EXEC" "${CF_ARGS[@]}" --label "$LABEL" --db "$DB"

echo "== analyze top 5"
"$CLI" analyze --label "$LABEL" --db "$DB" --top 5 --format json | head -c 2000
echo ""
echo "..."

echo "== suggest top 3"
"$CLI" suggest --label "$LABEL" --db "$DB" --top 3 --format json | head -c 2000
echo ""
echo "..."

echo "== OK smoke (db=$DB label=$LABEL)"
