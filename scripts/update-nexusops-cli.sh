#!/usr/bin/env bash
# 本机 nexusops CLI 全家桶更新：全部升到私有源最新版，清扫已退役的旧全局包。
#
# 用法:
#   bash scripts/update-nexusops-cli.sh            # 更新到最新 + 清扫过时包
#   bash scripts/update-nexusops-cli.sh --check    # 只看计划，不安装不卸载
#
# 前置: npm（registry 指向团队私有源）与 volta（全局包宿主）。
# 出参: 每包进度与结果各一行 + 汇总。
# 退出码: 0 全部就绪；1 有安装/卸载/查询失败。
set -euo pipefail

usage() { sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; }

check_only=0
case "${1:-}" in
  "") ;;
  --check) check_only=1 ;;
  -h|--help) usage; exit 0 ;;
  *) echo "未知参数：$1（用法见 -h）" >&2; exit 1 ;;
esac

command -v npm >/dev/null 2>&1 || { echo "npm 不可用——随 Node.js 安装"; exit 1; }
command -v volta >/dev/null 2>&1 || { echo "volta 不可用——全局包宿主缺失，先装 volta（https://volta.sh）"; exit 1; }

# 现行 CLI 清单（团队发布的用户面包；core/engine/config/build 是内部依赖，npm 自带，不在全局装）。
# 新包进列车时在此登记；被取代的旧包从清单移除后由下方清扫自动卸载。
PKGS=(
  "@nexusops/dashboard"
  "@nexusops/plugins-cli"
  "@nexusops/plugins-host"
  "@nexusops/plugins-insight"
  "@nexusops/plugins-knowledge"
  "@nexusops/plugins-observability"
  "@nexusops/plugins-autotest"
  "@nexusops/plugins-autotest-loop"
)

# volta 安装明细：逐行 "package <name>@<version> ..."
installed_lines=$(volta list --format plain 2>/dev/null | grep '^package ' || true)

in_list() { printf '%s\n' "${PKGS[@]}" | grep -Fxq "$1"; }

# 取已装版本；未装输出空。
installed_version() {
  line=$(printf '%s\n' "$installed_lines" | grep -F "package $1@" | head -1)
  [ -n "$line" ] || return 0
  rest=${line#"package $1@"}
  printf '%s\n' "${rest%% *}"
}

updated=0; fresh=0; uptodate=0; swept=0; failed=0

echo "== 更新（清单 ${#PKGS[@]} 包）=="
for pkg in "${PKGS[@]}"; do
  latest=$(npm view "$pkg" version 2>/dev/null) || {
    echo "$pkg  查询失败（registry 不可达或包不存在）"
    failed=$((failed + 1))
    continue
  }
  cur=$(installed_version "$pkg")
  if [ -z "$cur" ]; then
    if [ "$check_only" = 1 ]; then
      echo "$pkg  未安装 → 将新装 $latest"
    else
      echo "$pkg  新装 $latest  安装中…"
      if out=$(npm install -g "$pkg@latest" 2>&1); then
        echo "$pkg  新装 $latest  完成"
        fresh=$((fresh + 1))
      else
        echo "$pkg  新装失败：$(printf '%s' "$out" | tail -1)"
        failed=$((failed + 1))
      fi
    fi
  elif [ "$cur" = "$latest" ]; then
    echo "$pkg  $cur  已最新"
    uptodate=$((uptodate + 1))
  else
    if [ "$check_only" = 1 ]; then
      echo "$pkg  $cur → 将升到 $latest"
    else
      echo "$pkg  $cur → $latest  安装中…"
      if out=$(npm install -g "$pkg@latest" 2>&1); then
        echo "$pkg  $cur → $latest  已更新"
        updated=$((updated + 1))
      else
        echo "$pkg  $cur → $latest 更新失败：$(printf '%s' "$out" | tail -1)"
        failed=$((failed + 1))
      fi
    fi
  fi
done

echo "== 清扫（清单外的 nexusops 全局包）=="
sweepable=$(printf '%s\n' "$installed_lines" | sed -n 's/^package \([^ ]*\)@.*/\1/p' | sort -u |
  while IFS= read -r name; do
    case "$name" in @nexusops/*|nexusops-*) ;; *) continue ;; esac
    in_list "$name" || printf '%s\n' "$name"
  done)
if [ -z "$sweepable" ]; then
  echo "无过时包"
else
  while IFS= read -r name; do
    ver=$(installed_version "$name")
    if [ "$check_only" = 1 ]; then
      echo "$name@$ver  将卸载（不在现行清单）"
    else
      echo "$name@$ver  卸载中…"
      if out=$(volta uninstall "$name" 2>&1); then
        echo "$name@$ver  已卸载（不在现行清单）"
        swept=$((swept + 1))
      else
        echo "$name@$ver  卸载失败：$(printf '%s' "$out" | tail -1)"
        failed=$((failed + 1))
      fi
    fi
  done <<EOF
$sweepable
EOF
fi

if [ "$check_only" = 1 ]; then
  echo "== dry-run：未改动任何包 =="
  exit 0
fi

echo "== 汇总：更新 $updated / 新装 $fresh / 已最新 $uptodate / 清扫 $swept / 失败 $failed =="
[ "$failed" -eq 0 ] || exit 1
