# agile-dev 交付台账与并行调度（决策记录）

> 2026-11-06 记录，2026-11-10 拍板并实施（agile-dev 1.29.0）。本文件只剩未启用项的判据，已落内容见插件。
>
> - **L1 已落**：`batch-splitting.md` 的 `tasks.md` 改「计划 + 状态同表」（固定列 + 逐单元回写），`director.md` 加状态恢复与续接提示。
> - **并行已落（同工作树波次）**：依赖波次（契约/共享基建第 0 波串行先行）+ 写集不相交判据 + 同波 developer ≤3 + 评审并行 + 构建 Gate/提交串行；`design` 的 PM 脑暴与独立 feature 评审并行。
> - **git worktree 隔离否决**：子代理 worktree 从 `origin/HEAD` 起（丢契约基线提交）、返工态不跨派发保留、`<repo>/.claude/worktrees/` 在仓内污染 Java 多模块 Maven reactor、前端需每个 worktree 重装依赖。
> - **L2（`ledger.py` 脚本台账）暂不建**：状态由 `tasks.md` + git 兜住；启用判据见下。
> - **L3/L4 不做**：并行已由同树波次覆盖；常驻服务无场景。

## L2 启用判据（满足任一再评估）

- 出现两批任务同时改同一批文件，或需要显式 owner/接管语义。
- `tasks.md` 逐单元回写在真实大批量任务里反复漏写，靠 prompt 兜不住（需要脚本强制不变量）。
- 心跳超时接管、跨会话并发写同一单元的协调成为真实需求。

## 明确不做

- 常驻守护进程（agent 是一次性调用，返回值即交接）。
- 独立 CLI 包（无第二个非 Claude Code 消费者）。
- workflow 脚本编排（入口 command 编排即可）。
- hook 参与状态机（hook 静默 + 事件不完整）。
- git worktree 隔离并行（理由见上）。
- 为 quick/单点任务建台账（流程税）。
