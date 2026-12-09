# ainmm —— AI Native 上下文演进与项目知识库

## 安装

```bash
/plugin install ainmm@nexusops-plugins
```

> **借鉴 AINMM 框架，来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g**
>
> 把"我们在用 AI、效率提升了一些"这种模糊感知，变成**可测量、可比较、可指导**的工程框架——评估当前 AI Native 成熟度到哪一级（ML1-ML5）、哪个维度最弱、下一步做什么。

## 解决什么问题

AI 的代码产出能力在快速增长，但团队端到端交付效率并未同步提升（Harness Gap）。大多数组织对自身的 AI 协作能力缺乏客观、可量化的评估手段。本插件用 AINMM（AI Native Maturity Model）模型把模糊感知变成可量化指标。

## 核心定位：帮项目建 AI Native 机制脚手架

ainmm 的作用是**帮项目建立这套 AI Native 机制**。机制两层：

1. **上下文骨架**：`AGENTS.md`（地图）+ `docs/`（手册容器）+ `MEMORY.md`（本地记忆索引，gitignore）+ `project.local.yaml` 与 `project.example.yaml`（机器私有信息收口与模板）+ `.claude/commands/project-workspace.md`（成员工作空间初始化命令：环境体检/依赖/hooks/插件）——让 AI 认识项目。
2. **协作机制 rules + 陷阱三层**：`.claude/rules/` 下 `verification-gates`/`collaboration-contract`/`known-bad-patterns`（红线精选+索引，自动加载）——让 AI 行为可预测、产出可验证、契约清晰；完整陷阱清单下沉 `.claude/pitfalls/<stack>-pitfalls.md`（按需读，不占常驻上下文）。

`/ainmm:project-new` **探索代码库提取填实**这些（不是留空占位符），由 `/ainmm:project-new` 加载 `ainmm:project-harness` 执行；`update` 演进后增量同步漂移；`ainmm-guide` / `ainmm-norms` / `ainmm-self-improving` / `ainmm-observation` / `harness-init` 五个 skill 给成熟度评估与提升、协作规范、Self-Improving 学习闭环、观测、上下文初始化方法论；项目初始化与骨架编排归 `ainmm:project-scaffold`，版本管理归 `ainmm:version-management`。

知识库建设与整理由 `/ainmm:knowledge-organize`（整理到规范态）/ `/ainmm:knowledge-audit`（体检）/ `/ainmm:knowledge-curate`（生命周期治理）三入口 + 单一方法论 skill `ainmm:ainmm-knowledge`（references 分三份）承担。

## 组件清单

