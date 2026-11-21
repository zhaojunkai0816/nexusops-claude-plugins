---
description: AINMM 老项目结构重组（手动触发）——一次性把散乱的老项目收敛到标准 AI Native 形态。扫全貌识别组织问题（散乱文档/碎片化上下文/memory 散落/机制缺失/孤儿文件）→ 出重组方案（目标结构 + 动作表）→ 用户确认后落盘：docs/ 分层（按规范结构收敛、既有布局迁移；多模块形态集中根 docs/）+ AGENTS.md 地图（旧形态 CLAUDE.md 合并退役）+ .claude/memory/ 归位 + 机制补建（rules/pitfalls，版本模块经确认选装）。当用户要「重组项目结构/整理老项目/老项目上车/文档太乱/上下文碎片化/重新组织 docs/重新规划项目结构」时使用。
argument-hint: "<重组范围，如：整理 docs 和 memory；可省略，默认全量扫描>"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, TodoWrite, AskUserQuestion
---

# /ainmm:reorg —— AINMM 老项目结构重组

老项目（没 initialize 过、有一堆散乱现有内容）的一次性结构化重组。扫全貌识别组织问题，出重组方案，用户确认后把散乱结构收敛到标准 AI Native 形态。**只重组文档/上下文/机制，不碰源码。** 核心原则：**移动不删除、确认后落盘、不碰源码**——老文档是资产，只收敛不销毁。

**进度跟踪**：开工先用 TodoWrite 按下方各阶段建任务清单——进入某阶段置 in_progress、完成即置 completed，让用户全程看得到进度。

**交互约定**：重组方案先确认后落盘（动作表需用户批准，未批准不写盘）；收尾必给「下一步精确命令」（默认 `/ainmm:update`——收敛后的日常增量同步入口，可直接粘贴 + 一行理由）。

## 输入解析（不设参数语法）

把 `$ARGUMENTS` 当自由文本理解，不解析开关：

- **只看方案**：默认先出方案不落盘；用户说直接执行也先过动作表确认。
- **范围**：用户点名只重组某几块（如「只看 docs」「先理 memory」）就限定这些；没说按全量扫描。
- 范围或是否覆盖已有机制说不清 → AskUserQuestion 问一次（单次最多 4 题，超了分多次问）。

## 不做（转交）

- 已 initialize 项目的增量漂移 → `/ainmm:update`
- 从零建骨架（空/新项目）→ `/ainmm:initialize`
- 判据：结构标准、内容漂移 → update；结构散乱、从没 initialize 过 → 本命令；啥都没有 → initialize。

## 目标结构（标准 AI Native 形态）

> docs/ 分层用 `ainmm:ainmm-knowledge` 装配，按以下约定处理：

- **既有载体**：先判既有知识载体——wiki/散文档/独立文档仓/仓库即知识库，有则遵循治理；没有才证据驱动推导，先例词表四组作参考命名，用户确认后建；空确认仅 README 兜底。
- **多模块形态**：multi 工作区/monorepo 的知识库集中根 docs/，模块按需薄建。
- **版本模块**：经用户确认选装，信号只作推荐，方法论见 `ainmm:ainmm-versioning`。
- **署名校验 + 溯源**：默认装。
- **观测**：插件级全局采集，项目侧无 observation/ 产物。

```
<项目根>
├── AGENTS.md          # 地图（~100-200 行）：概览/技术栈/目录/约定/禁止事项/AI 边界（唯一项目指令真相源，不配 CLAUDE.md）
├── PREREQUISITES.md   # 环境预装清单：通用基线/栈运行时/依赖服务/插件 CLI/project.local.yaml KEY 索引/一键体检（团队共享入库）
├── project.example.yaml  # 机器私有信息入库模板（仓外参考仓/工具路径 KEY）
├── MEMORY.md          # 本地记忆索引（gitignore 不进仓；一行一条，指向 .claude/memory/<name>.md）
├── README.md          # 项目入口：给人和工具看的快速上手，不承担地图职责
├── docs/
│   ├── README.md      # 文档库：根索引只列目录；各目录 README 固定两段式（§1 规范 + §2 生成索引）
│   └── <按确认的知识目录建的子目录：需求流 requirements/spec/backlog；业务知识 domain/flows/services/decisions 等；先例词表与推导规则见 `ainmm:ainmm-knowledge` 的 references/general-docs-layout.md>
├── .claude/
│   ├── rules/         # 机制 rules（verification-gates/collaboration-contract/known-bad-patterns + versioning 按形态选装）
│   ├── pitfalls/      # 完整陷阱清单（按栈分文件）
│   └── memory/        # 记忆正文（一条一文件，gitignore 本地）
└── scripts/           # Gate0 门禁脚本（版本门禁按形态选装；check-ai-signature.sh 默认装）
```

