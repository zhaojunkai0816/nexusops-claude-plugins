#!/usr/bin/env bash
# update-plugins.sh —— 一键更新本机已安装的 nexusops 插件（覆盖 user / project / local 三处 scope）。
#
# marketplace 源内容变化后，每一处安装各自记录版本号，需逐条执行 `claude plugin update`；
# 本脚本从 `claude plugin list --json` 枚举已安装项并逐条更新。project / local scope
# 固定在其所属项目目录下执行（claude 按当前目录定位项目），跨项目安装也能一次刷完。
#
# 用法（任意目录执行均可）：
#   bash scripts/update-plugins.sh                    # 全部已安装插件（所有项目 / 所有 scope）
#   bash scripts/update-plugins.sh better-project agile-dev    # 只更新指定插件
#   bash scripts/update-plugins.sh --current          # 只更新当前项目的 project/local + user scope
#   bash scripts/update-plugins.sh --scope user       # 只更新指定 scope（可重复）
#   bash scripts/update-plugins.sh --project <path>   # 只更新指定项目下的 project/local 安装
#   bash scripts/update-plugins.sh --prune-disabled   # 不更新，只清理装而未启用的安装（配合 --dry-run 预览）
#   bash scripts/update-plugins.sh --dry-run          # 只打印更新计划，不执行
#
# 项目目录已删除的失效安装记录：直接摘除 installed_plugins.json 对应条目（dry-run 只提示）。
# --prune-disabled 判定口径：enabled 由 claude 按当前目录合并计算，必须到安装记录所属项目目录里问；
# project/local 记录在其项目目录未启用（enabled=false）即删；user 记录服务所有项目，
# 仅当用户级 settings.json 显式 false 且所有已知项目目录都不启用才删。
# 退出码：0 全部成功（已是最新也算成功）；1 存在更新失败或环境缺失（claude / jq 不可用）。
set -uo pipefail

MARKETPLACE="nexusops-plugins"
names=()
scopes=()
projects=()
current=0
dry=0
refresh=1
prune_disabled=0

usage() {
  sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'
}

