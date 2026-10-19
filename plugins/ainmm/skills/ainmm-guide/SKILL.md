---
name: ainmm-guide
description: AINMM AI Native 成熟度评估与提升。① 评估——扫仓库五维度（上下文工程/能力封装/验证回路/协作契约/自进化）0-20 打分，输出 ML1-ML5 等级 + 雷达图 + 短板 + 下一步；② 提升——给当前级到下一级的具体路径。当用户要「评估 AI Native 成熟度/打分/定级/看短板/雷达图/提升成熟度/从 ML1 到 ML2/补短板/演进路径/下一步做什么」时使用。不要用于：查协作规范/Gate/memory/陷阱（用 ainmm:ainmm-norms）、出 skill 使用观测报告（用 ainmm:ainmm-observation）、初始化上下文（/ainmm:init）。
user-invocable: true
---

# ainmm-guide —— AINMM 成熟度评估与提升

本 skill 是 AINMM 的**评估 + 提升**方法论（协作规范已拆到 `ainmm:ainmm-norms`，自进化观测在 `ainmm:ainmm-observation`）。Claude 按用户意图自选分支执行——用户要评估就走评估分支，要提升路径就走提升分支。借鉴 AINMM 框架。

## 意图识别（先判走哪个分支）

- 用户要**评估**当前成熟度（打分/定级/看短板/雷达图/成熟度在哪一级）→ **评估分支**。
- 用户要**提升**（从 MLx 到 MLy/补短板/演进路径/下一步做什么）→ **提升分支**。
- 用户要**查规范**（协作流程/置信度路由/前置后置断言/SOP/memory 怎么存/Gate 验证门/known-bad-patterns/陷阱清单）→ **不是本 skill**，用 `ainmm:ainmm-norms`（自动加载）。
- 用户要**看 skill 用得怎么样/观测报告/落地率** → **不是本 skill**，用 `ainmm:ainmm-observation`。
- 模糊时按上下文判：提到"评估/打分/等级"走评估；提到"提升/演进/补短板"走提升。可多分支串联（评估→提升常用）。

---

## 评估分支（原 assess）

对当前项目做 AINMM 成熟度评估。

### 流程

1. **读评分细则**（先加载，不凭记忆）：读 [references/process-areas.md](references/process-areas.md)（PA1-PA5）、[references/ml-definitions.md](references/ml-definitions.md)（ML1-ML5 等级定义）、[references/scoring-rubric.md](references/scoring-rubric.md)（D1-D5 五维度 0-20 细则，**评分主依据**）、[references/level-thresholds.md](references/level-thresholds.md)（等级↔阈值映射 + 判定算法）。

2. **扫仓库现状**（收集证据）：用 Glob/Grep/Read 扫证据源（语义判断，不硬匹配文件名）：
   > `.claude/rules/`、`CLAUDE.md` 等仅作 D1 **证据扫描**——判断「有无」以反映上下文工程成熟度，**不消费其规则内容**（本插件不读项目本地 rules 取知识）。
   - **D1 上下文工程**：`AGENTS.md`/`README.md`/`docs/`/`CLAUDE.md`/`.claude/rules/`/`MEMORY.md`/`.claude/memory/`。
   - **D2 能力封装**：`skills/*/SKILL.md`/项目自身封装的 agent + skill、**已装插件提供的 skill/agent**（外部插件能力也算可调用能力）/协议桥或网关配置。评的是 AI 可调用的能力总量，自身封装与外部插件都计。
   - **D3 验证回路**：CI/CD/Makefile/Taskfile/maven/ArchUnit 或 code-review-graph 约束/测试配置/known-bad-patterns 是否挂 Gate。
   - **D4 协作契约**：协作契约文档/AGENTS.md 或 CLAUDE.md 里的 SOP/置信度路由/偏航检测信号。
   - **D5 自进化**：`MEMORY.md`/known-bad-patterns 更新活跃度/观测闭环等飞轮/指标监控/跨项目复用证据/`~/.claude/observation/events.log` 全局观测台账 + `~/.claude/observation/reports/` 观测报告（详见 `ainmm:ainmm-observation`）。

3. **五维度打分**（每维度 0-20）：按 [scoring-rubric.md](references/scoring-rubric.md) 逐维度定档，每分档**必须有仓库证据**，无证据不加分。维度独立打分，就高不就低，不取"半个档"（离散档 0/4/8/12/16/20）。

4. **定级**（两个条件 AND）：按 [level-thresholds.md](references/level-thresholds.md) 从 ML5 往下逐级检查：① 各维度得分 ≥ 该等级阈值（"—"维度免判）；② 该等级关键过程域 SG 全达成（查 [ml-definitions.md](references/ml-definitions.md)）。两个条件都满足的最高等级即当前等级。

5. **找短板 + 下一步**：最弱维度 = 得分最低的 PA（并列时优先取未达下一级阈值的；均达标取编号最小并注明并列）。下一步指向提升分支做详细路径。