| 类型 | 入口 | 作用 |
| --- | --- | --- |
| 入口 command（手动触发） | `/ainmm:harness-update` | harness 增量同步：memory / rules / docs / AGENTS.md / 项目 skills、commands、agents / 运维脚本 / 观测台账的漂移对账，含跨载体重复去重；点名一类即聚焦，说「只看报告」不写盘。 |
| 入口 command（手动触发） | `/ainmm:harness-optimize` | harness 优化：盘点全部 harness 资产（常驻上下文 / skills / commands / agents / docs / hooks / 集成），静态质量审查 + 成本与使用证据，分方向审查（常驻上下文 / 知识面 / 自建组件）后由主会话汇合方案，出保留 / 修 / 精简 / 合并 / 下线分级方案，用户确认后落地；不跑两臂评测，子代理只写报告。 |
| 入口 command（手动触发） | `/ainmm:harness-init` | 已有项目 harness 初始化：扫现状、按装配决策生成 AGENTS / docs / MEMORY / 机制 rules / project-workspace，装 Gate0 与 CRG；新项目先走 `/ainmm:project-new`。 |
| 入口 command（手动触发） | `/ainmm:knowledge-organize` | 知识库整理到规范态：全库审计六维 → 一次确认 → 格式规范化 + 分组归位 + 按域补全 → 复核迭代 → 验收记分卡；支持只看诊断、按既有动作表执行、单文档 generate/modify/append/rewrite。 |
| 入口 command（手动触发） | `/ainmm:knowledge-audit` | 知识库只诊断体检：确定性检查 + 审计六维 + 分级动作表与验收记分卡，可选语义复核；供 `/ainmm:knowledge-organize` 按表修复。 |
| 入口 command（手动触发） | `/ainmm:knowledge-curate` | 文档生命周期治理（GC）：按载体半衰期治理 decisions/topics/backlog/requirements/memory/todo——保留 / 归位 / 蒸馏 / 删除 / 归档，默认只出方案、删除前分批确认。 |
| 入口 command（手动触发） | `/ainmm:project-new` | 项目初始化：新项目落工程骨架 + 建上下文；已有项目只建上下文。骨架按 `ainmm:project-scaffold`，上下文加载 `ainmm:project-harness`。 |
| 入口 command（手动触发） | `/ainmm:project-migrate` | 存量项目工程标准对账与迁移：按 `ainmm:project-scaffold` 标准扫现状、补缺、版本漂移迁移、冒烟复验出对账报告。 |
| skill | `ainmm:project-harness` | 我们自研的项目 harness 方法论（hidden）：上下文分层 / 验证门禁 / 机制 rules 生成 / 陷阱 / 模板 / 同步与优化口径 + 脚本；由 `/ainmm:harness-init`、`/ainmm:harness-update`、`/ainmm:harness-optimize` 三个执行 command 加载。 |
| skill | `ainmm:project-scaffold` | 项目初始化标准方法论（hidden）：部件/栈/版本基线确认、落骨架、冒烟、质量度量、git 门禁、对账；各栈标准在其 references/standards。 |
| skill | `ainmm:version-management` | 版本管理方法论（`disable-model-invocation: true`）：SemVer / 提交规范 / 功能点变更记录 / 发版与 Gate0。 |
| skill | `ainmm:ainmm-guide` | 成熟度评估（五维打分 → ML1-ML5 + 短板）与逐级提升路径。 |
| skill | `ainmm:ainmm-norms` | 协作规范方法论：协作契约、memory 存放、Gate0-6、陷阱三层、代码探索、上下文分层与载体卫生；`/ainmm:project-new` 生成项目机制 rules 的骨架。 |
| skill | `ainmm:ainmm-self-improving` | Self-Improving 学习闭环：五类学习事件提取、落既有载体、稳定模式两型升维与效果回写。 |
| skill | `ainmm:ainmm-observation` | 自进化观测：对观测台账出维护视角报告（消费总览/死 skill/漏触发/过度触发/纠正密度），驱动 description 调优与插件改进候选。 |
| skill | `ainmm:ainmm-knowledge` | 知识库建设与整理（单 skill，references 分结构 / 内容 / 审计三份，按任务读）：结构与落点、内容写法、保鲜审计、todo / memory 载体。 |
| agent | `ainmm:knowledge-author` | 知识文档只读作者：由 `/ainmm:knowledge-organize` 阶段 5 并行派发，工具层禁写、预加载 `ainmm:ainmm-knowledge`，按深度契约产出草稿或 diff，交主会话统一落盘。 |
| agent | `ainmm:gate-reviewer` | 高风险知识载体独立盲审员：由 `ainmm:ainmm-self-improving` 派发，`omitClaudeMd: true` 且只读，按 D1-D5 晋升门核查仓库证据并给出通过/不通过裁决。 |
| agent | `ainmm:harness-scanner` | harness 资产盘点员：扫常驻上下文、skills、commands、agents、docs 与集成面，产资产清单、成本榜、使用证据与确定性检查 JSON，供 `/ainmm:harness-optimize` 第一阶段调用。 |
| agent | `ainmm:harness-context-auditor` | 常驻上下文与配置面审查员：查 AGENTS.md、rules、memory、hooks 与 settings 的重复、陈旧、路径噪音、墓碑句与断链，供 `/ainmm:harness-optimize` 第二阶段调用。 |
| agent | `ainmm:harness-knowledge-auditor` | 知识库与文档面审查员：查 docs 的结构、入链可达、孤儿文档、死链、文头三键、墓碑句、保鲜与需求 / spec 重复，供 `/ainmm:harness-optimize` 第二阶段调用。 |
| agent | `ainmm:harness-component-auditor` | 项目组件审查员：查自建 skill、command、agent 的触发、职责、结构、引用接线与重复，标出与挂载插件能力重叠的候选，供 `/ainmm:harness-optimize` 第二阶段调用。 |
| hook | 观测采集·快照层 | 经 `nexusops-observability capture` 采集 skill/references/agent 消费 + 全工具操作 + prompt 意图 + 会话快照，写全局台账。 |
| hook | 全记录明细库 | 全局台账本地保存 prompt 明文、工具输入与响应摘录，按月分片，不进 git。 |
| hook | 模式提炼器 | Stop 时经 `nexusops-observability distill` 统计失败/重复操作/工具异常候选，只产候选不改规则。 |
| hook | 过期 `.gitkeep` 清理 | SessionStart 清理已有文档目录的残留占位。 |
| hook | 环境体检 | SessionStart 体检二进制、机器私有载体与 `.gitignore`，全绿静默。 |
| hook | 记忆保鲜 | SessionStart 检查 MEMORY 断链/孤儿/frontmatter，有漂移提示 update。 |
| mod | 观测采集·进程内补采层 | skill 展开 / agent 启动 / token / 任务台账，经 `nexusops-observability capture --append` 落全局台账。 |
| mod | 会话水位监控 | 上下文水位常亮状态行（占用/窗口 tokens + 百分比）+ 85% 将满预警（固定按 1M 窗口算）。 |

