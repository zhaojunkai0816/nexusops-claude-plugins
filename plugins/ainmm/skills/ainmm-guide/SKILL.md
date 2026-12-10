---
name: ainmm-guide
description: "用户要「评估 AI Native 成熟度、打分定级、看短板、画雷达图、提升成熟度、补短板、定演进路径」或提到 AINMM、ML1-ML5 时加载。AINMM 成熟度评估与提升方法论。"
user-invocable: true
argument-hint: "<评估或提升目标，如：评估当前成熟度 / ML2 升 ML3；可省略>"
---

# AINMM 成熟度评估与提升

先按用户意图选分支：要打分、定级、看短板、画雷达图走评估；要补短板、定演进路径、从 MLx 升到 MLy 走提升。两种意图常连着来，评估之后再走提升。意图模糊时按上下文判，判不出就问一句。

## 评估分支

评估靠仓库证据定档，不靠印象。派只读 `Explore` 子代理扫仓库；不支持子代理时用 Glob/Grep/Read 语义扫描。逐维找可观察的产物，按语义判不按文件名匹配：空壳同名文件不算达标，缺文件但有等价机制也算达标。

### 收集证据

逐维扫证据源：

- D1 上下文工程：`AGENTS.md`、`README.md`、`docs/`、`CLAUDE.md`、`.claude/rules/`，外加记忆类 `MEMORY.md`、`.claude/memory/`。
- D2 能力封装：`skills/*/SKILL.md`、项目与已装插件封装的 agent 和 skill、协议桥或网关配置。评 AI 可调用的能力总量，自身封装与外部插件都算。
- D3 验证回路：CI/CD、Makefile、Taskfile、maven 等构建检查配置，外加 ArchUnit 或 code-review-graph 约束、测试配置、known-bad-patterns 是否挂到门禁。
- D4 协作契约：协作契约文档、`AGENTS.md` 或 `CLAUDE.md` 里的 SOP、置信度路由、偏航检测信号。
- D5 自进化：`MEMORY.md`、known-bad-patterns 更新活跃度、观测飞轮、指标监控、跨项目复用证据。观测台账在全局 `~/.nexusops/observation/events.log`，报告落 `.claude/reports/ainmm/observation/`，跑法加载 `ainmm:ainmm-observation`。

`CLAUDE.md`、`.claude/rules/` 只作 D1 的「有没有」证据，不读其中的规则内容；读了会把项目规则当知识吃进来，评分不再客观。

扫不到任何上下文（空仓或新项目）时，判「低于 ML1」，给最小下一步（建 `AGENTS.md`），不交空报告。

### 打分与定级

每个维度按 [scoring-rubric.md](references/scoring-rubric.md) 定档，只取 0 / 4 / 8 / 12 / 16 / 20。每个分档落到见到的文件、配置或指标；凭印象给分会让等级虚高、复评复现不出来。

定级从 ML5 往下逐级检查，取都满足的最高等级：各维度得分达到该级阈值（「—」维度免判），且该级关键过程域 SG 全部达成。阈值映射查 [scoring-rubric.md](references/scoring-rubric.md)；核对目标级 SG/SP 时再读 [ml-definitions.md](references/ml-definitions.md)。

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

### 定起点

确定当前等级。用户给了等级直接用；没给就读 `.claude/reports/ainmm/assess/ainmm-report.md`，报告不存在就提示先走评估分支。参数等级与报告等级不一致时，以参数为准，开头提示不一致并建议重评。

当前已是 ML5 时不再逐级上升，读 [paths.md](references/paths.md) 的「ML5 封顶」段，转向跨项目复用与生态建设（PA5 跨域能力），到此结束。

### 定路径与重点

按当前级到下一级，只读 [paths.md](references/paths.md) 里对应的那一段：ML1 起点、ML1→ML2、ML2→ML3、ML3→ML4、ML4→ML5，读了这一段就不再读其余段。同时读 [ml-definitions.md](references/ml-definitions.md) 拿目标级的关键过程域 SG/SP。

评估报告还在时，取最弱维度（PA），在目标级定义里找该 PA 的 SP 作为本次重点，就近补强，不回退到低级别已做完的事。

### 按转型拉规范

按要做的转型主动加载对应规范，不涉及的转型不加载：

- 涉及门禁升级：加载 `ainmm:project-harness`，取它的验证门禁底稿。
- 涉及版本管理：直接读 `ainmm:version-management` 的 `references/commit-convention.md`、`references/versioning.md`、`references/changelog.md`，取提交规范、版本纪律、功能点变更记录与发布说明。这个 skill 禁自动加载，直接读 references 是它约定的装配方式。
- 涉及契约（转 ML3）：加载 `ainmm:ainmm-norms`，取 DbC、置信度路由与 SOP 写法。
- 涉及踩坑沉淀：加载 `ainmm:project-scaffold`，按它「标准速查」节列出的陷阱清单底稿取对应栈的范例，含通用协作陷阱。
- 涉及 memory 机制：读项目 `AGENTS.md` 的「记忆」段，取存放约定。
- 涉及知识库建设：加载 `ainmm:ainmm-knowledge`，结构与正文写法按它的语义判定取 reference。

### 输出与落盘

输出核心行动、步骤（短板维度优先标出）、预期耗时（参考值，按团队实际）、常见障碍、关键里程碑。落盘 `.claude/reports/ainmm/assess/evolve-plan-<当前级>-to-<下一级>.md`。
