# guardian

会话运行时守护与接续插件（hook + mod 型，Claude Code / ZCode 共用）：守「失败循环止损」「并发写冲突」「上下文水位」三个失控面，失控的出路是交接续做，hook 运行全程可观测；守护与接续都从模型自觉挪到 harness 控制面，判定只做确定性计数，语义判断归模型。

## 事件装配（hooks/hooks.json）

| 事件                 | matcher                     | mode       | 行为                                                                                                                                                                                            |
| -------------------- | --------------------------- | ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `PreToolUse`         | `Edit\|Write\|NotebookEdit` | prewrite   | 写前检查：主工作区写门——项目显式设 `GUARDIAN_MAIN_CHECKOUT_MODE=deny` 时，主检出写项目内文件直接拦，指路先派生 worktree（默认 off；非 git 项目回落并发门，见「主工作区写门」）；交付/规格工作空间先过租约闸门（见「工作空间租约」）；同时记入文件改动记录与跨会话改动流、交接文件落盘留痕 |
| `PreToolUse`         | `Read\|Grep\|Glob\|WebSearch\|WebFetch\|Bash\|PowerShell\|Agent\|Skill\|mcp__.*` | subguard   | 子代理上下文水位（载荷带 `agent_id` 才生效，主会话在启动器 shell 层快退）：读该子代理 transcript 算水位，60% 注入收敛提醒、70% 强制收敛、85% 或已自动压缩拒绝扩展类工具、放行 `Write` / `Edit`；每 agent 每档一次 |
| `SubagentStop`       | —                           | subagent   | 子代理收尾兜底：`agent_type` 非空且有 usage 时按同一口径算水位，70% 或已自动压缩且非 `stop_hook_active` → 拦一次要求把最终答复整理成「结论 / 证据 / 未完成项 / 下一步」，再次停止放行；内部 agent 跳过 |
| `PostToolUse`        | `Bash`                      | postok     | 同命令签名成功 → 清该签名失败计数；`bashEditDiff.changedFiles` 并入文件改动记录                                                                                                                 |
| `PostToolUseFailure` | `Bash`                      | failure    | 失败签名归一化；首次命中常见模式 → 首因提示；连败 ≥ `GUARDIAN_LOOP_THRESHOLD` → WARN 提醒（additionalContext，不拦截）                                                                          |
| `UserPromptSubmit`   | —                           | prompt     | 人介入 → 失败计数全清 + 并发会话知情放行（并发门 deny 的重新授权出口；文件改动记录保留，在场并发源记入确认表）                                                                                    |
| `SessionStart`       | —                           | session    | `source=compact` 注入压缩前状态；startup/resume 注入上次会话接续摘要；发现 active 交接文件 → 认领并注入接手指路（他人已认领则降级提示，过期可接管；留痕）；顺手清理过期状态、失效认领与轮转日志 |
| `Stop`               | —                           | context    | 写跨会话接续摘要；上下文水位：60% 软提示、70% 硬门（无 active 交接每轮拦到写完为止；`GUARDIAN_CONTEXT_MODE=off\|warn\|handoff`，默认 `handoff`）                                                |
| `PreCompact`         | —                           | precompact | 压缩兜底（仅 Claude Code，ZCode 无此事件自然降级）：`trigger=auto` 且无 active 交接 → 拦一次让对话先写交接，同压缩窗口只拦一代                                                                  |
| `SessionEnd`         | —                           | end        | 轻量收尾：把最终接续摘要再落盘一次（1.5 秒共享预算）                                                                                                                                            |

## 哨兵

### 失败循环哨兵（WARN 档）

失败签名 = `normalizeFailureSignature(命令) + normalizeFailureSignature(错误文本)` 双归一化键：hex、主机端口、引号串、路径、数字折叠为占位符（顺序敏感：先剥引号串再匹配路径，否则 `sed 's/a/b/g'` 会拆出假路径）。归一化只用于连败分组，日志里写原始命令与错误，方便人读。换皮重试（改返回值不改根因、换端口重连）折叠为同签名累计；提醒在阈值与 2× 阈值各一次，单签名最多 2 次；同命令成功即清零。签名归一化是启发式，按反模式九只提醒不拦截。

### 首因提示（首次，WARN）

