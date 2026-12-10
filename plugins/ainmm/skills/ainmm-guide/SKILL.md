---
name: ainmm-guide
description: "用户要「评估 AI Native 成熟度、打分定级、看短板、画雷达图、提升成熟度、补短板、定演进路径、了解 AINMM 模型或过程域」或提到 AINMM、ML1-ML5 时加载。AINMM 成熟度模型、评估与提升方法论。"
user-invocable: true
argument-hint: "<评估或提升目标，如：评估当前成熟度 / ML2 升 ML3；可省略>"
---

# AINMM 成熟度评估与提升

先按用户意图选分支：要打分、定级、看短板、画雷达图走评估；要补短板、定演进路径、从 MLx 升到 MLy 走提升；要了解模型定义、过程域、CMMI 关系走模型速览。两种意图常连着来，评估之后再走提升。意图模糊时按上下文判，判不出就问一句。

## 模型速览

AINMM（AI Native Maturity Model）借鉴 CMMI，评的是「AI 参与的深度与工程化程度」，不是「是否引入 AI」。三条设计哲学：Harness 比 Agent 更重要；信任可以工程化；成熟度是渐进式螺旋上升，每级独立有价值。

| PA | 过程域 | 对应 Harness 层 |
| --- | --- | --- |
| PA1 | 上下文工程 Context Engineering | Layer 1 |
| PA2 | 能力封装 Capability Encapsulation | Layer 2 |
| PA3 | 验证回路 Verification Loop | Layer 3 |
| PA4 | 协作契约 Collaboration Contract | Layer 4 |
| PA5 | 自进化 Self-Evolution | Layer 5 |

| 等级 | 名称 | 一句话 |
| --- | --- | --- |
| ML1 | 已感知级 Aware | 上下文就位，AI 认识项目，仓库即真相源 |
| ML2 | 已管理级 Managed | Skill 封装加基础门禁，AI 行为可预测可复制 |
| ML3 | 已定义级 Defined | 契约式协作加置信度路由，组织级标准流程形成 |
| ML4 | 已量化级 Quantitatively Managed | 数据驱动，自进化受控运行，Critic 审查 |
| ML5 | 持续优化级 Optimizing | 进化可遗传，组织级持续创新，AI Native 成为组织资产 |

两种表示法：阶段式取整体 ML 等级（所有关键过程域都达标的最高级）；雷达图式五维独立 0–20 分、总分 0–100。阶段式等级由雷达图评分推导，五维都达某级阈值且该级关键过程域 SG 全达成，该级才成立。

设计哲学、CMMI 关系、适用范围与模型价值的完整说明见 [foundations.md](references/foundations.md)；各 PA 的 SG/SP 见 [process-areas.md](references/process-areas.md)；各等级特征与判定标准见 [ml-definitions.md](references/ml-definitions.md)。

## 评估分支

评估靠仓库证据定档，不靠印象。派只读 `Explore` 子代理扫仓库；不支持子代理时用 Glob/Grep/Read 语义扫描。逐维找可观察的产物，按语义判不按文件名匹配：空壳同名文件不算达标，缺文件但有等价机制也算达标。

### 收集证据

逐维扫证据源：

- D1 上下文工程：`AGENTS.md`、`README.md`、`docs/`、`CLAUDE.md`、`.claude/rules/`，外加记忆类 `MEMORY.md`、`.claude/memory/`。
- D2 能力封装：`skills/*/SKILL.md`、项目与已装插件封装的 agent 和 skill、协议桥或网关配置。评 AI 可调用的能力总量，自身封装与外部插件都算。
- D3 验证回路：CI/CD、Makefile、Taskfile、maven 等构建检查配置，外加 ArchUnit 或 code-review-graph 约束、测试配置、known-bad-patterns 是否挂到门禁。
- D4 协作契约：协作契约文档、`AGENTS.md` 或 `CLAUDE.md` 里的 SOP、置信度路由、偏航检测信号。
- D5 自进化：`MEMORY.md`、known-bad-patterns 更新活跃度、观测飞轮、指标监控、跨项目复用证据。观测台账在全局 `~/.nexusops/observation/events.log`，报告落 `.claude/reports/harness/observation/`，跑法加载 `harness:harness-observation`。

`CLAUDE.md`、`.claude/rules/` 只作 D1 的「有没有」证据，不读其中的规则内容；读了会把项目规则当知识吃进来，评分不再客观。扫不到任何上下文（空仓或新项目）时判「低于 ML1」，给最小下一步（建 `AGENTS.md`），不交空报告。

### 打分与定级

每个维度按 [scoring-rubric.md](references/scoring-rubric.md) 定档，只取 0 / 4 / 8 / 12 / 16 / 20。每个分档落到见到的文件、配置或指标；凭印象给分会让等级虚高、复评复现不出来。

定级从 ML5 往下逐级检查，取都满足的最高等级：各维度得分达到该级阈值（「—」维度免判），且该级关键过程域 SG 全部达成。阈值映射查 [scoring-rubric.md](references/scoring-rubric.md)；核对目标级 SG/SP 时再读 [ml-definitions.md](references/ml-definitions.md)。证据采集、AINA 评估口径与报告模板见 [assessment-method.md](references/assessment-method.md)。

