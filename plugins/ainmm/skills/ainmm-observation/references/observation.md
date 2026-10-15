# 自进化观测（Skill 使用观测方法论）

> 借鉴淘天天猫 AI 助手团队《AI Coding 工程化》方法论（AI Coding 部分）。原文：https://mp.weixin.qq.com/s/fhcbG2_IyDq-QuH_dBHT-g
> 本文件是 ainmm **PA5 自进化**的工程实现——把「系统越用越好」从模糊感知变成**数据驱动**：插件级 hook 跨项目采集 → 全局台账 → 确定性报告 → 反馈调优 nexusops-plugins 的 skill 体系。
> 执行入口：`ainmm:ainmm-observation` skill。

## 0. 架构决策：插件级 + 全局台账 + 确定性报告

观测对象是**插件库的 skill 体系**，不是某个项目——这决定了采集架构：

| | 淘天原方案 | ainmm 实现（≥0.14） |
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
      │  模型解释 §6 反馈建议 → 用户确认
      ▼
回到 nexusops-plugins 的 description / 反模式分级 / skill 取舍（闭环）
```

飞轮转起来的前提是**每一环都在**：没有台账就没有报告依据；报告没反馈就无从调优；**反馈需要差分信号**——调完 description 下个月要能验证「对的方向触发了没有」，这正是意图分桶存在的理由。

## 2. 指标（v2，插件库维护视角，obs-report.py 钉死口径）

- **样本底线**：任何率值分母 < 20 会话标「样本不足」，不下结论。单人维护者数据密度低，宁可少说不可说错。
- **三类消费形态**：skill（Skill 工具触发，`插件:skill` 全名）；skill-read（Read 直读 skill 目录文件——references 消费 + 绕过 Skill 工具的信号）；agent（Agent/Task 调度 `subagent_type`——agile-dev 编排路径）。同一秒同 skill 重试去重。

| 指标 | 定义 | 数据来源 | 判读口径 |
| --- | --- | --- | --- |
| **消费总览（§1）** | 三类消费形态各自的次数与参与会话数 | skill/skill-read/agent 行 | 频率本身只是背景板，价值在与其他指标交叉 |
| **死 skill（§2）** | 分母=窗口内**插件快照并集**中各插件的 skill 清单，零触发且零直读者 | session-start 的 plugins= × installed_plugins.json 枚举 | 装了才算；先排除「近期才装/场景少见」，合并下线需用户确认 |
| **漏触发候选（§3）** | 会话 prompt 命中某领域意图（dom 分桶），但该领域 skill 全程零触发零直读 | prompt 的 dom= × skill/skill-read 行 | **意图 + 相关类型编辑 + 零触发**才是重嫌疑；只意图命中可能只是随口一问。指向 description 触发词缺失 |
| **过度触发候选（§4）** | skill 触发的那类会话里，既无该领域意图命中也无该领域扩展名编辑（「双无」） | skill 行 × dom= × edit-post 扩展名 | 双无=边界太宽信号，指向 description 边界段缺失。不在领域表内的 skill 如实标「无法判定」 |

- 意图分桶表 `scripts/obs-domains.json`：domain → {skill 前缀, 关键词, 相关扩展名}。ASCII 关键词做词边界匹配（java 不误命中 javascript、story 不误命中 history），中文子串匹配。**扩充插件库时同步维护**；宁可漏报不可误报。
- 次级指标（需要时才算，成本高）：**落地率**（skill 启动后 6h 内对应 cwd 仓是否产生 commit）、**GAP**（模型输出 vs 实际 commit 文件）——逐仓 git 查询，暂未脚本化。

## 3. Hook 基建（插件级采集 v2）

### 事件 → 全局台账

注册在 `plugins/ainmm/hooks/hooks.json`（plugin 级，装了 ainmm 的项目自动生效，项目侧零配置）：

| 事件（hook） | 台账 event | 载荷（脱敏） |
| --- | --- | --- |
| `SessionStart` | `session-start` | source ｜ host=主机名 ｜ **plugins=活跃插件快照 name@ver**（user 级 + projectPath 匹配 cwd 的 project 级，读 installed_plugins.json） |
| `UserPromptSubmit` | `prompt` | sha256 摘要 + 长度 ｜ **dom=领域分桶**（本地按 obs-domains.json 匹配，≤4 个，只落 domain 名） |
| `PreToolUse`（`Skill`） | `skill` | skill 全名，不记参数 |
| `PreToolUse`（`Agent\|Task`） | `agent` | subagent_type（编排调度） |
| `PostToolUse`（`Edit\|Write\|NotebookEdit\|MultiEdit`） | `edit-post` | 工具名 + 目标文件路径（编辑成功） |
| `PostToolUse`（`Read`） | `skill-read` | `plugin:skill`（仅当路径命中 skills/ 目录；与已装插件名比对定位 plugin，定位不到落裸 skill 名） |
| `Stop` / `PreCompact` | `stop` / `compact` | 回合结束 / 压缩 trigger |

台账：`~/.claude/observation/events.log`，单文件多事件，行格式 `时间戳 | event | sid(8位) | cwd | 载荷...`。**台账比会话转录活得久**（转录默认 30 天清理、项目转录目录会消失）——所以快照/意图在采集时落全，历史追溯只依赖台账自身。

**运维**：目录 700 / 文件 600；超 10MB 轮转切 `events.log.1`（保留一代）；开关在 `~/.claude/.env`：`AINMM_OBS_ENABLED=false` 全局关、`AINMM_OBS_TRACK_READS=false` 只关 Read 采集（PostToolUse(Read) 每次 Read 拉起 python 做路径过滤，异步不阻塞但重度阅读会话有 CPU 开销，介意可关，只损 skill-read 指标）。依赖 python3。历史行（0.14 前旧格式）obs-report.py 自动容错，不进新指标分母。

**已知局限（写进报告 §0）**：子代理内部 Skill/Read 是否触发 plugin hook 未经验证——agile-dev 编排靠主会话 agent 事件兜底可见；意图分桶是关键词近似，是候选信号不是结论。

> 历史注记：v0.10 曾用 per-project 脚手架（无法跨项目聚合，0.11 废弃）；v0.10 bash heredoc 吞 stdin 致日志恒空（0.12 起纯 Python 单文件，stdin 直读）；v0.11.1 撤 PreToolUse(Edit)（同步阻塞，每次编辑 ~160ms python 冷启动）。

### 数据隐私红线（采集即责任）

- **只记聚合字段**（skill 名/工具名/文件路径/prompt 摘要/**领域分桶**/cwd），**不记 prompt 明文/代码内容/敏感字段**。领域分桶是本地关键词匹配后的一次性标签，不可还原原文。
- 台账与报告都在 `~/.claude/` 下（目录 700/文件 600），**不进任何 git**。
- 报告只出聚合指标 + 文件路径；处置建议需用户确认，不自动改。

## 4. 观测报告（obs-report.py 生成 §0-§5，模型补 §6）

```bash
python3 scripts/obs-report.py [--since YYYY-MM-DD] [--until ...] [--min-sample 20] [--out FILE]
```

六段语义：§0 数据来源与覆盖（快照/意图覆盖率、多主机、局限声明）→ §1 消费总览 → §2 死 skill（真分母）→ §3 漏触发候选（明细最多 15 行，按「意图+编辑+零触发」分重嫌疑）→ §4 过度触发候选（双无判据，无法判定者如实列出）→ §5 口径备忘 → §6 反馈建议（模型解释：调哪个 description / 合并下线 / 分级调整，每条标依据行 + 「需用户确认」）。

**原则：敢于摊开数据。** 漏触发多、死 skill 多、过度触发——这些「不健康」指标比「用了多少次」更有价值，因为它们暴露问题。月度复盘的 90% 价值在问题里。

## 5. 反馈回路

报告建议 → **用户确认** → 落盘调优（都在 nexusops-plugins 仓库）：

- 调 skill **description**（按 §6 两段式边界写法）——漏触发补触发词（§3），过度触发收紧边界段（§4）。
- **合并/下线死 skill**（§2，先排除近期才装/场景少见）。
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
- [ ] §0 声明了数据覆盖（快照/意图覆盖率）与局限（子代理未验证、意图是关键词近似）。
- [ ] 标「样本不足」的行没有下结论；死 skill 先排除了「近期才装/场景少见」。
- [ ] 未输出任何 prompt 明文/代码内容；只出聚合指标 + 文件路径。
- [ ] 不归因个人（只讲机制/指标）；漏触发/过度触发表述为候选信号。
- [ ] §6 建议可执行（具体到调哪个 description/哪个 skill 怎么处置），每条标依据指标行 + 「需用户确认」。
- [ ] 报告落 `~/.claude/observation/reports/`，未进任何 git。
