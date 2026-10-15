#!/usr/bin/env bash
# 在被测仓根初始化完整 .autotest-loop/（config + process + rounds）
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SCAFFOLD="$SCRIPT_DIR/../assets"
ROOT="${1:-.}"
ROOT="$(cd "$ROOT" && pwd)"
DEST="$ROOT/.autotest-loop"

if [[ ! -d "$SCAFFOLD" ]]; then
  echo "缺少 scaffold: $SCAFFOLD" >&2
  exit 1
fi

mkdir -p "$DEST/rounds"

copy_if_missing() {
  local src="$1" dest="$2"
  if [[ -e "$dest" ]]; then
    echo "skip (exists): $dest"
  else
    cp "$src" "$dest"
    echo "created: $dest"
  fi
}

copy_if_missing "$SCAFFOLD/README.md" "$DEST/README.md"
copy_if_missing "$SCAFFOLD/config.yaml" "$DEST/config.yaml"
copy_if_missing "$SCAFFOLD/process.md" "$DEST/process.md"
copy_if_missing "$SCAFFOLD/rounds/README.md" "$DEST/rounds/README.md"
touch "$DEST/rounds/.gitkeep"

echo ""
echo "OK: $DEST"
echo "下一步：编辑 $DEST/config.yaml 填本仓 exec / classfiles / label"
echo "命令：$SCRIPT_DIR/cli-from-config.sh store|analyze|suggest …"