6. **落盘**：评估结果写到 `.claude/assess/ainmm-report.md`（项目内，跟 repo 走）。用户未要求落盘则只输出。

### 输出格式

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

`--detail` 参数：每个维度的证据展开列具体文件/行。

### 评估红线

- 不凭记忆打分——先读 reference 原文再评，分档必须有仓库证据。
- 不硬匹配文件名——上下文文档非 AGENTS.md 命名但等效的照样计分。
- 不取半个档——就高不就低。
- 不省短板——即使总分高也要点出最弱维度。

---

## 提升分支（原 evolve）

基于评估结果，给当前等级到下一级的具体提升路径。

### 流程

1. **确定当前等级 + 校验**：用户给了等级直接用；没给则读 `.claude/assess/ainmm-report.md` 取，文件不存在则提示先走评估分支。参数等级 ≠ 报告等级 → 以参数为准，开头提示不一致建议重评。
2. **ML5 封顶判断**：当前 ML5 → 读 [references/paths.md](references/paths.md) 的「ML5 封顶」段，转向跨项目复用与生态建设（PA5 跨域能力）。结束。
3. **读对应提升路径段**：读 [references/paths.md](references/paths.md) 里**当前级→下一级**那一段（只读这一段）：ML1 起点 / ML1→ML2 / ML2→ML3 / ML3→ML4 / ML4→ML5。同时读 [references/ml-definitions.md](references/ml-definitions.md) 拿目标级的关键过程域 SG/SP。
4. **结合短板就近补强**：若评估报告在，读其最弱维度（PA），按当前级别**就近补强**——在目标级的 ML 定义里找该 PA 的 SP 作为本次重点（不回退到低级别已做过的步骤）。
5. **按转型主动拉规范细节**：涉及 Gate 升级→读 `ainmm:ainmm-norms` 的 `references/verification-gates.md` 给 Gate 方法论 + 对应栈插件 gates reference（`java:java-coding-style` 的 `references/java-gates.md` / `react:react-coding-method` 的 `references/react-gates.md`）给具体命令；涉及版本管理→按 `ainmm:ainmm-versioning` 的 `references/versioning.md` 给 SemVer + bump 纪律（**该 skill 禁自动加载**，需显式调 Skill 加载或用户要求时用）；涉及契约（→ML3）→读 `ainmm:ainmm-norms` 的 `references/collaboration-contract.md` 给 DbC + 置信度路由 + SOP 写法；涉及踩坑沉淀→读对应技术栈插件的陷阱 reference（`java:java-coding-style` 的 `references/java-pitfalls.md`、`react:react-coding-method` 的 `references/react-pitfalls.md`、`pytest:api-test-method` 的 `references/pytest-pitfalls.md`）给清单范例；通用协作陷阱读 `ainmm:ainmm-norms` 的 `references/general.md`；涉及 memory 机制→读 `ainmm:ainmm-norms` 的 `references/memory-convention.md` 给存放约定。
6. **输出 + 落盘**：核心行动 + 步骤（短板维度优先加粗）+ 预期耗时 + 常见障碍 + 关键里程碑。默认落盘 `.claude/assess/evolve-plan-<当前级>-to-<下一级>.md`，用户未要求则只输出。

### 提升红线

- 不一次性铺全部等级——只给当前级→下一级，逐级递进。
- 不脱离评估空谈——若评估报告在，按短板在目标级就近补强，不回退基础步骤。
- 不硬定时间——预期耗时是参考，按团队实际。
- 不被动等问——涉及 Gate/契约/踩坑/memory 的转型，主动拉对应 reference 给具体写法。

---

## 何时读 reference

本 skill 给评估/提升的方法论骨架。评估细则（process-areas/ml-definitions/scoring-rubric/level-thresholds）、提升路径（paths）全在 `references/`，执行对应分支时按需读，不在此复制。协作契约/验证门禁/memory/通用陷阱等**规范全文**在 `ainmm:ainmm-norms` skill 的 `references/`（collaboration-contract/verification-gates/memory-convention/general）；**版本管理**全文在 `ainmm:ainmm-versioning` 的 `references/versioning.md`（**禁自动加载**，提升涉及版本转型时读其 references）；**知识库建设**方法论在 `ainmm:ainmm-knowledge`（非全员、禁自动加载，知识库/需求驱动转型需要时读其 references）。提升涉及这些转型时跨引用。各技术栈的编码陷阱清单与门禁命令形态在各栈插件（陷阱：`java:java-coding-style` 的 `references/java-pitfalls.md`、`react:react-coding-method` 的 `references/react-pitfalls.md`、`pytest:api-test-method` 的 `references/pytest-pitfalls.md`；门禁：`java:java-coding-style` 的 `references/java-gates.md`、`react:react-coding-method` 的 `references/react-gates.md`）。