> 观测采集与会话水位监控默认常开、失败静默，不阻塞会话。采集成本随工具调用次数线性增长；长会话或大仓库可用 `AINMM_OBS_ENABLED=false` 关闭，需要复盘时再开。

**入口分工**：

- `harness-update` 增量同步（已初始化项目演进后漂移）。
- `harness-optimize` harness 质量优化（update 姊妹：管资产该不该留、有没有用，静态审查 + 成本与使用证据，建议 update 后跑）。
- 均为 command 入口（用户 `/` 手动触发；模型侧也可能按 description 调度）。冷启动初始化归 `/ainmm:project-new`；知识库整理/治理（`/ainmm:knowledge-organize` / `/ainmm:knowledge-audit` / `/ainmm:knowledge-curate`）在本插件；补测入口 `/autotest:gaps` 在 autotest 插件。
- `harness-update` ↔ `harness-optimize` 是保鲜对账 → 质量优化（update 免费高频直接回写，optimize 低频只提议后确认，不合并）。

## 上手：任务台账与 token 视图

重启 Claude Code 生效后**全自动采集，零配置零手敲**：

- 任务登记：`/agile-dev:director`（技术链）起跑/收尾各登记一次（taskId=specId）；没走交付链、直接派 agent 的会话自动落 `auto-<会话id>` 兜底任务
- turn 归账：每轮 token 记到活跃任务名下（无活跃任务归「未关联」，不猜）
- 会话水位监控：上下文水位状态行常亮（占用/窗口 tokens + 百分比）+ 85% 将满预警（固定按 1M 窗口算）。

**看花了多少 / 任务视图**（全局台账 `~/.nexusops/observation/`：聚合台账 `events.log` + 全记录明细库 `detail-<YYYYMM>.jsonl`，纯文本、不进 git；`NEXUSOPS_OBSERVABILITY_HOME` 可覆盖）：

完整报告（消费总览 / 死 skill / 漏触发 / 过度触发 / token 成本 / 任务三维透视）：

```bash
nexusops-observability report                  # 读全局台账；只看某项目加 --project <项目根>
```

事件时间线（人读查看）在驾驶舱看：`/dashboard` 启动项目驾驶舱，开「观测台账」页（事件 / 会话 / 时间范围）。

字段统一用全称：`timestamp` / `event` / `session_id` / `working_directory`；明细库额外 `tool_name` / `tool_input` / `error` / `response`。

- 台账与明细库都在全局 `~/.nexusops/observation/`（目录 700 / 文件 600），不进任何 git、不上传。
- 报告落 `.claude/reports/ainmm/observation/`（项目内报告根）。
- `nexusops-observability` 属 CLI 仓 `@nexusops/plugins-observability`（随团队 CLI 分发安装）。

**知识库检索**：`docs/README.md` 只做目录表与知识地图路由，具体文件用 `rg` 搜文件名或 frontmatter `title` / `description`；不落盘逐文件索引。

- `nexusops-knowledge docs check` 校验结构 / 文头 / 链接；`docs drift` 查保鲜。
- 项目专属文案配 `project.yaml` 的 `nexusops.knowledge`（旧 `ainmm` 兼容）。

## AINMM 模型速览

**五大过程域**（对应 Harness 五层）：
- PA1 上下文工程 —— AI 能否"认识"项目？
- PA2 能力封装 —— AI 有没有"可控的手脚"？
- PA3 验证回路 —— AI 的产出"可信任"吗？
- PA4 协作契约 —— 人和 AI 边界清晰吗？
- PA5 自进化 —— 系统越用越好吗？

