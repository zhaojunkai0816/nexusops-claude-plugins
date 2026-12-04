#!/usr/bin/env bash
# crg-git-post-commit.sh —— git post-commit hook:提交后更新本仓库 CRG 图谱
#
# 装到各子仓库 .git/hooks/post-commit。提交哪个仓库,就对该仓库跑增量更新——
# code-review-graph update --skip-flows 在仓库根(cwd)自动检测当前仓库,不需 --repo。
#
# 设计要点:
# - 时点:commit 成功后触发,语义干净(提交了才更新,不预判未提交改动)。
# - 自动检测:git hook 执行时 cwd = 仓库根,update 不带 --repo 会自动认到当前仓库。
# - 失败静默:CLI 不在 PATH / update 报错都不阻塞 git commit(hook 失败不应影响提交)。
# - 日志:每次触发记一行 JSONL 到 <仓库根>/.claude/logs/code-review-graph/post-commit.jsonl
#   (整根 gitignore),记 ok/fail/timeout/cli-missing 与耗时——图谱是否随提交更新、
#   有没有超时,靠这份日志查。日志失败同样静默,不影响提交。
#
# 安装:见 install-git-hooks.sh(读 project.yaml 的 nexusops.code_review_graph 批量装到各仓库)。

set -uo pipefail

LOG_DIR="$PWD/.claude/logs/code-review-graph"
LOG_FILE="$LOG_DIR/post-commit.jsonl"

# 项目级日志整根 gitignore(幂等;失败静默)
ensure_log_dir() {
  mkdir -p "$LOG_DIR" 2>/dev/null || return 0
  if [ ! -f "$PWD/.claude/logs/.gitignore" ]; then
    printf '*\n!.gitignore\n' >"$PWD/.claude/logs/.gitignore" 2>/dev/null || true
  fi
}

# log_event <status> <ms>：追加一行 JSONL;任何失败静默,永不阻塞 commit
log_event() {
  ensure_log_dir
  local ts commit line
  ts=$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null) || ts='-'
  commit=$(git rev-parse --short HEAD 2>/dev/null) || commit='-'
  line=$(printf '{"ts":"%s","status":"%s","ms":%s,"commit":"%s"}' "$ts" "$1" "${2:-0}" "$commit")
  printf '%s\n' "$line" >>"$LOG_FILE" 2>/dev/null || true
}

# CLI 不在 PATH → 未装 CRG,记 cli-missing 后静默退出(不阻塞 commit)
if ! command -v code-review-graph >/dev/null 2>&1; then
  log_event cli-missing 0
  exit 0
fi

start_s=$(date +%s 2>/dev/null) || start_s=0

# 增量更新本仓库图谱。--skip-flows 只重解析签名+FTS(快,~0.2s),不重跑社区/流检测。
# stderr 重定向防刷屏;后台+watchdog 兜底 60s 超时——post-commit 是同步执行的,
# update 挂死(SQLite 锁竞争/大仓冷缓存)会卡住 git commit,必须兜底;超时同样静默。
# macOS 无 GNU timeout,用后台+轮询 kill 实现(兼容 BSD)。
code-review-graph update --skip-flows >/dev/null 2>&1 &
upd_pid=$!
(
  i=0
  while [ "$i" -lt 60 ]; do
    sleep 1
    kill -0 "$upd_pid" 2>/dev/null || exit 0
    i=$((i + 1))
  done
  kill -9 "$upd_pid" 2>/dev/null || true
  exit 0
) &
watchdog_pid=$!
wait "$upd_pid" 2>/dev/null
rc=$?
kill "$watchdog_pid" 2>/dev/null || true
wait "$watchdog_pid" 2>/dev/null || true

end_s=$(date +%s 2>/dev/null) || end_s=$start_s
elapsed=$((end_s - start_s))
ms=$((elapsed * 1000))

if [ "$rc" -eq 0 ]; then
  log_event ok "$ms"
elif [ "$elapsed" -ge 60 ]; then
  log_event timeout "$ms"
else
  log_event fail "$ms"
fi

exit 0
