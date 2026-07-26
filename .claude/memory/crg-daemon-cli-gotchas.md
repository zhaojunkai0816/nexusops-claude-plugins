---
name: crg-daemon-cli-gotchas
description: code-review-graph daemon CLI 两个陷阱——status 退出码恒 0、not running 含 running 子串；hook 脚本判断 daemon 是否运行必须解析输出内容
metadata:
  type: project
---

`code-review-graph daemon` CLI 有两个陷阱，写 hook 脚本/自动化判断 daemon 状态时必踩：

1. **`daemon status` 退出码恒为 0**——不论 daemon 是否运行，命令本身"成功输出了状态信息"就返回 0。不能靠 `if code-review-graph daemon status; then ...` 判断，未运行时也走"已在跑"分支，`daemon start` 永不触发。
2. **`not running` 包含 `running` 子串**——`daemon status` 未运行时输出 `Daemon:  not running`，`grep -q "running"` 会误匹配。必须锚定格式：`grep -qE "^Daemon:\s+running"`（匹配 `Daemon:  running`，冒号后紧跟 running，排除 `not running`）。

**Why:** 2026-07-26 给 CRG 加 SessionStart 自启 daemon hook（crg-auto-update 插件的 `hooks/scripts/crg-session-start.sh`），初版用 `if daemon status` 判断退出码、二版用 `grep -q "running"`，两版都错——daemon 停掉时脚本仍认为"已在跑"直接退出，start 永不触发。调试发现 `daemon status` 退出码恒 0 + `not running` 含 `running` 子串，改用 `grep -qE "^Daemon:\s+running"` 解析输出内容才修对。

**How to apply:**
- 任何判断 CRG daemon 是否运行的脚本，用 `code-review-graph daemon status 2>&1 | grep -qE "^Daemon:\s+running"`，**不要**靠退出码。
- `daemon start` 是异步的——fork 出 daemon 进程后立即返回，daemon 真正就绪需 1-2 秒；脚本跑完 `daemon start` 后若立即查 status 可能仍是 not running，等几秒才显示 running。
- `daemon start` 在已运行时退出码也是 0（但 stderr 有 "already running" 噪音），故先 status 判断再决定 start，避免刷屏。
- 参考实现：`plugins/crg-auto-update/hooks/scripts/crg-session-start.sh`。

关联 [[plugin-marketplace-git-source-install]]（crg-auto-update 插件安装机制）。
