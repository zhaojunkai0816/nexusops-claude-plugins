---
description: AINMM 上下文增量同步——项目演进后把漂移、过时、组织散乱的物料幂等对齐：同步 memory、检测 rules 过时、Self-Improving 学习沉淀效果回写（更新/降权/停用+升维建议）、整理 docs、更新 AGENTS.md（含旧形态 CLAUDE.md 合并退役）、CRG 代码图谱接入对账（漂移指引 /code-review-graph:update）、体检 ainmm 插件自己的 reference。当用户要『更新上下文/同步 memory/整理 rules/学习沉淀对账/经验效果回写/更新 AGENTS.md CLAUDE.md/CRG 接入对账/重组项目文档/整理插件 reference/上下文漂移了/物料过时了/重新组织上下文』时使用。
argument-hint: "[--only memory|rules|self-improving|docs|agents|claude|crg|observation|plugin-refs] [--dry-run]"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit
---

# /ainmm:update —— AINMM 上下文增量同步

项目演进后，上下文物料（memory/rules/docs/AGENTS.md）和 ainmm 插件自己的 reference 都会漂移、过时、组织散乱。本命令**幂等**增量同步：比对现状只补差、修漂移，已对齐的跳过（不像 `/ainmm:initialize` 冷启动全量建骨架）。

## 何时用这个 vs /ainmm:initialize

- `/ainmm:initialize` —— **首次**初始化，假设啥都没有，全量建上下文骨架 + 机制 rules。
- `/ainmm:update` —— **演进后**（改了技术栈/目录/踩了新坑/补了 memory/改了插件 reference），比对现状只修漂移，已对齐的跳过。

## 执行流程

### 1. 加载判定标准

读 [references/update-checklist.md](../references/update-checklist.md) 拿各类漂移判定 + 修正动作。

### 2. 扫现状（收集漂移证据）

对 `--only` 指定类（未指定则全量）扫：