### 短板与落盘

最弱维度是得分最低的 PA，PA 定义查 [process-areas.md](references/process-areas.md)。并列时优先取未达下一级阈值的；都达标取编号最小的，并注明并列。下一步转提升分支展开路径。

评估结果写 `.claude/reports/ainmm/assess/ainmm-report.md`（项目内报告根，gitignore）。

### 评估输出格式

```markdown
# AINMM 成熟度评估报告
> 评估时间：（当前日期）

## 等级
**ML<等级> <等级中文名>**（总分 <D1+D2+D3+D4+D5>）

## 雷达图（五维度）
D1 上下文工程  ████████░░ 16/20
D2 能力封装    ██████░░░░ 12/20
D3 验证回路    ██████░░░░ 12/20
D4 协作契约    ████░░░░░░  8/20
D5 自进化      ████░░░░░░  8/20

## 评分明细
| 维度 | 得分 | 满分 | 评分档 | 证据 |
| --- | --- | --- | --- | --- |
| D1 上下文工程 | <分> | 20 | <档> | <见到的文件/配置> |
| ... | | | | |
| **总分** | **<总分>** | 100 | | |

## 等级判定依据
<依据>

## 最弱维度（短板）
<PA 与得分>

## 下一步（当前级 → 下一级）
<核心行动>
```

雷达图固定 10 格、每格 2 分，`█` 为得分、`░` 为余量。实心格数取得分除以 2 四舍五入，按实际得分替换样例。要细看时，每个维度的证据展开到具体文件和行。

## 提升分支

提升按等级逐级走，不跳级。先定起点：用户给了等级直接用；没给就读 `.claude/reports/ainmm/assess/ainmm-report.md`，报告不存在先走评估分支；参数等级与报告不一致时以参数为准，开头提示并建议重评。

按当前级到下一级只读对应段，不一次全加载：

| 起点 → 目标 | Sprint | 核心动作 |
| --- | --- | --- |
| 低于 ML1 → ML1 | Context Day | 建 AGENTS.md、docs/ 与信息分级，让 AI 答对项目三问 |
| ML1 → ML2 | Skill Sprint + Gate Sprint | 封装 Top 高频 Skill，建编译门与架构门，启用 MEMORY.md |
| ML2 → ML3 | Contract Sprint | 契约式设计、置信度路由、8 阶段 SOP、偏航检测、全链路门禁 |
| ML3 → ML4 | Metrics Sprint + Evolution Sprint | 指标采集基线、Critic Agent、进化元约束、阈值校准 |
| ML4 → ML5 | Ecosystem Sprint | 提取 Kit、新项目验证、反哺与虚拟 Monorepo |

每级的执行步骤、预期耗时、常见障碍与关键里程碑见 [sprints.md](references/sprints.md)；逐级路径总览见 [paths.md](references/paths.md)；真实存量项目的演进节奏与踩坑见 [case-insights.md](references/case-insights.md)。已是 ML5 时不再升级，转跨项目复用与生态建设（PA5 跨域能力），读 `paths.md` 的「ML5 封顶」段。

按要做的转型主动加载对应规范，不涉及的加载：

- 门禁升级：加载 `harness:project-harness` 取验证门禁底稿。
- 版本管理：读 `harness:version-management` 的 references，取提交规范、版本纪律与发布说明。
- 契约与 SOP（转 ML3）：加载 `harness:project-harness`，取 DbC、置信度路由与 8 阶段 SOP。
- 踩坑沉淀：加载 `harness:project-scaffold`，按「标准速查」取对应栈陷阱底稿。
- 知识库建设：加载 `harness:harness-knowledge`，按语义判定取结构与写法。
- 观测飞轮：加载 `harness:harness-observation`，取指标定义、台账口径与报告方法。

输出核心行动、步骤（短板维度优先）、预期耗时（按团队实际）、常见障碍、关键里程碑。落盘 `.claude/reports/ainmm/assess/evolve-plan-<当前级>-到-<下一级>.md`。

## 参考文件

- [foundations.md](references/foundations.md)：设计哲学、CMMI 关系、两种表示法、适用范围与模型价值。
- [process-areas.md](references/process-areas.md)：PA1–PA5 的 SG/SP 与度量。
- [ml-definitions.md](references/ml-definitions.md)：ML1–ML5 典型特征与关键过程域要求。
- [scoring-rubric.md](references/scoring-rubric.md)：五维评分细则与等级阈值映射。
- [assessment-method.md](references/assessment-method.md)：AINA 评估口径、证据采集与报告模板。
- [paths.md](references/paths.md)：ML1 → ML5 逐级提升路径。
- [sprints.md](references/sprints.md)：各 Sprint 的执行步骤、耗时、障碍与里程碑。
- [case-insights.md](references/case-insights.md)：存量项目演进案例与洞察。