## 1. 结构体检（扫全貌，收集证据，不臆造）

用 Glob/Grep/Read/Bash 扫：
- **目录树**：项目根关键目录 + 一句话用途；`docs/` 现状（有无、分层、有无 README 索引）。
- **文档分布**：根目录/模块目录散落的 `.md` 文件（哪些是知识文档该进 docs/、哪些是临时/过程产物该留原处）。
- **上下文**：根有无 `AGENTS.md`、`CLAUDE.md`、`README.md`；三者各自承载什么（职责是否混淆——README 是否塞满了 AGENTS.md 该有的地图知识、CLAUDE.md 是否与 AGENTS.md 重复）。
- **memory**：根 `MEMORY.md`、`.claude/memory/`、散落在别处的记忆文件。
- **机制**：`.claude/rules/`（机制文件存在性：verification-gates/collaboration-contract/known-bad-patterns + versioning 按形态）、`.claude/pitfalls/`（观测为插件级全局采集，项目侧无产物，不查）。
- **git 状态**：是否干净（重组动作能否被 git 跟踪、好回滚）。

## 2. 识别重组点（问题清单，按 A-E 逐类判定）

### A. 文档归位判定

| 文档类型 | 特征 | 归位 | 动作 |
| --- | --- | --- | --- |
| **知识文档** | 讲架构/设计/约定/流程，跨模块可参考 | `docs/` 对应子目录（按确认的知识目录归位——先例词表见 `ainmm:ainmm-knowledge` 的 references/general-docs-layout.md，不硬造需求目录；既有 wiki/文档仓为主的项目留原处只补指针） | 移动（git mv 保历史） |
| **模块文档** | 跟某个源码模块强绑定、模块内才能读懂 | 留模块内（`<模块>/README.md`） | 不动 |
| **临时/过程产物** | 一次性备忘、草稿、临时方案 | 留原处或 `.claude/todo/<YYYYMMDD>-<slug>.md`（日期在前） | 标记，不搬 |
| **孤儿文档** | 无任何引用、语义孤立 | 原地 | 标记孤儿，建议人工看后删/归档 |
| **重复文档** | 与其他文档语义重叠 | —— | 合并（保留信息全的一份，另一份加指向） |

> 判定用语义：读文档内容判断是「知识」还是「过程产物」，不只看文件名/位置。**标准根载体不是散文档**：`README.md` / `AGENTS.md` / `TODO.md` / `PREREQUISITES.md` / `project.example.yaml` / `project.local.yaml` 按各自职责就地保留，不迁进 `docs/`（`PREREQUISITES.md` 是环境预装清单，不是知识库内容）。

### B. 上下文收敛判定（README / CLAUDE.md / AGENTS.md 职责）

| 当前状态 | 问题 | 目标动作 |
| --- | --- | --- |
| 无 `AGENTS.md`，README 塞满地图知识 | README 承担了地图职责，AI 每次靠 README 但结构不标准 | **新建 AGENTS.md**（按 `ainmm:ainmm-norms` 的 references/context-template.md 骨架，从 README+扫到的技术栈提炼，~100-200 行），README 收敛为入口 |
| 无 `AGENTS.md`，也无 README 承载知识 | 上下文空白 | **新建 AGENTS.md** + docs/ 索引 |
| `AGENTS.md` 存在但内容过时/占位多 | 地图失效 | **更新** AGENTS.md 过时段落（扫当前现状填实） |
| `CLAUDE.md` 与 AGENTS.md 重复 | 双真相源漂移 | **合并退役**：独有内容并入（通用→AGENTS.md 对应段；Claude Code 专属→`.claude/rules/`）后**删除**——不保留任何形态（@导入版、指向版都不建） |
| `CLAUDE.md` 缺 | —— | **正常态，不建**（Claude Code ≥v2.1.277 无 CLAUDE.md 时直读 AGENTS.md；`.claude/rules/` 不受影响照常加载） |