**五级成熟度**：
| 等级 | 名称 | 一句话 |
| --- | --- | --- |
| ML1 | 已感知级 Aware | 上下文就位，AI 认识项目，仓库即真相源 |
| ML2 | 已管理级 Managed | Skill 封装 + 基础门禁，AI 行为可预测可复制 |
| ML3 | 已定义级 Defined | 契约式协作 + 置信度路由，组织级标准流程形成 |
| ML4 | 已量化级 Quantitatively Managed | 数据驱动，自进化受控运行，Critic 审查 |
| ML5 | 持续优化级 Optimizing | 进化可遗传，组织级持续创新，AI Native 成为组织资产 |

**两种表示法**：阶段式（整体 ML 等级，取最低满足级）+ 雷达图式（五维度独立 0-20 分，总分 0-100）。等级由雷达图评分推导——五维度都达某级阈值 + 该级过程域全达成，才算该级。

## 成熟度评估与协作规范参考

详细定义见 [skills/ainmm-guide/references/](skills/ainmm-guide/references/)（评估 + 提升）：
- [process-areas.md](skills/ainmm-guide/references/process-areas.md) —— PA1-PA5 五大过程域
- [ml-definitions.md](skills/ainmm-guide/references/ml-definitions.md) —— ML1-ML5 等级定义
- [scoring-rubric.md](skills/ainmm-guide/references/scoring-rubric.md) —— D1-D5 五维度评分细则与等级↔雷达图阈值映射
- [paths.md](skills/ainmm-guide/references/paths.md) —— ML1→ML5 逐级提升路径

协作规范全文见 [skills/ainmm-norms/references/](skills/ainmm-norms/references/)（`ainmm:ainmm-norms` skill，全员，Claude 相关时自动加载）：
- [collaboration-contract.md](skills/ainmm-norms/references/collaboration-contract.md) —— 协作契约全文
- [context-layering.md](skills/ainmm-norms/references/context-layering.md) —— 上下文分层与载体卫生（加载域判重、投影声明、条件加载、验收四测）
- [general.md](skills/project-harness/references/pitfalls/general.md) —— commit / 协作 / workflow 通用陷阱底稿

Self-Improving 学习闭环方法论见 [skills/ainmm-self-improving/SKILL.md](skills/ainmm-self-improving/SKILL.md)（`ainmm:ainmm-self-improving` skill，全员，单文件自包含）——学习事件类型学五类 / 沉淀判据（必沉淀·值得·不沉淀 + 五问自检 + 操作型三条）/ 元数据纪律（有来源有边界有版本）/ 落点路由（零新知识载体）/ 两型升维（知识进 rules · 操作固化 skill/hook + 通用性路由）/ 注入匹配 / 效果回写三态 + 固化效果对账 / 反模式正反成对。
- [pitfalls-layout.md](skills/ainmm-norms/references/pitfalls-layout.md) —— 陷阱三层结构约定（rules/ 红线索引 + `.claude/pitfalls/` 全集 + P0/P1/P2 分级）
- [retired-contracts.md](skills/ainmm-norms/references/retired-contracts.md) —— 退役契约登记表（旧政策/机制 → 现行口径与检测签名；上下文增量同步对账与 repo-lint 共读）
- [scripts/check-ai-signature.sh](skills/ainmm-norms/references/scripts/check-ai-signature.sh) —— 署名与会话 id 注入（commit-msg；默认装）
- [skills/ainmm-norms/references/scripts/provenance.mjs](skills/ainmm-norms/references/scripts/provenance.mjs) —— 会话溯源（commit-msg 注入 `Provenance-Session` / post-commit 检测；随门禁安装器落项目 `scripts/`）
- 陷阱底稿自带（[skills/project-harness/references/pitfalls/](skills/project-harness/references/pitfalls/)，init seed 项目侧）：java（Spring Boot / MyBatis-Plus）/ react（React / antd / Tailwind）/ vue（Vue / Element Plus）/ pytest / general（commit / workflow）；python / go 无底稿，项目侧由项目发现填实

## 知识库与观测参考

知识库方法论（结构 / 内容写法 / 保鲜审计）与入口 `/ainmm:knowledge-organize` / `/ainmm:knowledge-audit` / `/ainmm:knowledge-curate` 由本插件的 `ainmm:ainmm-knowledge` skill 提供；update 按需加载。