**A. 消费者项目上下文类**：
- **memory**：`.claude/memory/*.md` 正文 + 索引（根 `MEMORY.md`，若不在根而在 `.claude/memory/` 则识别为位置漂移）；正文 frontmatter 三字段（name/description/metadata.type）是否齐；索引↔正文对账（孤儿正文、悬空索引）。
- **rules**：`.claude/rules/*.md`（无该目录则跳过）；判每条是否仍指向项目现状存在的东西（过时检测靠 Grep 当前代码，**不读 rules 内容当通用知识**）；探索代码库发现新踩坑/新约定未被覆盖则提议新增、发现重复提议合并。**形态漂移**：无 `versioning.md` 但项目出现版本化交付信号（新增 `CHANGELOG.md` / 发版 tag / deploy 发版流水线 / 多模块版本依赖）→ **AskUserQuestion 问用户是否补装版本模块**（信号作推荐，同 `/ainmm:initialize` 2.5 收集 + 2.6 确认），用户确认才落地；已装 `versioning.md` 但项目已明确停发版/纯文档化 → 提议退场（移除 rules + 版本门禁脚本 + pre-commit 版本行）。**所有加减改动修改前与用户确认**——rules 是项目自定真相源，update 提议、用户认可才落盘。**协作契约形态对账**：`.claude/rules/collaboration-contract.md` ↔ `ainmm:ainmm-norms` 最新模板——缺新增条目（如「委派型任务：待确认点决策收账」）→ 提议补行，用户确认后落盘（只补缺失条目，项目特化内容不动）。
- **self-improving（学习沉淀效果回写）**：`.claude/memory/*.md` 与 rules 里的学习类沉淀条目按三态对账——引用的 file:line/命令/路径是否仍成立（失效→停用）、命中后不适用/被再次纠正（→降权，标注存疑修订边界）、同类沉淀出现 ≥3 次未升维（→**两型升维建议**：知识型提炼进 rules 自动加载层 / 操作型固化项目 skill·hook，跨项目通用的提议进插件库）+ 已固化 skill 效果对账（grep 观测台账拿「固化后用没用」证据）；判据见 `ainmm:ainmm-self-improving` skill 的 SKILL.md §5/§7。
- **docs**：`docs/` 下**项目自身文档**（排除 .gitignore 已排除的第三方参考目录）；有无孤儿、有无 `docs/README.md` 索引；AGENTS.md「目录结构」段的目录清单与实际 `docs/` 结构是否对账（新增目录但 AGENTS.md 没更新、或 AGENTS.md 列的目录不存在 → 漂移，机械同步）。**知识目录漂移**：新出现某类知识目录（需求流 `docs/requirements/` 等 / 业务知识 `docs/domain/` `docs/decisions/` 等）→ 项目形态在长出新知识域，**问用户是否补齐对应知识结构**（同 initialize 2.6 Q1 的遵循既有/推导确认，命令直接读 `ainmm:ainmm-knowledge` 的 references），用户确认后补建；需求流补落点约定 + `.claude/rules/docs-convention.md`。**落点约定形态对账**（已勾需求流的项目）：AGENTS.md 目录段 + docs-convention.md ↔ `ainmm:ainmm-knowledge` 的 agile-docs-layout 最新补丁模板对账——缺 flows 落点行 / 知识库准入三判据行 / 产出分流与命名纪律行即漂移（插件升版的补丁更新靠此传导进老项目，不要求重跑 initialize）。**知识库过程态污染**：docs/ 知识文档出现「待确认」字样 / 批次计划 / 决策前调研基线、flows/ 设计稿关联代码近期大改未校准、**单体大杂烩与里程碑命名**（知识文档文件名带里程碑/版本标签如 `mvp-v1.md`，或单文档混装多载体内容——决策/字段级镜像/批次计划塞进 spec/全局篇兜底）→ 列清单提议按退役仪式处置（过程态出 docs / flows 校准 / 契约与取舍理由蒸馏 / 正向对账——分流搬移归位 + 内容语义改名）。**ADR 序号制迁移**：`docs/decisions/adr-<序号>-*.md` 序数编号命名 → 提议改 `adr-YYYYMMDD-<slug>.md`（日期取文头决策日，缺则取 git 首次提交日），同步改标题序号、互链与 docs/README 索引——序号制删篇要全体重排或留空洞，日期制稳定不重排。**知识保鲜对账**（勾了业务知识组的项目）：docs/README 知识地图与实际目录一致性；文头「确认」日期久远且关联代码近期大改的知识文档 → 提示人工复核，不自动改写（回源与保鲜判据见 `ainmm:ainmm-knowledge` 的 references/knowledge-methodology.md）。**文档文头与标识符对账**：知识文档文头元数据行（来源/确认/状态；sop/ 另加最近验证）缺失、`状态: deprecated` 仍被索引当有效引用、flows 缺校准状态、spec 缺反向 story 链接、epic `_index.md` 用旧状态词（目标模型/tobe/草稿/评审中/已确认）→ 列清单提示（建议级）；story 文头缺 `id: <域>-<NNN>`、正文裸 `AC5`/`R1`/裸 `INV-N`/`ADR-0007` 短号、ADR 文头缺同串 ID → 列清单提议渐进迁移（标识符规则真相源是 `product-design:product-design-method` 的 requirements-lifecycle 第十二节，update 不复制规则）；文件名带日期标签 → 与里程碑/版本标签同处理（ADR 例外）。**过程产物载体对账**（`.claude/` 下）：`.claude/todo/` 文件非 `<YYYYMMDD>-<slug>.md`（日期在前）→ 提议改名，已完成/过期会话 todo → 提示删或并入根 `TODO.md`；`.claude/specs/<specId>/pending.md` 旧形态 → 并入 `.claude/specs/decisions.md`（按 specId 分组，一条一行）后删除；根 `TODO.md` 存在但 AGENTS.md 目录段没列 → 机械补行；`docs/decisions/` 混入任务清单/状态跟踪/业务规则 → 按载体分流提议迁移（只收写得出背景 + 被否备选的已拍板裁定）；`.claude/specs/decisions.md` 有历史未决条目 → 汇总提给用户（不自动删）。
- **路径漂移（跨 memory / docs / AGENTS.md）**：文档正文里引用项目内文件的绝对路径（`/Users/<user>/...` 等本机路径——换机器即死链）→ Grep 扫描并列清单，机械改写为**相对项目根**（可自动修，改前列清单）；仓库外/环境专属路径不受限（`.mcp.json` command、CRG `repo_root` 传参、服务器部署路径、sibling 仓机器位置——机器本地实情，本来就该绝对）。
- **agents**：根 `AGENTS.md` 是否存在、技术栈/目录结构是否与当前代码现状一致（Grep/Read 核对）、代码探索段与 CRG 实际接入状态一致（接入状态变了段没变 → 漂移；速查表指向的 `.claude/rules/code-exploration.md` 存在）、禁止事项是否仍对得上 `.claude/rules/known-bad-patterns.md`（红线精选）与 `.claude/pitfalls/`（完整清单）（若有）。**monorepo 模块清单对账**：「仓库布局」表行 ↔ 实际模块目录（新模块目录未入表 → 补行；表列模块已删 → 提议清行，机械同步）；新模块确有独有复杂度 → 问是否补建模块级 `<module>/AGENTS.md`（默认不建，同 initialize；已有模块 AGENTS.md 的技术栈/命令漂移同 agents 类修）。
- **claude**：根 `CLAUDE.md`——默认**不应存在**（AGENTS.md 单真相源，Claude Code ≥v2.1.277 无 CLAUDE.md 时直读，`.claude/rules/` 不受影响照常加载）。存在即漂移：**合并退役**——独有内容并入（通用 → AGENTS.md 对应段；Claude Code 专属 → `.claude/rules/`）后删除，不保留任何形态（判定与陷阱详见 [update-checklist.md](../references/update-checklist.md)）；不存在且 AGENTS.md 已建 → **正常态，不建**。
- **crg（CRG 接入对账，仅已接入或 2.5 信号命中的项目）**：`.claude/code-review-graph.yaml` 的 repos ↔ 工作区实际 sibling git 仓 ↔ 各仓图谱已建（`<repo>/.code-review-graph/graph.db`）↔ git post-commit hook 已装 ↔ `.mcp.json`/`.mcp.json.example` 有 CRG 条目（command 须绝对路径），五面互相对账 + **形态对账**（单 git 仓含 monorepo 应 single（repo_root=仓根）；根非 git 仓 + sibling 独立子仓才 multi——配置形态与实际布局不符 → 提议改，用户确认）（判定见 [update-checklist.md](../references/update-checklist.md)）。漂移（新仓未入配置/图谱未建/hook 缺失/条目缺失）→ 提示执行 `/code-review-graph:update`（幂等补全）；未接入项目出现源码仓 + 用户有图谱诉求 → 提议走 `/ainmm:initialize` 的 CRG 模块（AskUserQuestion 确认，同 initialize 2.6 Q3）。
- **observation**：全局观测台账健康（`~/.claude/observation/events.log` 体量/轮转/是否被 `AINMM_OBS_ENABLED=false` 关闭）+ 旧版项目级观测脚手架残留检测（项目 settings.json 仍指向 `.claude/observation/scripts/` 的 hooks 条目 → 提示移除；旧 `.claude/observation/` 目录 → 归档提示，不删）（判定见 [update-checklist.md](../references/update-checklist.md)）。

