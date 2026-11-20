# guardian

过程守卫插件（hook 型，Claude Code / ZCode 共用）：把「失败循环止损」「改动范围预算」「上下文水位」「hook 运行可观测」四件事从模型自觉挪到 harness 控制面。判定只做确定性计数，语义判断归模型。

## 事件装配（hooks/hooks.json）

| 事件 | matcher | mode | 行为 |
| --- | --- | --- | --- |
| `PreToolUse` | `Edit\|Write\|NotebookEdit` | budget | 文件预算：项目根内 distinct 文件超 `GUARDIAN_MAX_FILES` → deny（`GUARDIAN_BUDGET_MODE=remind` 降提醒档）；同时记入文件改动记录 |
| `PostToolUse` | `Bash` | postok | 同命令签名成功 → 清该签名失败计数；`bashEditDiff.changedFiles` 并入文件改动记录 |
| `PostToolUseFailure` | `Bash` | failure | 失败签名归一化；首次命中常见模式 → 首因提示；连败 ≥ `GUARDIAN_LOOP_THRESHOLD` → WARN 提醒（additionalContext，不拦截） |
| `UserPromptSubmit` | — | prompt | 人介入 → 失败计数全清 + 预算文件表清空（= 对范围的重新授权；文件改动记录保留） |
| `SessionStart` | — | session | `source=compact` 注入压缩前状态；startup/resume 注入上次会话接续摘要；顺手清理过期状态与轮转日志 |
| `Stop` | — | context | 写跨会话接续摘要；上下文水位：读 transcript 末条 usage，到阈值每代注入一次（`GUARDIAN_CONTEXT_MODE=off\|warn\|handoff`） |
| `SessionEnd` | — | end | 轻量收尾：把最终接续摘要再落盘一次（1.5 秒共享预算） |

## 哨兵与水位

### 失败循环哨兵（WARN 档）

失败签名 = `mask(命令) + mask(错误文本)` 双掩码键——hex/主机端口/引号串/路径/数字折叠为占位符（顺序敏感：先剥引号串再匹配路径，否则 `sed 's/a/b/g'` 会拆出假路径）。换皮重试（改返回值不改根因、换端口重连）折叠为同签名累计；提醒在阈值与 2× 阈值各一次，单签名最多 2 次；同命令成功即清零。签名归一化是启发式，按反模式九只提醒不拦截。

### 首因提示（首次，WARN）

同一失败签名首次出现时，按常见模式给一行「原因 + 下一步」：命令未找到、权限不足、路径不存在、依赖缺失、连接拒绝、端口占用、超时、磁盘/内存不足、语法错误。命中才提示，第二次起交给连败哨兵，避免重复刷屏。

### 文件预算守卫（ERROR 档，默认 deny）

只计项目根内 distinct 文件（重编辑同一文件不增长、根外文件不计数——多仓工作不受扰）；scratch 豁免：`/tmp` 系临时目录、`$TMPDIR`、`.claude/logs/`、`handoff*.md`（大小写不敏感；临时文件与交接文件是工作材料不是改动范围）。超预算 deny 的 reason 附三条出路：回一条用户消息即重新授权清零 / `project.local.yaml` 调大 `GUARDIAN_MAX_FILES` / `GUARDIAN_BUDGET_MODE=remind`。

### 会话文件改动记录

`state.changedFiles` 记录本会话改过的项目内文件：`Edit` / `Write` / `NotebookEdit` 在预算检查时写入，Bash 的成功改动经 `bashEditDiff.changedFiles` 并入。记录去重、上限 200 条，`UserPromptSubmit` 只清预算表不清改动记录。

改动记录供后续 catch-up、写冲突检测与会话收尾复用；`bashEditDiff` 是尽力而为（v2.1.269+，可能截断或遗漏），不作为审计依据。

### 跨会话文件改动流（写冲突提示）

`.claude/logs/hook/state/file-changes.jsonl` 每行一条 `{ts, sessionId, path, tool}`，由 `Edit` / `Write` / `NotebookEdit` 与 Bash 成功改动追加。`PreToolUse` 编辑前查 10 分钟窗口内其他会话对同一文件的记录，命中则在 `additionalContext` 提示「先用 git diff 确认再覆盖」，默认不拦截。

- 只记路径与时间，不记内容；gitignore。
- 追加写，超过 256KB 时 SessionStart 保留最近 1000 行。
- 只覆盖 Claude 会话之间；IDE/终端手改不可见。

### 跨会话接续摘要（catchup）

`Stop` 把最近一次用户指令、改动记录（≤50 条）写入 `state/catchup.json`；下一次 `SessionStart`（非 `clear`）注入 ≤6 行摘要：最后指令、改动文件、当前未提交条目数。24h 过期，`compact` 与 `clear` 不注入。

摘要只做结构化提示，不是交接文件；复杂中断仍走 [handoff 模板](../agile-dev/references/handoff-template.md)。

### 上下文水位（Stop）

