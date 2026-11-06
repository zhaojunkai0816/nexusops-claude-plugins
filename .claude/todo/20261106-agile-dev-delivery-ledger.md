# agile-dev 交付台账（跨会话续接 / 结构化交接）待办

> 来源：2026-11-06 会话（与 SwarmForge 对比评估后）。**当前状态：待拍板，只记录不动手。**
> 结论先行：**不做独立 CLI 产品、不做常驻守护进程**；先做零成本的 L1 约定，按真实数据再决定是否升级 L2。

## 一、四个问题的证据状态

| 问题 | 来源 | 痛感 | 现有替代 |
| --- | --- | --- | --- |
| 断点不可续（换会话接不上） | **用户实述**（10 需求做到第 4 个上下文就重） | 高 | `tasks.md` 手写 + `git log`/`git status` 人工拼 |
| 交接非结构化 | 会话推演，未取证 | 中 | 两段式评审 + Gate 已带证据，但非强制字段 |
| 无并行写工作区 | 会话推演，未取证 | 低/待定 | 平台原生 `claude --bg` 自带 worktree 隔离 |
| 长任务黑盒 | 会话推演，未取证 | 低 | mod 指挥台已排期：[agile-dev-mod-console.md](agile-dev-mod-console.md) |

**只有第一条有用户实证**，其余是推演——这是分级路线的依据。

## 二、分级路线（按证据推进，不一步到位）

- **L0 现状**：零成本。
- **L1（推荐先做）**：`batch-splitting.md` 的 `tasks.md` 用固定列 + director 收尾提示下个会话从 tasks.md 续接。**改 10 行 prompt，零代码**，拿 80% 续接能力。
- **L2**：`scripts/ledger.py` + handoff schema + `resume`/`verify`。1~2 天 + 长期维护税，换强制不变量与并发安全。
- **L3**：写码并行 + 波次合并 + `run_wave.py`（按波次跑完即退出的监督进程）。数天 + 真实踩坑，只换墙钟时间。
- **L4**：常驻服务。**只在多机/多人共享队列时才有意义，当前不讨论。**

## 三、决策判据（先证伪，再建）

三个自测（任一为 YES 才值得动 L2）：

- 新会话接手时，需要翻聊天记录/回忆补充信息的次数 ≥2 次/月 → L1 值得，L2 待定
- 出现过两个会话同时改同一批文件 → L2 必须（需要 owner/接管语义）；没有则并发设计白做
- 任务慢是因为「等 agent 写」而非「你在审/在想」 → L3 才有收益

已有数据（不花钱）：跑 `/ainmm-report` 看 **§5A 任务清单 / §5B cwd×task×agent token 三维透视**——

- 单任务 token 分布的长尾（撞上下文上限的比例，不看均值）
- 每任务 turn 数与 agent spawn 数（链是否真到「主会话必须续」量级）
- 同 cwd 下任务是否时间重叠（跨会话并行是否真实发生）

数据说长尾很小 → 整个机制可不做，L1 也省。

## 四、L1 具体改动（批准后执行）

- `plugins/agile-dev/references/batch-splitting.md`：`tasks.md` 固定列——单元编号 / 名称 / 状态 / base_sha / 分支·worktree / 提交 sha / 门控(spec·quality) / 证据路径 / 返工轮次 / 备注。逐单元完成即写，不攒最后。
- `plugins/agile-dev/commands/director.md`：收尾固定步骤加一行「下个会话用 `/agile-dev:director 继续 <taskId>`，先读 `.claude/specs/<taskId>/tasks.md` 续接」。**不承诺 `--resume` 参数**（L1 无代码，不能写假入口）。
- 回退：删这几行即恢复，无残留。

## 五、L2 设计要点（已讨论，暂不建，留作升级依据）

