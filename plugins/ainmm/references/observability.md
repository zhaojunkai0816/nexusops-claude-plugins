# ainmm 观测与 context-lifeguard（实现细节）

> README 的组件表只做索引；本文件承载 hook / mod 的采集细节、开关与降级行为。版本基线见 [README「版本基线」](../README.md#版本基线)。

## 观测采集·快照层（hook）

- `hooks/scripts/obs-capture.py`（stdin 模式）随插件启用自动采集，跨项目写全局台账。
- 三类消费形态：skill 触发 / references 直读 / agent 调度。
- **全工具 PostToolUse**（1.48.0 起不设 matcher）：Bash 落 `bash-post`（err 标记 + 命令截断），其余非编辑工具落 `tool-post`，编辑工具落 `edit-post` 并附 err；err 从 `tool_response` 尽力判定，判不出记 `-`。
- **prompt 意图分桶**：本地关键词匹配 `scripts/obs-domains.json`，聚合行只落摘要与 domain。
- **会话快照**：插件清单（死 skill 真分母）+ harness 清单（`r:` 常驻 AGENTS.md/CLAUDE.md/rules 字节、`s:` 项目 skills 潜在字节，1.47.0 起）。
- **git 快照**：`session-start` / `stop` / `task` 边界各记短 sha，非仓记 `-`（产出归因与 commit 列的原料）。
- **台账落点**：未装 `nexusops-obs` 写 `~/.claude/observation/events.log`（超 10MB 原子并入当月 `events-<YYYYMM>.log`）；装了则自动转写 SQLite `observation.db`。目录 700 / 文件 600，不进任何 git。
- **开关**：`AINMM_OBS_ENABLED` 全局关、`AINMM_OBS_TRACK_READS` 只关 Read 采集、`AINMM_OBS_FULL` 关明细库。

## 观测采集·全记录明细库（hook，1.48.0 起）

- `obs-capture.py` 同进程落 `~/.claude/observation/detail-<YYYYMM>.jsonl`（按月分片）：prompt 明文 + 完整工具输入（Bash 命令、Edit/Write 的 old/new 等）+ err 标记 + 响应截断摘录（≤2000 字，不整份复制文件）。
- 用途：行为序列挖掘、失败归因、意图回查；聚合指标仍走 `events.log`，报告只出聚合。
- 只在本地（目录 700 / 文件 600），不进任何 git；`AINMM_OBS_FULL=false` 退回纯聚合口径；装 `nexusops-obs` 的机器待 CLI 侧同步。

## 观测采集·模式提炼器（hook，Stop，1.48.0 起）

- `hooks/scripts/obs-distill.sh` → `scripts/obs-distill.py`：Stop 时扫近 24h 台账，确定性统计三类候选——命令反复失败 ≥3 / 重复操作固化线索 ≥5 次跨 2 会话 / 工具异常率 ≥50% 且 ≥10 次。
- 结果落 `~/.claude/observation/distill-<YYYY-MM-DD>.md`，`obs-report.py` §5E 呈现。
- **只产候选，不落记忆/规则**；确认与升维走既有判据（≥3 次升维、用户确认）。节流 1h/次；haiku 语义候选默认关（`AINMM_OBS_SEMANTIC=1` 开，失败静默丢弃）。

## 其余 hook

- **过期 `.gitkeep` 清理**（SessionStart）：`prune-gitkeep.sh` → `nexusops-rules project --fix`，扫 `docs/`、`requirements/`、`.autotest-loop/`；目录当前实际有文档时才删残留占位。空目录、只剩空子目录、只剩被 ignore 文件（如 coverage.db）、索引里有但工作区已删的文件，一律保留占位防目录从 git 消失。
- **环境体检**（SessionStart）：`doctor-env.sh` → `nexusops-rules doctor env`（CLI ≥ 0.13.0）。体检必需二进制（git/node/nexusops-rules）、node ≥ 24、机器私有载体未被 git 跟踪、`.gitignore` 覆盖私有载体、`project.example.yaml` 齐备、`.mcp.json.example` 无绝对路径 command。全绿静默；有缺失注入一行摘要（≤5 项）。`AINMM_DOCTOR_ENV_ENABLED=0` 关闭，`NEXUSOPS_RULES_BIN` 指定 CLI。
- **记忆保鲜**（SessionStart，24h 节流）：`memory-fresh.sh` 检查 `MEMORY.md` 断链、`.claude/memory/` 孤儿、frontmatter 缺失与 `docs index --check` 漂移；有漂移提示运行 `/ainmm:update`，干净项目静默。
- **指令加载遥测**（InstructionsLoaded）：`obs-capture.sh` 记录 `file_path` / `load_reason` / `globs` / `trigger_file_path`，用于 rules/docs 使用率与死规则清理。
- **会话结束遥测**（SessionEnd）：`obs-capture.sh` 记录 `reason` 与 `head` 快照。
- **outcome 自报遥测**（1.70.0+，直调子命令非 hook）：`obs-capture.py outcome <success|failure> --skills <逗号清单> --memo <一句话>`——self-improving 收尾对实际用过的知识报成败（收尾是唯一能诚实判断成败的时点）；采集免闸门，漏报可容忍；报告 §4B 聚合 + disputed 存疑候选（failure ≥2 且 success=0 且跨 ≥2 会话），处置走 update 提议-确认。
- **知识沉淀提醒**（Stop）：`knowledge-reminder.sh` 读当日 `distill-<YYYY-MM-DD>.md` 候选，内容变化时提示运行 `/ainmm:ainmm-self-improving`；同内容只提醒一次，无候选静默。

## 观测采集·进程内补采层（mod）

`hooks/register.ts`（纯 observe，失败静默）：

- **skill 真实展开**：`skill.prompt`，含自动加载等快照看不到的路径；附 `src/plugin` 来源（v2.1.299+）。
- **agent 真实启动与 offer**：`agent.spawn`（deny 不记，附解析后模型）；offer 类型被提供即记（死 agent 分母，会话内同类型去重）。
- **每 turn token**：`turn.complete` 的 in/out/cache 读写 + 模型 + 时长；子代理 turn 经 `agentId` → 类型映射归型。
- **任务台账**：`ainmm-task-register start|end <taskId> <描述>` Bash marker 显式注册，mod 解析代发 task-start / task-end；解析失败静默零脏账；`agent.spawn` 无活跃任务时兜底建 `auto-<sid8>`。
- **单写入口**：经 `obs-capture.py --append` 写同一台账（轮转/权限/开关复用）；报告按「mod 事件优先、快照兜底」去重。
- **`/ainmm-report` 面板**（1.9.0）：侧栏近 30 天概览 + [打开可视化面板]（探活起服 + 开浏览器）+ [停止]（Windows PowerShell 按命令行停进程，macOS/Linux `pkill`）+ [刷新]；对话窗输出块现场附着按钮。未装 `nexusops-obs` 时给安装指引，采集不受影响。

## 会话要点引擎 F0（mod）

`hooks/lifeguard.ts`（1.12.0 起）是 `hooks.json` 唯一 `modules` 项的宿主入口——先原样装配观测采集，再装配本引擎；纯 observe，零阻塞零 stderr。

- **要点条目流**：逐轮采集轮次号 / 类别 / 一句话内容 / 归属者（claude|user）/ 推断来源（deterministic|semantic）；只增不删，只活本会话进程，不落台账。
- **确定性信号（零模型成本）**：改动（Edit/Write/MultiEdit/NotebookEdit 按文件去重）、测试状态（Bash 命中 pytest/jest/vitest/mvn test/gradle test/npm test/go test 等，只认结构化 exitCode，判不了记「结果未知」）、里程碑（TodoWrite 全部 completed，每会话一次闩锁）、用户拍板（AskUserQuestion 应答直接记「决定」，归属=用户）。
- **语义打标（可关）**：`turn.complete` 频控（每 5 主循环轮至多 1 次、每会话 20 次上限）调 `$.model.complete` 单提示，输入为增量线索；输出行「类别|归属|内容」防御解析，失败该批缺失不补。
- **开关**：`AINMM_LIFEGUARD_ENABLED` 总开关、`AINMM_LIFEGUARD_SEMANTIC` 语义开关（/config，默认均开）。

## 会话资源仪表 F1（mod，1.13.0 起）

- **水位常亮**：`$.ui.status` 自有行，与图谱状态行并存；<70% 常态、70–85% 警示加 ⚠、≥85% 临终并估算剩余轮数；数据缺失保持上一状态不弹错。
- **将满预警**：85% 跨越一次 toast，含估算剩余轮数（压缩线余量 ÷ 近 5 轮平均增量向下取整，样本 <3 轮不给数字）；回落超 10 个百分点才允许再警，压缩后重置。
- **任务预算线**：`/ainmm-lifeguard` 裸开面板、`预算 <tokens>` 设定、`清除预算` 解除；预算按 cwd 跨会话累计；90% 状态行提示、100% 一次 toast，开局超线首刷即报。
- **水位详情面板**：水位 + 逐轮消耗曲线（▎=压缩点）+ 近 5 轮平均增量 + 套餐额度余量 + 预算按钮（预设 10k/50k/100k）；数据缺失「暂无数据」降级；仅活当前会话，不落全局台账。

## 临终托管 / 收束卡 / 压缩随行 F2/F3/S8（mod，1.13.0 起）

- **F2 临终托管**：水位首升过 85% 且有可托条目时，`$.model.complete`（haiku）把决定/结论/里程碑压成候选草稿，toast 提示并摆面板（[查看草稿][入册][忽略]）；无事可托只预警，生成失败静默放弃条目保留；[忽略] 后本周期不再提示。
- **确认入册**：未经 [入册] 确认的条目不写文件；仅勾选项经 `$.process.run` 调 `scripts/memory-candidate.py` 写 `.claude/memory/<日期>-<slug>.md`（frontmatter `source: lifeguard-deathbed`，正文标注候选待 `/ainmm:update` 收编），幂等追加根 `MEMORY.md` 索引行；零勾选/写入失败面板内如实反馈可重试。
- **F3 收束战绩卡**：`session.compact` 与 `session.end` 各快照一次，toast 一行会话收束（时长/轮次/token/改动文件）；缺失项标「-」不编造；面板「最近收束」出详单。
- **S8 压缩随行**：压缩且有未入册草稿时，把要点清单作为摘要保留指令随行注入；无条目/注入失败静默原样——绝不阻塞压缩，绝不写记忆。