同一失败签名首次出现时，按常见模式给一行「原因 + 下一步」：命令未找到、权限不足、路径不存在、依赖缺失、连接拒绝、端口占用、超时、磁盘/内存不足、语法错误。命中才提示，第二次起交给连败哨兵，避免重复刷屏。

### 会话文件改动记录

`state.changedFiles` 记录本会话改过的项目内文件：`Edit` / `Write` / `NotebookEdit` 在写前检查时写入，Bash 的成功改动经 `bashEditDiff.changedFiles` 并入。记录去重、上限 200 条，`UserPromptSubmit` 不清改动记录。范围只收项目根内文件；`/tmp` 系临时目录、`$TMPDIR`、`.claude/logs/`、`.claude/handoff/` 与 `handoff*.md`（大小写不敏感）豁免——临时文件与交接文件是工作材料不是改动范围。

改动记录供后续 catch-up、写冲突检测与会话收尾复用；`bashEditDiff` 是尽力而为（v2.1.269+，可能截断或遗漏），不作为审计依据。

### 跨会话文件改动流（并发检测数据源）

`.claude/logs/hook/guardian-file-changes.jsonl` 每行一条 `{timestamp, session_id, file_path, tool}`，由 `Edit` / `Write` / `NotebookEdit` 与 Bash 成功改动追加。

- 只记路径与时间，不记内容；gitignore。
- 追加写，超过 256KB 时 SessionStart 保留最近 1000 行。
- 只覆盖 Claude 会话之间；IDE/终端手改不可见。

### 跨会话接续摘要（catchup）

`Stop` 把最近一次用户指令、改动记录（≤50 条）写入 `guardian-last-session-summary.json`；下一次 `SessionStart`（非 `clear`）注入 ≤6 行摘要：最后指令、改动文件、当前未提交条目数（含会话 id 前 8 位）。24h 过期，`compact` 与 `clear` 不注入。

摘要只做结构化提示，不是交接文件；复杂中断仍走 [handoff 模板](references/handoff-template.md)。

### 主工作区写门（PreToolUse）

默认关闭。全局安装的 guardian 不替其他项目做「主工作区不可写」的决策；项目在 `project.yaml` / `project.local.yaml` 的 `nexusops.env` 里显式设 `GUARDIAN_MAIN_CHECKOUT_MODE: deny` 后才生效。

开启后主检出是集成检出，不承载写操作。写前检查在**每次写文件前**判定会话 cwd：`git rev-parse --git-dir` 与 `--git-common-dir` 指向同一目录即主工作区，不同即 linked worktree。工作树命名统一为 `session-<会话前8位>-<任务短名>`，由本门给出，其他插件不重复规定。

| 位置 | 处置 |
| --- | --- |
| 主工作区写项目内文件 | 拒绝写入，reason 指路先派生 worktree |
| 主工作区写 gitignore 覆盖的路径（`.claude/logs`、`.claude/todo` 等协作产物与构建输出） | 放行 |
| linked worktree | 放行，各写各的树，冲突留给归并 |
| 非 git 项目 | 回落并发改动硬门（见下节） |

deny reason 指路「先派生 worktree 再改（EnterWorktree 工具优先，没有就手动 git worktree add，分支名 `session-<本会话前8位>-<任务短名>`）」，并给出已写改动的迁移方式：优先临时 WIP 提交，必须暂存时用带唯一标记的 `git stash push -u -m`，进 worktree 后 apply 对应 sha，不用 pop（stash 栈全仓共享）。

- **持续拦**：deny 后继续写主工作区会持续被拦，直到转 worktree。
- **租约冲突让位**：交付/规格工作空间冲突由租约闸门给精确处置，主工作区写门不重复拦。
- 自身会话跳过；分层上与编辑期同文件提示、提交期跨会话暂存拦截互补。

### 并发改动硬门（非 git 项目回落）

并行会话的开工检测只看 git diff 会漏掉「接了任务还没写文件」的会话——每个 hook 触发都会刷新本会话状态文件的 `updated_at`，所以活跃会话哪怕只在读代码也能被看见。旧并发门在**每次写文件前**重新检测（持续检测，不是开工时点采样），并按证据强度分两档处置；项目不是 git 仓库时生效：

