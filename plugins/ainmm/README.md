# ainmm —— AI Native 上下文演进与项目知识库

## 安装

```bash
/plugin install ainmm@nexusops-plugins
```

本插件的理论模型借鉴 AINMM（AI Native Maturity Model）框架，把「我们在用 AI、效率提升了一些」这种模糊感知，变成可测量、可比较、可指导的工程框架：评估当前 AI Native 成熟度到哪一级（ML1–ML5）、哪个维度最弱、下一步做什么。文章来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g

## 解决什么问题

AI 的代码产出能力在快速增长，但团队端到端交付效率并未同步提升（Harness Gap）。大多数组织对自身的 AI 协作能力缺乏客观、可量化的评估手段。本插件用 AINMM 模型把模糊感知变成可量化指标，并给出把项目补到更高成熟度的方法论与入口。

## 核心定位：帮项目建 AI Native 机制脚手架

ainmm 帮项目建立两层机制。第一层是上下文骨架：`AGENTS.md`（地图）、`docs/`（手册容器）、`MEMORY.md` 与 `.claude/memory/`（本地记忆索引，gitignore）、`project.local.yaml` 与 `project.example.yaml`（机器私有信息收口与模板）、`.claude/commands/project-workspace.md`（成员工作空间初始化命令），让 AI 认识项目。第二层是协作机制 rules 与陷阱三层：`.claude/rules/` 下的 `verification-gates`、`collaboration-contract`、`known-bad-patterns` 自动加载，让 AI 行为可预测、产出可验证、契约清晰；完整陷阱清单下沉 `.claude/pitfalls/<stack>-pitfalls.md`，按需读，不占常驻上下文。

`/ainmm:project-new` 探索代码库并提取填实这些内容，不留空占位符；新项目的上下文阶段按 `/ainmm:harness-init` 的步骤执行，方法论由它加载 `ainmm:project-harness`。项目演进后用 `/ainmm:harness-update` 增量同步漂移。成熟度评估与提升、协作规范、学习闭环、观测、上下文初始化方法论分别由 `ainmm-guide`、`ainmm-norms`、`ainmm-self-improving`、`ainmm-observation`、`ainmm:project-harness` 五个 skill 承载；项目骨架标准归 `ainmm:project-scaffold`，版本管理归 `ainmm:version-management`。

知识库建设与整理由三个入口与一个方法论 skill 承担：`/ainmm:knowledge-organize` 整理到规范态，`/ainmm:knowledge-audit` 体检，`/ainmm:knowledge-curate` 做生命周期治理；方法论在 `ainmm:ainmm-knowledge`，references 按结构、内容、审计分三份。

## 组件清单

