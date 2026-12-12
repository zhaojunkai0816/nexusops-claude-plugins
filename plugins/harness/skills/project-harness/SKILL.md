---
name: project-harness
description: "用户要「设计或审计项目 harness、定验证门禁、生成机制 rules、定协作契约与置信度路由、定 memory 约定、选代码探索方式、做上下文载体分层、初始化或增量同步 harness」时加载。项目 harness 的建设、同步与优化方法论。"
user-invocable: false
---

# 项目 harness 方法论

本 skill 定消费项目的 harness 长什么样、怎么建、怎么保鲜、怎么优化，并定任务执行时的协作契约与代码探索口径。判断与裁定在正文，机械检查交脚本：先跑脚本拿清单，模型只做判读与用户确认。

## 一、目标形态与载体分工

健康 harness 的组成：

- `AGENTS.md` 是 100–200 行的地图，只放 AI 不知道就会写错的事实：技术栈、业务领域、目录结构、编码约定、本地开发命令、提交规范、禁止事项。细节不堆进来。
- `.claude/rules/` 三份薄规则，单文件不超过 150 行：`verification-gates.md`（门禁与真实命令）、`collaboration-contract.md`（协作契约）、`known-bad-patterns.md`（红线精选与索引）。会话自动加载，每行都要挣得位置。
- `.claude/pitfalls/<stack>-pitfalls.md` 放完整陷阱清单，按需读；rules 只留红线与索引。
- `docs/` 是知识库：`docs/README.md` 只做目录表与知识地图，正文档按域分目录，目录按需创建。
- `scripts/` 承载全部确定性操作：构建、检查、测试、起服务、门禁。规则与文档只写脚本入口，不写裸命令。
- `MEMORY.md` 与 `.claude/memory/` 放本地记忆，gitignore；`project.yaml` 三件套放配置；`.claude/commands/project-workspace.md` 是新成员的一次性初始化命令。

同一事实只留一个载体，其他载体写一行指针：

| 内容 | 载体 |
| --- | --- |
| 技术栈、版本、依赖、目录、起测命令 | `AGENTS.md` |
| 每任务机制约束 | `.claude/rules/*.md` |
| 完整陷阱与判例 | `.claude/pitfalls/*.md` |
| memory 条目 | `MEMORY.md` 与 `.claude/memory/` |
| 详细知识与方法论 | `docs/` 或插件 skill |

memory 只放本机记忆：索引 `MEMORY.md` 配 `.claude/memory/`，两处都 gitignore；写入约定写项目 `AGENTS.md` 的「记忆」段，不另产 rules；团队知识写 rules、pitfalls 或 docs，不进 memory；机器私有值写 `project.local.yaml`。

判两处是否重复、或要改载体结构时读 [loading-model](../../references/loading-model.md)；只编辑单个文件不读。

## 二、设计判定

- 地图与手册分开：AGENTS 管事实与地图，rules 管机制约束，pitfalls 管完整陷阱，docs 管长知识。
- 判定进规则，机械检查进脚本：文件名、行数、链接、键缺失、哈希漂移这类可数事实由脚本判；该不该删、该不该合并这类语义判断由模型做，用户确认后落盘。
- 项目版规则是唯一运行时真相源：插件 skill 只给方法与模板，不复制项目实例；项目真实命令由 init 扫描填实。
- 可选模块经用户确认才装：版本模块、CRG 都是可选项，信号命中才推荐，未确认不装、不引用。

## 三、协作契约与置信度路由

执行任务分四步：

1. 复述目标与可验证的成功标准，作为前置断言。
2. 按置信度路由决定自动执行、标记后执行、暂停询问还是拒绝。
3. 走 8 阶段 SOP：目标、状态、上下文、分块、链路、校准、验证、回写。
4. 用 Gate 证据做后置断言，不用「我觉得对了」。

| 置信度 | 动作 |
| --- | --- |
| >90% | 自动执行 |
| 60–90% | 执行并标记 |
| 30–60% | 暂停问用户 |
| <30% | 拒绝 |
| 越红线 | 一律拒绝 |