- **落点**：复用 `.claude/specs/<taskId>/ledger/`，**不新建 `.claude/tasks/`**（避免两套工作空间；与 `docs-convention.md` 落点一致）。文件分工：`task.json`（静态：单元/依赖/触达面/波次/契约 base_sha/shared_files）+ `units/u03.json`（每单元一文件，多会话并发写不同文件天然无冲突）+ `events.jsonl`（追加式审计，单行 <4KB）+ `tasks.md`（只读渲染）。
- **状态机**：`pending → wip → review → ready → done`，旁支 `blocked` / `abandoned`；两段门各记 verdict + 证据；3 轮返工上限由脚本兜底（现只在 prompt 里）。
- **脚本面（stdlib，`${CLAUDE_PLUGIN_ROOT}/scripts/ledger.py`）**：init / next / start / handoff / gate / finish / block / status / resume / verify。退出码 0 通过 / 2 校验失败 / 3 需人拍板（**非 hook，失败必须响**）。
- **`verify` 真不变量**：依赖已 done；commit 可从集成分支到达；gates 齐；`base_sha` 是 HEAD 祖先；未超 3 轮；`git diff base..commit --name-only` 越出声明 scope 即告警；非集成单元碰 `shared_files` 即判拆分违规。
- **handoff schema**：unit/role/status/branch/commits/files_changed/verification[{cmd,result,evidence}]/gates/decisions/open_questions/next；`done` 必须 commits 非空 + 验证全 pass，`blocked` 必须带原因。校验不过 exit 2 退回重报。
- **跨会话一等公民**：`ledger.py list` 扫 `.claude/specs/*/ledger/task.json`；`units/*.json` 记 `owner_session` + `last_event_at`；`resume` 对心跳超时的 wip 单元提示 `--takeover` 显式接管（**禁止默认并发写同一单元**）。
- **派遣确定性（比常驻更有效）**：`doctor` 前置预检（插件/agent 类型/权限/worktree/py 版本 → GO·NO-GO + 修法）+ 无 handoff 即判派遣失败并 `attempts++` + 显式降级阶梯（①主会话直做 ②停并问用户，绝不静默跳过）。
- **并行与合并**：判据是写集不相交，不是 agent 数。前置门三条——契约先提交成基线、单元 `files_scope` 互不相交、`shared_files` 未占。执行：`isolation: worktree` 子代理 → **开工先 `git reset --hard <base_sha>`**（官方 worktree 默认从 `origin/HEAD` 起，会丢契约提交）→ `git branch -m unit/<task>/<unit>` → 过门最小提交 → **波次合并**（一波齐后按拓扑序 `git merge --no-ff`，合一个跑一次 `verify`，冲突立即停）。冲突定性为拆分缺陷，记事件并在下一波重拆。
- **已知排除**：Java 多模块仓不做 worktree 并行（历史踩坑：worktree 含子模块 pom 副本污染 Maven reactor）；worktree 不共享 `target/`、`node_modules/`。
- **形态**：脚本逻辑落 plugin `scripts/`，文档只写调用 + 出参 + 退出码（反模式十三）；`${CLAUDE_PLUGIN_ROOT}` 只在插件 skill 正文替换，命令面放 skill、command 只写「命中大批量则加载」。
- **uv**：可选不硬依赖。台账 stdlib 够用；将来需第三方依赖才用 PEP 723 内联 + `uv run`，**缺 uv 必须回退 `python3`**。

## 六、明确不做

- **不做常驻守护进程**：它的 handoffd 是给长驻终端 agent 互相唤醒用的；我们的 agent 是一次性 Agent 调用，返回值即交接。常驻还引入生命周期/版本漂移（`${CLAUDE_PLUGIN_ROOT}` 随版本变）/单点故障/跨会话并发隔离，且平台已有 `claude --bg` + `claude agents --json` + worktree + `CronCreate`。
- **不做独立 CLI 包**（无第二个非 Claude Code 消费者）。
- **不用 workflow 脚本编排**（反模式四）。
- **不让 hook 参与状态机**（hook 静默 + 事件不完整，写状态必然缺）。
- **不并入 ainmm 观测台账**（append-only 遥测 ≠ 可变控制状态；只留 `ainmm-task-register` marker 作任务级关联键）。
- **不为 quick / 单点任务建台账**（流程税，反模式九）。

## 七、待拍板

1. 先做 L1（两文件小改），还是先跑 `/ainmm-report` 看数据？
2. L2 是否等 L1 跑 2~3 个真实大批量任务后再定？
3. 并行（L3）当前是否完全搁置，只把合并纪律写进 `batch-splitting.md`？