| 类型 | 入口 | 作用 |
| --- | --- | --- |
| 入口 command | `/ainmm:harness-init` | 已有项目 harness 初始化：扫现状、按装配决策生成 AGENTS / docs / MEMORY / 机制 rules / project-workspace，装 Gate1 与 CRG；新项目先走 `/ainmm:project-new`。 |
| 入口 command | `/ainmm:harness-update` | harness 增量同步：memory、rules、docs、AGENTS.md、项目 skills/commands/agents、运维脚本、观测台账的漂移对账，含跨载体重复去重；点名一类即聚焦，说「只看报告」不写盘。 |
| 入口 command | `/ainmm:harness-optimize` | harness 优化：盘点全部 harness 资产，静态质量审查加成本与使用证据，分方向审查后由主会话汇合方案，出保留、修、精简、合并、下线分级方案，用户确认后落地；子代理只写报告。 |
| 入口 command | `/ainmm:knowledge-organize` | 知识库整理到规范态：全库审计六维、一次确认、格式规范化与分组归位、按域补全、复核迭代、验收记分卡；支持只看诊断与单文档改写。 |
| 入口 command | `/ainmm:knowledge-audit` | 知识库只诊断体检：确定性检查、审计六维、分级动作表与验收记分卡，可选语义复核。 |
| 入口 command | `/ainmm:knowledge-curate` | 文档生命周期治理：按载体半衰期治理 decisions/topics/backlog/requirements/memory/todo，保留、归位、蒸馏、删除或归档，默认只出方案。 |
| 入口 command | `/ainmm:project-new` | 项目初始化：新项目落工程骨架并建上下文，已有项目只建上下文。 |
| 入口 command | `/ainmm:project-migrate` | 存量项目工程标准对账与迁移：按 `ainmm:project-scaffold` 标准扫现状、补缺、做版本漂移迁移、冒烟复验并出对账报告。 |
| skill | `ainmm:project-harness` | 项目 harness 方法论：上下文分层、验证门禁、机制 rules 生成、陷阱、模板、同步与优化口径；由三个 harness command 加载。 |
| skill | `ainmm:project-scaffold` | 项目骨架标准方法论：部件、栈与版本基线确认、落骨架、冒烟、质量度量、git 门禁、对账；各栈标准在 references/standards。 |
| skill | `ainmm:version-management` | 版本管理方法论（选装，禁自动加载）：SemVer、提交规范、功能点变更记录、发版与 Gate1 版本门禁；开关在 `project.yaml` 的 `nexusops.version.enabled`。 |
| skill | `ainmm:ainmm-guide` | 成熟度评估（五维打分 → ML1–ML5 与短板）与逐级提升路径。 |
| skill | `ainmm:ainmm-norms` | 协作规范方法论：协作契约、memory 存放、Gate 验证门、陷阱三层、代码探索、上下文分层与载体卫生。 |
| skill | `ainmm:ainmm-self-improving` | 学习闭环：五类学习事件提取、落既有载体、稳定模式两类沉淀与效果回写。 |
| skill | `ainmm:ainmm-observation` | 自进化观测：对全局观测台账出维护视角报告（消费总览、死 skill、漏触发、过度触发、纠正密度），驱动 description 调优与插件改进候选。 |
| skill | `ainmm:ainmm-knowledge` | 知识库建设与整理（单 skill，references 分结构、内容、审计三份，按任务读）：结构与落点、内容写法、保鲜审计、todo 与 memory 载体。 |
| agent | `ainmm:knowledge-author` | 知识文档只读作者：由 `/ainmm:knowledge-organize` 深度补全阶段并行派发，工具层禁写，按深度契约产出草稿、diff 或只列发现，交主会话统一落盘。 |
| agent | `ainmm:gate-reviewer` | 高风险知识载体独立盲审员：`omitClaudeMd: true` 且只读，按五道门核查知识该留项目还是进插件库，给通过或不通过裁决。 |
| agent | `ainmm:harness-scanner` | harness 资产盘点员：扫常驻上下文、skills、commands、agents、docs 与集成面，产资产清单、成本榜、使用证据与确定性检查 JSON。 |
| agent | `ainmm:harness-context-auditor` | 常驻上下文与配置面审查员：查 AGENTS.md、rules、memory、hooks 与 settings 的重复、陈旧、路径噪音、墓碑句与断链。 |
| agent | `ainmm:harness-knowledge-auditor` | 知识库与文档面审查员：查 docs 的结构、入链可达、孤儿文档、死链、文头三键、墓碑句、保鲜与需求资产重复。 |
| hook | 观测采集·快照层 | 经 `nexusops-observability capture` 采集 skill、references、agent 消费、全工具操作、prompt 意图与会话快照，写全局台账。 |
| hook | 全记录明细库 | 全局台账本地保存 prompt 明文、工具输入与响应摘录，按月分片，不进 git。 |
| hook | 模式提炼器 | Stop 时经 `nexusops-observability distill` 统计失败、重复操作与工具异常候选，只产候选不改规则。 |
| hook | 过期 `.gitkeep` 清理 | SessionStart 清理已有文档目录的残留占位。 |
| hook | 环境体检 | SessionStart 体检二进制、机器私有载体与 `.gitignore`，全绿静默。 |
| hook | 记忆保鲜 | SessionStart 检查 MEMORY 断链、孤儿与 frontmatter，有漂移提示 update。 |
| mod | 观测采集·进程内补采层 | skill 展开、agent 启动、token、任务台账，经 `nexusops-observability capture --append` 落全局台账。 |
| mod | 会话水位监控 | 上下文水位常亮状态行（占用与窗口 tokens 加百分比），85% 将满预警，固定按 1M 窗口算。 |