### C. memory 归位判定

- 存放约定（真相源）：项目 `AGENTS.md`「记忆」段，不在此复制——memory 是本地个人工作记忆（gitignore），团队级知识落 rules/pitfalls/docs。
- **索引位置**：根 `MEMORY.md`（不在根而在 `.claude/memory/` 下 → 识别为位置漂移，归根）。
- **正文位置**：`.claude/memory/<name>.md`（散落在根/全局/其他目录 → 归位）。
- **gitignore**：`.gitignore` 缺 `.claude/memory/` 与 `MEMORY.md` 两行 → 补（机械项）；误被 git 跟踪 → `git rm --cached` 提议（用户确认）。
- **团队知识误入 memory**：三判据命中的条目 → 列迁移清单（搬归属载体，memory 留指针或删，用户确认）。
- **frontmatter**：正文缺 name/description/metadata.type 任一 → 补。
- **索引↔正文对账**：孤儿正文（有正文无索引行）/ 悬空索引（有索引无正文）→ 对账修正。
- **过时 memory**：引用 file:line/运行时行为前先核对当前代码，过时则修正或删除，同步索引。

### D. 机制缺失判定

| 机制 | 存在性检查 | 缺失动作 |
| --- | --- | --- |
| `.claude/rules/`（基础机制文件） | verification-gates / collaboration-contract / known-bad-patterns | 以 `ainmm:ainmm-norms` 各对应 reference 为骨架补建（扫项目技术栈填实） |
| `.claude/rules/versioning.md`（版本模块，选装） | 存在性 | 用户确认启用版本模块才补建（信号作推荐，骨架 `ainmm:ainmm-versioning`）；未确认不装 |
| `AGENTS.md` 落点约定（需求流形态） | 「目录结构」段有无敏捷形态补丁 | 确认含需求流才补落点约定（补丁见 `ainmm:ainmm-knowledge` 的 references/agile-docs-layout.md；**不产 `.claude/rules/docs-convention.md`**，存量该文件提议迁移合并后删除）；未确认不落 |
| `project.example.yaml` + `project.local.yaml` | 存在性 | 缺则按 `ainmm:ainmm-norms` 的 references/context-template.md「`project.local.yaml` 骨架」节补（KEY 机器私有信息收口 + `.gitignore` 补 `project.local.yaml`）；已有只补缺失 KEY |
| `PREREQUISITES.md`（环境预装清单） | 存在性 | 项目有源码/外部依赖而缺失 → 按 `ainmm:ainmm-norms` 的 references/context-template.md「PREREQUISITES.md 骨架」节补（版本从构建/锁文件提取，插件 CLI 按实际启用列，不套全家桶）；纯文档仓可无；已有只补缺失节/行 |
| `.claude/pitfalls/` | `<stack>-pitfalls.md` | 以 `ainmm:ainmm-norms` 的 references/pitfalls-layout.md 为结构约定 + 各栈插件 pitfalls reference 为骨架补建（检测到的栈） |
| Gate0 版本门禁（选装） | `scripts/version-gate.sh` 薄入口（按发版模式改 `MODE=freeze\|bump`，Maven 置 `POM_SYNC=1`；规则实现在 `nexusops-rules version check`，CLI ≥ 0.12.0）+ pre-commit 接入 | 用户确认启用版本模块才落地（薄入口在 `ainmm:ainmm-versioning`） |
| Gate0 署名校验 + 溯源 | `scripts/check-ai-signature.sh` + commit-msg 接入（post-commit 台账可选） | 落地（与版本无关，默认装；脚本在 `ainmm:ainmm-norms`） |

> 观测无项目侧机制（插件级 hook 全局采集），不在补建表内。已有 → **跳过不覆盖**（同 initialize 原则），用户明确要求重生成并确认后才覆盖。

### E. 动作风险分级（确认策略）

| 风险 | 含义 | 确认策略 |
| --- | --- | --- |
| **低（推荐）** | 新建缺失文件（AGENTS.md/docs 索引/机制补建） | 可批量确认 |
| **中（建议）** | 移动文档（git mv 可回滚）、收敛 README/CLAUDE.md、memory 归位 | 逐项确认 |
| **高（需特别确认）** | 合并重复文档（涉及删内容方）、修改已有文档内容 | 逐项确认 + 保留原文备查 |

