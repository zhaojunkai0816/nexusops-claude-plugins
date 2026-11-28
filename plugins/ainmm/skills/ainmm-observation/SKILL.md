---
name: ainmm-observation
description: "AINMM 自进化观测：跑 obs-report.py 对全局观测台账（~/.claude/observation/events.log，插件级 hook 跨项目采集）出维护视角报告（消费总览/死 skill/漏触发/过度触发候选）与调优建议。当用户要「自进化观测/月度观测报告/skill 使用频率/死 skill/漏触发/过度触发/调 skill description/数据驱动优化 skill/AI Coding 工程化复盘」时使用。"
user-invocable: true
---

# ainmm-observation —— AINMM 自进化观测

> Windows 提示：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

对全局观测台账跑确定性报告脚本，解释结果并给反馈建议，驱动 skill 体系数据化演进。

## 架构（插件级采集 + 全局台账 + 确定性报告）

观测对象是插件库的 skill 体系（nexusops-plugins），不是某个项目。组件三件套：

### 采集（两层，同写一台账）

#### 快照层（settings hook）

- settings hook 快照（`hooks/hooks.json` → `scripts/obs-capture.py`，stdin 模式）。
- settings hook 采三类消费事件（skill / skill-read / agent）+ 全工具 PostToolUse（err 尽力判定）。
- PostToolUse 1.48.0 起不设 matcher：Bash 落 bash-post，其余非编辑工具落 tool-post。
- 附带采集 prompt 领域意图分桶：聚合行只落摘要与 domain。
- 附带采集会话插件快照：死 skill 真分母。
- 附带采集 head= git 快照：session-start/stop/task 边界，产出归因原料。
- 全记录明细库（1.48.0 起，同进程写）：`detail-<YYYYMM>.jsonl` 按月分文件。
- 明细库落 prompt 明文 + 完整工具输入 + err 标记 + 响应截断摘录（≤2000 字）。
- 完整工具输入含 Bash 命令与 description、Edit/Write 的 old/new 等，响应不整份复制文件内容。
- 明细库用于行为序列模式挖掘、失败归因、意图回查，报告仍只出聚合指标。
- `AINMM_OBS_FULL=false` 退回纯聚合口径（1.47 及之前的行为）。

#### mod 层与提炼器

- mod 进程内补采（`hooks/register.ts`，Claude Code v2.1.287+，旧版静默忽略）。
- mod 采 skill 真实展开（skill.prompt，含 src/plugin 来源）。
- mod 采 agent 真实启动（agent.spawn，deny 不记）与 offer（死 agent 分母）。
- mod 采每 turn token 用量（in/out/cache 读写 + 模型 + 时长）与瞬时上下文水位（turn.complete 落行附 ctx= 字段）。
- 子代理 token 经 agentId 归型。
- mod 经 `obs-capture.py --append` 写同一台账，单写入口（轮转/权限/开关复用）。
- 模式提炼器（1.48.0 起，Stop 触发）：`scripts/obs-distill.py` 节流 1h 扫近 24h 台账。
- 提炼结果确定性统计三类候选，落 `distill-<YYYY-MM-DD>.md`，报告 §5E 呈现，只产候选不落记忆/规则。
- 提炼候选判据：命令反复失败 ≥3、固化线索 ≥5 次跨 2 会话、工具异常率 ≥50% 且 ≥10 次。

### 计算与解释

- 计算：`scripts/obs-report.py` 把指标口径钉死（join/去重/分桶/样本底线），两次运行同窗口同台账数字必然一致。
- 解释：本 skill 读脚本输出补写反馈建议，模型不即兴算数。
- 双记去重：mod 事件优先、快照兜底，同会话有 mod 行时快照行不计为另一次消费（obs-report.py 钉死口径）。
- 台账 `~/.claude/observation/events.log` 比会话转录活得久：快照与意图在采集时落全，历史追溯只依赖台账自身。

## 流程