边界模糊归低置信处理，不归中。偏航出现就停下回到契约，四项信号是：绕过成功标准、跳过中间产物、用主观判断代替客观证据、把单个阶段当成全局完成。

每阶段完成判据、委派型任务的待确认点收账读 [collaboration-contract](references/collaboration/collaboration-contract.md)；只做普通编码不读。

## 四、代码探索

结构性代码问题先查 CRG 图谱，覆盖定义、调用链、影响面、执行路径、测试覆盖与跨仓找码；非代码文本用 Grep，图谱不索引这些语义。图谱定位不等于读码，动手前仍 Read 实现与其测试确认现状。

CRG 不可用时走 [code-exploration](references/collaboration/code-exploration.md) 的降级链：deferred 工具先 ToolSearch 载入再调，调用报错才算不可用；此后正常 Grep 与 Read 干活。项目侧不产 `.claude/rules/code-exploration.md`，原则与硬约束进 `AGENTS.md` 的「代码探索」段；`repo_root` 共享配置放 `project.yaml` 的 `nexusops.code_review_graph`，绝对路径覆盖放 `project.local.yaml`。

## 五、脚本与校验

- `scripts/scan.py`：确定性扫描配置键、memory、rules 体量、脚本引用面、docs 结构、hook 接线、版本开关、死链、引用互指。`python3 scan.py [--root <项目根>] [--section <小节>|all] [--format json|text]`，退出 0 只表示扫描完成，不代表全绿。
- `scripts/validate.py`：校验产物结构（AGENTS 必填节与占位符、workspace 命令步骤、project.yaml 必落键）。`python3 validate.py agents|workspace|config <目标>`，退出 1 有 ERROR。
- `scripts/templates.py`：模板列出、复制与占位符校验。`python3 templates.py list|copy|check ...`。
- `scripts/install-git-hooks.py`：安装 Gate1 提交门脚本与 hook 转发。`python3 install-git-hooks.py --project <项目根> [--husky <目录>]`。

模板在 [references/templates/](references/templates/)，Gate1 转发 hook 模板在 `references/templates/githooks/`，落盘时用。

版本号改动集中在发版脚本，提交前冻结版本。默认装三件：署名校验 [check-ai-signature.sh](references/scripts/check-ai-signature.sh) 挂 commit-msg；提交门禁 [commit-gate.sh](references/scripts/commit-gate.sh) 挂 pre-commit；会话溯源 [provenance.mjs](references/scripts/provenance.mjs) 挂 commit-msg 与 post-commit。

陷阱分三层：红线精选与索引放 `.claude/rules/known-bad-patterns.md`，自动加载；完整清单放 `.claude/pitfalls/<stack>-pitfalls.md`，按需读；陷阱底稿由 init 自 seed。python 与 go 没有底稿，项目侧发现后填实。

## 六、reference 加载点

按决策点加载，做到哪步读哪份，没做到的不读。

初始化与装配，做到该步才读，未做不读：

- 生成或填实机制 rules：[rules-generation](references/init/rules-generation.md)，只跑扫描不改 rules 时不读
- 填实门禁与各栈命令：[verification-gates](references/init/verification-gates.md)，本次不动门禁时不读
- 建上下文骨架：[context-template](references/init/context-template.md)，骨架已存在时不读
- 机器私有载体、插件启用、worktree 基线：[plugin-enablement](references/init/plugin-enablement.md)，不碰 `project.local.yaml` 与 `settings.json` 时不读
- 陷阱三层与 P0/P1/P2 分级：[pitfalls-layout](references/collaboration/pitfalls-layout.md)，不改陷阱文件时不读

增量同步按类别读，下令全量同步时全读，只做单类时只读该类：