- **取数**：读 `transcript_path` 尾部（≤512KB）最后一条 assistant `message.usage`，tokens = `input + cache_read + cache_creation`。
- **窗口**：取 `GUARDIAN_CONTEXT_WINDOW`，再退 `CLAUDE_CODE_MAX_CONTEXT_TOKENS`；都未配置时按 transcript 里的模型默认——带 `[1m]` 后缀按 1M、其余按 200k（宁可晚触发，不误触发）。
- **提醒**：达 `GUARDIAN_CONTEXT_WARN` 注入水位提醒；`GUARDIAN_CONTEXT_MODE=handoff` 时达 `GUARDIAN_CONTEXT_HANDOFF` 注入交接指令（按 [agile-dev 交接模板](../agile-dev/references/handoff-template.md) 写 `handoff-<slug>.md`，必要时调 `handoff.sh spawn`）。
- **节奏**：每代至多注入一次，水位回落 >10 点重置；`stop_hook_active` 为真不注入。
- **协议**：Claude Code 走 `hookSpecificOutput.additionalContext`，ZCode 走 `decision: block` + `reason`。

## 观测日志（`.claude/logs/hook/`，gitignore）

- `sessions/<session_id>/<plugin>-<hook>.jsonl`：按「会话 × hook」分文件的运行流水（java/react/vue/autotest lint、security git-gate、agile-dev commit-gate、guardian 哨兵），一行一决策 `ts/sid/plugin/hook/action` + 摘要字段（file/cmd 已 mask，提交信息原文不落盘）；旧版单文件 `hooks.jsonl` 只读兼容、不再写。
  - action 取值：lint `pass/red/warn/block/infra`；gate `deny/remind/pass/infra`；guardian `count/warn/clear/reset/deny/remind/observe/handoff/no-usage`。
- `errors.jsonl`：fail-open 吞掉的引擎异常留痕（带 sid；hook 对 Claude 静默，这里可查）。
- `state/guardian-<session_id>.json`：会话状态（失败签名表 + 预算文件表 + 上下文水位 `ctx`，原子写，24h TTL）。
- 轮转：单文件 >5MB 原子改名 `.1`；SessionStart 清 >14d 的会话流水与 `.1`、>24h 状态。
- 落盘文本一律先 mask + 截断；`GUARDIAN_LOG=off` 全关；`GUARDIAN_LOG_DIR` 重定向（测试 hermetic）。

## 配置

配置来自 `project.yaml` / `project.local.yaml` 的 `nexusops.env`，由 `nexusops-rules env` 注入；缺失时全走默认。

| 键 | 默认 | 语义 |
| --- | --- | --- |
| `GUARDIAN_LOOP_THRESHOLD` | 3 | 同签名连败提醒阈值 |
| `GUARDIAN_MAX_FILES` | 20 | 单会话项目内 distinct 文件预算 |
| `GUARDIAN_BUDGET_MODE` | deny | 超预算 `deny` / `remind` |
| `GUARDIAN_LOG` | on | 观测日志开关（off 时哨兵照常工作，只是不落盘） |
| `GUARDIAN_LOG_DIR` | `<项目根>/.claude/logs/hook` | 日志根重定向 |
| `GUARDIAN_CONTEXT_MODE` | warn | `off` / `warn`（只提醒）/ `handoff`（提醒 + 交接指令） |
| `GUARDIAN_CONTEXT_WARN` | 70 | 水位提醒阈值（%） |
| `GUARDIAN_CONTEXT_HANDOFF` | 85 | 交接阈值（%） |
| `GUARDIAN_CONTEXT_WINDOW` | 按模型（`[1m]` → 1M，其余 200k） | 上下文窗口 tokens；空则退 `CLAUDE_CODE_MAX_CONTEXT_TOKENS`，再按模型默认 |
| `HANDOFF_AUTOSPAWN` | 未设置 | 交接时是否提示执行 `handoff.sh spawn` 拉起本地后继会话；值为 `1` 才提示 |

## /guardian:status

人工看板（只读）：失败循环提醒记录、文件预算占用、活跃会话状态、异常留痕明细、日志路径与开关。数据源 `scripts/status.mjs`；退出码 0 正常 / 1 读取失败（如实报错）。

## 前置与启用

- 依赖 Node ≥ 18（`hooks/tests` 用 node:test 内建测试器）；配置读取依赖 `nexusops-rules` CLI 的 `env` 子命令。
- `nexusops-rules` 缺失时 hook 静默走默认值（水位默认 `warn`，不会自动交接）。
- 带 hook 插件按项目级启用：`claude plugin install guardian@nexusops-plugins --scope project`，并登记项目 `.claude/settings.json` 的 `enabledPlugins`（见根 PREREQUISITES.md）。

## 测试

```bash
node --test plugins/guardian/hooks/tests/*.test.mjs   # 27 用例
```

回归纪律：新增用例先在旧实现上确认 FAIL，再在新实现上确认 PASS；套件收尾统一元检查 `errors.jsonl` 增量（fail-open 吞异常会让「期望放行」用例假通过，留痕即失败）。

## 设计裁定

日志载体、「无状态裁定」修订边界、事件白名单扩展（`PostToolUseFailure` / `UserPromptSubmit` 两边同形）见 [ADR](../../docs/decisions/adr-20261117-observation-and-guard.md) 与 [hook 可靠性与门禁分层设计裁定](../../docs/topics/hook-reliability-and-gates.md)。设计借鉴：腾讯云开发者《用 Harness Hook 把止损写进架构》（2026-11，mp.weixin.qq.com/s/0nO92ufveC_cXjkMiontNg）。