| 证据（`GUARDIAN_ACTIVE_MIN` 窗口内，默认 10 分钟） | 处置 |
| --- | --- |
| 其他会话**写过文件**（改动流有记录） | `GUARDIAN_CONCURRENCY_MODE=deny`（默认）拒绝写入，reason 列出对方在改的文件路径；`remind` 同文案只提醒；`off` 跳过 |
| 其他会话**只有活动痕迹、零写入**（可能是重启残留、早已收工或纯读） | 一次性提醒（同源窗口内不重复）：git status 看交集，有交集再转 worktree，无关可忽略 |

deny reason 指路「先转入独立 worktree 再改（EnterWorktree 工具优先，没有就手动 git worktree add，分支名 `session-<本会话前8位>-<任务短名>`，未提交改动一并带过去）」；对方已结束则回一条用户消息即放行（只放行已确认的源，新会话出现仍拦）。窗口取宽松值即可——纯活动的误报代价只是一条可忽略的提醒，写文件才是真证据。

- **持续拦**：deny 后继续写主工作区会持续被拦，直到转 worktree 或用户回一条消息。
- **worktree 内路径豁免**：`.claude/worktrees/` 下的写入不再触发（已隔离的会话自由干活）。
- **租约冲突让位**：交付/规格工作空间冲突由租约闸门给精确处置，并发门不重复拦。
- 自身会话跳过；分层上与编辑期同文件提示、提交期跨会话暂存拦截互补。

### 会话自交接（handoff）

任务中断、失败循环不过、水位到顶时的跨会话续做机制，模板与脚本都在本插件（`references/handoff-template.md` + `scripts/handoff.sh`），交付流程（agile-dev 等）只是消费方。交接文件统一落 `.claude/handoff/`（整目录 gitignore，写入自动留痕），写法、frontmatter 契约、止损与子代理两种接手形态见模板。

正文首行 `User ask (verbatim)` 保留用户原话与关键约束，跨代交接不改写成自己的总结。用户也可用 `/guardian:handoff` 主动生成交接并拿到续做提示词；hook 只负责在水位/压缩时注入「该写交接了」的指令。

多代续做走代际链：同一任务的新一代交接继承链头 `chain`，`validate` / `prompt` / `spawn` 落地时脚本自动把同链上一代置 `superseded`（更早的已在各自上一步置好），每步只收口一代。不变式是每条链最多一个非 `superseded` 文件（链头），SessionStart 只认链头、不回落到已作废旧代，连着十次交接也只会剩一个 active 链头。

触发链全程留痕，`/guardian:status` 聚合呈现：

1. 强制交接（Stop，`action=handoff`）：70% 且无 active 交接 → 注入「先交接再停」，点名在跑的后台子代理先收割落盘；写完 active 交接自动放行（`handoff-hold`）。
2. 落盘观测（PreToolUse，`handoff-write`）：交接文件写入时留痕（不进改动记录）。
3. 认领与接手指路（SessionStart）：
   - 首个会话认领交接并注入路径与摘要（`handoff-resume`）
   - 交接已被存活会话认领时降级为一行提示（`handoff-claimed-elsewhere`）
   - 认领过期由新会话接管（`handoff-claim-takeover`）
4. 压缩兜底（PreCompact，`block`）：官方空闲压缩/自动压缩触发但无交接 → 拦一次先写交接（同窗口只拦一代，压缩完成后解锁）。
5. 校验与交接（`scripts/handoff.sh`）：validate/release 写 `.claude/logs/handoff/<delivery>/events.jsonl`；`spawn` 仅由用户显式调用（`/guardian:handoff` 明确要求或手动 `handoff.sh spawn`），hook 不再自动拉起后继会话。

配置经 `HANDOFF_*` 键（见配置表）。强制交接写完交接文件后把路径告诉用户，由用户决定何时开新会话续接。

认领（消费确认）：`.claude/handoff/.claims/<交接文件名>.json` 记录谁接手、由谁拉起（`by` / `source` / `parent`），`HANDOFF_CLAIM_TTL`（分钟，默认 1440）过期后可被接管；`handoff.sh release <file>` 手动释放。认领解决「自动拉起 + 人工会话重复认领同一交接」与双后继问题；交接文件里的 `to` 只是人读备注。