版本管理（SemVer / 提交规范 / 功能点变更记录 / 发版建议与门禁）属项目工程纪律，由本插件 `ainmm:version-management` 承载（`disable-model-invocation: true`，用户显式调或项目初始化确认后直接 Read），不在各栈插件维护。

观测方法论（自进化闭环）见 [skills/ainmm-observation/SKILL.md](skills/ainmm-observation/SKILL.md)（单文件自包含）—— 插件库维护视角指标（消费总览/死 skill/漏触发候选/过度触发候选，样本底线 20）+ 插件级 hook 采集（三类消费形态 + 意图分桶 + 插件快照 → 全局台账 `~/.nexusops/observation/`）。

报告侧：确定性报告 `nexusops-observability report`（CLI 仓 `@nexusops/plugins-observability`，口径钉死可复现，模型只解释；含 §4C 纠正密度——摩擦条数/会话、按资产层与类型分布）+ 载体卫生扫描 `nexusops-insight harness`（常驻预算 / 逐字与近重复 / 概念簇 / 规则路径 / 加载过程复述 / 跨 skill 重复 / 指针孤儿 / 需求与 spec 资产重复 / 正文日期 / 巨型单元格 / 摘要重复）。

反馈调优 + description 边界声明 + 反模式分级。采集与意图分桶表内置在 `nexusops-observability`。

## 设计取舍

- **可选模块经用户确认才装，不强装全家桶**：版本规范（versioning rule + Gate0 版本门禁）与知识库结构（需求流 requirements/spec/backlog + AGENTS.md 落点约定补丁；业务知识 domain/flows/services/decisions 等）是**可选模块**；知识库方法论在本插件（`ainmm:ainmm-knowledge` skill），update 按需引用。
  - `/ainmm:project-new` 与 `/ainmm:harness-update` **先盘既有布局与规范偏差**（wiki/散文档/独立文档仓/仓库即知识库；既有布局迁移，不沿用自造结构），初始化只建 `docs/` 根与 README、知识目录按需创建（标准目录名不可自造），**最终由用户确认**（见 `ainmm:project-harness` 步骤 3 装配决策）；确认需要才读对应 skill 的 references 落地，未确认不装。
  - 门禁底稿自带（[skills/project-harness/references/verification-gates.md](skills/project-harness/references/verification-gates.md)，init seed 项目侧）——门序、判定口径与各栈命令形态速查；项目真实命令由 `/ainmm:project-new` 填实到项目 `.claude/rules/verification-gates.md`（会话自动加载），项目侧命令一律走 `scripts/` 脚本入口
  - 版本模块（`ainmm:version-management`）为 `disable-model-invocation: true` **禁自动加载**（用户 `/ainmm:version-management` 可显式调）——不因用户随口提版本相关词被 Claude 自动加载进上下文；本插件入口在用户确认后直接 Read 其 references。
  - 知识库 skill（`ainmm:ainmm-knowledge`）已放开模型调用（description 收窄触发面），本插件命令在确认后按域 Skill 加载或直接 Read 其 references。
  - 形态不是一次定死——`/ainmm:harness-update` 做形态漂移对账（项目开始发版/开始跑需求/长出新知识域 → 提示补装，用户确认后落地）。
  - 知识库装配**规范优先**：既有布局迁移进规范结构（不自造顶层目录、不改规范目录名），初始化只建 `docs/` 根与 README、目录按需创建；多模块形态（multi 工作区/monorepo）知识库集中根 docs/，模块（含 monorepo 模块级 AGENTS.md）不经确认不建。
