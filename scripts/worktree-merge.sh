#!/usr/bin/env bash
# worktree-merge.sh —— 把隔离 worktree 的分支合回主工作区的集成分支。
#
# 主工作区是集成检出（模型：写文件前先派生 worktree，主工作区保持干净），所以本脚本
# 要求主工作区干净才合并；不干净时列出阻塞文件并退出，不做 stash、不 --force。
# 合并期间用 common git dir 下的锁串行化，避免两个会话同时归并。
#
# 用法:
#   bash scripts/worktree-merge.sh <分支> [--main <主工作区路径>]
#   bash scripts/worktree-merge.sh -h
#
# 退出码: 0 已合入；1 阻塞（主工作区脏 / 分支不存在 / 冲突 / 合并锁被占）；2 用法错误。
set -euo pipefail

usage() {
  cat <<'EOF'
用法: bash scripts/worktree-merge.sh <分支> [--main <主工作区路径>]

  <分支>                要合回集成分支的工作树分支（如 session-d57cf133-worktree-naming）
  --main <路径>         指定主工作区（默认取 git worktree list 的第一条，即主检出）

要求主工作区干净；脏、分支不存在、冲突或合并锁被占时退出 1。
退出码: 0 已合入；1 阻塞；2 用法错误。
EOF
}

branch=""
main_root=""
while [ $# -gt 0 ]; do
  case "$1" in
    -h | --help)
      usage
      exit 0
      ;;
    --main)
      if [ $# -lt 2 ] || [ -z "$2" ]; then
        echo "[FAIL] --main 需要一个路径" >&2
        exit 2
      fi
      main_root="$2"
      shift 2
      ;;
    -*)
      echo "[FAIL] 未知参数：$1" >&2
      usage >&2
      exit 2
      ;;
    *)
      if [ -n "$branch" ]; then
        echo "[FAIL] 只能指定一个分支" >&2
        exit 2
      fi
      branch="$1"
      shift
      ;;
  esac
done

if [ -z "$branch" ]; then
  usage >&2
  exit 2
fi

git rev-parse --is-inside-work-tree >/dev/null 2>&1 || {
  echo "[FAIL] 当前目录不在 git 仓库内" >&2
  exit 1
}

if [ -z "$main_root" ]; then
  # git worktree list 的第一条永远是主检出
  while IFS= read -r line; do
    case "$line" in
      worktree\ *)
        main_root="${line#worktree }"
        break
        ;;
    esac
  done < <(git worktree list --porcelain)
fi

if [ -z "$main_root" ] || [ ! -d "$main_root" ]; then
  echo "[FAIL] 找不到主工作区，用 --main 指定" >&2
  exit 1
fi

target_branch="$(git -C "$main_root" symbolic-ref --quiet --short HEAD)" || {
  echo "[FAIL] 主工作区处于 detached HEAD，先切回集成分支" >&2
  exit 1
}

git -C "$main_root" rev-parse --verify --quiet "$branch^{commit}" >/dev/null || {
  echo "[FAIL] 分支不存在：$branch" >&2
  exit 1
}

dirty="$(git -C "$main_root" status --porcelain)"
if [ -n "$dirty" ]; then
  echo "[FAIL] 主工作区不干净，不做合并。以下文件阻塞：" >&2
  printf '%s\n' "$dirty" | sed 's/^/  /' >&2
  echo "下一步：让占用主工作区的会话提交或迁到 worktree（stash 走唯一标记 + apply，不用 pop），再重跑。" >&2
  exit 1
fi

common_dir="$(git -C "$main_root" rev-parse --git-common-dir)"
case "$common_dir" in
  /*) ;;
  *) common_dir="$main_root/$common_dir" ;;
esac
lock="$common_dir/nexusops-merge.lock"
if ! mkdir "$lock" 2>/dev/null; then
  echo "[FAIL] 另一会话正在合并（锁：${lock}）。稍后重试；确认无进程后手动 rmdir。" >&2
  exit 1
fi
cleanup() { rmdir "$lock" 2>/dev/null || true; }
trap cleanup EXIT INT TERM

echo "合并 ${branch} → ${target_branch}（主工作区 ${main_root}）"
if ! git -C "$main_root" merge --no-ff "$branch" -m "merge: 合入 $branch"; then
  conflicted="$(git -C "$main_root" diff --name-only --diff-filter=U || true)"
  if git -C "$main_root" rev-parse -q --verify MERGE_HEAD >/dev/null 2>&1; then
    git -C "$main_root" merge --abort || true
  fi
  echo "[FAIL] 合并冲突，已回滚。冲突文件：" >&2
  if [ -n "$conflicted" ]; then
    printf '%s\n' "$conflicted" | sed 's/^/  /' >&2
  fi
  echo "下一步：在 worktree 内变基到 $target_branch 解决冲突后重跑；暂时合不了就在 .claude/todo/ 记 merge-pending。" >&2
  exit 1
fi

echo "[PASS] 已合入 $branch → $target_branch"
echo "下一步：git worktree remove <worktree路径> && git branch -d $branch"