血缘追溯：`handoff.sh lineage` 按代际输出「原会话 → 交接文件 → 接手会话」链；spawn 审计（`events.jsonl`）记录 `parent_session_id` / `child_session_id` / `handoff_file` / `handoff_generation`，认领侧车记 `parent_session_id`，后继会话的 SessionStart 日志记 `handoff_from_session_id` / `parent_session_id`，三处可互相印证谁拉起了谁。

定位上，guardian 只做传感器 + 注入：发现中断、认领交接、把接手指路交给新会话；诊断与执行由接手会话读交接、git 与日志后自己判断，方向不明或要人拍板就标 `status: blocked` 停手。不在 hook 里跑诊断子进程或合并管线，合并走项目正常提交与 Gate。

### 工作空间租约（并发写保护）

交付工作空间 `.claude/delivery/<id>/` 的写入带租约与 Fencing：

- 首次写入获取租约，后续写入续租；`GUARDIAN_LEASE_TTL`（分钟，默认 30）内有效。
- 其他存活会话持有时按 `GUARDIAN_LEASE_MODE` 处置：`remind`（默认，放行 + 提醒持有人说与接管方式）/ `deny`（拒绝写入）/ `off`（跳过）。
- 过期接管时 fence +1；旧会话的迟到写入会拿到冲突提醒，提示执行权已转交。
- 手动出口：`scripts/lease.sh status` 看占用，`lease.sh release delivery:<id>` 释放；租约存 `<日志根>/guardian-lease-state.json`。

### 上下文水位（Stop + mod）

- 状态行（mod `hooks/context-meter.ts`，Claude Code 独占，ZCode 静默降级）：常亮显示 `上下文 420k/1M（42%）· <会话 id>`，60% 软提示、70% 建议交接、85% 将满预警；窗口固定按 1M 算。
- 取数：读 `transcript_path` 尾部（≤512KB）最后一条 assistant `message.usage`，tokens = `input + cache_read + cache_creation`。
- 窗口分母（从高到低）：
  1. `GUARDIAN_CONTEXT_WINDOW`
  2. `CLAUDE_CODE_MAX_CONTEXT_TOKENS`
  3. `GUARDIAN_MODEL_WINDOWS` 项目映射
  4. 内置窗口表（`deepseek-v4.1-flash`、`glm-5.3` / `glm-5.3-flash` / `glm-5.4` → 1M）
  5. 模型名 `[1m]`
  6. 代理别名（`ANTHROPIC_*_MODEL` / `CLAUDE_CODE_SUBAGENT_MODEL`）里的 `[1M]`
  7. 兜底 1M（默认）
- 窗口校准：再与官方自动压缩窗口 `CLAUDE_CODE_AUTO_COMPACT_WINDOW` 取小，水位相对「实际会被压缩的点」而非名义满窗口；`CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` 的百分比语义未叠加，调过该值的项目以 `/context` 实测为准。
- 网关别名：transcript 的 `message.model` 被网关改写成上游别名时，靠内置表、项目映射或别名环境变量兜底；水位日志落 `model` / `context_window_source` 便于对账。
- 提醒：达 `GUARDIAN_CONTEXT_WARN`（默认 60%）注入上下文水位提醒。
- 硬门：`GUARDIAN_CONTEXT_MODE=handoff`（默认）时达 `GUARDIAN_CONTEXT_HANDOFF`（默认 70%）且无 active 交接 → 每轮注入「先交接再停」。
- 硬门放行：`.claude/handoff/` 存在 active 交接，或 `stop_hook_active` 为真（同轮不重复）。
- 防死循环：最终兜底为官方续跑上限（Claude Code 8 次 / ZCode 3 次）。
- 协议：Claude Code 走 `hookSpecificOutput.additionalContext`，ZCode 走 `decision: block` + `reason`。
- 子代理水位（Claude Code 独占，ZCode 无 `SubagentStop` 事件自然降级）：子代理不写交接文件、不拉起后继会话，水位满时只做「收敛 + 结构化返回」，重派由父会话决定。
  - 中途（`subguard`，PreToolUse 载荷带 `agent_id` / `agent_type`）：读子代理 transcript 尾部 usage 与 `compact_boundary` 同口径算水位，60% 注入收敛提醒、70% 注入强制收敛、85% 或已自动压缩拒绝扩展类工具（`Read` / `Grep` / `Glob` / `WebSearch` / `WebFetch` / `Bash` / `PowerShell` / `Agent` / `Skill` / MCP），放行 `Write` / `Edit` / `NotebookEdit`；每 agent 每档只提醒一次，回落 >10 点重置。
  - 收尾（`subagent`，SubagentStop）：70% 或已自动压缩且 `stop_hook_active` 未置位 → `decision: block` 一次，要求把最终答复整理为「已确认结论 / 证据路径 / 未完成项 / 下一步」；再次停止放行；`agent_type` 为空、无 transcript 的内部 agent 跳过。
  - mod `hooks/context-meter.ts` 的 `turn.step` 按 `agentId` 记账，状态行追加 `· 子代理 <类型> <百分比>%`（≥60% 才显示），子代理 ≥85% 弹一次 toast；ZCode 无 mod 仅少展示。
  - 日志 `hook=subagent-context`：`action` 为 `observe` / `warn` / `converge` / `critical` / `deny` / `stop-block` / `stop-allow`。
