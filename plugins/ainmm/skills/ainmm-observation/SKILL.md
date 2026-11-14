---
name: ainmm-observation
description: AINMM 自进化观测。当用户要「看 skill 用得怎么样/自进化观测/月度观测报告/skill 使用频率/哪些 skill 没被触发/死 skill/漏触发/过度触发/调 skill description/数据驱动优化 skill/AI Coding 工程化复盘」时使用。跑 obs-report.py 对全局观测台账（~/.claude/observation/events.log，插件级 hook 跨项目采集）出维护视角报告（消费总览/死 skill/漏触发/过度触发候选）+ 调优建议，驱动 skill 体系数据化演进。不要用于：成熟度评估打分（用 ainmm:ainmm-guide）、上下文初始化（用 /ainmm:initialize）、需求开发、代码审查。
user-invocable: true
---

# ainmm-observation —— AINMM 自进化观测

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

对全局观测台账跑**确定性报告脚本**，**解释**结果并给反馈建议，驱动 skill 体系数据化演进。这是 ainmm **PA5 自进化**的执行入口——把「系统越用越好」从模糊感知变成**数据驱动**：插件级 hook 跨项目采集 → 全局台账 → 确定性报告 → 反馈调优 nexusops-plugins 的 skill 体系。

## 架构（插件级采集 + 全局台账 + 确定性报告）

观测对象是**插件库的 skill 体系**（nexusops-plugins），不是某个项目。三件套：

- **采集（两层，同写一台账）**：
  - **settings hook 快照**（`hooks/hooks.json` → `scripts/obs-capture.py`，stdin 模式）：skill 触发（Skill 工具）/ references 直读（Read 读到 skill 目录）/ agent 调度（Agent/Task 工具）+ **全工具 PostToolUse**（1.48.0 起不设 matcher——Bash 落 bash-post、其余非编辑工具落 tool-post，均附 err 尽力判定）+ prompt 领域意图分桶（聚合行只落摘要与 domain）+ 会话插件快照（死 skill 真分母）+ **head= git 快照**（session-start/stop/task 边界——产出归因原料）。
  - **全记录明细库**（1.48.0 起，同进程写）：`detail-<YYYYMM>.jsonl` 按月分文件——prompt 明文 + 完整工具输入（Bash 命令与 description、Edit/Write 的 old/new 等）+ err 标记 + 响应截断摘录（≤2000 字）。行为序列模式挖掘、失败归因、意图回查用明细库；**报告仍只出聚合指标**。`AINMM_OBS_FULL=false` 退回纯聚合。
  - **mod 进程内补采**（`hooks/register.ts`，Claude Code v2.1.287+，旧版静默忽略）：skill **真实展开**（skill.prompt，含 src/plugin 来源）、agent **真实启动**（agent.spawn，deny 不记）与 offer（死 agent 分母）、**每 turn token 用量**（turn.complete，in/out/cache 读写 + 模型 + 时长，子代理经 agentId 归型）与**瞬时上下文水位**（turn.step 逐请求在内存记末次响应 ctx，turn.complete 落行附 ctx= 字段——turn 的 in/cache 字段是逐响应求和，算不出瞬时水位）。经 `obs-capture.py --append` 写同一台账（单写入口：轮转/权限/开关复用）。
  - **模式提炼器**（1.48.0 起，Stop 触发）：`scripts/obs-distill.py` 节流 1h 扫近 24h 台账，确定性统计三类候选（命令反复失败 ≥3 / 固化线索 ≥5 次跨 2 会话 / 工具异常率 ≥50% 且 ≥10 次）落 `distill-<YYYY-MM-DD>.md`，报告 §5E 呈现——只产候选不落记忆/规则。
  - 双记去重：**mod 事件优先、快照兜底**——同会话有 mod 行时快照行不计为另一次消费（obs-report.py 钉死口径）。
- **计算**：`scripts/obs-report.py` 把指标口径钉死（join/去重/分桶/样本底线），两次运行同窗口同台账数字必然一致。
- **解释**：本 skill 读脚本输出，补写 §6 反馈建议——模型不即兴算数。

台账比会话转录活得久（转录默认 30 天清理，项目转录目录会消失）——快照与意图在**采集时**落全，历史追溯只依赖台账自身。

