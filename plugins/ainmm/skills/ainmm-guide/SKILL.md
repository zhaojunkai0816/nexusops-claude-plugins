---
name: ainmm-guide
description: "AINMM AI Native 成熟度评估与提升：五维度（上下文工程/能力封装/验证回路/协作契约/自进化）评分定级 ML1-ML5、短板定位与逐级提升路径。当用户要「评估 AI Native 成熟度/打分/定级/看短板/雷达图/提升成熟度/补短板/演进路径」时使用。"
user-invocable: true
---

# ainmm-guide —— AINMM 成熟度评估与提升

## 意图识别（先判走哪个分支）

- 用户要评估当前成熟度（打分、定级、看短板、雷达图、成熟度在哪一级）→ 走评估分支。
- 用户要提升（从 MLx 到 MLy、补短板、演进路径、下一步做什么）→ 走提升分支。
- 用户要查协作规范（协作流程、置信度路由、memory 怎么存、Gate 验证门、陷阱清单等）→ 不是本 skill，用 `ainmm:ainmm-norms`（自动加载）。
- 用户要看 skill 用得怎么样（观测报告、落地率）→ 不是本 skill，用 `ainmm:ainmm-observation`。
- 模糊时按上下文判：提到评估、打分、等级走评估分支，提到提升、演进、补短板走提升分支。
- 分支可串联，评估 → 提升是常用组合。

---

## 评估分支

### 流程

#### 细则与证据

1. 读评分细则（先加载，不凭记忆）：
   - [process-areas.md](references/process-areas.md)：PA1-PA5 过程域定义。
   - [ml-definitions.md](references/ml-definitions.md)：ML1-ML5 等级定义。
   - [scoring-rubric.md](references/scoring-rubric.md)：D1-D5 评分细则，评分主依据。
   - [level-thresholds.md](references/level-thresholds.md)：等级阈值映射与判定算法。

2. 扫仓库现状收集证据：用 Glob/Grep/Read 扫下列证据源，语义判断，不硬匹配文件名。
   > `.claude/rules/`、`CLAUDE.md` 等仅作 D1 证据扫描，判断「有无」；不消费其规则内容（本插件不读项目本地 rules 取知识）。
   - D1 上下文工程：`AGENTS.md`、`README.md`、`docs/`、`CLAUDE.md`、`.claude/rules/`。
     - 记忆类：`MEMORY.md`、`.claude/memory/`。
   - D2 能力封装：`skills/*/SKILL.md`、项目与已装插件封装的 agent + skill、协议桥或网关配置。
     - 评 AI 可调用的能力总量，自身封装与外部插件都计。
   - D3 验证回路：CI/CD、Makefile、Taskfile、maven 等构建检查配置。
     - 外加 ArchUnit 或 code-review-graph 约束、测试配置、known-bad-patterns 是否挂 Gate。
   - D4 协作契约：协作契约文档、AGENTS.md 或 CLAUDE.md 里的 SOP、置信度路由、偏航检测信号。
   - D5 自进化：`MEMORY.md`、known-bad-patterns 更新活跃度、观测飞轮、指标监控、跨项目复用证据。
     - 全局观测台账 `~/.claude/observation/events.log`。
     - 报告目录 `~/.claude/observation/reports/`，跑法见 `ainmm:ainmm-observation`。

#### 打分与定级

3. 五维度打分（每维度 0-20）：按 [scoring-rubric.md](references/scoring-rubric.md) 逐维度定档。
   - 每分档必须有仓库证据（见到的文件、配置、指标），无证据不加分。

4. 定级（两个条件 AND）：按 [level-thresholds.md](references/level-thresholds.md) 从 ML5 往下逐级检查，取都满足的最高等级。
   - 各维度得分 ≥ 该等级阈值（「—」维度免判）。
   - 该等级关键过程域 SG 全达成，明细查 [ml-definitions.md](references/ml-definitions.md)。

#### 短板与落盘

5. 找短板 + 下一步：最弱维度 = 得分最低的 PA（并列时优先取未达下一级阈值的，均达标取编号最小并注明并列），下一步转提升分支出详细路径。

6. 落盘：评估结果写 `.claude/reports/ainmm/assess/ainmm-report.md`（项目内报告根，gitignore）。用户未要求落盘则只输出。

## 评估输出格式

```markdown
# AINMM 成熟度评估报告
> 评估时间：（当前日期）

## 等级
**ML<等级> <等级中文名>**（总分 <D1+D2+D3+D4+D5>）

## 雷达图（五维度）
| 维度 | 得分 | 满分 | 评分档 | 证据 |
| --- | --- | --- | --- | --- |
| D1 上下文工程 | <分> | 20 | <档> | <见到的文件/配置> |
| ... | | | | |
| **总分** | **<总分>** | 100 | | |

（ASCII 雷达图：五维度分数可视化）

## 等级判定依据 / 最弱维度（短板） / 下一步（当前级 → 下一级）
```

要细看时：每个维度的证据展开列具体文件/行。

---

## 提升分支

### 流程

#### 定起点

1. 确定当前等级并校验：用户给了等级直接用，没给则读 `.claude/reports/ainmm/assess/ainmm-report.md`，文件不存在则提示先走评估分支。
   - 参数等级与报告等级不一致时以参数为准，开头提示不一致并建议重评。
2. ML5 封顶判断：当前 ML5 → 读 [paths.md](references/paths.md) 的「ML5 封顶」段，转向跨项目复用与生态建设（PA5 跨域能力），结束。

#### 定路径与重点

3. 读对应提升路径段：读 [paths.md](references/paths.md) 里当前级 → 下一级那一段，只读这一段（ML1 起点、ML1→ML2、ML2→ML3、ML3→ML4、ML4→ML5）。
   - 同时读 [ml-definitions.md](references/ml-definitions.md) 拿目标级的关键过程域 SG/SP。
4. 结合短板就近补强：若评估报告在，读其最弱维度（PA），在目标级 ML 定义里找该 PA 的 SP 作为本次重点。
   - 就近补强，不回退到低级别已做过的步骤。

#### 按转型拉规范

5. 按转型主动拉规范细节（不被动等问）：
   - 涉及 Gate 升级 → `ainmm:ainmm-norms` 的 verification-gates 给 Gate 方法论。
     - 栈插件 gates reference 给具体命令：`java:java-coding-style`、`react:react-coding-method`。
   - 涉及版本管理 → `project:version-management` 给提交规范、版本纪律、CHANGELOG 生成。
     - 该 skill 禁自动加载：直接读其 references，或用户要求时用。
   - 涉及契约（→ML3）→ `ainmm:ainmm-norms` 的 collaboration-contract 给 DbC、置信度路由、SOP 写法。
   - 涉及踩坑沉淀 → 对应栈插件的 pitfalls reference 给清单范例。
     - java、react 栈：`java:java-coding-style`、`react:react-coding-method`。
     - autotest 栈：`autotest:pytest-api-autotest`。
     - 通用协作陷阱读 `ainmm:ainmm-norms` 的 general。
   - 涉及 memory 机制 → 看项目 `AGENTS.md`「记忆」段给存放约定。
   - 涉及知识库建设 → `knowledge:knowledge-layout`（结构）、`knowledge:knowledge-writing`（内容）。

#### 输出与落盘

6. 输出 + 落盘：核心行动、步骤（短板维度优先加粗）、预期耗时（参考值，按团队实际）、常见障碍、关键里程碑。
   - 默认落盘 `.claude/reports/ainmm/assess/evolve-plan-<当前级>-to-<下一级>.md`，用户未要求则只输出。