- 定位：官方自动压缩被禁用（`DISABLE_AUTO_COMPACT`）时，本机制是上下文的唯一护栏。

## 观测日志（`.claude/logs/hook/`，gitignore）

- `sessions/<YYYYMMDDHHMMSS>-<session_id>/<生产者>.jsonl`：按「会话 × 生产者」聚合的运行流水（目录名 = 会话首写时间到秒 + 完整会话标识；`guardian.jsonl` 收哨兵与门禁、`host.jsonl` 收各栈 lint / 提交门），一行一决策，行内 `plugin` / `hook` 字段区分。
  - 公共字段 `timestamp` / `session_id` / `plugin` / `hook` / `event` / `action` / `summary`。
  - 其余字段按事件给全称（`file_path` / `file_count` / `failure_command` / `context_percent` 等）；完整字段与动作枚举见 [`references/hook-log-schema.md`](references/hook-log-schema.md)。
- `guardian-hook-errors.jsonl`：fail-open 吞掉的引擎异常留痕（`session_id` / `error_source` / `error_message`）。
- `sessions/<YYYYMMDDHHMMSS>-<session_id>/guardian-state.json`：会话状态（`session_id` + `failure_signatures` + `changed_files` + `context`），原子写，24h TTL。
- 查看：驾驶舱「Hooks / 门禁流水」页（`/dashboard` 启动项目驾驶舱）；`/guardian:status` 出文本看板（活跃会话按目录名列出，可对照上下文水位状态行尾缀的会话 id 前 8 位定位）。
- 轮转：单文件 >5MB 原子改名 `.1`；SessionStart 清 >14d 的会话流水与 `.1`、>24h 状态。
- 日志保留原文（只压缩空白与截断）；目录 700、文件 600；`GUARDIAN_LOG=off` 全关；`GUARDIAN_LOG_DIR` 重定向（测试 hermetic）。

## 配置

配置来自 `project.yaml` / `project.local.yaml` 的 `nexusops.env`，由 `nexusops-plugins env` 注入；缺失时全走默认。