观测采集与会话水位监控默认常开、失败静默，不阻塞会话。采集成本随工具调用次数线性增长；长会话或大仓库可用 `AINMM_OBS_ENABLED=false` 关闭，需要复盘时再开。

## 入口分工

- `harness-update` 管已初始化项目演进后的漂移，免费高频，直接回写。
- `harness-optimize` 管资产该不该留、有没有用，低频，只提议后确认；建议 update 之后跑。
- 两者是保鲜对账与质量优化两个阶段，不合并。冷启动初始化归 `/ainmm:project-new`；知识库三入口在本插件；补测入口 `/autotest:gaps` 在 autotest 插件。
- `harness-optimize` 的组件面评审派 `component-craft:reviewer`；未装时按命令内清单人工审。

## 上手：任务台账与 token 视图

重启 Claude Code 生效后全自动采集，零配置零手敲：

- 任务登记：`/agile-dev:director` 技术链起跑与收尾各登记一次（taskId=specId）；没走交付链、直接派 agent 的会话自动落 `auto-<会话id>` 兜底任务。
- turn 归账：每轮 token 记到活跃任务名下；无活跃任务归「未关联」，不猜。
- 会话水位监控：上下文水位状态行常亮，85% 将满预警，固定按 1M 窗口算。

台账在全局 `~/.nexusops/observation/`：聚合台账 `events.log` 加全记录明细库 `detail-<YYYYMM>.jsonl`，纯文本、不进 git，`NEXUSOPS_OBSERVABILITY_HOME` 可覆盖。查看方式：

```bash
nexusops-observability report                  # 读全局台账；只看某项目加 --project <项目根>
```

事件时间线在驾驶舱看：`/dashboard` 启动项目驾驶舱，开「观测台账」页。

台账与明细库都在全局目录（目录 700、文件 600），不进任何 git、不上传。报告落 `.claude/reports/ainmm/observation/`（项目内报告根）。`nexusops-observability` 属 CLI 仓 `@nexusops/plugins-observability`，随团队 CLI 分发安装。

知识库检索：`docs/README.md` 只做目录表与知识地图路由，具体文件用 `rg` 搜文件名或 frontmatter 的 `title`、`description`，不落盘逐文件索引。`nexusops-knowledge docs check` 校验结构、文头与链接，`docs drift` 查保鲜。项目专属文案配 `project.yaml` 的 `nexusops.knowledge`。

## AINMM 模型速览

五大过程域对应 Harness 五层。PA1 上下文工程回答「AI 能否认识项目」；PA2 能力封装回答「AI 有没有可控的手脚」；PA3 验证回路回答「AI 的产出可不可信」；PA4 协作契约回答「人和 AI 边界清不清楚」；PA5 自进化回答「系统会不会越用越好」。

| 等级 | 名称 | 一句话 |
| --- | --- | --- |
| ML1 | 已感知级 Aware | 上下文就位，AI 认识项目，仓库即真相源 |
| ML2 | 已管理级 Managed | Skill 封装加基础门禁，AI 行为可预测可复制 |
| ML3 | 已定义级 Defined | 契约式协作加置信度路由，组织级标准流程形成 |
| ML4 | 已量化级 Quantitatively Managed | 数据驱动，自进化受控运行，Critic 审查 |
| ML5 | 持续优化级 Optimizing | 进化可遗传，组织级持续创新，AI Native 成为组织资产 |

两种表示法：阶段式取整体 ML 等级（最低满足级），雷达图式按五维度独立 0–20 分、总分 0–100。等级由雷达图评分推导：五维度都达某级阈值且该级过程域全达成，才算该级。

