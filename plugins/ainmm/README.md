# ainmm —— AI Native 成熟度评估与提升

> **借鉴 AINMM 框架，来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g**
>
> 把"我们在用 AI、效率提升了一些"这种模糊感知，变成**可测量、可比较、可指导**的工程框架——评估当前 AI Native 成熟度到哪一级（ML1-ML5）、哪个维度最弱、下一步做什么。

## 解决什么问题

AI 的代码产出能力在快速增长，但团队端到端交付效率并未同步提升（Harness Gap）。大多数组织对自身的 AI 协作能力缺乏客观、可量化的评估手段。本插件用 AINMM（AI Native Maturity Model）模型把模糊感知变成可量化指标。

## 核心定位：帮项目建 AI Native 机制脚手架

ainmm 的作用是**帮项目建立这套 AI Native 机制**。机制两层：

1. **上下文骨架**：`AGENTS.md`（地图）+ `docs/`（手册容器）+ `MEMORY.md`（本地记忆索引，gitignore）+ `project.local.yaml(.example)`（机器私有信息收口）+ `PREREQUISITES.md`（环境预装清单：工具链/CLI/依赖服务/一键体检）——让 AI 认识项目。
2. **协作机制 rules + 陷阱三层**：`.claude/rules/` 下 `verification-gates`/`collaboration-contract`/`known-bad-patterns`（红线精选+索引，自动加载）/`memory-convention`——让 AI 行为可预测、产出可验证、契约清晰；完整陷阱清单下沉 `.claude/pitfalls/<stack>-pitfalls.md`（按需读，不占常驻上下文）。

`initialize` **探索代码库提取填实**这些（不是留空占位符），`update` 演进后增量同步漂移，`clean` 按载体半衰期清存量，`ainmm-guide` / `ainmm-norms` / `ainmm-self-improving` / `ainmm-knowledge` / `ainmm-versioning` / `ainmm-observation` 六个 skill 给评估/提升/规范/Self-Improving 学习闭环/知识库建设/版本管理/观测方法论。

## 七个入口 command + 六个 skill + 观测采集（hook + mod）