| 键                         | 默认                         | 语义                                                                                                                                                       |
| -------------------------- | ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `GUARDIAN_LOOP_THRESHOLD`  | 3                            | 同签名连败提醒阈值                                                                                                                                         |
| `GUARDIAN_LOG`             | on                           | 观测日志开关（off 时哨兵照常工作，只是不落盘）                                                                                                             |
| `GUARDIAN_LOG_DIR`         | `<项目根>/.claude/logs/hook` | 日志根重定向                                                                                                                                               |
| `GUARDIAN_CONTEXT_MODE`    | handoff                      | `off` / `warn`（只提醒）/ `handoff`（提醒 + 硬门 + 压缩兜底）                                                                                              |
| `GUARDIAN_CONTEXT_WARN`    | 60                           | 上下文水位提醒阈值（%）                                                                                                                                    |
| `GUARDIAN_CONTEXT_HANDOFF` | 70                           | 交接硬门阈值（%）；子代理 70% 强制收敛 / 收尾拦截                                                                                                          |
| `GUARDIAN_CONTEXT_CRITICAL` | 85                          | 临界阈值（%）；子代理临界档拒绝扩展类工具、状态行临终估算                                                                                                  |
| `GUARDIAN_CONTEXT_WINDOW`  | 按模型                       | 显式窗口 tokens（最高优先级）；空则退 `CLAUDE_CODE_MAX_CONTEXT_TOKENS` / 模型映射 / 模型与别名推断，兜底 1M；最终与 `CLAUDE_CODE_AUTO_COMPACT_WINDOW` 取小 |
| `GUARDIAN_CONCURRENCY_MODE` | deny                        | 并发改动硬门（仅非 git 项目）：`deny`（写过文件才拦，拦到转 worktree 或用户确认）/ `remind` / `off`                                                       |
| `GUARDIAN_MAIN_CHECKOUT_MODE` | off                       | 主工作区写门：`deny` 时主检出写项目内文件被拦（项目级 opt-in）；`off` 放行                                                                                  |
| `GUARDIAN_ACTIVE_MIN`      | 10                           | 并发窗口（分钟）：写过文件 → deny，纯活动痕迹 → 一次性提醒（宽松值即可，纯活动误报只是一条提醒）                                                          |
| `GUARDIAN_MODEL_WINDOWS`   | 空                           | 模型子串→窗口映射，如 `deepseek-v4.1-flash=1m,alias=200k`（大小写不敏感、最长键优先），覆盖内置窗口表；用于代理网关改写模型名且别名环境变量不带 `[1M]` 时  |
| `HANDOFF_CLAIM_TTL`        | 1440                         | 交接认领有效期（分钟）；过期后新会话可接管                                                                                                                 |
| `GUARDIAN_LEASE_MODE`      | remind                       | 工作空间被其他会话持有时：`remind` / `deny` / `off`                                                                                                        |
| `GUARDIAN_LEASE_TTL`       | 30                           | 工作空间租约有效期（分钟）；持有会话每次写入续租                                                                                                           |
| `HANDOFF_MAX_GENERATIONS`  | 5                            | 代数上限，超过拒绝拉起                                                                                                                                     |
| `HANDOFF_MAX_BUDGET_USD`   | off                          | 单代后继会话预算上限（美元，`--max-budget-usd`）；默认不设上限，设数字才封顶                                                                               |
| `HANDOFF_PERMISSION_MODE`  | acceptEdits                  | 拉起权限档                                                                                                                                                 |
| `HANDOFF_CLAUDE_BIN`       | claude                       | CLI 路径（测试可替换）                                                                                                                                     |

## /guardian:status

查询看板（只读，用户手动调用）：失败循环提醒记录、改动流、活跃会话状态、交接认领与血缘链、工作空间租约、日志采集开关。数据源 `scripts/status.mjs`；退出码 0 正常 / 1 读取失败（如实报错）。

## /guardian:handoff

手动生成交接（用户主动调用）：`/guardian:handoff <一句话任务或停下原因>` 按模板落 `.claude/handoff/handoff-<时间戳>-<slug>.md`，校验通过后输出新会话可直接粘贴的续做提示词；用户明确要求「直接拉起」时改跑 `spawn`。机制不重复：骨架与代数由 `scripts/handoff.sh new` 生成，提示词由 `prompt` 输出且与 `spawn` 共用同一份。

## 前置与启用

- 依赖 Node ≥ 18（`hooks/tests` 用 node:test 内建测试器）；配置读取依赖 `nexusops-plugins` CLI 的 `env` 子命令。
- `nexusops-plugins` 缺失时 hook 静默走默认值（上下文水位默认 `handoff` 档）。
- `PreCompact` 事件仅 Claude Code 有；ZCode 侧上下文水位硬门与提醒不受影响，仅压缩兜底、子代理水位与状态行降级为无。
- 本插件设计为全局常开（跨项目运行时守护）：`claude plugin install guardian@nexusops-plugins --scope user`；装后重启 Claude Code 生效。项目级安装需在每个项目的 `.claude/settings.json` 单独启用。

## 测试

```bash
node --test plugins/guardian/hooks/tests/*.test.mjs plugins/guardian/tests/*.test.mjs
```

回归纪律：新增用例先在旧实现上确认 FAIL，再在新实现上确认 PASS；套件收尾统一元检查 `errors.jsonl` 增量（fail-open 吞异常会让「期望放行」用例假通过，留痕即失败）。

## 设计借鉴

腾讯云开发者《用 Harness Hook 把止损写进架构》（2026-11，mp.weixin.qq.com/s/0nO92ufveC_cXjkMiontNg）。