## 流程

1. **跑报告脚本**（一切数字出自脚本，不凭记忆、不手算）：

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/obs-report.py" --since <YYYY-MM-DD>
   ```

   月度复盘传上月首末日；看最近 30 天省略 `--since`；落盘加 `--out ~/.claude/observation/reports/skill-usage-<YYYY-MM>.md`。`${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位 `**/ainmm/scripts/obs-report.py`。台账不存在/恒空 → 检查：ainmm 是否启用、版本 ≥0.14、`/config` 面板是否关闭了 `AINMM_OBS_ENABLED`，如实报告无法观测的原因。§5 无数据但 skill 行有 → mod 未生效（ainmm <1.6 或 Claude Code <v2.1.287 或升级后未重启），如实标注不影响 §1-§4。装了独立观测 CLI `nexusops-obs`（PATH 可见且 `~/.claude/observation/observation.db` 已建）时，本脚本自动转发出 SQLite 台账报告（可视化面板 `nexusops-obs dashboard`；一次性迁移 `nexusops-obs import`，数字同口径），未装自动回退文本台账，本步骤用法不变。

2. **核对 §0 数据覆盖**：插件快照/意图分桶覆盖率低（0.14 前旧格式会话占比高）时，如实声明「本窗 §2-§4 可信度受限」，不硬凑结论；mod 采集覆盖率低（升级后新会话少）时同理声明「§5 token 维度样本薄、跨口径不可环比」；覆盖率随新数据积累自然回升。

3. **解释补写 §7 反馈建议**：结合 §1-§6 给可执行建议——调哪个 skill 的 description（按两段式边界：漏触发补触发词、过度触发收紧边界段）/ 哪个死 skill 合并下线（先排除「近期才装/场景少见」）/ 反模式分级怎么调 / 成本大头落在哪些 agent·模型·会话（§5，评估编排开销与模型选型）、哪些会话上下文水位超 45%~55% 警戒线（§5，「该开会话/该压缩」候选信号）。每条建议标注依据的指标行；**敢于摊开数据**，不健康指标最有价值；标「样本不足」的行不下结论。

4. **落盘**：`--out` 已写则把 §7 补进文件，否则全份写入 `~/.claude/observation/reports/skill-usage-<YYYY-MM>.md`（跟台账同处，不进任何 git）。用户未要求落盘则只在对话输出。

## 红线

- **报告口径**：只出聚合指标 + 文件路径，报告**不输出 prompt 明文/代码内容**（明细库 1.48.0 起全记录，仅本地按需查询、不进任何 git，报告不引用其明文）；台账/报告都在 `~/.claude/` 下不进任何 git。
- **不归因个人**：只讲机制/指标；漏触发/过度触发是候选信号不是定罪，处置前与用户确认，不自动改。
- **不手算指标**：数字只出自 obs-report.py（可复现），模型只做解释。

## 0. 架构决策：插件级 + 全局台账 + 确定性报告

观测对象是**插件库的 skill 体系**，不是某个项目——这决定了采集架构：

| | 外部原方案 | ainmm 实现（≥0.14） |
| --- | --- | --- |
| 语境 | 团队共用一套 skill，对单一 framework 仓 | 公共插件市场，skill 装到任意项目 |
| 采集单元 | 项目（`.agent/hooks/` per-repo） | **插件**（plugin 级 hook，装到哪采到哪） |
| 存储 | 项目本地日志 | **全局台账** `~/.claude/observation/events.log`，跨项目聚合 |
| 绕过判定基准 | 范式定义的目录锚定路径 | **意图分桶 + 文件类型**双信号（见 §2 漏触发） |
| 报告生成 | —— | **确定性脚本** `obs-report.py`（口径钉死可复现，模型只解释） |

维护者一个人在 N 个项目的会话，聚合起来就是对插件库的观测语料；将来推给团队，数据密度只会更高。

### 0.1 v0.13→v0.14 的教训（为什么重做采集与指标）

0.13 版五指标在真实台账（2 个月 / 77 会话 / 46 次 skill 触发）上验尸的结论：

- **绕过率不可解释**：编辑了 `.tsx` 没触发 react skill 的会话占 90%——但「改两行不需要方法论」是**设计目标**（宁可漏触发不过度触发），三个成因（琐碎编辑/description 没触发/故意绕开）共用一个数字，无法判读。
- **死 skill 无分母**：台账不记「该会话装了哪些插件」，未装≠没用，marketplace 清单当分母会误杀。
- **意图触发缺口自认不可算**：prompt 只有 sha256，隐私红线（正确）恰好删掉了调 description 需要的失败案例信号——反馈回路断在信息层。
- **指标靠模型即兴算**：join/去重口径每次不同，数字不可复现、不可月度对比。
- **单一消费形态**：只看 Skill 工具，agent 编排（agile-dev 全链）与 references 直读不可见。

v0.14 对症下药：意图分桶（§3）/ 插件快照（§3）/ 确定性报告脚本 / 三类消费形态。**教训本身是资产**——任何观测指标上线前，先拿真实数据验一遍「这个数字能回答什么问题、分母是什么」。

### 0.2 v1.5→v1.6 的 mod 采集升级（2026-10-21，为什么加进程内事件）

settings hook 快照的三类结构性盲区（mod 形态才看得到，见 docs/topics/mod-opportunities.md §2②）：

- **skill 只有工具调用快照**：PreToolUse(Skill) 看不到自动加载/命令展开等真实展开路径，也拿不到来源（哪个插件/项目级/内置）——`skill.prompt` 事件两者都有（src/plugin 字段需 Claude Code v2.1.299+）。
- **agent 只有调度快照**：PreToolUse(Agent) 在权限检查前触发，被拒的调度也入账；`agent.spawn` 的 next 解析才是真实启动（deny 不记），`agent.offer` 给出「被提供」分母（offer 多启动少 = 死 agent 候选，类比死 skill）。
- **token 完全没有**：`turn.complete` 的 e.usage 带每 turn 四项 token 计数 + 最后模型 + 子代理 agentId（取 turn.complete 而非 turn.step：usage 已逐响应求和，一行/turn，不占流式热路径）。

mod 与 settings hook **并存**（hooks.json 同时声明 `modules` 与 `hooks`），同一事件可能双记——口径钉死为**mod 事件优先、快照兜底**：同会话有 skill-prompt/agent-spawn 行时，该会话的 skill/agent 快照行不计为另一次消费；无 mod 行的会话（旧版 ainmm / Claude Code <v2.1.287）回退快照口径。token 维度只有 mod 会话，跨口径不环比。

### 0.3 v1.17.0 的水位口径修正（2026-10-29，turn 求和算不出瞬时水位）

水位指标首版直接拿 turn 行 `in+cache_r+cache_w` 除以模型窗口，真实台账上算出 30M / 15466% 的荒谬值。验尸结论：**turn.complete 的 usage 是逐响应求和**——agent 一轮跑 N 次工具调用就有 N 个请求，每个请求的 cache 都计入，求和 ≈ N × 上下文，**任何模型**都不能当瞬时水位用（判例再次验证 §0.1 教训：指标上线前先拿真实数据验「这个数字能回答什么问题、分母是什么」）。

修正：采集侧加 `turn.step` 观察者，逐请求只在内存记「末次响应 ctx」（上下文单调增长，末次请求即本 turn 峰值；Anthropic 协议形状各模型/路由翻译后同口径），turn.complete 落行附 `ctx=` 字段；报告侧窗口已知模型（claude 系）判 45%/55% 占比，窗口未知模型（glm 等）只列绝对值不判 %。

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

飞轮转起来的前提是**每一环都在**：没有台账就没有报告依据；报告没反馈就无从调优；**反馈需要差分信号**——调完 description 下个月要能验证「对的方向触发了没有」，这正是意图分桶存在的理由。

## 2. 指标（v2，插件库维护视角，obs-report.py 钉死口径）

- **样本底线**：任何率值分母 < 20 会话标「样本不足」，不下结论。单人维护者数据密度低，宁可少说不可说错。
- **三类消费形态**：skill（展开优先——mod skill-prompt 真实展开，快照 Skill 工具调用兜底）；skill-read（Read 直读 skill 目录文件——references 消费 + 绕过 Skill 工具的信号）；agent（真实启动优先——mod agent-spawn，快照 Agent/Task 调度兜底）。同一秒同 skill 重试去重；**mod 事件优先、快照兜底**的双记去重见 §0.2。

| 指标 | 定义 | 数据来源 | 判读口径 |
| --- | --- | --- | --- |
| **消费总览（§1）** | 三类消费形态各自的次数与参与会话数 + agent offer/启动分母表 | skill-prompt/skill、skill-read、agent-spawn/agent、agent-offer 行 | 频率本身只是背景板，价值在与其他指标交叉 |
| **死 skill（§2）** | 分母=窗口内**插件快照并集**中各插件的 skill 清单，零触发且零直读者 | session-start 的 plugins= × installed_plugins.json 枚举 | 装了才算；先排除「近期才装/场景少见」，合并下线需用户确认 |
| **漏触发候选（§3）** | 会话 prompt 命中某领域意图（dom 分桶），但该领域 skill 全程零触发零直读 | prompt 的 dom= × skill/skill-read 行 | **意图 + 相关类型编辑 + 零触发**才是重嫌疑；只意图命中可能只是随口一问。指向 description 触发词缺失 |
| **过度触发候选（§4）** | skill 触发的那类会话里，既无该领域意图命中也无该领域扩展名编辑（「双无」） | skill 行 × dom= × edit-post 扩展名 | 双无=边界太宽信号，指向 description 边界段缺失。不在领域表内的 skill 如实标「无法判定」 |
| **Token 成本（§5）** | 每 turn token（in/out/cache 读写）按归属（主循环/agent 类型）、模型、会话聚合 | mod turn 行 | 成本大头定位（哪个 agent/模型贵）、编排开销评估；只有 mod 会话，快照会话不在分母 |
| **上下文水位（§5）** | 会话峰值 = max(turn 行 `ctx=`)——末次响应瞬时上下文（1.17.0 起采集），窗口已知模型（claude 系）对近似窗口（含 [1m] 记 1M，否则 200K）判占比 | mod turn 行 ctx= 字段 | 45%~55% 经验警戒线：超线会话是「该开会话/该压缩」候选信号，非硬阈值；窗口未知模型只列绝对值不判 %；无 ctx 的旧行（1.17.0 前/零响应）不进水位；只有 mod 会话在分母 |
| **Harness 常驻成本（§5C）** | r:=常驻资产（AGENTS.md/CLAUDE.md/`.claude/rules/*.md`）累计暴露 = 窗口内最大字节 × 出现会话数；s:=项目 skills 潜在体积（触发才进上下文） | session-start harness= 键（1.47.0 起） | 高累计暴露 + §2/§3 零使用证据 + update 陈旧 → `/ainmm:eval` 高嫌疑抽检候选（rules 无真 A/B 走代理信号，处置需用户确认）；旧会话无此键不出分母 |
| **产出归因（§5D，1.48.0+）** | 会话产出 = head 快照对的 `git log start..end` 区间 commit（现场查询）；任务级看 §5A commit 列 | session-start/stop/task 行 head= | 回答「token 烧出了哪些 commit」；区间含同期其他会话 commit 非纯本会话产出；有编辑无 head 变化 = 未提交/仅探索线索 |
| **工具失败与模式候选（§5E，1.48.0+）** | 工具 err= 聚合（bash-post/tool-post/edit-post）+ obs-distill 三类统计候选（命令反复失败 ≥3 / 固化线索 ≥5 次跨 2 会话 / 工具异常率 ≥50% 且 ≥10 次） | err= 字段 + distill-<日期>.md | 错误重复基线（调优前后可对比）；err=- 不进失败分母；候选不自动落盘，确认走既有升维判据 |

- 意图分桶表 `scripts/obs-domains.json`：domain → {skill 前缀, 关键词, 相关扩展名}。ASCII 关键词做词边界匹配（java 不误命中 javascript、story 不误命中 history），中文子串匹配。**扩充插件库时同步维护**；宁可漏报不可误报。
- 上下文水位阈值 45%~55% 是外部经验口径（不是定理）——近似窗口、未计系统提示差异，随自观测数据校准。首版「turn 求和 ÷ 窗口」口径的翻车与修正见 §0.3。
- 次级指标（需要时才算，成本高）：**落地率**（skill 启动后 6h 内对应 cwd 仓是否产生 commit）、**GAP**（模型输出 vs 实际 commit 文件）——逐仓 git 查询，暂未脚本化。

## 3. Hook 基建（插件级采集 v2 + mod 补采层 v1.6）

### 事件 → 全局台账

settings hook 注册在 `plugins/ainmm/hooks/hooks.json` 的 `hooks` 键（plugin 级，装了 ainmm 的项目自动生效，项目侧零配置）；mod 注册在同文件 `modules` 键（`hooks/register.ts`，Claude Code v2.1.287+，旧版静默忽略——`modules` 与 `hooks` 可共存）：

| 事件（hook） | 台账 event | 载荷（聚合行） |
| --- | --- | --- |
| `SessionStart` | `session-start` | source ｜ host=主机名 ｜ **plugins=活跃插件快照 name@ver**（user 级 + projectPath 匹配 cwd 的 project 级，读 installed_plugins.json）｜ **harness=项目 harness 清单快照**（r:常驻资产 AGENTS.md/CLAUDE.md/`.claude/rules/*.md` 字节、s:项目 skills 潜在字节；1.47.0 起，只记文件名与字节不记内容；跨工具文件 `.cursor` 等不进 Claude 会话成本账不记——发现式盘点归 `/ainmm:eval`）｜ **head=git 短 sha**（1.48.0 起，非仓记 -） |
| `UserPromptSubmit` | `prompt` | sha256 摘要 + 长度 ｜ **dom=领域分桶**（本地按 obs-domains.json 匹配，≤4 个，只落 domain 名；**明文进明细库**，聚合行不落） |
| `PreToolUse`（`Skill`） | `skill` | skill 全名，不记参数（快照口径，被 mod 行遮蔽时兜底） |
| `PreToolUse`（`Agent\|Task`） | `agent` | subagent_type（调度快照，被 mod 行遮蔽时兜底） |
| `PostToolUse`（`Edit\|Write\|NotebookEdit\|MultiEdit`） | `edit-post` | 工具名 + 目标文件路径 ｜ err=0/1/-（1.48.0 起） |
| `PostToolUse`（`Bash`） | `bash-post` | err= ｜ 命令截断 160 字（1.48.0 起；命令与 description 全文在明细库） |
| `PostToolUse`（其余全部工具，1.48.0 起不设 matcher） | `tool-post` | 工具名 ｜ err=0/1/-（尽力判定，判不出记 -） |
| `PostToolUse`（`Read`） | `skill-read` | `plugin:skill`（仅当路径命中 skills/ 目录；与已装插件名比对定位 plugin，定位不到落裸 skill 名；非 skill 目录的 Read 落 tool-post） |
| `Stop` / `PreCompact` | `stop` / `compact` | head=git 短 sha（1.48.0 起）/ 压缩 trigger |

mod 进程内事件（v1.6.0，补 settings hook 看不到的信号；写同一台账——mod 经 `$.process.run` 调 `obs-capture.py --append`，**台账单写入口**：轮转/权限/开关检查都在 python 侧，`$.fs.write` 是整文件替换不可用）：

| mod 事件 | 台账 event | 载荷（脱敏） |
| --- | --- | --- |
| `skill.prompt` | `skill-prompt` | skill 全名（裸名+pluginName 拼回命名空间）｜ src=来源 ｜ plugin=插件名（来源字段需 v2.1.299+，旧版记 -） |
| `agent.spawn`（next 解析后） | `agent-spawn` | subagent_type ｜ model=解析后模型（deny 不记；agentId→类型映射供 turn 归型） |
| `agent.offer` | `agent-offer` | type ｜ src=来源（死 agent 分母；mod 侧会话内同类型去重） |
| `turn.complete` | `turn` | dur=ms ｜ in= ｜ out= ｜ cache_r= ｜ cache_w= ｜ model=最后应答模型 ｜ agent=类型或-（主循环；无 usage 的零响应 turn 不落行） |

台账：`~/.claude/observation/events.log`，单文件多事件，行格式 `时间戳 | event | sid(8位) | cwd | 载荷...`。**台账比会话转录活得久**（转录默认 30 天清理、项目转录目录会消失）——所以快照/意图在采集时落全，历史追溯只依赖台账自身。

**运维**：目录 700 / 文件 600；超 10MB 原子并入当月 `events-<YYYYMM>.log` 永久归档（1.48.0 起废弃 `.1` 单代覆盖，历史不丢）；明细库 detail-<YYYYMM>.jsonl 天然按月分文件；开关走 userConfig 面板（`AINMM_OBS_ENABLED`，mod 侧读 register options、settings hook 侧读注入的 `CLAUDE_PLUGIN_OPTION_*`）：`AINMM_OBS_ENABLED=false` 全局关、`AINMM_OBS_FULL=false` 只关全记录明细库（退回纯聚合）、`AINMM_OBS_TRACK_READS=false` 只关 Read 采集（PostToolUse(Read) 每次 Read 拉起 python 做路径过滤，异步不阻塞但重度阅读会话有 CPU 开销，介意可关，只损 skill-read 指标）。依赖 python3/python/py（解释器解析链，Windows 三者任一即可）。历史行（0.14 前旧格式 / 1.6 前无 mod 事件 / 1.48 前无 bash-post·tool-post·err·head）obs-report.py 自动容错，不进新指标分母。

**已知局限（写进报告 §0）**：子代理内部 Skill/Read 是否触发 plugin hook 未经验证——agile-dev 编排靠主会话 agent 事件兜底可见；意图分桶是关键词近似，是候选信号不是结论；mod 事件（含 token）只有 Claude Code ≥v2.1.287 的会话有，§5 与快照口径不环比；err 判定是 tool_response 形状的尽力解析（判不出记 -，不进失败分母）。

> 历史注记：v0.10 曾用 per-project 脚手架（无法跨项目聚合，0.11 废弃）；v0.10 bash heredoc 吞 stdin 致日志恒空（0.12 起纯 Python 单文件，stdin 直读）；v0.11.1 撤 PreToolUse(Edit)（同步阻塞，每次编辑 ~160ms python 冷启动）。

### 记录边界（1.48.0 全记录裁定，采集即责任）

- **两层记录**：聚合台账 events.log（口径兼容历史报告）+ 全记录明细库 detail-<YYYYMM>.jsonl（prompt 明文 + 完整工具输入 + err 标记；工具响应只落 ≤2000 字截断摘录，不整份复制文件内容）。
- **本地边界不变**：台账/明细库/报告都在 `~/.claude/` 下（目录 700/文件 600），**不进任何 git、不上传**。
- **报告只出聚合指标 + 文件路径**——明细库仅按需人工查询（失败归因/意图回查），报告与建议不引用明文。
- `AINMM_OBS_FULL=false` 退回纯聚合口径（1.47 及之前的行为）。
- 处置建议需用户确认，不自动改。

## 4. 观测报告（obs-report.py 生成 §0-§6，模型补建议段）

```bash
python3 scripts/obs-report.py [--since YYYY-MM-DD] [--until ...] [--min-sample 20] [--out FILE]
```

分段语义：§0 数据来源与覆盖（快照/意图/**mod** 覆盖率、多主机、局限声明）→ §1 消费总览（含 agent offer/启动分母表）→ §2 死 skill（真分母）→ §3 漏触发候选（明细最多 15 行，按「意图+编辑+零触发」分重嫌疑）→ §4 过度触发候选（双无判据，无法判定者如实列出）→ §5 Token 成本（归属/模型/top 会话/上下文水位，仅 mod 会话）→ §5C harness 常驻成本榜（r:常驻/s:按需分账，1.47.0 起）→ §5D 会话产出归因（head 区间 commit，1.48.0 起）→ §5E 工具失败与模式候选（err 聚合 + distill 候选，1.48.0 起）→ §6 口径备忘（含 mod 优先快照兜底去重）→ §7 反馈建议（模型解释：调哪个 description / 合并下线 / 分级调整 / 成本大头与水位超线定位 / harness 高暴露低证据资产指路 `/ainmm:eval`，每条标依据行 + 「需用户确认」）。

**原则：敢于摊开数据。** 漏触发多、死 skill 多、过度触发——这些「不健康」指标比「用了多少次」更有价值，因为它们暴露问题。月度复盘的 90% 价值在问题里。

## 5. 反馈回路

报告建议 → **用户确认** → 落盘调优（都在 nexusops-plugins 仓库）：

- 调 skill **description**（按 §6 两段式边界写法）——漏触发补触发词（§3），过度触发收紧边界段（§4）。
- **合并/下线死 skill**（§2，先排除近期才装/场景少见）。
- **确认 §5E 模式候选**：反复失败命令 → 修环境/前置检查进 PREREQUISITES；固化线索 → 按升维判据（≥3 次）固化 hook/skill；工具异常率 → 核对使用姿势或环境。候选不自动落盘，确认走既有判据。
- 调**反模式分级**（P0/P1/P2 上下挪）——过严降使用率，过松漏拦截。
- 调优后 `plugin.json` + `marketplace.json` 版本同步、push、重启 Claude Code 生效。**下个观测窗验证**：§3 该领域的零触发会话数应下降——这就是差分信号闭环。

**维护 owner**：skill / hook / 报告需要 owner。无人维护飞轮必停——周期性跑一次报告是真实成本，不是可选项。

## 6. description 调优准则（两段式边界声明）

skill description 是「70% 的工作」——难的不是内容，是让 agent 在正确场景**想到**用它。**description 不是关键词堆叠，是边界声明**：

```
什么时候该触发（用户会自然说的场景词）
+
什么时候不该触发（边界外场景，防过度触发）
```

写「什么场景该触发」+「什么场景不该触发」两段，**明确边界比堆关键词有效**。边界太宽 → 过度触发，开发者烦、长期降低主动使用率；边界太窄 → 漏触发，skill 形同虚设。当前策略倾向「宁可漏触发也不过度触发」。台账 §3/§4 指标就是这条准则的数据校验：§3 持续高企才考虑放宽触发词，§4 双无占比高则收紧边界段。

## 7. 反模式分级（P0 / P1 / P2）

陷阱/反模式清单按严重度分级，**「严」和「好用」冲突，需要持续微调**：

- **P0**（必须拦截，不知道就会写错且后果重）→ `.claude/rules/known-bad-patterns.md` 红线精选（自动加载）
- **P1**（提醒不强拦，该注意但不致命）→ 完整清单（按需读）
- **P2**（仅 review 时建议，风格/倾向）→ review 检查项

范式过严会让开发者觉得「用 skill 比手写还累」，落地率下降；分级后使用率回升。**范式是给人用的，不是给人受罪的。**分级粒度随观测报告微调。

## 自检（观测报告交付前）

- [ ] 一切数字出自 obs-report.py（未手算）；窗口与样本底线如实标注。
- [ ] §0 声明了数据覆盖（快照/意图/**mod** 覆盖率）与局限（子代理未验证、意图是关键词近似、token 只有 mod 会话）。
- [ ] 标「样本不足」的行没有下结论；死 skill 先排除了「近期才装/场景少见」。
- [ ] 报告未输出 prompt 明文/代码内容（明细库仅本地按需查询，报告不引用）；只出聚合指标 + 文件路径。
- [ ] 不归因个人（只讲机制/指标）；漏触发/过度触发表述为候选信号。
- [ ] 建议可执行（具体到调哪个 description/哪个 skill 怎么处置），每条标依据指标行 + 「需用户确认」。
- [ ] 报告落 `~/.claude/observation/reports/`，未进任何 git。

## 与 ainmm 其他能力的衔接

- 观测闭环（hook 采集 + 全局台账 + 确定性报告 + 反馈调优）是 **D5 自进化 12-16 分 / ML4 量化级** 的证据——有没有台账、有没有报告，评估分支据此打分。
- 评审质量旁路指标（评审轮次 rounds-to-pass / 误报率 / 判例分级）出自各项目 `.claude/specs/<specId>/check_reports/` 的「判例记录」（agile-dev dev 命令返工闭环落盘），**不进全局台账、obs-report.py 不统计**——要分析按判例记录单独汇总，别在台账/报告里找。