- **`/ainmm:project-new` 探索填实，不复制空模板**：机制 rules 由 `/ainmm:project-new` 扫项目代码库提取真实技术栈/命令/陷阱填实（如检测 Spring Boot 3 → 写 javax→jakarta 陷阱；扫 pom.xml → 填真实 mvn 命令），扫不到才留 `<按项目实际填>` 占位符。不是留空模板让用户自己填。陷阱走三层：`.claude/rules/known-bad-patterns.md` 放红线精选+索引（~100 行，自动加载），`.claude/pitfalls/<stack>-pitfalls.md` 放完整清单（按需读）。
- **纯 skill 语义评估，不做 bash 评分脚本**：五维度打分是语义判断（D1 得 8 还是 16 取决于"信息分级是否清晰"），不是文件名 grep。skill 型评估让等效上下文文档（README 写了项目概览也算）照样计分。
- **插件 reference = 方法论骨架 + 常见技术栈范例**：门禁底稿（各栈命令形态速查）/陷阱清单（java/react/pytest/general 分文件）等含 Java/React/pytest 的常见范例，**用的时候结合项目技术栈取用/改造**，不硬绑。项目专属内容（具体类名/命令/版本）由 `/ainmm:project-new` 填实到项目 rules，不在插件 reference 里。
- **评分时不消费项目 rules 内容**：ainmm-guide 评估成熟度时，项目 rules 只作 D1 **证据扫描**（判断"有无"以反映上下文工程成熟度），**不把规则内容当知识吃**（保证评分客观）。项目 rules 内容是给后续执行 agent 消费的（拿项目特化 Gate 命令/陷阱/契约），不是给评估消费的。
- **观测插件级采集（自进化数据底座）**：观测对象是**插件库的 skill 体系**而非单个项目——采集两层（settings hook 快照 + mod 进程内补采，见上表），装到哪采到哪，台账落全局 `~/.nexusops/observation/`（按 cwd 区分项目），`ainmm:ainmm-observation` 出维护视角报告（消费总览/死 skill/漏触发/过度触发 + token 成本，mod 事件优先快照兜底去重）。
  - 台账落全局 `~/.nexusops/observation/`（`NEXUSOPS_OBSERVABILITY_HOME` 可覆盖，不进任何 git）；旧项目级台账用 `nexusops-observability import --from <项目>/.claude/logs/observation` 一次性迁移。
  - 两层记录：**聚合台账**（events.log，月分片归档，口径兼容历史报告）+ **全记录明细库**（detail-<YYYYMM>.jsonl，prompt 明文与完整工具输入——本地 700/600，`AINMM_OBS_FULL=false` 退回纯聚合）；`AINMM_OBS_ENABLED=false` 可全局关。
  - 观测是 PA5 自进化/ML4 量化的基建——无数据无反馈，飞轮转不起来（借鉴淘天《AI Coding 工程化》，架构按「插件库是维护资产」改造：采集单元从项目换成插件；mod 补采层由 ainmm 观测采集承担）。
- **Self-Improving 零新知识载体，操作固化走能力载体**：持续学习是独立 skill（`ainmm:ainmm-self-improving`，方法论）+ collaboration-contract 骨架 + AGENTS.md「记忆」段携带 SOP ② 注入 / ⑧ 提取钩子（项目侧零新 rules 文件），**知识**沉淀形态就是 memory 条目与 known-bad-patterns 反例条目——与 AgentLoop「经验实体」等价但零新基建。
  - 判据宁缺毋滥（防腐第一道在入口：进度进 todo、猜测不记、能查到的不记），元数据三件套（来源/边界/版本），稳定模式（同类 ≥3 次）才升维——知识型固化进 rules（update 提示、用户确认）。
  - **操作型固化项目 skill（语义流程）/ hook（确定性检查）**（平台既有能力载体，非项目自创文档类型；command/agent 是用户主动建的编排层不进升维路由），跨项目通用的提议进本插件库——项目环发现模式 → 插件库沉淀 → observation 台账验证，两环接成完整自循环。
  - 固化效果有对账：观测台账采集所有 Skill 触发（含项目级），固化后仍次次手写 → 修边界或降级。与 observation 飞轮分工：observation 观测插件库（维护视角），Self-Improving 沉淀项目业务知识（项目视角），两环并行不混。

## 与需求开发工作流的协作

要跑需求流的项目（`ainmm:project-harness` 步骤 3 确认需要需求流目录）先 `/ainmm:project-new`（空项目/已有项目建上下文）或 `/ainmm:harness-update` 做增量对账（老项目有散乱内容）初始化上下文骨架 + 机制 rules，后续需求开发工作流跑需求时各 agent 会读这些文档恢复上下文（AINMM SOP ② 状态恢复），形成闭环；未确认需求流的项目不建需求骨架：