- memory 与学习沉淀：[update-memory](references/sync/update-memory.md)，不碰 memory 时不读
- rules 与退役契约：[update-rules](references/sync/update-rules.md)，不同步 rules 时不读
- docs：[update-docs](references/sync/update-docs.md)，不同步 docs 时不读
- 接入与工作空间：[update-integrations](references/sync/update-integrations.md)，不碰 CRG / 观测 / workspace 配置时不读
- AGENTS 与全局物料：[update-project-map](references/sync/update-project-map.md)，不同步 AGENTS 或项目组件时不读
- 退役契约对账：[retired-contracts](references/collaboration/retired-contracts.md)

## 七、AI 协作资产架构

诊断项目里 skill、command、agent、hook、rules、脚本、docs 的组织结构与加载层，找出重复、错层、缺失自动化与形态错位，给出大胆重构方案。默认只诊断；用户要求落地才动文件。

五层模型与同一事实只留一份的判据见 [loading-model](../../references/loading-model.md)。逐维细则读 [audit-dimensions.md](references/architecture/audit-dimensions.md)；出重构动作与迁移顺序读 [redesign-playbook.md](references/architecture/redesign-playbook.md)。

六步：

1. 资产盘点：跑 `scripts/architecture-scan.py`，扫常驻面、组件面、知识面与脚本面。
2. 加载层地图：每个资产定主层与触发；每个事实定正典载体。
3. 重复与缺口检测：按重复、冲突、缺失、自动化缺口四类归档。
4. 架构诊断：按八维逐项判；按域 fan-out，主会话合并去重。
5. 大胆重构方案：每个资产给保留、合并、拆分、搬层、改名、删除、新建。
6. 确认与落地：默认只诊断；删除、合并、改名、拆分、搬移逐项确认，按 expand-contract 落地。

八维一句话：

| 维度 | 核心问题 |
| --- | --- |
| 组织结构 | 每个资产有唯一 owner、主层、消费者吗？ |
| 形态选型 | rule、skill、command、agent、script、hook、MCP 落对了吗？ |
| 内容 | 只写 AI 不知道的程序性知识吗？判据四要素齐吗？ |
| 格式 | frontmatter、标题、列表、链接、机检合规吗？ |
| 加载与重复 | 同一事实只在一个加载域出现一次吗？ |
| 自动化 | 确定性检查进脚本或 hook 了吗？ |
| 接线与协同 | command 到 agent、agent 到 skill、hook 到脚本的契约齐吗？ |
| 上下文预算 | 常驻层、激活层、派发层、按需层在预算内吗？ |

八条硬判据：自动加载层不重复；方法论与工作流隔离；冗余默认删；能自动化就自动化；形态边界清楚；评审先看结构；command 不写跨入口矩阵；面向 AI 写作。命中任一条必须给结构动作，不留「观察」。

按域 fan-out 时每域独立上下文，返回 `path:line`、维度、严重度、加载层、证据、建议动作与置信度；主会话按「资产路径加行号加维度」去重，矛盾标 `CONFLICT`，跨域重复按事实到正典层收敛。

## 八、组件与载体评审

评审项目自建或挂载插件的组件时，先做结构盘点，再走五视角，分阻断项与非阻断项，过硬门后评分。类型专属检查项按被评组件自己的自查门对照，不另立一份类型规范。

完整的证据规则、结构盘点、五视角、硬门、scorecard 与项目面全量审查读 [component-review/review.md](references/component-review/review.md)；只做架构审查不读。

评审在独立上下文执行，由调用方派只读评审员，只写报告。设计规范与行文规范在各自组件里，本 skill 只定评审口径。

## 九、红线

- 方法论与执行分离：本 skill 只放设计与口径，执行步骤归三个 harness 命令；项目专属内容（部署、主题、架构）不进本 skill。
- 不复制其他方法论 skill 的内容，需要时用完整 `插件:skill` 加载；不凭记忆，以 reference 原文为准。
- 机械检查先跑脚本拿清单再判读，脚本能判的事实不再用正文清单兜底。
- 消费项目侧机制规则命令走 `scripts/` 薄入口，不写裸命令。
- 通用方法论不读项目本地 `.claude/rules/` 取知识；项目现状靠 Grep 与 Read 现场取证。