1. 跑报告脚本（一切数字出自脚本，不凭记忆、不手算）：

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/obs-report.py" --since <YYYY-MM-DD>
   ```

   - 月度复盘传上月首末日，看最近 30 天省略 `--since`。
   - 落盘加 `--out ~/.claude/observation/reports/skill-usage-<YYYY-MM>.md`。
   - `${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位 `**/ainmm/scripts/obs-report.py`。
   - 台账不存在或恒空：检查 ainmm 是否启用、版本 ≥0.14、`/config` 面板是否关闭了 `AINMM_OBS_ENABLED`，如实报告无法观测的原因。
   - §5 无数据但 skill 行有：mod 未生效（ainmm <1.6 或 Claude Code <v2.1.287 或升级后未重启），如实标注，不影响 §1-§4。
   - 装了独立观测 CLI `nexusops-obs`（PATH 可见且 `~/.claude/observation/observation.db` 已建）时自动转发。
   - 转发目标是 SQLite 台账报告，本步骤用法不变。
   - 未装自动回退文本台账。
   - `nexusops-obs dashboard` 看可视化面板，`nexusops-obs import` 做一次性迁移，数字同口径。

2. 核对 §0 数据覆盖：

   - 插件快照/意图分桶覆盖率低（0.14 前旧格式会话占比高）：如实声明「本窗 §2-§4 可信度受限」，不硬凑结论。
   - mod 采集覆盖率低（升级后新会话少）：声明「§5 token 维度样本薄、跨口径不可环比」。
   - 覆盖率随新数据积累自然回升。

3. 解释补写 §7 反馈建议：

   - 结合 §1-§6 给可执行建议，处置方向见「反馈回路」「description 调优准则」两节。
   - 每条建议标注依据的指标行。
   - 标「样本不足」的行不下结论。

4. 落盘：`--out` 已写则把 §7 补进文件，否则全份写入 `~/.claude/observation/reports/skill-usage-<YYYY-MM>.md`（跟台账同处，不进任何 git）。用户未要求落盘则只在对话输出。

## 红线

- 报告只出聚合指标 + 文件路径，不输出 prompt 明文/代码内容。
- 台账、明细库、报告都在 `~/.claude/` 下（目录 700/文件 600），不进任何 git、不上传。
- 明细库仅本地按需人工查询（失败归因/意图回查），报告与建议不引用其明文。
- 不归因个人：只讲机制/指标。
- 漏触发/过度触发是候选信号不是定罪，处置前与用户确认，不自动改。
- 不手算指标：数字只出自 obs-report.py（可复现），模型只做解释。

## 前置：口径铁律

- 观测单元是插件而非项目：hook 装到哪采到哪，跨项目聚合进全局台账，报告由 `obs-report.py` 确定性生成（口径钉死可复现，模型只解释）。
- 指标设计铁律：任何观测指标上线前，先拿真实台账验「这个数字能回答什么问题、分母是什么」，分母不清的指标不可判读，宁可不上线。

## 1. 观测闭环（飞轮）

```
设计/范式（长期决策、知识资产，落 nexusops-plugins 各插件 references）
      │  抽出范式、编码进 Skill
      ▼
Skill 矩阵（nexusops-plugins 各插件 SKILL.md + description）
      │  agent 按 description 触发（装了插件的项目里）
      ▼
agent 执行（skill 触发 / references 直读 / agent 调度 三类消费形态）
      │  插件级 hook 采集（事件 → 全局台账，含意图分桶与插件快照）
      ▼
~/.claude/observation/events.log（跨项目聚合，比转录活得久）
      │  周期性跑 obs-report.py（确定性口径）
      ▼
观测报告（消费总览/死 skill/漏触发/过度触发 + 样本底线标注）
      │  模型解释反馈建议 → 用户确认
      ▼
回到 nexusops-plugins 的 description / 反模式分级 / skill 取舍（闭环）
```

飞轮每一环都在才转得动：没有台账就没有报告依据，报告没反馈就无从调优。反馈需要差分信号，调完 description 下个月要能验证「对的方向触发了没有」，这正是意图分桶存在的理由。

## 2. 指标（v2，插件库维护视角，obs-report.py 钉死口径）

### 口径底线

- 样本底线：任何率值分母 < 20 会话标「样本不足」，不下结论。单人维护者数据密度低，宁可少说不可说错。
- 三类消费形态：
  - skill：mod skill-prompt 真实展开优先，快照 Skill 工具调用兜底。
  - skill-read：Read 直读 skill 目录文件，references 消费 + 绕过 Skill 工具的信号。
  - agent：mod agent-spawn 真实启动优先，快照 Agent/Task 调度兜底。
  - 同一秒同 skill 重试去重（双记去重口径见「架构」节）。

### 指标表

| 指标 | 定义 | 数据来源 | 判读口径 |
| --- | --- | --- | --- |
| 消费总览（§1） | 三类消费形态各自次数与参与会话数 + agent offer/启动分母表 | skill-prompt/skill、skill-read、agent-spawn/agent、agent-offer 行 | 频率是背景板，价值在与其他指标交叉判读 |
| 死 skill（§2） | 窗口内插件快照并集中各插件 skill 清单，零触发且零直读者 | session-start plugins= 快照 | 装了才算，先排除「近期才装/场景少见」，合并下线需用户确认 |
| 漏触发候选（§3） | prompt 命中领域意图（dom 分桶），该领域 skill 零触发零直读 | prompt 的 dom= × skill/skill-read 行 | 意图 + 相关类型编辑 + 零触发才是重嫌疑，只意图命中可能只是随口一问 |
| 过度触发候选（§4） | skill 触发的会话里，既无该领域意图命中也无该领域扩展名编辑（双无） | skill 行 × dom= × edit-post 扩展名 | 双无 = 边界太宽信号，指向 description 边界段缺失 |
| Token 成本（§5） | 每 turn token（in/out/cache 读写）按归属、模型、会话聚合 | mod turn 行 | 成本大头定位与编排开销评估，仅 mod 会话在分母 |
| 上下文水位（§5） | 会话峰值 = max(turn 行 ctx=)（1.17.0 起采集） | mod turn 行 ctx= 字段 | 45%~55% 经验警戒线（非硬阈值），超线是「该开会话/该压缩」候选信号 |
| Harness 常驻成本（§5C） | r: 常驻资产累计暴露，s: 项目 skills 潜在体积 | session-start harness= 键（1.47.0 起） | 高暴露 + 零使用证据 + update 陈旧 → `/ainmm:eval` 高嫌疑抽检候选 |
| 产出归因（§5D，1.48.0+） | 会话产出 = head 快照对区间的 commit | session-start/stop/task 行 head= | 回答「token 烧出了哪些 commit」，区间含同期其他会话 commit |
| 工具失败与模式候选（§5E，1.48.0+） | 工具 err= 聚合 + obs-distill 三类候选（判据见「架构」节） | err= 字段 + distill-<日期>.md | 错误重复基线（调优前后可对比），候选不自动落盘 |

### 指标细则

- 意图分桶表 `scripts/obs-domains.json`：domain → {skill 前缀, 关键词, 相关扩展名}。
- ASCII 关键词词边界匹配（java 不误命中 javascript、story 不误命中 history），中文子串匹配。
- 分桶表扩充插件库时同步维护，宁可漏报不可误报。
- 水位窗口已知模型（claude 系）判占比：含 [1m] 记 1M，否则 200K。
- ctx= 即末次响应瞬时上下文。
- 窗口未知模型只列绝对值不判 %，无 ctx 的旧行（1.17.0 前或零响应）不进水位。
- 上下文水位阈值 45%~55% 是外部经验口径（近似窗口、系统提示差异未计入），随自观测数据校准。
- 5C 的 r: 累计暴露 = 窗口内最大字节 × 出现会话数。
- 5C 判读走代理信号（成本 × 使用 × 陈旧 × 违反复发，rules 无真 A/B），处置需用户确认。
- 旧会话无 harness= 键不出 §5C 分母。
- §5D 会话产出 = head 快照对的 `git log start..end` 区间 commit（现场查询）。
- §5D 有编辑无 head 变化 = 未提交/仅探索线索，任务级产出看 §5A commit 列。
- 次级指标（暂未脚本化，逐仓 git 查询，需要时才算）。
- 落地率 = skill 启动后 6h 内对应 cwd 仓是否产生 commit。
- GAP = 模型输出 vs 实际 commit 文件。

## 3. Hook 基建（插件级采集 v2 + mod 补采层 v1.6）

### 事件 → 全局台账

settings hook 注册在 `plugins/ainmm/hooks/hooks.json` 的 `hooks` 键（plugin 级，装了 ainmm 的项目自动生效，项目侧零配置）；mod 注册在同文件 `modules` 键（`hooks/register.ts`，Claude Code v2.1.287+，旧版静默忽略，`modules` 与 `hooks` 可共存）。

### 快照事件（settings hook）

| 事件（hook） | 台账 event | 载荷（聚合行） |
| --- | --- | --- |
| `SessionStart` | `session-start` | source、host=、plugins=、harness=、head= |
| `UserPromptSubmit` | `prompt` | sha256 摘要 + 长度、dom=、synthetic 标记 |
| `PreToolUse`（`Skill`） | `skill` | skill 全名，不记参数（快照口径，mod 遮蔽时兜底） |
| `PreToolUse`（`Agent\|Task`） | `agent` | subagent_type（调度快照，mod 遮蔽时兜底） |
| `PostToolUse`（`Edit\|Write\|NotebookEdit\|MultiEdit`） | `edit-post` | 工具名 + 目标文件路径、err=0/1/- |
| `PostToolUse`（`Bash`） | `bash-post` | err=、命令截断 160 字 |
| `PostToolUse`（其余全部工具，1.48.0 起不设 matcher） | `tool-post` | 工具名、err=0/1/-（尽力判定） |
| `PostToolUse`（`Read`） | `skill-read` | `plugin:skill`（路径命中 skills/ 目录才记） |
| `Stop` / `PreCompact` | `stop` / `compact` | head=git 短 sha / 压缩 trigger |

字段细则：

- plugins=：活跃插件快照 name@ver，读 installed_plugins.json。
- 覆盖 user 级 + projectPath 匹配 cwd 的 project 级。
- harness=（1.47.0 起）：r: 常驻资产与 s: 项目 skills 的字节快照，只记文件名与字节。
- r: 常驻资产 = AGENTS.md、CLAUDE.md、`.claude/rules/*.md`。
- 跨工具文件（`.cursor` 等）不进 Claude 会话成本账，不记，发现式盘点归 `/ainmm:eval`。
- head=（1.48.0 起）：git 短 sha，非仓记 -。
- dom=（≤4 个）：本地按 obs-domains.json 匹配，聚合行只落 domain 名，prompt 明文进明细库。
- synthetic：宿主合成消息（后台任务回执/本地命令回显/斜杠命令展开）记 synthetic + 长度，仍计轮次不参与分桶。
- bash-post（1.48.0 起）命令截断 160 字，命令与 description 全文在明细库。
- skill-read：与已装插件名比对定位 plugin，定位不到落裸 skill 名，非 skill 目录的 Read 落 tool-post。
- err=（1.48.0 起）：0 成功 / 1 失败 / - 判不出，err=- 不进失败分母。

### mod 补采事件

mod 进程内事件（v1.6.0，补 settings hook 看不到的信号，写同一台账）：mod 经 `$.process.run` 调 `obs-capture.py --append`，台账单写入口，轮转/权限/开关检查都在 python 侧（`$.fs.write` 是整文件替换不可用）。

| mod 事件 | 台账 event | 载荷（脱敏） |
| --- | --- | --- |
| `skill.prompt` | `skill-prompt` | skill 全名、src=来源、plugin=插件名 |
| `agent.spawn`（next 解析后） | `agent-spawn` | subagent_type、model=解析后模型 |
| `agent.offer` | `agent-offer` | type、src=来源（死 agent 分母） |
| `turn.complete` | `turn` | dur=ms、in=、out=、cache_r=、cache_w=、model=、agent= |

mod 字段细则：

- skill-prompt：裸名 + pluginName 拼回命名空间，src 来源字段需 v2.1.299+（旧版记 -）。
- agent-spawn：deny 不记，agentId→类型映射供 turn 归型。
- agent-offer：mod 侧会话内同类型去重。
- turn：model= 最后应答模型，agent= 类型或 -（主循环），无 usage 的零响应 turn 不落行。
- ctx=：turn.step 逐请求在内存记末次响应 ctx，turn.complete 落行附 ctx= 字段。

台账行格式 `时间戳 | event | sid(8位) | cwd | 载荷...`，落 `~/.claude/observation/events.log`，单文件多事件。

### 台账运维

- 目录 700 / 文件 600。
- 超 10MB 原子并入当月 `events-<YYYYMM>.log` 永久归档，历史不丢。
- 明细库 `detail-<YYYYMM>.jsonl` 天然按月分文件。
- 开关走 userConfig 面板（`AINMM_OBS_ENABLED`）。
- mod 侧读 register options，settings hook 侧读注入的 `CLAUDE_PLUGIN_OPTION_*`。
- `AINMM_OBS_ENABLED=false` 全局关。
- `AINMM_OBS_FULL=false` 只关全记录明细库，退回纯聚合。
- `AINMM_OBS_TRACK_READS=false` 只关 Read 采集，只损 skill-read 指标。
- Read 采集异步拉起 python 做路径过滤，重度阅读会话有 CPU 开销，介意可关。
- 依赖 python3/python/py 解释器解析链（Windows 三者任一即可）。
- 历史行 obs-report.py 自动容错，不进新指标分母。
- 历史行 = 0.14 前旧格式、1.6 前无 mod 事件、1.48 前无 bash-post、tool-post、err、head。

### 已知局限

已知局限（写进报告 §0）：

- 子代理内部 Skill/Read 是否触发 plugin hook 未经验证，agile-dev 编排靠主会话 agent 事件兜底可见。
- 意图分桶是关键词近似，是候选信号不是结论。
- mod 事件（含 token）只有 Claude Code ≥v2.1.287 的会话有，§5 与快照口径不环比。
- err 判定是 tool_response 形状的尽力解析（判不出记 -，不进失败分母）。

## 4. 观测报告（obs-report.py 生成 §0-§6，模型补建议段）

```bash
python3 scripts/obs-report.py [--since YYYY-MM-DD] [--until ...] [--min-sample 20] [--budget 30] [--out FILE]
```

分段语义：

- §0 数据来源与覆盖（快照/意图/mod 覆盖率、多主机、局限声明）。
- §1 消费总览（含 agent offer/启动分母表）。
- §2 死 skill（真分母）。
- §3 漏触发候选（明细超预算压行，按「意图+编辑+零触发」分重嫌疑）。
- §4 过度触发候选（双无判据，无法判定者如实列出）。
- §5 Token 成本（归属/模型/top 会话/上下文水位，仅 mod 会话）。
- §5C harness 常驻成本榜（r:常驻 / s:按需分账，1.47.0 起）。
- §5D 会话产出归因（head 区间 commit，1.48.0 起）。
- §5E 工具失败与模式候选（err 聚合 + distill 候选，1.48.0 起）。
- §4B outcome 信号（收尾自报 success/failure：per-skill 聚合 + disputed 候选 + failure 负例，1.70.0 起）。
- §6 口径备忘（含 mod 优先快照兜底去重）。
- §7 反馈建议（模型解释：调 description / 合并下线 / 分级调整 / 成本与水位超线定位 / 高暴露资产指路 `/ainmm:eval`）。

注入预算（压行降级）：每段清单行数上限 `--budget`（默认 30，0 = 全量）。超限条目压一行保留线索（名称逗号连排或条数提示），防止长清单（死 skill 可达数百行）撑爆消费方上下文，要看全量清单传 `--budget 0`。

原则：敢于摊开数据。漏触发多、死 skill 多、过度触发，这些「不健康」指标比「用了多少次」更有价值，月度复盘的 90% 价值在问题里。

## 5. 反馈回路

报告建议 → 用户确认 → 落盘调优（都在 nexusops-plugins 仓库）：

- 调 skill description：漏触发补触发词（§3），过度触发收紧边界段（§4），写法见「description 调优准则」节。
- 合并/下线死 skill（§2）：先排除「近期才装/场景少见」。
- 确认 §5E 模式候选：
  - 反复失败命令 → 修环境/前置检查进 PREREQUISITES。
  - 工具异常率 → 核对使用姿势或环境。
  - 固化线索 → 走 `ainmm:ainmm-self-improving` 的升维判据。
  - 候选不自动落盘，确认走既有判据。
- 确认 §4B 存疑候选：
  - disputed 判据（failure ≥2 且 success=0 且跨 ≥2 会话）命中的知识/skill → 走 `/ainmm:update` 降权/停用对账。
  - observe 只列清单不自动改。
  - failure 明细做沉淀/蒸馏的负例规避提示。
- 调反模式分级（P0/P1/P2 上下挪），分级定义见「反模式分级」节。
- 调优后 `plugin.json` + `marketplace.json` 版本同步、push、重启 Claude Code 生效。
- 下个观测窗验证：§3 该领域的零触发会话数应下降，这就是差分信号闭环。
- 维护 owner：skill / hook / 报告需要 owner，无人维护飞轮必停，周期性跑一次报告是真实成本，不是可选项。

## 6. description 调优准则（只写正向触发）

skill description 是「70% 的工作」：难的不是内容，是让 agent 在正确场景想到用它。

- description 只写能力 + 正向触发。
- 不写「不要用于」否定边界，不写「归 X / 查 X」归属路由，边界内容（不做什么、换哪个入口）放正文。
- 台账 §3/§4 指标是数据校验：§3 持续高企才考虑放宽触发词。
- 误触发用 should-not-trigger 查询集测，测出再改描述或加 `disable-model-invocation`。

## 7. 反模式分级（P0 / P1 / P2）

陷阱/反模式清单按严重度分级，「严」和「好用」冲突，需要持续微调：

- P0（必须拦截：不知道就会写错且后果重）→ `.claude/rules/known-bad-patterns.md` 红线精选（自动加载）。
- P1（提醒不强拦：该注意但不致命）→ 完整清单（按需读）。
- P2（仅 review 时建议：风格/倾向）→ review 检查项。

分级过严会让开发者觉得「用 skill 比手写还累」，落地率下降；分级后使用率回升。范式是给人用的，不是给人受罪的，分级粒度随观测报告微调。

## 自检（观测报告交付前）

- [ ] 一切数字出自 obs-report.py（未手算），窗口与样本底线如实标注。
- [ ] 标「样本不足」的行没有下结论。
- [ ] 报告未输出 prompt 明文/代码内容，只出聚合指标 + 文件路径。
- [ ] 不归因个人（只讲机制/指标），漏触发/过度触发表述为候选信号。

## 与 ainmm 其他能力的衔接

- 观测闭环（hook 采集 + 全局台账 + 确定性报告 + 反馈调优）是 D5 自进化 12-16 分 / ML4 量化级的证据，评估分支据此打分。
- 评审质量旁路指标（评审轮次 rounds-to-pass / 误报率 / 判例分级）出自各项目 check_reports 判例记录。
- 判例记录落 `.claude/specs/<specId>/check_reports/`，由 /agile-dev:director 返工闭环落盘。
- 旁路指标不进全局台账、obs-report.py 不统计，要分析按判例记录单独汇总，别在台账/报告里找。
