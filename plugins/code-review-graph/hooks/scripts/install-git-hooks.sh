#!/usr/bin/env bash
# install-git-hooks.sh —— 把 crg-git-post-commit.sh 装到配置内各子仓库的 .git/hooks/post-commit
#
# 读 .claude/code-review-graph.yaml(multi: workspace_root+repos / single: repo_root),
# 对每个仓库:
#   1. 校验是 git 仓库(.git/hooks 目录存在)
#   2. 拷 crg-git-post-commit.sh 到 .git/hooks/post-commit
#   3. chmod +x
# 幂等:已存在则覆盖(确保是我们的版本)。只碰配置内仓库,不动其他项目。
# 保留其他 hook(pre-commit 等不动),只装/覆盖 post-commit。
#
# 确认:默认列出将装的仓库清单,等用户 y/n 确认才装;--yes 跳过确认(供 /code-review-graph:setup 非交互调)。
#
# 不建图:本安装器只装 hook,不跑 build。首次建图走 /code-review-graph:setup(register+build+装 hook)。
#
# 用法:在项目根(nexusops 工作区根)跑
#   bash <plugin>/hooks/scripts/install-git-hooks.sh          # 交互式,列清单等确认
#   bash <plugin>/hooks/scripts/install-git-hooks.sh --yes    # 跳过确认(非交互场景)

set -uo pipefail

# 解析参数:--yes 跳过确认
ASSUME_YES=0
for arg in "$@"; do
  case "$arg" in
    --yes|-y) ASSUME_YES=1 ;;
    -h|--help)
      echo "用法: install-git-hooks.sh [--yes]"
      echo "  --yes  跳过确认,直接装(供 /code-review-graph:setup 等非交互场景)"
      exit 0 ;;
  esac
done

# 脚本自身目录(定位 hook 模板)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HOOK_TEMPLATE="$SCRIPT_DIR/crg-git-post-commit.sh"

# 配置文件:优先当前 cwd 的 .claude/code-review-graph.yaml
CONFIG_FILE=".claude/code-review-graph.yaml"

# 颜色(终端友好)
GREEN="\033[32m"
RED="\033[31m"
YELLOW="\033[33m"
CYAN="\033[36m"
RESET="\033[0m"

# hook 模板必须存在
if [[ ! -f "$HOOK_TEMPLATE" ]]; then
  echo -e "${RED}✗ 找不到 hook 模板: $HOOK_TEMPLATE${RESET}"
  exit 1
fi

# 配置必须存在
if [[ ! -f "$CONFIG_FILE" ]]; then
  echo -e "${RED}✗ 配置文件不存在: $CONFIG_FILE${RESET}"
  echo "  请先在项目根建 .claude/code-review-graph.yaml(见插件 README)"
  exit 1
fi

# Python 解析 YAML:输出 mode / workspace_root / repo_root,其后 repos 多行
# 解释器解析链:python3(macOS/Linux)→ python/py(Windows;Windows 无 python3 常名)
# 逐个 --version 探测:跳过 WindowsApps 的 python 商店 stub(退出码非 0)
PY_BIN=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" --version >/dev/null 2>&1; then
    PY_BIN="$cand"
    break
  fi
done
if [[ -z "$PY_BIN" ]]; then
  echo -e "${RED}✗ 未找到 python(需 python3/python/py 任一在 PATH)${RESET}"
  exit 1
fi
PARSED=$("$PY_BIN" -c "
import yaml, sys
try:
    c = yaml.safe_load(open('$CONFIG_FILE'))
except Exception as e:
    sys.stderr.write(str(e))
    sys.exit(1)
if not c or c.get('enabled') is not True:
    sys.exit(1)
print(c.get('mode', ''))
print(c.get('workspace_root', '') or '')
print(c.get('repo_root', '') or '')
for r in (c.get('repos') or []):
    print(r)
" 2>/dev/null) || {
  echo -e "${RED}✗ 解析配置失败(检查 YAML 语法 / enabled: true)${RESET}"
  exit 1
}

MODE=$(echo "$PARSED" | sed -n '1p')
WORKSPACE_ROOT=$(echo "$PARSED" | sed -n '2p')
REPO_ROOT=$(echo "$PARSED" | sed -n '3p')
REPOS=$(echo "$PARSED" | sed -n '4,$p')

