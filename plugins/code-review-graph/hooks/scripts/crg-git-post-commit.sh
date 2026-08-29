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
# - stderr 静默 + || true 兜底:不刷屏、不报错。
#
# 安装:见 install-git-hooks.sh(读 .claude/code-review-graph.yaml 批量装到各仓库)。

set -uo pipefail

# CLI 不在 PATH → 未装 CRG,静默退出(不阻塞 commit)
if ! command -v code-review-graph >/dev/null 2>&1; then
  exit 0
fi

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
wait "$upd_pid" 2>/dev/null || true
kill "$watchdog_pid" 2>/dev/null || true
wait "$watchdog_pid" 2>/dev/null || true

exit 0
