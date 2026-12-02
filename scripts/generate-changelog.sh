#!/usr/bin/env bash
# 生成/更新自研插件的 CHANGELOG.md —— 基于 git 历史与 plugin.json 版本轨迹重建各版本变更清单
#
# 用法: bash scripts/generate-changelog.sh [插件名 ...]
#       缺省 = 全部自研插件（plugins/ 下目录）；收录插件在 external_plugins/，跳过（版本跟上游）
# 出参: plugins/<name>/CHANGELOG.md 整文件重写；stdout 逐插件汇总「版本段数 / 条目数」
# 退出码: 0 成功；1 环境或参数问题（jq/git 缺失、插件目录不存在）
#
# 版本段切分规则:
#   - 以 plugin.json 的 version 在 git 历史中的每次变化为界，界前累积的提交归入新版本（含触发 bump 的提交本身）；
#   - 最后一个版本界之后的提交归入「未发布」；
#   - 插件改名继承链见 ancestors_of（祖先目录的提交与版本轨迹并入当前插件时间线）。
#   - 提交按 type 分四类：feat→新增 / fix→修复 / docs→文档 / 其余→变更；merge 提交不列条目（只作段界锚点）。
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
command -v jq >/dev/null 2>&1 || { echo "缺少 jq，先安装（brew install jq）" >&2; exit 1; }

# 插件改名继承链：当前插件 → 祖先目录（空格分隔；整体改名或并入，历史接续）
ancestors_of() {
  case "$1" in
    ainmm)             echo "project-rules" ;;
    java)              echo "java-coding junit" ;;
    react)             echo "react-coding" ;;
    autotest)          echo "pytest playwright" ;;
    code-review-graph) echo "crg-auto-update" ;;
    skills)            echo "skill-design" ;;
    jacoco)            echo "autotest-loop" ;;
    *)                 echo "" ;;
  esac
}

gen_one() {
  local plugin="$1"
  local ancestors
  ancestors=$(ancestors_of "$plugin")
  local -a dir_args=() json_paths=()
  dir_args+=("plugins/$plugin/")
  json_paths+=("plugins/$plugin/.claude-plugin/plugin.json")
  local a
  for a in $ancestors; do
    dir_args+=("plugins/$a/")
    json_paths+=("plugins/$a/.claude-plugin/plugin.json")
  done

  local evfile streamfile
  evfile=$(mktemp)
  streamfile=$(mktemp)

  # 版本事件：触碰任一 plugin.json 的提交（升序），读该提交树上的版本号，相邻同版本去重
  local vlog prev_ver="" sha d v p got
  vlog=$(git log --reverse --date=short --format='%H%x09%ad' -- "${json_paths[@]}")
  while IFS=$'\t' read -r sha d; do
    [ -n "$sha" ] || continue
    v=""; got=0
    for p in "${json_paths[@]}"; do
      if v=$(git show "$sha:$p" 2>/dev/null | jq -er '.version' 2>/dev/null); then got=1; break; fi
    done
    [ "$got" = 1 ] || continue
    if [ "$v" != "$prev_ver" ]; then
      printf 'B\t%s\t%s\n' "$sha" "$v" >> "$evfile"
      prev_ver="$v"
    fi
  done <<< "$vlog"

  # 版本事件流在前（awk 流式处理：先建版本表，再切提交流的段）+ 提交流（含 merge 作段界锚点）
  {
    cat "$evfile"
    git log --reverse --date=short --format='C%x09%H%x09%ad%x09%s' -- "${dir_args[@]}"
  } > "$streamfile"
  rm -f "$evfile"

  local outfile="plugins/$plugin/CHANGELOG.md"
  awk -v plugin="$plugin" -v ancestors="${ancestors// /、}" '
    BEGIN { FS = "\t"; pn = 0; nsec = 0 }
    $1 == "B" { bump[$2] = $3; next }
    $1 == "C" {
      sha = $2; dt = $3; s = $4
      if (s !~ /^Merge /) {
        t = "变更"; text = s
        if (match(text, /^[a-z]+(\([^)]*\))?: /)) {
          off = RLENGTH
          pre = substr(text, 1, RLENGTH - 2)
          if (match(pre, /^[a-z]+/)) t = substr(pre, 1, RLENGTH)
          text = substr(text, off + 1)
        }
        if (t == "feat") c = 1; else if (t == "fix") c = 2; else if (t == "docs") c = 3; else c = 4
        gsub(/[(（][0-9]+(\.[0-9]+){1,2}[)）]$/, "", text)
        gsub(/[ \t]+$/, "", text)  # 历史提交消息带尾随空格会漏进条目，过不了 md 门禁（0.8.4 两例）
        pn++; pcat[pn] = c; ptext[pn] = text
      }
      if (sha in bump) {
        nsec++
        secver[nsec] = bump[sha]; secdate[nsec] = dt
        cnt[nsec] = pn
        for (k = 1; k <= pn; k++) { scat[nsec, k] = pcat[k]; stext[nsec, k] = ptext[k] }
        pn = 0
      }
    }
    END {
      if (pn > 0) {
        nsec++
        secver[nsec] = ""; secdate[nsec] = ""
        cnt[nsec] = pn
        for (k = 1; k <= pn; k++) { scat[nsec, k] = pcat[k]; stext[nsec, k] = ptext[k] }
        pn = 0
      }
      print "# Changelog"
      print ""
      print "`" plugin "` 插件的版本变更记录，版本号与 [`plugin.json`](.claude-plugin/plugin.json) / [`marketplace.json`](../../.claude-plugin/marketplace.json) 同步；由 [`scripts/generate-changelog.sh`](../../scripts/generate-changelog.sh) 基于 git 历史生成，发版 bump 后重跑更新。"
      if (ancestors != "") {
        print ""
        print "本插件由 " ancestors " 演进而来，早期版本段包含其时期记录。"
      }
      catname[1] = "新增"; catname[2] = "修复"; catname[3] = "文档"; catname[4] = "变更"
      for (i = nsec; i >= 1; i--) {
        print ""
        if (secver[i] == "") print "## 未发布"
        else print "## " secver[i] " - " secdate[i]
        for (c = 1; c <= 4; c++) {
          first = 1
          for (k = 1; k <= cnt[i]; k++) {
            if (scat[i, k] != c) continue
            if (first) { print ""; print "### " catname[c]; print ""; first = 0 }
            print "- " stext[i, k]
          }
        }
      }
    }
  ' "$streamfile" > "$outfile"
  rm -f "$streamfile"

  local nsec nent
  nsec=$(grep -c '^## ' "$outfile" || true)
  nent=$(grep -c '^- ' "$outfile" || true)
  echo "$plugin: $nsec 个版本段 / $nent 条记录"
}

main() {
  local -a targets=()
  if [ $# -gt 0 ]; then
    local p
    for p in "$@"; do
      if [ -f "external_plugins/$p/upstream.json" ]; then
        echo "跳过 $p: 收录插件（external_plugins/），版本跟上游" >&2
        continue
      fi
      [ -d "plugins/$p" ] || { echo "自研插件目录不存在: plugins/$p" >&2; exit 1; }
      targets+=("$p")
    done
  else
    local d
    for d in plugins/*/; do
      targets+=("$(basename "$d")")
    done
  fi
  local p total=0
  for p in "${targets[@]}"; do
    if [ -f "plugins/$p/upstream.json" ]; then
      echo "跳过 $p: 收录插件（external_plugins/），版本跟上游"
      continue
    fi
    gen_one "$p"
    total=$((total + 1))
  done
  echo "完成：$total 个插件 CHANGELOG 已生成"
}

main "$@"