详细定义见 [skills/ainmm-guide/references/](skills/ainmm-guide/references/)：[process-areas.md](skills/ainmm-guide/references/process-areas.md) 是 PA1–PA5 过程域，[ml-definitions.md](skills/ainmm-guide/references/ml-definitions.md) 是 ML1–ML5 等级定义，[scoring-rubric.md](skills/ainmm-guide/references/scoring-rubric.md) 是五维度评分细则与阈值映射，[paths.md](skills/ainmm-guide/references/paths.md) 是逐级提升路径。

## 方法论参考

协作规范参考在 [skills/ainmm-norms/references/](skills/ainmm-norms/references/)：[collaboration-contract.md](skills/ainmm-norms/references/collaboration-contract.md) 是协作契约全文，[context-layering.md](skills/ainmm-norms/references/context-layering.md) 管上下文分层与载体卫生，[pitfalls-layout.md](skills/ainmm-norms/references/pitfalls-layout.md) 定义陷阱三层结构，[retired-contracts.md](skills/ainmm-norms/references/retired-contracts.md) 是退役契约登记表（上下文增量同步与 repo-lint 共读）。

学习闭环方法论见 [skills/ainmm-self-improving/SKILL.md](skills/ainmm-self-improving/SKILL.md)：五类学习事件、沉淀判据与五问自检、元数据纪律、落点路由、两类沉淀与效果回写。

观测方法论见 [skills/ainmm-observation/SKILL.md](skills/ainmm-observation/SKILL.md)：插件库维护视角指标（消费总览、死 skill、漏触发候选、过度触发候选，样本底线 20 会话）与插件级 hook 采集。报告侧工具是 `nexusops-observability report`（口径由 CLI 钉死，模型只解释）与 `nexusops-insight harness`（载体卫生扫描：常驻预算、逐字与近重复、概念簇、指针孤儿、需求资产重复、巨型单元格）。

版本管理方法论见 [skills/version-management/SKILL.md](skills/version-management/SKILL.md)：SemVer、提交规范、功能点变更记录、发版建议与门禁；开关在项目 `project.yaml` 的 `nexusops.version.enabled`，启用后只接 `version-gate.sh` 薄入口，不生成 rules 文件。

## 设计取舍

- 可选模块经用户确认才装，不强装全家桶。版本模块与知识库结构都是可选项；`/ainmm:project-new` 与 `/ainmm:harness-update` 先盘既有布局与规范偏差，初始化只建 `docs/` 根与 README，知识目录按需创建，标准目录名不可自造，最终由用户确认。
- `/ainmm:project-new` 探索填实，不复制空模板。机制 rules 由 init 扫项目代码库提取真实技术栈、命令与陷阱填实，例如检测 Spring Boot 3 就写 javax 到 jakarta 的陷阱，扫 pom.xml 就填真实 mvn 命令；扫不到才留 `<按项目实际填>` 占位符。陷阱走三层：rules 放红线精选与索引，pitfalls 放完整清单。
- 纯 skill 语义评估，不做 bash 评分脚本。五维度打分是语义判断，equivalent 的上下文文档（README 写了项目概览也算）照样计分。
- 插件 reference 是方法论骨架加常见技术栈范例，用时结合项目技术栈取用或改造，不硬绑。项目专属内容由 init 填实到项目 rules，不在插件 reference 里。
- 评分时不消费项目 rules 内容。ainmm-guide 评估时项目 rules 只作 D1 证据扫描，判断有无，不把规则内容当知识吃，保证评分客观。
- 观测采集是插件级、面向插件库的 skill 体系，不是单个项目。采集两层（settings hook 快照加 mod 进程内补采），装到哪采到哪，台账落全局目录并按 cwd 区分项目。聚合台账与全记录明细库并存，明细库存 prompt 明文与完整工具输入，本地 700/600；`AINMM_OBS_FULL=false` 退回纯聚合，`AINMM_OBS_ENABLED=false` 可全局关。
- 学习闭环不新增知识载体：知识沉淀就是 memory 条目与 known-bad-patterns 反例，操作型固化走项目 skill 或 hook。判据宁缺毋滥，元数据三件套是来源、边界、版本，同类三次以上才固化；固化效果用观测台账对账，仍次次手写就修边界或降级。

