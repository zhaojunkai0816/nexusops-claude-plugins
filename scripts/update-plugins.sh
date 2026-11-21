#!/usr/bin/env bash
# update-plugins.sh —— 一键更新本机已安装的 nexusops 插件（覆盖 user / project / local 三处 scope）。
#
# marketplace 源内容变化后，每一处安装各自记录版本号，需逐条执行 `claude plugin update`；
# 本脚本从 `claude plugin list --json` 枚举已安装项并逐条更新。project / local scope
# 固定在其所属项目目录下执行（claude 按当前目录定位项目），跨项目安装也能一次刷完。
#
# 用法（任意目录执行均可）：
#   bash scripts/update-plugins.sh                    # 全部已安装插件（所有项目 / 所有 scope）
#   bash scripts/update-plugins.sh ainmm agile-dev    # 只更新指定插件
#   bash scripts/update-plugins.sh --current          # 只更新当前项目的 project/local + user scope
#   bash scripts/update-plugins.sh --scope user       # 只更新指定 scope（可重复）
#   bash scripts/update-plugins.sh --project <path>   # 只更新指定项目下的 project/local 安装
#   bash scripts/update-plugins.sh --dry-run          # 只打印更新计划，不执行
#
# 退出码：0 全部成功（已是最新也算成功）；1 存在更新失败或环境缺失（claude / jq 不可用）。
set -uo pipefail

MARKETPLACE="nexusops-plugins"
names=()
scopes=()
projects=()
current=0
dry=0
refresh=1

usage() {
  sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'
}

die() {
  echo "✘ $*" >&2
  exit 1
}

contains() {
  local needle=$1
  shift
  local item
  for item in "$@"; do
    [ "$item" = "$needle" ] && return 0
  done
  return 1
}

while [ $# -gt 0 ]; do
  case "$1" in
    --marketplace)
      MARKETPLACE=${2:?--marketplace 需要参数}
      shift 2
      ;;
    --scope)
      case "${2:-}" in
        user | project | local) scopes+=("$2") ;;
        *) die "非法 scope：${2:-}（可选 user / project / local）" ;;
      esac
      shift 2
      ;;
    --project)
      projects+=("$(cd "${2:?--project 需要参数}" && pwd -P)")
      shift 2
      ;;
    --current)
      current=1
      shift
      ;;
    --dry-run | -n)
      dry=1
      shift
      ;;
    --no-refresh)
      refresh=0
      shift
      ;;
    -h | --help)
      usage
      exit 0
      ;;
    -*)
      die "未知参数：$1（-h 看用法）"
      ;;
    *)
      names+=("$1")
      shift
      ;;
  esac
done

command -v claude >/dev/null 2>&1 || die "claude CLI 不可用——先安装 / 升级 Claude Code，见 PREREQUISITES.md"
command -v jq >/dev/null 2>&1 || die "jq 未安装——brew install jq，见 PREREQUISITES.md"

if [ "$refresh" -eq 1 ]; then
  printf '▶ 刷新 marketplace %s … ' "$MARKETPLACE"
  if claude plugin marketplace update "$MARKETPLACE" >/dev/null 2>&1; then
    echo "完成"
  else
    echo "失败（继续使用现有缓存）"
  fi
fi

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
# 三个空文件各自 touch（: >a b c 只有第一个是重定向，后两个只是参数——常见 bash 坑）
: >"$tmp/seen"
: >"$tmp/plan"
: >"$tmp/skipped"

