# 上下文水位与续跑

上下文水位监控是接入设计的**必选项**。没有水位策略的方案不予通过。

## 为什么必须有

- 平台对同一 `(agent, issue)` 默认续用 provider session；返工、子代理调用与长文档会持续膨胀。
- 上下文一满，模型会丢尾部约束、重复劳动、结论漂移；直接换 run 又会丢工作记忆。
- 水位策略把「什么时候收尾、写到哪、下个 run 从哪继续」变成确定性动作。

## 指标与阈值

用 `guardian` 插件的 context hook：

- 触发：`Stop`，每轮结束。
- 取数：`transcript_path` 尾部最后一条 assistant `message.usage`，tokens = `input + cache_read + cache_creation`。
- 窗口：`GUARDIAN_CONTEXT_WINDOW` → `CLAUDE_CODE_MAX_CONTEXT_TOKENS` → `GUARDIAN_MODEL_WINDOWS` 映射 / 内置窗口表 → 模型名 `[1m]` / 代理别名 `[1M]` → 1M（默认）。
- 默认阈值：提醒 60%，交接 70%；模式默认 `warn`。
- 平台 run 保持 guardian 默认 `GUARDIAN_CONTEXT_MODE=handoff`：70% 水位硬门要求先写交接，60% 先软提示。
- 每代最多注入一次；水位回落超过 10 点才重置。

配置键：

> 阈值的团队统一值放入库的 `project.yaml` 的 `nexusops.env`；机器特定值才放 `project.local.yaml`。issue run 的 worktree 只保证拿到入库文件，本机私有文件可能缺失。

| 键 | 建议 | 作用 |
| --- | --- | --- |
| `GUARDIAN_CONTEXT_MODE` | `handoff` | `off` / `warn` / `handoff` |
| `GUARDIAN_CONTEXT_WARN` | 60 | 提醒阈值（%） |
| `GUARDIAN_CONTEXT_HANDOFF` | 70 | 交接阈值（%） |
| `GUARDIAN_CONTEXT_WINDOW` | 按模型 | 显式窗口 tokens；不确定时留空 |
| `GUARDIAN_MODEL_WINDOWS` | 空 | 代理改写模型名时的窗口映射（`别名=1m`） |

## 接线

- 项目级启用 `guardian`：`claude plugin install guardian@nexusops-plugins --scope project`，并登记项目 `.claude/settings.json` 的 `enabledPlugins`。
- issue run 的 git worktree 会加载项目设置，hook 生效。
- chat 的 workdir 不一定有项目设置，hook 不生效；长任务必须走 issue run。
- 平台 instructions 不要假设 chat 有水位数；chat 只按提示手动管理。
- guardian 仅 Claude Code / ZCode 可用；其他 provider 用阶段检查点兜底。
- guardian 的交接文件统一落 `.claude/handoff/handoff-<slug>.md`（guardian 七节模板），水位硬门与压缩兜底只要求先写交接，**不会建平台 issue**。编排器 instructions 必须把水位信号当触发器：写设计指定的检查点 → 建续跑 issue → 取消原 issue → 结束 run。设计指定的检查点路径优先，guardian 路径只作默认。

## 动作

### 提醒档（70%）

- 停止扩范围，优先完成当前步骤。
- 写检查点草稿：已完成阶段、产物路径、下一步。
- 不再启动新的子代理探索；把剩余工作收敛到当前阶段。

### 交接档（85%）

1. 写 `handoff-<slug>.md`，至少包含：
   - 已完成阶段与对应产物路径。
   - 当前做到哪一步，下一步是什么。
   - 未决问题、已决策与理由。
   - 验证状态与未验证项。
2. 建续跑 issue：同父、同阶段、同业务键、`part+1`。
3. 原 issue 取消或关闭，评论指向续跑 issue。
4. 结束当前 run。
5. 新 run 先读交接文件与已完成产物，跳过已完成阶段。

### 平台侧动作

- 平台 run 设置 `HANDOFF_AUTOSPAWN=0`：guardian 的本地 `handoff.sh spawn` 只用于本地会话；平台续跑只由编排器建续跑 issue，避免两套续接方式并存。
- 续跑 issue 用 `multica issue create` 创建，先 `backlog` 再启动，避免创建即跑。
- metadata 记录业务键、part、继续自哪个 issue，便于查重与追溯。
- hook 只发信号；由编排器创建 issue。不要让 hook 直接创建，重试会重复。
- 具体命令查 `multica:multica-platform` 的 issues。

## 检查点契约

- 路径：仓库内固定位置，例如 `.claude/<流程>/<名称>/CHECKPOINT.md` 或交接文件。
- 必写时机：每个阶段或门边界、累计若干次子代理调用、同一产物返工 ≥2 次、收到水位提醒。
- 必含内容：
  - 已完成阶段。
  - 产物路径。
  - 下一步。
  - 未决问题与决策。
  - 验证状态。
- 新 run 的第一条指令就是读检查点，不重新推导已完成阶段。

## 续跑协议

- 续跑 issue 与原 issue 同父、同阶段、同业务键。
- `part` 递增；原 issue 指向新 issue，新 issue 指回原 issue。
- 原 issue 取消或关闭，不删除，保留历史。
- 续跑完成后由续跑 issue 推进父级状态，原 issue 不再推进。
- 一个单元最多少量续跑；超过说明单元太大，回计划阶段拆。

## 可观测

- guardian 状态：`.claude/logs/hook/state/guardian-<session_id>.json` 的 `ctx`。
- 运行流水：`.claude/logs/hook/sessions/<sid>/guardian-context-meter.jsonl`，关注 `warn` / `handoff` / `no-usage`。
- 平台侧：`multica issue usage` 与 `multica runtime usage` 看历史用量，用于调阈值，不用于实时判断。
- 平台任务目录清理会带走 `.claude/logs/hook/`；需要留存时用 `GUARDIAN_LOG_DIR` 重定向到持久目录。

## 验收

首次真实 run 时强制验证一次水位链路：

1. 验证提醒：先置 `GUARDIAN_CONTEXT_MODE=warn`（或把 HANDOFF 调到当前水位之上），再调低 `GUARDIAN_CONTEXT_WARN`，确认提醒出现。
2. 验证交接：切回 `GUARDIAN_CONTEXT_MODE=handoff`，临时调低 `GUARDIAN_CONTEXT_HANDOFF`，确认交接指令出现。只调低 `WARN` 不会触发交接。
3. 确认检查点写入、续跑 issue 创建、原 issue 指向新 issue。
4. 确认新 run 先读检查点并跳过已完成阶段。
5. 恢复阈值。

未验证水位链路的接入方案，不算完成。

## 兜底

- `guardian` 不可用时，至少在每个阶段边界写检查点，并用平台 usage 做事后调优。
- 但「必选项」的标准不变：方案里必须有明确的指标来源、阈值、动作与续跑协议，不能用「上下文长了再说」代替。
