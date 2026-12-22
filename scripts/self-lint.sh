#!/usr/bin/env bash
# self-lint.sh —— 本仓格式与通用 lint 硬门（eslint → prettier --check → ruff check + ruff format --check → nexusops-plugins md --check）。
#
# 本仓吃自己的狗粮：.mjs 走 eslint（recommended + jsdoc 注释门）+ prettier，
# .py 走 ruff（E/F + pydocstyle D，口径与 python:python-quality-gates 的消费项目基线一致），
# .md 走 nexusops-plugins md --check（语法层：空白/标题/列表/引用/fence，内容层归 skills 三脚本与 repo-lint）。
# 四步任一失败 exit 1；工具缺失同样 exit 1 并给装机指引（硬门，不降级放行）。
# 用法：bash scripts/self-lint.sh          全量（手动 / 全仓报告）
#       bash scripts/self-lint.sh --staged  只查本次暂存 .mjs（pre-commit 用，输出与提交成正比）
# 装机：仓库根 npm install（eslint/prettier devDeps）+ uv（uvx 拉 ruff，版本 pin 见下）+ Node ≥ 24，跑 scripts/setup.sh。
set -uo pipefail

die() {
  echo "[FAIL] $*" >&2
  exit 1
}

root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"

# 1-2) eslint + prettier 目标：默认全量；--staged 只取暂存区 .mjs（无则跳过，不扫存量告警）
eslint_bin="$root/node_modules/.bin/eslint"
if [ ! -x "$eslint_bin" ]; then
  eslint_bin="$(command -v eslint || true)"
fi
[ -n "$eslint_bin" ] ||
  die "eslint 未安装——先在仓库根 npm install（devDeps 见 package.json），或跑 scripts/setup.sh"

prettier_bin="$root/node_modules/.bin/prettier"
if [ ! -x "$prettier_bin" ]; then
  prettier_bin="$(command -v prettier || true)"
fi
[ -n "$prettier_bin" ] ||
  die "prettier 未安装——先在仓库根 npm install（devDeps 见 package.json），或跑 scripts/setup.sh"

mjs_targets=()
if [ "${1:-}" = "--staged" ]; then
  while IFS= read -r file; do
    case "$file" in
      plugins/*.mjs | scripts/*.mjs) mjs_targets+=("$file") ;;
    esac
  done < <(cd "$root" && git diff --cached --name-only --diff-filter=ACMR)
  [ ${#mjs_targets[@]} -gt 0 ] || echo "本次提交无 .mjs 改动，跳过 eslint / prettier"
else
  mjs_targets=("plugins/**/*.mjs" "scripts/**/*.mjs")
fi

if [ ${#mjs_targets[@]} -gt 0 ]; then
  # 紧凑报告器：每条一行 + 相对路径（默认真实路径 + 多行块太占 token）
  (cd "$root" && "$eslint_bin" --format "$root/scripts/eslint-compact-formatter.mjs" "${mjs_targets[@]}") || exit 1
  # 格式差异按提示跑 npm run format
  (cd "$root" && "$prettier_bin" --check "${mjs_targets[@]}") || exit 1
fi

# 3) ruff：优先 uvx 固定版本（与 ruff.toml 同口径），其次 PATH 的 ruff
# hook 进程不读交互式 shell 配置（PATH 常无 ~/.local/bin）——uv 的默认安装位也要兜底
RUFF_PIN="0.17.5"
if command -v uvx >/dev/null 2>&1; then
  ruff_cmd=(uvx "ruff@${RUFF_PIN}")
elif command -v ruff >/dev/null 2>&1; then
  ruff_cmd=(ruff)
elif [ -x "$HOME/.local/bin/uvx" ]; then
  ruff_cmd=("$HOME/.local/bin/uvx" "ruff@${RUFF_PIN}")
elif [ -x "$HOME/.cargo/bin/uvx" ]; then
  ruff_cmd=("$HOME/.cargo/bin/uvx" "ruff@${RUFF_PIN}")
else
  die "ruff 不可用——安装 uv（https://docs.astral.sh/uv/）后 uvx 自动拉 ruff@${RUFF_PIN}"
fi
(cd "$root" && "${ruff_cmd[@]}" check . && "${ruff_cmd[@]}" format --check .) || exit 1

# 4) md：md 语法层门禁（nexusops-plugins md，--check 只查不改；第三方快照与收录插件自动隔离）
# gitignore 的根文件（MEMORY.md）与未落盘的 docs 目录在 worktree / 精简检出里不存在——只检查在场的路径
rules_bin="${NEXUSOPS_RULES_BIN:-}"
[ -n "$rules_bin" ] || rules_bin="$(command -v nexusops-plugins 2>/dev/null || true)"
[ -n "$rules_bin" ] ||
  die "nexusops-plugins 不可用——先装团队 CLI（≥ 0.2.0，含 md 命令）"
"$rules_bin" md --help >/dev/null 2>&1 ||
  die "nexusops-plugins 版本过旧——需 ≥ 0.2.0（含 md 命令），升级团队 CLI"
md_targets="plugins README.md"
[ -d docs ] && md_targets="docs $md_targets"
[ -f AGENTS.md ] && md_targets="$md_targets AGENTS.md"
[ -f MEMORY.md ] && md_targets="$md_targets MEMORY.md"
# 成功时不回放逐文件 [PASS]（全仓约 600 行纯噪音），只留汇总；失败时原样输出诊断
# 新版 CLI 用 --quiet；旧版没有该开关（strict 解析会报错），用本地过滤兜底
md_quiet=""
"$rules_bin" md --help 2>/dev/null | grep -q -- '--quiet' && md_quiet="--quiet"
md_log="$(mktemp)"
# shellcheck disable=SC2086
if (cd "$root" && "$rules_bin" md --check $md_targets --exclude docs/references $md_quiet) >"$md_log" 2>&1; then
  grep -v -E '^\[PASS\] .*\.md$' "$md_log" || true
  rm -f "$md_log"
else
  cat "$md_log" >&2
  rm -f "$md_log"
  exit 1
fi