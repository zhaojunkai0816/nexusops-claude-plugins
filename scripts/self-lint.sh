#!/usr/bin/env bash
# self-lint.sh —— 本仓格式与通用 lint 硬门（eslint → prettier --check → ruff check + ruff format --check → nexusops-plugins md --check）。
#
# 本仓吃自己的狗粮：.mjs 走 eslint（recommended + jsdoc 注释门）+ prettier，
# .py 走 ruff（E/F + pydocstyle D，口径与 python:python-quality-gates 的消费项目基线一致），
# .md 走 nexusops-plugins md --check（语法层：空白/标题/列表/引用/fence，内容层归 skills 三脚本与 repo-lint）。
# 四步任一失败 exit 1；工具缺失同样 exit 1 并给装机指引（硬门，不降级放行）。
# 装机：仓库根 npm install（eslint/prettier devDeps）+ uv（uvx 拉 ruff，版本 pin 见下）+ Node ≥ 24，见 PREREQUISITES.md。
set -uo pipefail

die() {
  echo "✖ $*" >&2
  exit 1
}

root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"

# 1) eslint：优先仓库根 devDeps（npm install 产物），其次 PATH
eslint_bin="$root/node_modules/.bin/eslint"
if [ ! -x "$eslint_bin" ]; then
  eslint_bin="$(command -v eslint || true)"
fi
[ -n "$eslint_bin" ] ||
  die "eslint 未安装——先在仓库根 npm install（devDeps 见 package.json），见 PREREQUISITES.md"
(cd "$root" && "$eslint_bin" "plugins/**/*.mjs") || exit 1

# 2) prettier --check（格式差异按提示跑 npm run format）
prettier_bin="$root/node_modules/.bin/prettier"
if [ ! -x "$prettier_bin" ]; then
  prettier_bin="$(command -v prettier || true)"
fi
[ -n "$prettier_bin" ] ||
  die "prettier 未安装——先在仓库根 npm install（devDeps 见 package.json），见 PREREQUISITES.md"
(cd "$root" && "$prettier_bin" --check "plugins/**/*.mjs") || exit 1

# 3) ruff：优先 uvx 固定版本（与 ruff.toml 同口径），其次 PATH 的 ruff
RUFF_PIN="0.17.5"
if command -v uvx >/dev/null 2>&1; then
  ruff_cmd=(uvx "ruff@${RUFF_PIN}")
elif command -v ruff >/dev/null 2>&1; then
  ruff_cmd=(ruff)
else
  die "ruff 不可用——安装 uv（https://docs.astral.sh/uv/）后 uvx 自动拉 ruff@${RUFF_PIN}，见 PREREQUISITES.md"
fi
(cd "$root" && "${ruff_cmd[@]}" check . && "${ruff_cmd[@]}" format --check .) || exit 1

# 4) md：md 语法层门禁（nexusops-plugins md，--check 只查不改；第三方快照与收录插件自动隔离）
# gitignore 的根文件（MEMORY.md）在 worktree 里不存在——只检查在场的路径
rules_bin="${NEXUSOPS_RULES_BIN:-}"
[ -n "$rules_bin" ] || rules_bin="$(command -v nexusops-plugins 2>/dev/null || true)"
[ -n "$rules_bin" ] ||
  die "nexusops-plugins 不可用——先装团队 CLI（≥ 0.2.0，含 md 命令），见 PREREQUISITES.md"
"$rules_bin" md --help >/dev/null 2>&1 ||
  die "nexusops-plugins 版本过旧——需 ≥ 0.2.0（含 md 命令），见 PREREQUISITES.md"
md_targets="plugins docs README.md"
[ -f AGENTS.md ] && md_targets="$md_targets AGENTS.md"
[ -f MEMORY.md ] && md_targets="$md_targets MEMORY.md"
# shellcheck disable=SC2086
(cd "$root" && "$rules_bin" md --check $md_targets --exclude docs/references) || exit 1