**B. 插件自带 reference 类（plugin-refs）**——只体检 ainmm 自己的文档（`plugins/ainmm/skills/` 下 ainmm-guide/ainmm-norms/ainmm-knowledge/ainmm-versioning/ainmm-observation 的 SKILL.md + references、`commands/`、README）：
- SKILL.md 的 `description`/「何时读 reference」段与实际 reference 内容是否对账（引用的 reference 文件存不存在、描述准不准）。
- reference 间交叉链接是否失效（`[x](y.md)` 指向不存在文件）。
- README 的 skill/command 表是否过期（initialize 改 command、新增 update 后要同步）。
- AINMM 出处标注一致性（各文档引用的来源 URL 是否统一）。
- reference 体量（>500 行提示拆分，反模式六）。
- **语义内容漂移只列清单**，不自动改规范语义。

### 3. 列漂移清单

先输出「发现什么过时/错位/孤儿/失效链接」，`--dry-run` 则到此为止只给报告不写盘。

### 4. 修正（默认写盘）

处置分三档：**自动修** = 机械一致性，直接写；**确认后落盘** = 动语义或项目真相源，逐项问；**只列清单** = 规范语义供人工定，不改。

**消费者项目**

- **memory**（自动修）：补 frontmatter、索引↔正文对账、合并/删孤儿；位置漂移迁到统一约定——根 `MEMORY.md` 索引 + `.claude/memory/` 正文。
- **rules**（确认后落盘）：新增 / 移除过时 / 合并重复，每项先问；协作契约缺模板新增条目（如「委派型任务：待确认点决策收账」）一并提议补行。rules 是项目自定真相源，update 只提议。
- **self-improving**（确认后落盘）：三态处置（有效保留 / 存疑修订 / 过时清理）+ 两型升维建议（知识进 rules / 操作固化 skill·hook；选型见 `ainmm:ainmm-self-improving` SKILL.md §5）。
- **docs**：
  - **自动修**：补 `docs/README.md` 索引、标记孤儿（不删第三方参考目录）；AGENTS.md 目录段按实际结构对账；文档正文里的绝对路径改写为相对项目根（先列清单，环境专属路径不动）；根 `TODO.md` 存在时 AGENTS.md 目录段补一行。
  - **确认后落盘**：文档形态漂移（通用项目长出需求流目录）→ 补落点约定 + docs-convention.md；落点约定缺 flows 行 / 知识库准入判据行 → 按 agile-docs-layout 最新模板补行；story ID / 裸编号 / ADR 短号 → 按第十二节列渐进迁移清单；`.claude/todo/` 命名与过期清理、`specs/<specId>/pending.md` 并入 `decisions.md`；`decisions/` 误放 → 载体分流迁移。
  - **只列清单**：知识库过程态污染（「待确认」/ 批次计划 / 调研基线 / flows 欠校准 / 单体大杂烩 / 里程碑命名）→ 退役处置清单；文头元数据行缺失、deprecated 仍被当有效引用、flows 缺校准状态、spec 缺反向 story 链接、epic 旧状态词 → 提示补，不改语义。