claude plugin list --json >"$tmp/list.json" 2>/dev/null || die "读取已安装插件失败：claude plugin list"
jq -r --arg mk "$MARKETPLACE" '
  .[] | select(.id | endswith("@" + $mk))
  | [.id, (.scope // ""), (.projectPath // ""), (.version // "?")] | join("\u001f")
' "$tmp/list.json" >"$tmp/entries.tsv" 2>/dev/null || die "解析插件列表失败：claude plugin list --json"

cwd=$(pwd -P)
while IFS=$'\x1f' read -r id scope project version; do
  [ -n "$id" ] || continue
  name=${id%%@*}

  # 过滤：插件名（位置参数）/ scope / 项目 / 仅当前项目
  if [ "${#names[@]}" -gt 0 ] && ! contains "$name" "${names[@]}"; then continue; fi
  if [ "${#scopes[@]}" -gt 0 ] && ! contains "$scope" "${scopes[@]}"; then continue; fi
  if [ "$current" -eq 1 ] && [ "$scope" != "user" ] && [ "$project" != "$cwd" ]; then continue; fi
  if [ "${#projects[@]}" -gt 0 ] && [ "$scope" != "user" ]; then
    matched=0
    for p in "${projects[@]}"; do
      case "$project" in
        "$p" | "$p"/*) matched=1 ;;
      esac
    done
    [ "$matched" -eq 1 ] || continue
  fi

  # 去重：同一 (插件, scope, 项目) 只更新一次
  key="$id|$scope|$project"
  if grep -qxF "$key" "$tmp/seen" 2>/dev/null; then continue; fi
  echo "$key" >>"$tmp/seen"

  if [ "$scope" != "user" ] && [ -z "$project" ]; then
    printf '%s\x1f%s\x1f%s\n' "$id" "$scope" "安装记录缺少 projectPath" >>"$tmp/skipped"
    continue
  fi
  if [ -n "$project" ] && [ ! -d "$project" ]; then
    # 变量后紧跟多字节字符必须花括号定界（${project}；）——bash 3.2 会把 UTF-8 首字节吞进变量名报 unbound
    printf '%s\x1f%s\x1f%s\n' "$id" "$scope" "项目目录不存在：${project}；若 marketplace 已无此插件，手删 ~/.claude/plugins/installed_plugins.json 中 ${id} 条目" >>"$tmp/skipped"
    continue
  fi
  printf '%s\x1f%s\x1f%s\x1f%s\x1f%s\n' "${project:-"~user"}" "$id" "$scope" "$project" "$version" >>"$tmp/plan"
done <"$tmp/entries.tsv"

if [ ! -s "$tmp/plan" ] && [ ! -s "$tmp/skipped" ]; then
  echo "没有匹配的已安装插件（marketplace: $MARKETPLACE）"
  exit 0
fi

LC_ALL=C sort -t $'\x1f' -k1,1 -k2,2 "$tmp/plan" >"$tmp/plan.sorted"
total=$(wc -l <"$tmp/plan.sorted" | tr -d ' ')
if [ "$dry" -eq 1 ]; then
  echo "计划更新 $total 处安装（dry-run，不执行）："
else
  echo "执行更新 $total 处安装："
fi

updated=0
uptodate=0
failed=0
stale=0
group=""
while IFS=$'\x1f' read -r sortkey id scope project version; do
  name=${id%%@*}
  if [ "$sortkey" != "$group" ]; then
    group=$sortkey
    if [ "$sortkey" = "~user" ]; then
      echo ""
      echo "user scope（全局）"
    else
      echo ""
      echo "$project"
    fi
  fi

  if [ "$dry" -eq 1 ]; then
    printf '  -  %-18s[%-7s] 当前 %s\n' "$name" "$scope" "$version"
    continue
  fi

  if [ "$scope" = "user" ]; then
    claude plugin update "$id" -y -s "$scope" --json >"$tmp/out.json" 2>/dev/null
    rc=$?
  else
    (cd "$project" && claude plugin update "$id" -y -s "$scope" --json) >"$tmp/out.json" 2>/dev/null
    rc=$?
  fi
  line=$(tail -n 1 "$tmp/out.json" 2>/dev/null)

  if [ "$(jq -r '.outcome // empty' <<<"$line" 2>/dev/null)" = "ok" ]; then
    if [ "$(jq -r '.updateOutcome // "updated"' <<<"$line")" = "up_to_date" ]; then
      uptodate=$((uptodate + 1))
      printf '  ·  %-18s[%-7s] 已是 %s\n' "$name" "$scope" "$(jq -r '.newVersion // "?"' <<<"$line")"
    else
      updated=$((updated + 1))
      printf '  ✔  %-18s[%-7s] %s → %s\n' "$name" "$scope" \
        "$(jq -r '.oldVersion // "?"' <<<"$line")" "$(jq -r '.newVersion // "?"' <<<"$line")"
    fi
  else
    msg=$(jq -r '.message // empty' <<<"$line" 2>/dev/null)
    if [ "$(jq -r '.failureCode // empty' <<<"$line" 2>/dev/null)" = "not_found" ]; then
      # marketplace 已无此插件（僵尸安装记录）：不算更新失败，按登记的安装位置就地清理
      # （project/local scope 的 CLI 按当前目录定位项目，必须在其 projectPath 下执行才命中）
      stale=$((stale + 1))
      cleaned=0
      if [ "$scope" = "user" ]; then
        if claude plugin uninstall "$id" -s "$scope" >/dev/null 2>&1; then cleaned=1; fi
      elif [ -n "$project" ] && [ -d "$project" ]; then
        if (cd "$project" && claude plugin uninstall "$id" -s "$scope") >/dev/null 2>&1; then cleaned=1; fi
      fi
      if [ "$cleaned" -eq 1 ]; then
        printf '  ✔  %-18s[%-7s] marketplace 已无此插件，残留安装已清理\n' "$name" "$scope"
      else
        printf '  ⊘  %-18s[%-7s] marketplace 已无此插件，自动清理失败；手动跑：cd %s && claude plugin uninstall %s -s %s\n' \
          "$name" "$scope" "${project:-.}" "$id" "$scope"
      fi
    else
      failed=$((failed + 1))
      [ -n "$msg" ] || msg="exit $rc"
      printf '  ✘  %-18s[%-7s] 失败：%s\n' "$name" "$scope" "$msg"
    fi
  fi
done <"$tmp/plan.sorted"

if [ "$dry" -eq 1 ]; then
  if [ -s "$tmp/skipped" ]; then
    echo ""
    echo "跳过："
    while IFS=$'\x1f' read -r id scope reason; do
      printf '  ⊘  %-18s[%-7s] %s\n' "${id%%@*}" "$scope" "$reason"
    done <"$tmp/skipped"
  fi
  exit 0
fi

skipped=0
if [ -s "$tmp/skipped" ]; then
  echo ""
  echo "跳过："
  while IFS=$'\x1f' read -r id scope reason; do
    skipped=$((skipped + 1))
    printf '  ⊘  %-18s[%-7s] %s\n' "${id%%@*}" "$scope" "$reason"
  done <"$tmp/skipped"
fi

echo ""
echo "合计：更新 $updated · 已最新 $uptodate · 失效 $stale · 失败 $failed · 跳过 $skipped"
if [ "$updated" -gt 0 ]; then
  echo "⚠ 改动需重启 Claude Code 才生效"
fi
[ "$failed" -eq 0 ]