| 类型 | 入口 | 作用 |
| --- | --- | --- |
| 入口 command（手动触发） | `/ainmm:initialize` | Context Day 工程化落地——**新项目传 `--project` 先按 `project:new` 搭骨架（栈/版本基线确认 + 冒烟）再建上下文，顺序内置**；扫项目现状生成 ML1 起点上下文骨架（AGENTS.md ~100-200 行地图 + docs/ + MEMORY.md 本地记忆 + `project.local.yaml` 机器私有信息收口 + `PREREQUISITES.md` 环境预装清单）+ **探索代码库提取填实机制 rules**（verification-gates/versioning/collaboration-contract/known-bad-patterns/memory-convention，结合项目真实技术栈/命令/陷阱，已有不覆盖，`--force` 强制重生成）+ **可选模块按用户确认装配（非全家桶）**：版本规范 + Gate0 版本门禁仅用户确认启用版本模块装（信号只作推荐，`--no-versioning` 强制跳过）、知识库按规范结构装配（先盘既有布局与规范偏差，迁移交 reorg；组可裁剪、目录命名必须规范；外部 wiki 只留指针、仓库即知识库例外——需求流落点约定进 AGENTS.md 目录段补丁，真相源唯一不产 rules 薄索引）；知识库落位跟多模块形态走（multi 工作区/monorepo 集中根 docs/，模块按需薄建；monorepo 另按用户确认产模块级 AGENTS.md 薄版——嵌套按需加载）；AI 署名门禁与版本无关默认装 + 观测迁移清理（采集已由插件级 hook 全局接管，initialize 只清理旧版项目级脚手架） |
| 入口 command（手动触发） | `/ainmm:reorg` | **老项目结构重组**——扫全貌识别组织问题（散乱文档/碎片化上下文/memory 散落/机制缺失/孤儿文件）→ 出重组方案 → 用户确认后收敛到标准形态（docs/ 分层 + AGENTS.md 地图 + CLAUDE.md 合并退役 + memory 归位 + 机制补建）。只重组文档/上下文/机制，不碰源码 |
| 入口 command（手动触发） | `/ainmm:update` | 演进后增量同步漂移：同步 memory（位置/frontmatter/索引对账）、检测 rules 过时、整理 docs（`--semantic` 按需语义评审：与引用方/ADR/rules 一跳对照，查矛盾、过期、双真相源、越界，只提议不改）、更新 AGENTS.md（CLAUDE.md 合并退役）、体检全局观测台账、体检 ainmm 插件自己的 reference。`--only` 聚焦某一类，`--dry-run` 只报告 |
| 入口 command（手动触发） | `/ainmm:clean` | **文档生命周期清理（GC）**——按载体半衰期清 decisions/topics/backlog/requirements/debt/memory/todo：默认 dry-run，`--apply` 分批确认；归位优先于删除，删除前必须有存活副本或事实不成立证据；过程产物先蒸馏后删；ADR 支持族谱合并/降级。与 update 分工：update 管“对不上现状”，clean 管“该不该留、该归谁” |
| 入口 command（手动触发） | `/ainmm:knowledge` | **知识库整理（一条命令到规范态）**——默认无参数跑全流程：全库审计六维（结构/覆盖/深度/格式/保鲜/过程泄漏）→ 一次确认 → 格式规范化 + 分组归位 + 按域派子代理补全重写（architecture:explore / java:java-api-design / db:db-design-migration / devops / impeccable 等）→ 自动复核迭代 → 验收记分卡；确认态保护（`confirmed` 文档只给 diff）；保留 generate/modify/append/rewrite 单文档干预。与 update/reorg/clean 分工：update 管增量漂移、reorg 管整体结构、clean 管生命周期去留，本命令管内容质量 |
| 入口 command（手动触发） | `/ainmm:autotest` | **自动化测试补全**（覆盖率与缺口驱动）：读项目上下文与真实 Gate 命令 → 按栈采集单测/接口/UI 运行时覆盖率（无产物则跑现有测试采集）→ autotest-loop store/analyze/suggest → 缺口按测试分层边界归因（后端单元/接口、前端组件/单元、UI/E2E、视觉）→ 结合 AC 分层与视觉 AC 映射、字段契约三方一致性（前端规则×后端注解×DB 约束）设计场景 → 调对应 autotest skill 落码 → 跑 Gate3/Gate4、过防退化门、diff 验收并记 process.md。`--dry-run` 只出设计；不写生产代码、不造 AC、不掩盖缺口；方法论真相源在 autotest 插件 skill，本入口只编排 |
| 入口 command（手动触发） | `/ainmm:eval` | **项目 harness 效果评估**（update 姊妹：update 管过时没、eval 管有没有用，建议 update 后跑）：盘点 AGENTS.md / `.claude/rules/` / 项目 skills / 挂载插件的成本与证据 → 分层取证——项目 skills（skills-dir 形态）与带 evals 的插件跑 `claude plugin eval` 两臂**真 Δ**（with 挂载 vs without 裸跑）；rules / AGENTS.md 无真 A/B（eval 沙箱排除项目配置），用成本×使用（观测台账）×陈旧×违反复发**代理信号**，高嫌疑（成本高+零证据）提议临时下线对照——+ skill 静态质量门（两段式 description / <500 行 / 与插件 skill 查重）→ 分级处置建议（保留/修 description/精简/合并下线候选），提议-确认不自动改；Δ 与汇总出自 eval CLI + `scripts/eval-report.py` 确定性口径，不手算 |
| skill | `ainmm:ainmm-guide` | 成熟度评估 + 提升（动作类，可 `/` 调）：① 评估——五维度 0-20 打分 → ML1-ML5 等级 + 雷达图 + 短板；② 提升——当前级→下一级路径 |
| skill | `ainmm:ainmm-norms` | 协作规范方法论（全员，`user-invocable: false`，Claude 相关时自动加载）：协作契约（DbC + 置信度路由 + 8 阶段 SOP——② 注入 / ⑧ 提取 Self-Improving 学习事件钩子；§3.2 待办与技术债记录格式——详细、多级标题不用表格、todo 只放未完成）/ memory 存放 / 验证门禁 Gate0-4 / known-bad-patterns 陷阱清单 / AI 署名门禁 |
| skill | `ainmm:ainmm-self-improving` | Self-Improving 持续学习闭环（全员，`user-invocable: false`，任务收尾/沉淀相关时自动加载）：任务收尾按**五类学习事件**（verified 已验证 / refuted 被排除驳回 / insufficient 证据不足 / correction 用户纠正 / outdated 知识过时）提取沉淀 + 重复操作识别，判据自判宁缺毋滥，**知识落既有载体零新知识载体**，`/ainmm:update` 效果回写三态（更新/降权/停用）+ 稳定模式**两型升维**（知识 ≥3 次进 rules / 重复操作 ≥3 次固化项目 skill·hook，通用的提议进插件库）+ 固化效果对账，SOP ② 下次注入不重走已排除路径、不重写已固化流程 |
| skill | `ainmm:ainmm-knowledge` | 知识库建设、审计与重构方法论（**可自动加载**——description 两段式收窄触发面；用户也可 `/ainmm:ainmm-knowledge` 显式调；initialize/reorg/knowledge 入口 command 可 Skill 加载或直接 Read 其 references 落地）：结构层=**规范结构目标态**（既有布局盘点后迁移，不沿用自造结构；组可裁剪、目录命名必须规范；外部 wiki 只留指针、仓库即知识库例外）+ 按需选组+ 单仓/multi 工作区/monorepo 三种落位 + README 知识地图确定性阅读路径；内容层=知识方法论（分流矩阵/沉淀判断三问/知识文档写法含元语消歧/**知识检索协议**（意图分流 → 索引树收敛 → 声明式一跳 → 逐篇精排；不借代码图谱形态）/ADR/SOP 步骤化流程（独立 sop/ 与 ops/ 分工——ops 写系统「是什么」、sop 写人「怎么做」；系统操作+团队流程，前置条件→步骤→确认点→完成判据→异常/回退）/技术债台账（`debt/`：准入判据、`debt-<域>-<3位序号>` 编号与代码注释标记双向可查、**每笔详情文件 + README 索引行**、固定小节（成因与取舍/影响/偿还（建议/成功判据/回退/触发/承接）/证据）展开不用表格承载、偿还闭环、复审）/知识文档深度契约与审计六维（`/ainmm:knowledge` 全库整理验收基准）/存量系统不反向生成现状文档/回源原则/保鲜协议与漂移检测（source_files+anchor_commit frontmatter、`nexusops-rules docs drift` 两级比对）/保鲜废弃 deprecated 不删） |
| skill | `ainmm:ainmm-versioning` | 版本管理方法论·三层一体（**非全员，`disable-model-invocation: true` 禁自动加载**——用户可 `/ainmm:ainmm-versioning` 显式调；initialize/reorg 用户确认启用版本模块后入口 command 直接读其 references 落地）：提交规范（Conventional Commits：type→版本位矩阵 / BREAKING 显式 / AI 跑脚本改版本字段、禁手写数字）+ AI 时代版本纪律（构建身份≠发布版本、开发期版本字段冻结、变更登记 CHANGELOG `[Unreleased]`、`nexusops-rules version plan` 只读推导版本与 CHANGELOG 原料、发版执行归项目脚本/CI，AI 发起、人只确认 major/publish；major 只给下游可见契约；按形态分档：产品库/持续部署服务/monorepo/存量手工；存量项目优先 Unreleased 累积、仅纯手工逐笔交付才逐改动 bump；前端 monorepo 单选 release-please、Java 多模块 ${revision}+flatten）+ SemVer + CHANGELOG 生成（git 历史 → 分类 → 翻译成用户语言 → 过滤噪音；发版说明/周报/商店文案——原 changelog 插件能力并入）+ Gate0 版本门禁（`nexusops-rules version check`：freeze / bump 存在性 / pom 同步，装不装是项目选择），版本化交付项目用（CHANGELOG 生成任何 git 项目可用） |
| skill | `ainmm:ainmm-observation` | 自进化观测——跑 `scripts/obs-report.py`（确定性口径）对全局台账出**插件库维护视角**报告（消费总览/死 skill/漏触发候选/过度触发候选，样本不足不下结论）+ 解释 §6 反馈调优建议。装了独立 CLI `nexusops-obs`（仓库 nexusops-plugins-ainmm-observation）时脚本自动转发 SQLite 台账并附 dashboard 可视化（`nexusops-obs dashboard`），未装回退文本台账 `~/.claude/observation/events.log`。借鉴淘天《AI Coding 工程化》方法论 |
| hook | 观测采集·快照层（自动，无需配置） | 插件级 hooks/hooks.json → scripts/obs-capture.py（stdin 模式）：装了 ainmm 的项目自动采集三类消费形态（skill 触发/references 直读/agent 调度）+ **全工具 PostToolUse**（1.48.0 起不设 matcher——Bash 落 bash-post（err 标记 + 命令截断）、其余非编辑工具落 tool-post、edit-post 附 err；err 从 tool_response 尽力判定，判不出记 -）+ prompt 意图分桶（本地关键词匹配 obs-domains.json，聚合行只落摘要与 domain）+ 会话插件快照（死 skill 真分母）+ 会话 harness 清单快照（r:常驻 AGENTS.md/CLAUDE.md/rules 字节、s:项目 skills 潜在字节——§5C 成本榜原料，1.47.0 起，跨工具文件不记）+ **head= git 快照**（session-start/stop/task 边界各记短 sha，非仓记 -——§5D 产出归因与 §5A commit 列的原料），跨项目聚合写全局台账（未装 CLI 写 `~/.claude/observation/events.log` 文本，超 10MB 原子并入当月 events-<YYYYMM>.log 永久归档；装了独立 CLI `nexusops-obs` 自动转写 SQLite `observation.db`——两脚本入口检测 PATH 转发、未装原样回退，目录 700/文件 600，不进任何 git；台账比转录活得久，快照/意图采集时落全可历史追溯）。`/config` 面板设 `AINMM_OBS_ENABLED` 全局关、`AINMM_OBS_TRACK_READS` 只关 Read 采集、`AINMM_OBS_FULL` 关全记录明细库 |
| hook | 全记录明细库（自动，1.48.0 起） | obs-capture.py 同进程落 `~/.claude/observation/detail-<YYYYMM>.jsonl`（按月分文件）：prompt **明文** + 完整工具输入（Bash 命令与 description、Edit/Write 的 old/new 等）+ err 标记 + 响应截断摘录（≤2000 字，不整份复制文件内容）——行为序列模式挖掘、失败归因、意图回查用明细库；聚合指标仍走 events.log，报告只出聚合。`AINMM_OBS_FULL=false` 退回纯聚合口径；明细库只在本地（目录 700/文件 600）、不进任何 git；装了 nexusops-obs 的机器采集整进程转发，明细库待 CLI 侧同步 |
| hook | 模式提炼器（Stop，自动，1.48.0 起） | hooks/scripts/obs-distill.sh → scripts/obs-distill.py：Stop 时扫近 24h 聚合台账，确定性统计三类模式候选（命令反复失败 ≥3 / 重复操作固化线索 ≥5 次跨 2 会话 / 工具异常率 ≥50% 且 ≥10 次）落 `~/.claude/observation/distill-<YYYY-MM-DD>.md`，obs-report.py §5E 呈现——**只产候选不落记忆/规则**，确认与升维走既有判据（≥3 次升维、用户确认）；节流 1h/次（Stop 每回合触发，重活限频）；haiku 语义候选默认关（`AINMM_OBS_SEMANTIC=1` 开，耗 token，失败静默丢弃） |
| hook | 过期 `.gitkeep` 清理（自动，无需配置） | SessionStart → hooks/scripts/prune-gitkeep.sh → **`nexusops-rules project --fix`**（规则 `project-gitkeep-lifecycle`，实现在独立 CLI 仓）：扫项目 `docs/`、`requirements/`、`.autotest-loop/`，**目录当前实际有文档时**才删残留的 `.gitkeep` 占位（不再永远赖在 git 里）；空目录、只剩空子目录、只剩被 ignore 的运行期文件（如 coverage.db）、索引里有但工作区已删的文件，一律保留占位防目录从 git 消失；静默失败不阻塞 |
| hook | 环境体检（SessionStart，自动，无需配置） | SessionStart → hooks/scripts/doctor-env.sh → **`nexusops-rules doctor env`**（CLI ≥ 0.13.0，机制实现在独立 CLI 仓）：会话启动时体检——必需二进制在 PATH（git/node/nexusops-rules）、node ≥ 24 基线、机器私有载体（`project.local.yaml` / `*.local` / `.mcp.json` / `.env` / settings.local.json）未被 git 跟踪、`.gitignore` 覆盖私有载体、`project.example.yaml` 模板齐备、`.mcp.json.example` 无绝对路径 command。**全绿静默零输出**；有缺失注入一行 `additionalContext` 摘要（≤5 项，详情跑 `nexusops-rules doctor env`）；CLI 缺失 / 旧版（<0.13.0 无 doctor 子命令）/ 异常一律静默不阻塞会话。`project.local.yaml` 配 `AINMM_DOCTOR_ENV_ENABLED=0` 关闭、`NEXUSOPS_RULES_BIN` 指定 CLI 路径 |
| hook | 记忆保鲜（SessionStart，自动，24h 节流） | SessionStart → hooks/scripts/memory-fresh.sh：检查 `MEMORY.md` 断链、`.claude/memory/` 孤儿条目、frontmatter 缺失与 `docs index --check` 漂移；有漂移注入一行 `additionalContext` 提示运行 `/ainmm:update`，干净项目静默 |
| hook | 指令加载遥测（InstructionsLoaded，自动） | InstructionsLoaded → obs-capture.sh：记录 `file_path` / `load_reason` / `globs` / `trigger_file_path` 到观测台账，用于 rules/docs 使用率与死规则清理；异步、不阻塞 |
| hook | 会话结束遥测（SessionEnd，自动） | SessionEnd → obs-capture.sh：记录 `reason` 与 `head` 快照；异步、轻量 |
| hook | 知识沉淀提醒（Stop，自动） | Stop → hooks/scripts/knowledge-reminder.sh：读 `distill-<YYYY-MM-DD>.md` 当日候选，内容变化时注入一行「运行 /ainmm:ainmm-self-improving」；同内容只提醒一次，无候选静默 |
| mod | 观测采集·进程内补采层（自动，Claude Code v2.1.287+，旧版静默忽略） | hooks/register.ts（纯 observe，失败静默）：**skill 真实展开**（skill.prompt——含自动加载等快照看不到的路径，附 src/plugin 来源（v2.1.299+））、**agent 真实启动**（agent.spawn，deny 不记，附解析后模型）与 **offer**（类型被提供——死 agent 分母，会话内同类型去重）、**每 turn token 用量**（turn.complete：in/out/cache 读写 + 模型 + 时长，子代理 turn 经 agentId→类型映射归型）、**项目任务台账**（1.11.0：交付链经 `ainmm-task-register start|end <taskId> <描述>` Bash marker 显式注册——mod 解析代发 task-start（载荷含 sid_full 会话回查线索）/task-end，解析失败静默零脏账；agent.spawn 时无活跃任务兜底建 `auto-<sid8>` 任务；turn 载荷有活跃任务时追加 `task=` 归账键）。经 `obs-capture.py --append` 写同一台账（单写入口：轮转/权限/开关复用）；报告按「**mod 事件优先、快照兜底**」去重，token 维度（§5）只有 mod 会话，任务台账派生视图见 §5A 任务清单（状态 closed/superseded/auto-closed/active × 时长 × token × 会话线索）与 §5B token 三维透视（cwd×task×agent，未关联桶单列），`--project <cwd前缀>` 过滤全报告。**`/ainmm-report` 快捷入口**（1.9.0，CRG 操作台范式；1.10.0 加 [停止] 与对话窗附着块）：侧栏 Pane 观测面板——近 30 天概览行 + [打开可视化面板]（探活起服 + 开浏览器，服务常驻）+ [停止]（跨平台停服：Windows 用 PowerShell 按命令行停进程，macOS/Linux 用 pkill；没在跑如实反馈）+ [刷新] + 底部输出区；命令执行后**对话窗内的输出块现场附着按钮**（打开/停止/刷新在对话流可点，CRG 查询结果标注同款附着范式）；未装 nexusops-obs 时给安装指引，采集不受影响。mod 测试：`claude plugin test plugins/ainmm` |
| mod | 会话要点引擎·context-lifeguard F0（自动，Claude Code v2.1.287+，旧版静默忽略） | hooks/lifeguard.ts（1.12.0 起，hooks.json 唯一 modules 项的宿主入口——官方 modules 每插件至多一个模块，其 register 先原样装配观测采集（hooks/register.ts 零改动复用）再装配本引擎，纯 observe 失败静默，零阻塞零 stderr）：逐轮增量采集**共享会话要点条目流**（只采集不呈现，供后续临终托管/收束卡等消费面读取；条目=轮次号/类别/一句话内容/归属者（claude\|user）/推断来源（deterministic\|semantic），模块内只增不删，条目只活本会话进程不落台账，重载窗口丢标不补采）。**确定性信号零模型成本**：改动（Edit/Write/MultiEdit/NotebookEdit 按文件去重，同文件多轮只计一次）、测试状态（Bash 命中 pytest/jest/vitest/mvn test/gradle test/npm test/go test 等形态；结果只认结构化 exitCode，判不了如实记「结果未知」不编造）、里程碑（TodoWrite 全部 completed，每会话一次闩锁）、用户拍板（AskUserQuestion 应答直接记「决定」，归属=用户、来源=确定性，不走模型）。**语义打标可关、低成本**：turn.complete 频控触发（每 5 主循环轮至多 1 次 + 每会话 20 次上限，参数为模块常量可调）`$.model.complete` 单提示（输入=自上次打标以来的增量线索，非全对话），输出行「类别\|归属\|内容」防御解析，解析不了/调用失败/超时该批条目缺失不补。查询 API：按类别筛 / 最近 N 条（同进程模块导入共享同一实例状态）。开关：`AINMM_LIFEGUARD_ENABLED` 总开关与 `AINMM_LIFEGUARD_SEMANTIC` 语义开关（/config 面板，默认均开；总开关关=零采集零模型调用，语义关=只出确定性条目）。mod 测试：`claude plugin test plugins/ainmm` |
| mod | 会话资源仪表·context-lifeguard F1（自动，Claude Code v2.1.287+，旧版静默忽略） | hooks/lifeguard.ts 同模块扩展（1.13.0 起，与 F0 同宿主、数据走管道甲 `$.session.usage` 主口径——`session.measure` 事件每轮推送免轮询 + `turn.complete` 兜底）：**水位常亮**（`$.ui.status` 本插件自有行，与图谱状态行各占一行并存零改造；<70% 常态 `上下文 42% · 12.4k/轮`、70–85% 警示加 ⚠（status 样式属性 d.ts 未提供，文案标记兜底）、≥85% 临终 `上下文 87% · 预计还剩约 5 轮`；健康也常亮，数据缺失保持上一状态不弹错）。**将满预警**（85% 跨越一次 toast 含估算剩余轮数——压缩线余量 ÷ 近 5 轮平均增量向下取整、增量样本 <3 轮不给数字；回落超 10 个百分点才允许再警；压缩后自动重置，压缩本身不弹任何东西）。**任务预算线**（`/ainmm-lifeguard` 命令：裸开面板、`预算 <tokens>`（支持 10k）设定、`清除预算` 解除；预算按项目（cwd）跨会话累计存 `$.store`；90% 状态行提示 `预算 9.2k/10k · 接近预算线`、100% 一次 toast `已达任务预算线`（各自每会话至多一次）；开局超线首刷即报；用量缺失不判断不误报）。**水位详情面板**（/ainmm-lifeguard 开侧栏 Pane，复用 /ainmm-report 范式）：水位 + 逐轮消耗曲线（▎=压缩点）+ 近 5 轮平均增量 + 套餐额度余量 + [设定预算]（面板内预设 10k/50k/100k，自定义走命令）[清除预算][刷新] 按钮；区块数据缺失「暂无数据」降级；面板数据仅活当前会话进程，与 /ainmm-report 同源不双采（那边跨会话历史聚合、这边当前会话实时），本件数据不落全局台账。mod 测试：`claude plugin test plugins/ainmm` |
| mod | 临终记忆托管 · 收束战绩卡 · 压缩随行·context-lifeguard F2/F3/S8（自动，Claude Code v2.1.287+，旧版静默忽略） | hooks/lifeguard.ts 同模块收官扩展（1.13.0 起，与 F0/F1 同宿主同版）。**F2 临终托管**：水位首升过 85%（与将满预警同一激活周期额度，回落超 10 点/压缩重置）且有可托条目时，`$.model.complete`（haiku 单提示）把要点条目（决定/结论/里程碑为主）压缩成候选草稿，一次 toast `上下文将满 · 本会话有 N 条未沉淀结论` + 自动摆出 lifeguard 面板承载草稿与 [查看草稿][入册][忽略] 三动作（临终高优允许自动摆，取舍已备案）；无事可托不提示只预警、生成失败静默放弃条目保留；[忽略] 后本周期不再提示，草稿保留至会话结束。**确认入册**（红线：未经 [入册] 确认的任何条目绝不写文件——压缩随行同样只进摘要）：面板逐条勾选（内容+类别+归属标注）+ [入册] 仅勾选项经 `$.process.run` 调 `scripts/memory-candidate.py` 写项目记忆候选（`<cwd>/.claude/memory/<日期>-<slug>.md`，frontmatter 按 memory-convention 含 `source: lifeguard-deathbed` + 正文首行标注候选待 `/ainmm:update` 收编，幂等追加根 MEMORY.md 索引行）；零勾选面板内提示不写入、写入失败面板内如实反馈草稿保留可重试；已入册条目标记后不再进后续草稿。**F3 收束战绩卡**：`session.compact`（压缩前可见）与 `session.end`（如实发，退出场景可见窗口无保证）各快照一次，toast 一行 `会话收束：42 分钟 · 38 轮 · 156k tokens · 改动 9 文件`（时长=会话首事件起算、轮次=主循环轮、token=管道甲逐轮正增量累计、改动数=改动去重集大小；缺失项标「-」不编造；用量侧聚合失败不弹卡不弹错）；面板「最近收束」区块出详单（里程碑/决定含归属/测试状态/分类计数，新会话如实空白）。**S8 压缩随行**：压缩发生且有未入册草稿时，把要点清单作为摘要保留指令随行注入（`next({...e, instructions})`，原指令在前保留块在后、如实标注要点条目非对话原文）；无条目/注入失败一律静默原样——压缩绝不被阻塞/延迟/拦截；随行只影响摘要内容，绝不写记忆。mod 测试：`claude plugin test plugins/ainmm` |

**七个入口分工**：

- `initialize` 冷启动（空项目）；`reorg` 老项目重组（有散乱内容）；`update` 增量同步（已上车项目演进后漂移）。
- `clean` 生命周期清理（该不该留、该归谁，默认 dry-run）；`knowledge` 知识库整理（一条命令到规范态：审计 + 格式规范化 + 分组归位 + 深度补全）。
- `autotest` 测试补全（覆盖率与缺口驱动，独立于上下文生命周期，随时可跑）；`eval` harness 效果评估（update 姊妹：管挂载有没有用，两臂 Δ + 代理信号，建议 update 后跑）。
- 均为 command（仅 `/` 手动触发，Claude 不自动调）。`autotest` 只编排，方法论真相源在 autotest 插件 skill。
- 前三个的关系同 `code-review-graph:setup` ↔ `:update`：首次全量建、演进增量幂等补差。
- `update` ↔ `eval` 是保鲜对账 → 效果体检（update 免费高频直接回写，eval 昂贵低频只提议不落盘，不合并）；`knowledge` 与 `clean` 分工：knowledge 管内容质量与整理，clean 管生命周期去留。

## 上手：任务台账与 token 视图（1.11.0+）

重启 Claude Code 生效后**全自动采集，零配置零手敲**：

- 任务登记：`/agile-dev:director`（技术链）起跑/收尾各登记一次（taskId=specId）；没走交付链、直接派 agent 的会话自动落 `auto-<会话id>` 兜底任务
- turn 归账：每轮 token 记到活跃任务名下（无活跃任务归「未关联」，不猜）
- 会话要点引擎（F0，会话内）+ 会话资源仪表（F1，1.13.0）：要点自动记（改动/测试状态/里程碑/用户拍板/决定与结论）；F1 加水位常亮状态行、85% 将满预警、任务预算线与水位详情面板（`/ainmm-lifeguard`，预算线面板按钮 + 命令两条等价入口）——呈现细节见上表 mod 行；开关在 /config（`AINMM_LIFEGUARD_ENABLED` / `AINMM_LIFEGUARD_SEMANTIC`）
- 临终托管 + 收束卡 + 压缩随行（F2/F3/S8，1.13.0 同版收官）：水位升过 85% 自动把未沉淀结论整理成候选草稿并摆面板，**你勾选 [入册] 才写入项目记忆**（`.claude/memory/` 候选条目，`/ainmm:update` 收编；不勾/忽略绝不落盘）；压缩发生时未入册结论自动随压缩摘要保留（不写记忆）；每次压缩/会话结束弹一行战绩卡，面板「最近收束」出详单——呈现细节见上表 F2/F3/S8 mod 行

**看花了多少**（台账 SQLite：`~/.claude/observation/observation.db`）：

```bash
# 按项目（今天）：谁烧得最多一目了然
sqlite3 ~/.claude/observation/observation.db \
  "SELECT cwd, COUNT(*) turns, SUM(tok_in+tok_out) tokens FROM events
   WHERE etype='turn' AND ts>=DATE('now') GROUP BY cwd ORDER BY tokens DESC"

# 按任务：turn 行 task= 归账键（auto-* = 兜底任务）
sqlite3 ~/.claude/observation/observation.db \
  "SELECT cwd, ts, parts FROM events WHERE etype='turn' AND parts LIKE '%task=%' ORDER BY id DESC"

# 按 agent：turn 行 agent= 字段即子代理类型（主循环为 -）
```

完整报告（任务清单四态 + 项目×任务×agent 三维透视）：

```bash
python3 plugins/ainmm/scripts/obs-report.py --project <项目路径前缀>   # Windows 无 python3 时用 python/py
```

> **已知缝隙**：装了 nexusops-obs 的机器，capture 走 SQLite、文本台账停更——`--project` 回退读文本台账，只含装 CLI 前的旧数据。装 CLI 机器上项目/任务视图以上面 SQL 为准，CLI schema 同步后排期收敛（已列队）；1.48.0 的全记录明细库与月分片轮转同样只在回退路径生效，待 CLI 侧同步。

**全局 30 天概览**：`/ainmm-report`（侧栏面板，跨项目聚合，既有能力，不受上述缝隙影响）。

**索引派生化（本仓库维护者）**：`nexusops-rules docs index` 生成 docs 目录索引（机制在独立 CLI）。

- ≥ 0.14.0 生成目录索引；≥ 5.2.0 起同机制接管带标记对的 `docs/<组>/README.md`（如 `decisions/README.md`）；≥ 5.3.0 起 `index.root_mode: directories` 让根索引只列目录、文件清单归各目录 README。
- `--check` 提交前查漂移；手维护索引的漏登记由 `docs check` 的 `docs-debt-index`（ERROR）/ `docs-index-completeness`（WARN）兜底（≥ 5.2.0）。
- 项目专属文案配 `project.yaml` 的 `nexusops.ainmm`。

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
- [scoring-rubric.md](skills/ainmm-guide/references/scoring-rubric.md) —— D1-D5 五维度评分细则
- [level-thresholds.md](skills/ainmm-guide/references/level-thresholds.md) —— 等级↔雷达图阈值映射
- [paths.md](skills/ainmm-guide/references/paths.md) —— ML1→ML5 逐级提升路径

协作规范全文见 [skills/ainmm-norms/references/](skills/ainmm-norms/references/)（`ainmm:ainmm-norms` skill，全员，Claude 相关时自动加载）：
- [collaboration-contract.md](skills/ainmm-norms/references/collaboration-contract.md) —— 协作契约全文
- [verification-gates.md](skills/ainmm-norms/references/verification-gates.md) —— Gate0-4 方法论（各栈命令形态在对应栈插件的 gates reference：`java:java-coding-style` 的 `references/java-gates.md`、`react:react-coding-method` 的 `references/react-gates.md`；项目专属命令按实际替换）
- [general.md](skills/ainmm-norms/references/general.md) —— commit / 协作 / workflow 通用陷阱（留 ainmm）

Self-Improving 学习闭环方法论见 [skills/ainmm-self-improving/SKILL.md](skills/ainmm-self-improving/SKILL.md)（`ainmm:ainmm-self-improving` skill，全员，单文件自包含）——学习事件类型学五类 / 沉淀判据（必沉淀·值得·不沉淀 + 五问自检 + 操作型三条）/ 元数据纪律（有来源有边界有版本）/ 落点路由（零新知识载体）/ 两型升维（知识进 rules · 操作固化 skill/hook + 通用性路由）/ 注入匹配 / 效果回写三态 + 固化效果对账 / 反模式正反成对。
- [memory-convention.md](skills/ainmm-norms/references/memory-convention.md) —— memory 存放全文（本地记忆 + 团队知识分流判据）
- [pitfalls-layout.md](skills/ainmm-norms/references/pitfalls-layout.md) —— 陷阱三层结构约定（rules/ 红线索引 + `.claude/pitfalls/` 全集 + P0/P1/P2 分级）
- [scripts/check-ai-signature.sh](skills/ainmm-norms/references/scripts/check-ai-signature.sh) —— AI 署名门禁（commit-msg 剥离 AI trailer，与版本无关默认装）
- 陷阱清单按技术栈分到各栈插件（项目专属类/包名按实际替换）：
  - `java:java-coding-style` 的 `references/java-pitfalls.md` —— Java / Spring Boot / MyBatis-Plus 陷阱
  - `react:react-coding-method` 的 `references/react-pitfalls.md` —— React / antd / Tailwind 陷阱
  - `autotest:pytest-api-autotest` 的 `references/pytest-pitfalls.md` —— pytest 陷阱

## 知识库、版本与观测参考

知识库建设全文见 [skills/ainmm-knowledge/references/](skills/ainmm-knowledge/references/)（`ainmm:ainmm-knowledge` skill——**可自动加载：description 两段式收窄触发面，也可 `/` 显式调**，`/ainmm:initialize` 2.6 / `/ainmm:reorg` 用户确认需要知识库结构后 / `/ainmm:knowledge` 全库整理入口 command 可 Skill 加载或直接 Read 其 references）：
- [general-docs-layout.md](skills/ainmm-knowledge/references/general-docs-layout.md) —— 既有布局偏差盘点与迁移（wiki/散文档/独立文档仓/仓库即知识库）+ 规范结构装配 + 先例词表四组 + 单仓/工作区落位 + 创建动作
- [agile-docs-layout.md](skills/ainmm-knowledge/references/agile-docs-layout.md) —— 需求流组落点约定 + AGENTS.md 目录段补丁
- [knowledge-methodology.md](skills/ainmm-knowledge/references/knowledge-methodology.md) —— 写作主干：分流矩阵 / 沉淀三问 / 正文结构与写法 / 知识组织 / 知识地图 / 存量系统不反向生成 / 回源 / 配置对方法论的影响
- [knowledge-debt.md](skills/ainmm-knowledge/references/knowledge-debt.md) —— 技术债台账 `debt/`：准入判据 / 编号与代码标记 / 详情文件 + 索引 / 偿还闭环 / 复审
- [knowledge-audit.md](skills/ainmm-knowledge/references/knowledge-audit.md) —— 保鲜协议与漂移检测 / 深度契约 / 审计六维 / 整理动作
- [knowledge-retrieval.md](skills/ainmm-knowledge/references/knowledge-retrieval.md) —— 知识检索协议：意图分流 → 索引树收敛 → 声明式一跳 → 逐篇精排
- [debt-template.md](skills/ainmm-knowledge/references/debt-template.md) —— 技术债详情文件模板（`debt-YYYYMMDD-<域>-<3位序号>-<slug>.md` 命名 + 文头 + 固定小节正文 + 台账索引行 + 偿还/删除流程）

版本管理全文见 [skills/ainmm-versioning/references/](skills/ainmm-versioning/references/)（`ainmm:ainmm-versioning` skill——**非全员，禁自动加载，可 `/` 显式调**，`/ainmm:initialize` 2.6 / `/ainmm:reorg` 用户确认启用版本模块后入口 command 读其 references）：
- [versioning.md](skills/ainmm-versioning/references/versioning.md) —— SemVer + AI 时代版本纪律（构建身份≠发布版本 / Unreleased 累积 + 发布点统一发版 / major 只给下游可见契约 / CLI 只读推导版本与 CHANGELOG 原料、发版执行归项目脚本/CI / 按形态分档：产品库·持续部署服务·monorepo·存量手工）+ 多模块 ${revision} 布局 + 前端 release-please 单选 + Gate0 门禁（`version check --mode freeze|bump --pom-sync`，装不装是项目选择）
- [commit-convention.md](skills/ainmm-versioning/references/commit-convention.md) —— 提交规范（格式 / type→版本位→CHANGELOG 归类统一矩阵 / release 提交 / AI 纪律）
- [changelog.md](skills/ainmm-versioning/references/changelog.md) —— CHANGELOG 生成（分类 → 翻译成用户语言 → 噪音过滤 → 格式/变体，原 changelog 插件能力并入）
- [scripts/version-gate.sh](skills/ainmm-versioning/references/scripts/version-gate.sh) —— 版本门禁薄入口（复制到项目 scripts/，按发版模式改 `MODE=freeze|bump`、Maven 置 `POM_SYNC=1`；规则实现在 `nexusops-rules version check`：`version-freeze` / `version-bump` / `version-pom-sync`，CLI 缺失放行；仅用户确认启用版本模块的项目装）

观测方法论（自进化闭环）见 [skills/ainmm-observation/SKILL.md](skills/ainmm-observation/SKILL.md)（单文件自包含）—— 插件库维护视角指标（消费总览/死 skill/漏触发候选/过度触发候选，样本底线 20）+ 插件级 hook 采集（三类消费形态 + 意图分桶 + 插件快照 → 全局台账）。

报告侧：确定性报告 `scripts/obs-report.py`（口径钉死可复现，模型只解释）+ 反馈调优 + description 边界声明 + 反模式分级 + v0.13 指标验尸教训。采集脚本 [scripts/obs-capture.py](scripts/obs-capture.py)、意图分桶表 [scripts/obs-domains.json](scripts/obs-domains.json)。

## 设计取舍

- **可选模块经用户确认才装，不强装全家桶**：版本规范（versioning rule + Gate0 版本门禁）与知识库结构（需求流 requirements/spec/backlog + AGENTS.md 落点约定补丁；业务知识 domain/flows/services/decisions 等）是**可选模块**。
  - initialize/reorg **先盘既有布局与规范偏差**（wiki/散文档/独立文档仓/仓库即知识库；既有布局迁移，不沿用自造结构），按需选组（先例词表四组，组可裁剪、目录命名必须规范），**最终由用户确认**（见 initialize 2.5 收集 + 2.6 确认）；确认需要才读对应 skill 的 references 落地，未确认不装。
  - `ainmm-versioning` 因此 `disable-model-invocation: true` **禁自动加载**（不设 `user-invocable: false`，用户 `/` 可显式调）——不因用户随口提版本相关词被 Claude 自动加载进上下文，入口在确认后直接读其 references。
  - `ainmm-knowledge` 已放开模型调用（description 两段式收窄触发面，不设 `user-invocable: false`，用户 `/` 也可显式调），命令在确认后可 Skill 加载或直接 Read 其 references。
  - 形态不是一次定死——`/ainmm:update` 做形态漂移对账（项目开始发版/开始跑需求/长出新知识域 → 提示补装，用户确认后落地）。
  - 知识库装配**规范优先**：既有布局迁移进规范结构（不自造顶层目录、不改规范目录名），空确认仅 README 兜底；多模块形态（multi 工作区/monorepo）知识库集中根 docs/，模块（含 monorepo 模块级 AGENTS.md）不经确认不建。
- **initialize 探索填实，不复制空模板**：机制 rules 由 initialize 扫项目代码库提取真实技术栈/命令/陷阱填实（如检测 Spring Boot 3 → 写 javax→jakarta 陷阱；扫 pom.xml → 填真实 mvn 命令），扫不到才留 `<按项目实际填>` 占位符。不是留空模板让用户自己填。陷阱走三层：`.claude/rules/known-bad-patterns.md` 放红线精选+索引（~100 行，自动加载），`.claude/pitfalls/<stack>-pitfalls.md` 放完整清单（按需读）。
- **纯 skill 语义评估，不做 bash 评分脚本**：五维度打分是语义判断（D1 得 8 还是 16 取决于"信息分级是否清晰"），不是文件名 grep。skill 型评估让等效上下文文档（README 写了项目概览也算）照样计分。
- **插件 reference = 方法论骨架 + 常见技术栈范例**：`verification-gates`/陷阱清单（java/react/pytest/general 分文件）等含 Java/React/pytest 的常见范例，**用的时候结合项目技术栈取用/改造**，不硬绑。项目专属内容（具体类名/命令/版本）由 initialize 填实到项目 `.claude/rules/`，不在插件 reference 里。
- **评分时不消费项目 rules 内容**：ainmm-guide 评估成熟度时，`.claude/rules/` 只作 D1 **证据扫描**（判断"有无"以反映上下文工程成熟度），**不把规则内容当知识吃**（保证评分客观）。项目 rules 内容是给后续执行 agent 消费的（拿项目特化 Gate 命令/陷阱/契约），不是给评估消费的。
- **观测插件级全局采集（自进化数据底座）**：观测对象是**插件库的 skill 体系**而非单个项目——采集两层（settings hook 快照 + mod 进程内补采，见上表），装到哪采到哪，数据聚合到 `~/.claude/observation/`（跨项目），`ainmm:ainmm-observation` 出维护视角报告（消费总览/死 skill/漏触发/过度触发 + token 成本，mod 事件优先快照兜底去重）。
  - 项目侧零产物（initialize 不再装 `.claude/observation/` 脚手架，旧版残留由 initialize/update 清理）。1.48.0 起两层记录：**聚合台账**（events.log，月分片归档，口径兼容历史报告）+ **全记录明细库**（detail-<YYYYMM>.jsonl，prompt 明文与完整工具输入——本地 700/600 不进任何 git，`AINMM_OBS_FULL=false` 退回纯聚合）；`AINMM_OBS_ENABLED=false` 可全局关。
  - 观测是 PA5 自进化/ML4 量化的基建——无数据无反馈，飞轮转不起来（借鉴淘天《AI Coding 工程化》，架构按「插件库是维护资产」改造：采集单元从项目换成插件；mod 补采层的选型评估见仓库 docs/topics/mod-opportunities.md §2②）。
- **Self-Improving 零新知识载体，操作固化走能力载体**：持续学习是独立 skill（`ainmm:ainmm-self-improving`，方法论）+ collaboration-contract / memory-convention 骨架携带 SOP ② 注入 / ⑧ 提取钩子（项目侧零新 rules 文件），**知识**沉淀形态就是 memory 条目与 known-bad-patterns 反例条目——与 AgentLoop「经验实体」等价但零新基建。
  - 判据宁缺毋滥（防腐第一道在入口：进度进 todo、猜测不记、能查到的不记），元数据三件套（来源/边界/版本），稳定模式（同类 ≥3 次）才升维——知识型固化进 rules（update 提示、用户确认）。
  - **操作型固化项目 skill（语义流程）/ hook（确定性检查）**（平台既有能力载体，非项目自创文档类型；command/agent 是用户主动建的编排层不进升维路由），跨项目通用的提议进本插件库——项目环发现模式 → 插件库沉淀 → observation 台账验证，两环接成完整自循环。
  - 固化效果有对账：观测台账采集所有 Skill 触发（含项目级），固化后仍次次手写 → 修边界或降级。与 observation 飞轮分工：observation 观测插件库（维护视角），Self-Improving 沉淀项目业务知识（项目视角），两环并行不混。

## 与需求开发工作流的协作

要跑需求流的项目（initialize 2.5 收集到需求流信号、2.6 确认需要需求流目录）先 `/ainmm:initialize`（空项目）或 `/ainmm:reorg`（老项目有散乱内容）初始化上下文骨架 + 机制 rules，后续需求开发工作流跑需求时各 agent 会读这些文档恢复上下文（AINMM SOP ② 状态恢复），形成闭环；未确认需求流的项目不建需求骨架：

```
/ainmm:initialize --project → 新项目：先 project:new 搭骨架（栈/版本基线确认 + 冒烟 + 质量度量）→ 再建上下文（一步到位）
/ainmm:initialize          → 已有代码项目：仅生成 AGENTS.md / docs/ / MEMORY.md + 填实机制 rules（ML1 起点骨架）
/ainmm:reorg         → 老项目：扫全貌 → 方案确认 → 收敛散乱结构到标准形态（docs 分层 + 上下文收敛 + memory 归位 + 机制补建）
        ↓
/ainmm:ainmm-guide(评估)  → 扫这些文档给 D1 分 + ML 等级 + 短板
        ↓
/ainmm:ainmm-guide(提升)  → 给补短板路径
        ↓
需求开发工作流跑需求  → 各 agent 读 AGENTS.md/MEMORY + 项目 .claude/rules/ 拿项目特化（Gate 命令/陷阱/契约）+ 加载各栈 skill 拿通用方法论
        ↓
/ainmm:autotest      → 覆盖率与缺口驱动补全自动化测试（三路缺口盘点 + 分层补测 + Gate 验收）
        ↓
/ainmm:update        → 演进后增量同步漂移的上下文 + rules + 插件 reference
```

**关键区分**：执行 agent 读**上下文层**（AGENTS.md / MEMORY.md，存在则读、缺失跳过）**+ 规则层**（`.claude/rules/`，拿项目特化的 Gate 命令/陷阱/契约实例化）——ainmm initialize 已把 ainmm-norms 的方法论骨架填实到这里，**机制规则以项目版为唯一运行时真相源**。

agile-dev 角色 agent 不再加载 ainmm-norms skill 骨架，防双份真相源；**栈通用方法论**在 `java:*` / `autotest:*` 等各栈 skill 里（自包含不丢，agent 调 Skill 加载，不凭记忆）。

`ainmm:ainmm-norms` skill 本体的定位 = initialize 的生成模板 + 主会话协作规范（Claude 相关时自动加载）。两层各司其职。详见仓库 `.claude/rules/known-bad-patterns.md` 反模式一例外条款。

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

- 观测 mod 补采层（`hooks/register.ts`，v1.6.0 起）：Claude Code **v2.1.287+**（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+）；skill 来源字段（src=/plugin=）需 v2.1.299+，旧版记 `-`。旧版本忽略 `modules` 键静默降级——快照采集与其余组件不受影响，报告自动回退快照口径。
- 会话要点引擎 mod（`hooks/lifeguard.ts`，v1.12.0 起；1.13.0 起同模块含会话资源仪表 + 临终托管/收束卡/压缩随行——水位状态行/toast/面板与收束卡需有 UI 的会话，headless 静默无呈现；入册脚本 `scripts/memory-candidate.py` 依赖 python 标准库）：同上 v2.1.287+ 基线（与观测 mod 同 `modules` 加载机制，旧版本静默降级不采集）。
- 其余组件（入口 command / skill / settings hook）：无版本基线要求；采集与报告依赖 python 标准库（无第三方包），解释器按 python3 → python → py 解析链定位（Windows 三者任一即可，事件 hook 需 Git for Windows 供 Git Bash）。`onFailure` 兜底字段需 Claude Code v2.1.295+（旧版忽略该字段；旧版 + 无 Git Bash 的 Windows 上 PreToolUse hook 失败仍可能阻断工具调用）。

## 来源与致谢

本插件的理论模型借鉴 **AINMM（AI Native Maturity Model）** 框架，文章来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g 。模型借鉴 CMMI 五级递进思想，特化到 AI Native 研发范式。各等级定义、过程域、评分细则、阈值表均来自该文章（ML4/ML5 阈值取文章第五章正文）。

**观测方法论**（自进化观测飞轮：5 个 skill 使用指标 + Hook 采集 + 月度报告 + 反馈调优；description 边界声明；反模式分级 P0/P1/P2）借鉴淘天天猫 AI 助手团队《AI Coding 工程化》文章：https://mp.weixin.qq.com/s/fhcbG2_IyDq-QuH_dBHT-g 。

**Self-Improving 学习闭环**（学习事件类型学 / 经验生命周期：事实解析→稳定模式→质量 Gate→版本发布→任务匹配→效果回写 / 有来源-边界-版本元数据纪律 / 效果回写三态）借鉴 AgentLoop《AI Coding 的观测与科学降本：从一次 Trace 到自动调优闭环》：https://mp.weixin.qq.com/s/JGiZxD9U3vaPQZde8ofp6Q 。

**知识库建设**（业务知识目录体系 domain/flows/services/decisions/infrastructure/references / 知识地图按需查阅路径 / 元语消歧 / AI 初稿待人工确认 / 回源原则）融合两篇实践：

京东零售海博团队《AI-Native 落地保障》库存知识库 https://mp.weixin.qq.com/s/8VbEoVKdBxatTUuvwgcq2A 、高德技术《「架构师 Agent」系统化落地》领域知识库 https://mp.weixin.qq.com/s/A4qgZ49KnrDAM8vikbDgMg （目录与机制按 ainmm 单仓/多模块 multi 工作区/monorepo 形态裁剪改造，描述自写非原文收录）。

> 注：AINMM 是通用参考框架，非必须逐字照搬的标准答案。不同团队的业务特点、技术债规模、人员情况各不同，落地时结合改造 ROI 和团队现状裁剪适配。
