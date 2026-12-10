# 评估方法与报告模板

> 评估分支的执行细则：证据采集、打分、定级、报告。评分标准见 [scoring-rubric.md](scoring-rubric.md)，等级定义见 [ml-definitions.md](ml-definitions.md)，过程域见 [process-areas.md](process-areas.md)。

## AINA 评估方法

AINA（AI Native Assessment）参考 CMMI 的 SCAMPI 方法设计，按评估严格度分层：轻量自评、团队评审、独立评估。本插件默认走轻量自评：靠仓库证据定档，不靠印象；需要对外汇报或组织对标时，再叠加团队评审与独立评估。

评估对象是「AI 参与的深度与工程化程度」，不是「是否引入 AI」。空壳同名文件不算达标，缺文件但有等价机制也算达标；`CLAUDE.md` 与规则文件只作「有没有」证据，不读规则内容，避免把项目规则当知识吃进来影响客观性。

## 证据采集

逐维扫可观察产物：

- D1 上下文工程：`AGENTS.md`、`README.md`、`docs/`、`CLAUDE.md`、`.claude/rules/`，加 `MEMORY.md` 与 `.claude/memory/`。
- D2 能力封装：`skills/*/SKILL.md`、项目与已装插件封装的 agent / skill、协议桥或网关配置；评 AI 可调用能力总量，自身封装与外部插件都算。
- D3 验证回路：CI/CD、Makefile、Taskfile、Maven 等构建检查，ArchUnit 或 code-review-graph 约束，测试配置，known-bad-patterns 是否挂门禁。
- D4 协作契约：协作契约文档、AGENTS.md 或 CLAUDE.md 里的 SOP、置信度路由、偏航检测信号。
- D5 自进化：MEMORY.md、known-bad-patterns 更新活跃度、观测飞轮、指标监控、跨项目复用证据。观测台账在全局 `~/.nexusops/observation/events.log`，报告落 `.claude/reports/harness/observation/`，跑法加载 `harness:harness-observation`。

扫不到任何上下文（空仓或新项目）时判「低于 ML1」，给最小下一步（建 AGENTS.md），不交空报告。

## 打分与定级

- 每维按 scoring-rubric 定档，只取 0 / 4 / 8 / 12 / 16 / 20；每个分档落到见到的文件、配置或指标。
- 定级从 ML5 往下逐级检查，取都满足的最高级：各维达该级阈值，且该级关键过程域 SG 全部达成；两个条件 AND。
- 最弱维度是得分最低的 PA；并列时优先取未达下一级阈值的，都达标取编号最小的并注明并列。

## 报告模板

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
<维度阈值 + 过程域 SG 达成情况>

## 最弱维度（短板）
<PA 与得分>

## 下一步（当前级 → 下一级）
<核心行动，转 ainmm:ainmm-evolution 展开>
```

雷达图固定 10 格、每格 2 分，`█` 为得分、`░` 为余量；实心格数取得分除以 2 四舍五入。要细看时，每个维度的证据展开到具体文件与行。

## 输出纪律

- 每个分档必须有证据，无证据不加分，程度不足取较低档。
- 按语义判不按文件名匹配；跨档特征部分满足时取已达的最高完整档。
- 五维独立，互不拔高；D1=16 而 D3=4 属正常，不均衡交给雷达图。
- 结果落 `.claude/reports/ainmm/assess/ainmm-report.md`（项目内报告根，gitignore）。