```
/ainmm:project-new 新项目，连骨架一起搭 → 一步搭骨架（栈/版本基线确认 + 冒烟 + 质量度量）+ 建上下文
/ainmm:project-new → 已有代码项目：跳过骨架，仅生成 AGENTS.md / docs/ / MEMORY.md + 填实机制 rules（ML1 起点骨架）
/ainmm:harness-update → 老项目：按类别增量对账（docs 结构 / memory / rules / AGENTS.md）
        ↓
/ainmm:ainmm-guide(评估)  → 扫这些文档给 D1 分 + ML 等级 + 短板
        ↓
/ainmm:ainmm-guide(提升)  → 给补短板路径
        ↓
需求开发工作流跑需求  → 各 agent 加载项目上下文与 rules + 各栈 skill 拿方法论
        ↓
/autotest:gaps      → 覆盖率与缺口驱动补全自动化测试（三路缺口盘点 + 分层补测 + Gate 验收）
        ↓
/ainmm:harness-update        → 演进后增量同步漂移的上下文 + rules + 插件 reference
```

**关键区分**：执行 agent 加载项目上下文与 rules（`/ainmm:project-new` 已填实），**项目版规则是唯一运行时真相源**。

**栈通用方法论**在 `java:*` / `autotest:*` 等各栈 skill 里（自包含不丢，agent 调 Skill 加载，不凭记忆）。

`ainmm:ainmm-norms` skill 本体的定位 = `/ainmm:project-new` 上下文初始化的生成模板 + 主会话协作规范（Claude 相关时自动加载）。两层各司其职。详见 known-bad-patterns 反模式一例外条款。

## 评估输出示例

```
等级：ML2 已管理级（总分 44）
D1 上下文工程 16/20 ✓ ML2 阈值≥12
D2 能力封装 12/20 ✓ ML2 阈值≥8
D3 验证回路 8/20  ✓ ML2 阈值≥8
D4 协作契约 4/20  ✗ ML3 需≥10（短板，差 6）
D5 自进化 4/20   ✓ ML2 阈值≥4 / ✗ ML3 需≥8（差 4）
最弱维度：PA4 协作契约（4/20）—— 无文档化协作契约
下一步：补契约式设计 + 8 阶段 SOP，详细路径用 /ainmm:ainmm-guide（提升分支）ML2
```

> 每维度得分取离散档 0/4/8/12/16/20（见 [scoring-rubric.md](skills/ainmm-guide/references/scoring-rubric.md)），不取中间值。

## 版本基线

- 观测 mod 补采层（`hooks/register.ts`）：Claude Code **v2.1.287+**（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+）；skill 来源字段（src=/plugin=）需 v2.1.299+，旧版记 `-`。旧版本忽略 `modules` 键静默降级——快照采集与其余组件不受影响，报告自动回退快照口径。
- 会话水位监控 mod（`hooks/lifeguard.ts`）：Claude Code v2.1.287+（与观测 mod 同 `modules` 加载机制）；上下文水位状态行 + 85% 将满预警需有 UI 的会话，headless 静默无呈现；固定按 1M 窗口算。
- 其余组件（入口 command / skill / settings hook）：无版本基线要求；采集与报告依赖团队 CLI（Node，随 `nexusops-observability` 分发）；事件 hook 需 Git for Windows 供 Git Bash。`onFailure` 兜底字段需 Claude Code v2.1.295+（旧版忽略该字段；旧版 + 无 Git Bash 的 Windows 上 PreToolUse hook 失败仍可能阻断工具调用）。

## 来源与致谢

本插件的理论模型借鉴 **AINMM（AI Native Maturity Model）** 框架，文章来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g 。模型借鉴 CMMI 五级递进思想，特化到 AI Native 研发范式。各等级定义、过程域、评分细则、阈值表均来自该文章（ML4/ML5 阈值取文章第五章正文）。

**观测方法论**（自进化观测飞轮：5 个 skill 使用指标 + Hook 采集 + 月度报告 + 反馈调优；description 边界声明；反模式分级 P0/P1/P2）借鉴淘天天猫 AI 助手团队《AI Coding 工程化》文章：https://mp.weixin.qq.com/s/fhcbG2_IyDq-QuH_dBHT-g 。

**Self-Improving 学习闭环**（学习事件类型学 / 经验生命周期：事实解析→稳定模式→质量 Gate→版本发布→任务匹配→效果回写 / 有来源-边界-版本元数据纪律 / 效果回写三态）借鉴 AgentLoop《AI Coding 的观测与科学降本：从一次 Trace 到自动调优闭环》：https://mp.weixin.qq.com/s/JGiZxD9U3vaPQZde8ofp6Q 。

> 注：AINMM 是通用参考框架，非必须逐字照搬的标准答案。不同团队的业务特点、技术债规模、人员情况各不同，落地时结合改造 ROI 和团队现状裁剪适配。