## 3. 出重组方案（目标结构 + 动作表）

输出目标结构图 + 动作表（风险分级按上方 E 表），每项：**当前路径 → 目标路径 / 动作类型（移动|合并|新建|标记）/ 风险等级（低=推荐、中=建议、高=需特别确认）**。方案输出后先停：默认不落盘，等用户批准动作表。

```
结构体检：
- docs/ 不存在，根目录散落 5 个知识文档（xxx.md / yyy.md / ...）
- 无 AGENTS.md，README.md 承担了 60% 地图职责
- memory 无索引，记忆散落

重组方案（先到此为止，等批准）：
| 动作 | 当前 | 目标 | 风险 |
| 新建 | —— | AGENTS.md（从 README+扫到的技术栈提炼，~100-200 行地图） | 低 |
| 移动 | xxx.md / yyy.md | docs/requirements/ 或 docs/architecture/ | 低 |
| 收敛 | README.md | 只留项目入口，地图知识移 AGENTS.md | 中 |
| 归位 | 散落记忆 | .claude/memory/ + MEMORY.md 索引 | 中 |
| 补建 | —— | .claude/rules/ + pitfalls/（同 initialize 2.5/5.5-5.6，版本模块经用户确认选装；观测为插件级全局采集，无需项目产物） | 低 |
| 补建 | —— | PREREQUISITES.md（环境预装清单，同 initialize 2.8，按项目栈裁剪） | 低 |
| 标记 | 孤儿文档 | 不动，标孤儿 | 中 |
```

## 4. 用户确认 → 执行（默认落盘）

- 逐项确认后执行（可批量确认：低风险项一起，中高风险逐项——策略按 E 表）。
- **移动不删除**：老文档是资产，只移动/合并/标记，不删；目标路径已存在则不覆盖（合并前给方案）。
- 机制补建：按步骤 2 D 表判定，缺失项按 `/ainmm:initialize` 2.5（信号收集）/2.6（可选模块用户确认）/2.8（PREREQUISITES）/5.5-5.7 逻辑补建（已有则跳过，同 initialize 原则）。

## 5. 验证 + 自检（重组是否有效）

**对用户怎么说**：先说结论（重组是否有效、主要变化是什么），再给证据（评估对比、结构地图、文件清单），最后列残留项与下一步；用户可见文本不出现内部代号（ML 等级、维度编号、脚本名），需要指代时换成结果语言。

跑 `ainmm:ainmm-guide`（评估分支）对比重组前后 ML 等级/五维分数——docs 结构化、上下文收敛、机制补建应带来 D1（上下文工程）显著提升，证明重组有效。输出重组后结构地图 + 评估对比。

自检逐条过：

- [ ] 所有动作都经用户确认落盘；未批准前未写盘。
- [ ] 未删除任何文档（孤儿只标记）；移动均用 git mv 保历史。
- [ ] 未移动任何源码文件。
- [ ] docs/ 有 README 索引、分层正确；AGENTS.md 是唯一项目指令地图（CLAUDE.md 已合并退役删除/本就不存在）。
- [ ] memory 归位（根 MEMORY.md + .claude/memory/ 正文 + frontmatter 齐 + 索引对账）。
- [ ] 缺失机制已补建（rules 基础四件 + pitfalls；versioning 与版本门禁按形态判定；有源码/外部依赖的仓补 `PREREQUISITES.md`），已有机制未覆盖。
- [ ] 跑 ainmm:ainmm-guide 评估对比重组前后（D1 应提升），证明重组有效。

## 红线

- **移动不删除**：老文档不丢（孤儿只标记不删），一切移动/合并前用户确认。
- **不动源码**：只重组文档/上下文/机制（AI Native 结构），不移动任何代码文件。
- **不覆盖已有机制**：rules/pitfalls 已有则跳过（同 initialize 原则），用户明确要求重生成并确认后才覆盖。
- **不臆造**：扫不到就留建议/占位符，不编文档归属和技术栈。
- **失败不阻塞**：单项扫不到/拿不准就标记待人工确认，不报错中断。