# 按模式收集要装的仓库路径
declare -a TARGETS=()
if [[ "$MODE" == "single" ]]; then
  [[ -n "$REPO_ROOT" ]] && TARGETS+=("${REPO_ROOT%/}")
elif [[ "$MODE" == "multi" ]]; then
  if [[ -z "$WORKSPACE_ROOT" ]]; then
    echo -e "${RED}✗ multi 模式缺 workspace_root${RESET}"
    exit 1
  fi
  WORKSPACE_ROOT="${WORKSPACE_ROOT%/}"
  while IFS= read -r repo_name; do
    [[ -z "$repo_name" ]] && continue
    TARGETS+=("$WORKSPACE_ROOT/$repo_name")
  done <<< "$REPOS"
else
  echo -e "${RED}✗ 未知 mode: $MODE(应为 single|multi)${RESET}"
  exit 1
fi

if [[ ${#TARGETS[@]} -eq 0 ]]; then
  echo -e "${YELLOW}⚠ 配置里没有仓库${RESET}"
  exit 0
fi

echo "模式: $MODE,将装 hook 到 ${#TARGETS[@]} 个仓库:"
echo ""
for i in "${!TARGETS[@]}"; do
  repo="${TARGETS[$i]}"
  num=$((i + 1))
  # 标注是否已是 git 仓库 + 是否已有 post-commit(覆盖提示)
  if [[ ! -d "$repo/.git/hooks" ]]; then
    echo -e "  $num. ${repo} ${YELLOW}(非 git 仓库,将跳过)${RESET}"
  elif [[ -f "$repo/.git/hooks/post-commit" ]]; then
    echo -e "  $num. ${repo} ${CYAN}(已有 post-commit,将覆盖为本插件版本)${RESET}"
  else
    echo -e "  $num. ${repo} ${GREEN}(新装)${RESET}"
  fi
done
echo ""

# 非交互或非 tty 时跳过确认;--yes 也跳过
if [[ $ASSUME_YES -eq 1 ]]; then
  echo -e "${CYAN}--yes 已传,跳过确认${RESET}"
else
  if [[ ! -t 0 ]]; then
    echo -e "${YELLOW}⚠ 非交互终端(stdin 非 tty),未装。手动跑请去掉管道;或在 /code-review-graph:setup 里用 --yes。${RESET}"
    exit 1
  fi
  read -rp "确认装 hook 到以上 ${#TARGETS[@]} 个仓库? [y/N] " confirm
  if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "已取消"
    exit 0
  fi
fi

echo ""
OK=0
FAIL=0
for repo in "${TARGETS[@]}"; do
  hooks_dir="$repo/.git/hooks"
  if [[ ! -d "$hooks_dir" ]]; then
    echo -e "${YELLOW}⚠ $repo: 非 git 仓库(无 .git/hooks),跳过${RESET}"
    FAIL=$((FAIL + 1))
    continue
  fi
  target="$hooks_dir/post-commit"
  # 已有且非本插件版本的 post-commit → 先备份再覆盖(用户自定义 hook 不可再生,直接覆盖即丢失)
  # 本插件版本判定同 doctor:内容含 code-review-graph update --skip-flows
  if [[ -f "$target" ]] && ! grep -q 'code-review-graph update --skip-flows' "$target" 2>/dev/null; then
    bak="${target}.bak.$(date +%Y%m%d%H%M%S)"
    if cp "$target" "$bak" 2>/dev/null; then
      echo -e "  ${YELLOW}↳ 已有自定义 post-commit,已备份: $(basename "$bak")${RESET}"
    else
      echo -e "${RED}✗ $repo: 备份已有 post-commit 失败,跳过(不覆盖)${RESET}"
      FAIL=$((FAIL + 1))
      continue
    fi
  fi
  if cp "$HOOK_TEMPLATE" "$target" 2>/dev/null && chmod +x "$target" 2>/dev/null; then
    echo -e "${GREEN}✓ ${repo}${RESET} → $target"
    OK=$((OK + 1))
  else
    echo -e "${RED}✗ $repo: 拷贝/赋权失败${RESET}"
    FAIL=$((FAIL + 1))
  fi
done

echo ""
echo "完成:成功 $OK,失败/跳过 $FAIL"

# 若有失败,退出码非 0
if [[ $FAIL -gt 0 ]]; then
  exit 1
fi
exit 0