- **agents**（自动修）：用当前现状修正 AGENTS.md 过时段落（技术栈 / 目录 / 约定漂移），保持「地图而非手册」。
- **claude**（确认后删）：CLAUDE.md 合并退役——独有通用内容并入 AGENTS.md、Claude Code 专属移 `.claude/rules/`，然后删文件。不新建、不保留任何形态。
- **crg**（列清单 + 指引）：漂移项指引执行 `/code-review-graph:update`（插件未启用按 `code-review-graph:code-review-graph` skill「接入自理」）；`.mcp.json` / example / 配置 yaml 的补改，确认后落盘。
- **observation**（确认后执行）：旧版项目级观测 hooks 条目移除（双采会重复计数；改 settings.json 前确认）；全局台账归档只提示，不删历史。

**插件 reference（只体检 ainmm 自己的文档）**

- 自动修机械项：失效交叉链接、README 表格过期、SKILL.md「何时读 reference」与实际文件对账、AINMM 出处标注统一。
- 语义内容漂移只列清单，不改——规范语义人工定。

### 5. 输出

列改动清单（改了/新建了/建议人工确认了哪些）+ 提示下一步：
```
改了：memory 索引对账（补 2 条/删 1 孤儿）、AGENTS.md 技术栈段、README 表格
收敛：CLAUDE.md 已合并退役（独有内容并入 AGENTS.md/rules 后删除，如有）
建议人工确认：.claude/rules/verification-gates.md 的 Gate3 命令可能过时（项目已换构建工具）
体检建议：官方 /doctor prompt-audit 一把审 AGENTS.md + .claude/rules/ + memory 的冗余与冲突；/context 的 Memory files 列表可核指令加载现状（AGENTS.md 与 rules 是否都在）

下一步：跑 /ainmm:ainmm-guide 让 AI 重新评估成熟度（看同步后分数变化）。
```

## 红线

- **改项目 `.claude/rules/` 前必须用户确认**——可加新/移除过时/合并重复，但每项修改前与用户确认才落盘，不自动改、不臆造。rules 是项目自定真相源，update 只提议。
- **不改插件 reference 的规范语义**——只修机械一致性（链接/表格/标注/体量提示）。语义漂移列清单让人工定。
- **不改源码**——只维护上下文物料。
- **不删第三方 docs/ 目录**（.gitignore 排除的）。
- **失败不阻塞**：扫不到就跳过、留建议，不报错中断。

## 何时读 reference

本 skill 给流程骨架。各类判定标准 + 漂移典型 + 修正动作表在 [references/update-checklist.md](../references/update-checklist.md)，执行时必读。