die() {
  echo "[FAIL] $*" >&2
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

# 已安装插件的记录文件：项目目录被删后 CLI 无法在该目录定位 project/local 安装，
# `claude plugin uninstall` 用不了，只能直接精确摘除对应记录。
INSTALLED_JSON="${CLAUDE_CONFIG_DIR:-${HOME}/.claude}/plugins/installed_plugins.json"

# prune_stale_record <id> <scope> <projectPath>
# 从 installed_plugins.json 摘除一条（同 id + scope + projectPath）安装记录，原子替换写回。
# 返回 0 = 记录已不存在或清理成功；1 = 清理失败（文件不可写 / jq 解析失败）。
prune_stale_record() {
  local id=$1 scope=$2 project=$3 out
  [ -f "$INSTALLED_JSON" ] || return 0
  out=$(mktemp "${INSTALLED_JSON}.XXXXXX" 2>/dev/null) || return 1
  if ! jq --arg id "$id" --arg scope "$scope" --arg pp "$project" '
        .plugins |=
          (if has($id) then
             .[$id] |= [ .[] | select((.scope // "") != $scope or ((.projectPath // "") != $pp)) ]
             | if (.[$id] | length) == 0 then del(.[$id]) else . end
           else . end)
      ' "$INSTALLED_JSON" >"$out" 2>/dev/null; then
    rm -f "$out"
    return 1
  fi
  if ! mv -f "$out" "$INSTALLED_JSON" 2>/dev/null; then
    rm -f "$out"
    return 1
  fi
  return 0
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
    --prune-disabled)
      prune_disabled=1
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

command -v claude >/dev/null 2>&1 || die "claude CLI 不可用——先安装 / 升级 Claude Code"
command -v jq >/dev/null 2>&1 || die "jq 未安装——brew install jq"

if [ "$refresh" -eq 1 ]; then
  printf '== 刷新 marketplace %s … ' "$MARKETPLACE"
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
: >"$tmp/pruned"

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
    if [ "$dry" -eq 1 ]; then
      printf '%s\x1f%s\x1f%s\n' "$id" "$scope" "项目目录不存在：${project}（dry-run，将清理残留安装记录）" >>"$tmp/skipped"
    elif prune_stale_record "$id" "$scope" "$project"; then
      printf '%s\x1f%s\x1f%s\n' "$id" "$scope" "$project" >>"$tmp/pruned"
    else
      printf '%s\x1f%s\x1f%s\n' "$id" "$scope" "项目目录不存在：${project}；自动清理失败，手删 ~/.claude/plugins/installed_plugins.json 中 ${id}（projectPath 为 ${project}）条目" >>"$tmp/skipped"
    fi
    continue
  fi
  printf '%s\x1f%s\x1f%s\x1f%s\x1f%s\n' "${project:-"~user"}" "$id" "$scope" "$project" "$version" >>"$tmp/plan"
done <"$tmp/entries.tsv"

if [ ! -s "$tmp/plan" ] && [ ! -s "$tmp/skipped" ] && [ ! -s "$tmp/pruned" ]; then
  echo "没有匹配的已安装插件（marketplace: $MARKETPLACE）"
  exit 0
fi

LC_ALL=C sort -t $'\x1f' -k1,1 -k2,2 "$tmp/plan" >"$tmp/plan.sorted"
total=$(wc -l <"$tmp/plan.sorted" | tr -d ' ')
if [ "$total" -gt 0 ]; then
  if [ "$prune_disabled" -eq 1 ]; then
    if [ "$dry" -eq 1 ]; then
      echo "扫描 $total 处安装，判定装而未启用（dry-run，不删除）："
    else
      echo "扫描 $total 处安装，清理其中装而未启用的："
    fi
  elif [ "$dry" -eq 1 ]; then
    echo "计划更新 $total 处安装（dry-run，不执行）："
  else
    echo "执行更新 $total 处安装："
  fi
fi

if [ "$prune_disabled" -eq 1 ]; then
  # enabled 由 claude 按当前目录合并计算——逐个项目目录采集一次启用状态（JSONL：[目录, 插件id, enabled]）
  USER_SETTINGS="${CLAUDE_CONFIG_DIR:-${HOME}/.claude}/settings.json"
  : >"$tmp/cwdmaps"
  : >"$tmp/userenabled"
  if [ -f "$USER_SETTINGS" ]; then
    jq -r '.enabledPlugins // {} | to_entries[] | select(.value == true) | .key' \
      "$USER_SETTINGS" >"$tmp/userenabled" 2>/dev/null || : >"$tmp/userenabled"
  fi
  cut -d $'\x1f' -f1 "$tmp/plan.sorted" | grep -v '^~user$' | sort -u >"$tmp/dirs"
  while IFS= read -r d; do
    [ -n "$d" ] || continue
    (cd "$d" && claude plugin list --json) >"$tmp/cwd.json" 2>/dev/null || continue
    jq -r --arg d "$d" '.[] | [$d, .id, ((.enabled // false) | tostring)] | @json' "$tmp/cwd.json" >>"$tmp/cwdmaps"
  done <"$tmp/dirs"

  removed=0
  kept=0
  prune_failed=0
  group=""
  while IFS=$'\x1f' read -r sortkey id scope project version; do
    name=${id%%@*}
    if [ "$sortkey" != "$group" ]; then
      group=$sortkey
      echo ""
      if [ "$sortkey" = "~user" ]; then
        echo "user scope（全局）"
      else
        echo "$project"
      fi
    fi
    alive=0
    note=""
    if [ "$scope" = "user" ]; then
      # user 安装服务所有项目：用户级显式 true 或任一已知项目目录启用都算在用
      if grep -qxF "$id" "$tmp/userenabled" 2>/dev/null \
        || [ -n "$(jq -r --arg id "$id" 'select(.[1] == $id and .[2] == "true") | .[1]' "$tmp/cwdmaps" 2>/dev/null | head -n 1)" ]; then
        alive=1
      fi
    else
      status=$(jq -r --arg d "$project" --arg id "$id" 'select(.[0] == $d and .[1] == $id) | .[2]' "$tmp/cwdmaps" 2>/dev/null | head -n 1)
      if [ "$status" = "true" ]; then
        alive=1
      elif [ -z "$status" ]; then
        # 该目录没采到启用状态（claude 调用失败）：宁保留不误删
        alive=1
        note="无法评估启用状态，跳过"
      fi
    fi
    if [ "$alive" -eq 1 ]; then
      kept=$((kept + 1))
      printf '  %-6s %-18s[%-7s] %s\n' "NOTE" "$name" "$scope" "${note:-启用中，保留}"
      continue
    fi
    if [ "$dry" -eq 1 ]; then
      printf '  %-6s %-18s[%-7s] 装而未启用（dry-run，将删除）\n' "NOTE" "$name" "$scope"
      continue
    fi
    if [ "$scope" = "user" ]; then
      claude plugin uninstall "$id" -s user -y --json >/dev/null 2>&1 </dev/null
      rc=$?
    else
      (cd "$project" && claude plugin uninstall "$id" -s "$scope" -y --json) >/dev/null 2>&1 </dev/null
      rc=$?
    fi
    if [ "$rc" -eq 0 ]; then
      removed=$((removed + 1))
      printf '  %-6s %-18s[%-7s] 装而未启用，已删除\n' "PASS" "$name" "$scope"
    else
      prune_failed=$((prune_failed + 1))
      printf '  %-6s %-18s[%-7s] 删除失败（exit %d）；手动跑：cd %s && claude plugin uninstall %s -s %s -y\n' \
        "FAIL" "$name" "$scope" "$rc" "${project:-.}" "$id" "$scope"
    fi
  done <"$tmp/plan.sorted"

  if [ -s "$tmp/pruned" ]; then
    echo ""
    echo "清理失效安装记录（项目目录已不存在）："
    while IFS=$'\x1f' read -r id scope project; do
      printf '  %-6s %-18s[%-7s] 已清理（%s）\n' "PASS" "${id%%@*}" "$scope" "$project"
    done <"$tmp/pruned"
  fi
  if [ -s "$tmp/skipped" ]; then
    echo ""
    echo "跳过："
    while IFS=$'\x1f' read -r id scope reason; do
      printf '  %-6s %-18s[%-7s] %s\n' "NOTE" "${id%%@*}" "$scope" "$reason"
    done <"$tmp/skipped"
  fi
  echo ""
  echo "合计：删除 $removed · 保留 $kept · 失败 $prune_failed"
  exit 0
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
    printf '  %-6s %-18s[%-7s] 当前 %s\n' "PLAN" "$name" "$scope" "$version"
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
      printf '  %-6s %-18s[%-7s] 已是 %s\n' "NOTE" "$name" "$scope" "$(jq -r '.newVersion // "?"' <<<"$line")"
    else
      updated=$((updated + 1))
      printf '  %-6s %-18s[%-7s] %s → %s\n' "PASS" "$name" "$scope" \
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
        printf '  %-6s %-18s[%-7s] marketplace 已无此插件，残留安装已清理\n' "PASS" "$name" "$scope"
      else
        printf '  %-6s %-18s[%-7s] marketplace 已无此插件，自动清理失败；手动跑：cd %s && claude plugin uninstall %s -s %s\n' \
          "FAIL" "$name" "$scope" "${project:-.}" "$id" "$scope"
      fi
    else
      failed=$((failed + 1))
      [ -n "$msg" ] || msg="exit $rc"
      printf '  %-6s %-18s[%-7s] 失败：%s\n' "FAIL" "$name" "$scope" "$msg"
    fi
  fi
done <"$tmp/plan.sorted"

pruned_count=0
if [ -s "$tmp/pruned" ]; then
  echo ""
  echo "清理失效安装记录（项目目录已不存在）："
  while IFS=$'\x1f' read -r id scope project; do
    pruned_count=$((pruned_count + 1))
    printf '  %-6s %-18s[%-7s] 已清理（%s）\n' "PASS" "${id%%@*}" "$scope" "$project"
  done <"$tmp/pruned"
fi

if [ "$dry" -eq 1 ]; then
  if [ -s "$tmp/skipped" ]; then
    echo ""
    echo "跳过："
    while IFS=$'\x1f' read -r id scope reason; do
      printf '  %-6s %-18s[%-7s] %s\n' "NOTE" "${id%%@*}" "$scope" "$reason"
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
    printf '  %-6s %-18s[%-7s] %s\n' "NOTE" "${id%%@*}" "$scope" "$reason"
  done <"$tmp/skipped"
fi

echo ""
echo "合计：更新 $updated · 已最新 $uptodate · 失效 $((stale + pruned_count)) · 失败 $failed · 跳过 $skipped"
if [ "$updated" -gt 0 ]; then
  echo "[WARN] 改动需重启 Claude Code 才生效"
fi
[ "$failed" -eq 0 ]