## 与需求开发工作流的协作

要跑需求流的项目，先 `/ainmm:project-new`（新项目连骨架一起搭，已有项目只建上下文）或 `/ainmm:harness-update`（老项目增量对账）初始化上下文骨架与机制 rules。后续需求开发时，各 agent 加载项目上下文与 rules 恢复状态，形成闭环。未确认需求流的项目不建需求骨架。

```
/ainmm:project-new 新项目，连骨架一起搭 → 栈与版本基线确认 + 冒烟 + 质量度量 + 建上下文
/ainmm:project-new → 已有代码项目：跳过骨架，仅生成 AGENTS.md / docs/ / MEMORY.md + 填实机制 rules
/ainmm:harness-update → 老项目：按类别增量对账
        ↓
/ainmm:ainmm-guide 评估 → D1 分 + ML 等级 + 短板
        ↓
/ainmm:ainmm-guide 提升 → 补短板路径
        ↓
需求开发 → 各 agent 加载项目上下文与 rules，再按栈加载方法论 skill
        ↓
/autotest:gaps → 覆盖率与缺口驱动补全自动化测试
        ↓
/ainmm:harness-update → 演进后增量同步漂移的上下文与 rules
```

执行 agent 加载项目上下文与 rules，项目版规则是唯一运行时真相源。栈通用方法论在各栈 skill 里，自包含不丢，agent 调 Skill 加载，不凭记忆。

## 评估输出示例

```
等级：ML2 已管理级（总分 44）
D1 上下文工程 16/20  达 ML2 阈值 12
D2 能力封装 12/20  达 ML2 阈值 8
D3 验证回路 8/20  达 ML2 阈值 8
D4 协作契约 4/20  未达 ML3 阈值 10（短板，差 6）
D5 自进化 4/20  达 ML2 阈值 4，未达 ML3 阈值 8（差 4）
最弱维度：PA4 协作契约（4/20），无文档化协作契约
下一步：补契约式设计与 8 阶段 SOP，详细路径用 /ainmm:ainmm-guide 的提升分支
```

每维度得分取离散档 0/4/8/12/16/20，不取中间值，判据见 [scoring-rubric.md](skills/ainmm-guide/references/scoring-rubric.md)。

## 版本基线

- 观测 mod 补采层（`hooks/register.ts`）：Claude Code v2.1.287+（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+）；skill 来源字段需 v2.1.299+，旧版记 `-`。旧版本忽略 `modules` 键静默降级，快照采集与其余组件不受影响。
- 会话水位监控 mod（`hooks/lifeguard.ts`）：Claude Code v2.1.287+，与观测 mod 同 `modules` 加载机制；状态行与预警需有 UI 的会话，headless 静默无呈现；固定按 1M 窗口算。
- 其余组件（入口 command、skill、settings hook）无版本基线要求；采集与报告依赖团队 CLI（Node），事件 hook 在 Windows 上需 Git Bash。`onFailure` 兜底字段需 Claude Code v2.1.295+。

## 来源与致谢

AINMM 模型借鉴 CMMI 五级递进思想并特化到 AI Native 研发范式，文章来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g 。各等级定义、过程域、评分细则与阈值表均来自该文章（ML4、ML5 阈值取文章第五章正文）。

观测方法论（skill 使用指标、Hook 采集、月度报告、反馈调优、description 边界声明、反模式分级）借鉴淘天天猫 AI 助手团队《AI Coding 工程化》文章：https://mp.weixin.qq.com/s/fhcbG2_IyDq-QuH_dBHT-g 。

学习闭环（学习事件类型学、经验生命周期、来源-边界-版本元数据纪律、效果回写三态）借鉴 AgentLoop《AI Coding 的观测与科学降本：从一次 Trace 到自动调优闭环》：https://mp.weixin.qq.com/s/JGiZxD9U3vaPQZde8ofp6Q 。

AINMM 是通用参考框架，不是必须逐字照搬的标准答案。团队业务特点、技术债规模、人员情况各不相同，落地时结合改造 ROI 与团队现状裁剪适配。
