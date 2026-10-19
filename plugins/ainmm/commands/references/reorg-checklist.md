# reorg 判定清单（老项目结构重组）

> `/ainmm:reorg` 执行时参照。各类「组织问题」的识别判定 + 目标结构 + 动作模板 + 风险分级。
> 核心原则：**移动不删除、确认后落盘、不碰源码**——老文档是资产，只收敛不销毁。

## 目标结构（标准 AI Native 形态）

> docs/ 分层用 `ainmm:ainmm-knowledge` 的目录总览按需装配（multiSelect 勾组：需求流组 → requirements/spec/backlog；业务知识组 → domain/flows/services/decisions/infrastructure/references；应用设计组/库工具组按信号推荐；全不选仅 README 兜底；工作区形态知识库集中 workspace 根 docs/，模块仓按需薄建）；版本模块经用户确认选装（信号只作推荐，方法论见 `ainmm:ainmm-versioning`）；AI 署名门禁默认装。观测为插件级全局采集，项目侧无 observation/ 产物。

```
<项目根>
├── AGENTS.md          # 地图（~100-200 行）：概览/技术栈/目录/约定/禁止事项/AI 边界
├── CLAUDE.md          # 指向版（若有）：只放 Claude Code 专属补充，无则指向 AGENTS.md
├── MEMORY.md          # 经验索引（一行一条，指向 .claude/memory/<name>.md）
├── README.md          # 项目入口：给人和工具看的快速上手，不承担地图职责
├── docs/
│   ├── README.md      # 文档库索引
│   └── <按勾选组建的子目录：需求流组 requirements/spec/backlog；业务知识组 domain/flows/services/decisions/infrastructure/references；应用设计组/库工具组按勾选，目录总览见 `ainmm:ainmm-knowledge` 的 references/general-docs-layout.md>
├── .claude/
│   ├── rules/         # 机制 rules（verification-gates/collaboration-contract/known-bad-patterns/memory-convention + versioning、docs-convention 落点薄索引 按结构确认选装）
│   ├── pitfalls/      # 完整陷阱清单（按栈分文件）
│   └── memory/        # 记忆正文（一条一文件）
└── scripts/           # Gate0 门禁脚本（版本门禁按形态选装；check-ai-signature.sh 默认装）
```

## A. 文档归位判定

| 文档类型 | 特征 | 归位 | 动作 |
| --- | --- | --- | --- |
| **知识文档** | 讲架构/设计/约定/流程，跨模块可参考 | `docs/` 对应子目录（按勾选目录组归位——需求流组 requirements/spec/backlog、业务知识组 domain/flows/services/decisions 等，目录总览见 `ainmm:ainmm-knowledge` 的 references/general-docs-layout.md，不硬造需求目录） | 移动（git mv 保历史） |
| **模块文档** | 跟某个源码模块强绑定、模块内才能读懂 | 留模块内（`<模块>/README.md`） | 不动 |
| **临时/过程产物** | 一次性备忘、草稿、临时方案 | 留原处或 `.claude/todo/` | 标记，不搬 |
| **孤儿文档** | 无任何引用、语义孤立 | 原地 | 标记孤儿，建议人工看后删/归档 |
| **重复文档** | 与其他文档语义重叠 | —— | 合并（保留信息全的一份，另一份加指向） |

> 判定用语义：读文档内容判断是「知识」还是「过程产物」，不只看文件名/位置。

## B. 上下文收敛判定（README / CLAUDE.md / AGENTS.md 职责）

| 当前状态 | 问题 | 目标动作 |
| --- | --- | --- |
| 无 `AGENTS.md`，README 塞满地图知识 | README 承担了地图职责，AI 每次靠 README 但结构不标准 | **新建 AGENTS.md**（按 `ainmm:ainmm-norms` 的 references/context-template.md 骨架，从 README+扫到的技术栈提炼，~100-200 行），README 收敛为入口 |
| 无 `AGENTS.md`，也无 README 承载知识 | 上下文空白 | **新建 AGENTS.md** + docs/ 索引 |
| `AGENTS.md` 存在但内容过时/占位多 | 地图失效 | **更新** AGENTS.md 过时段落（扫当前现状填实） |
| `CLAUDE.md` 与 AGENTS.md 重复 | 双真相源漂移 | **CLAUDE.md 收敛为指向版**（只留 Claude Code 专属补充） |
| `CLAUDE.md` 缺 | 无 Claude Code 专属指令 | 可选**建最小指向版** |

## C. memory 归位判定

- 存放约定（真相源）：`ainmm:ainmm-norms` 的 references/memory-convention.md，不在此复制。
- **索引位置**：根 `MEMORY.md`（不在根而在 `.claude/memory/` 下 → 识别为位置漂移，归根）。
- **正文位置**：`.claude/memory/<name>.md`（散落在根/全局/其他目录 → 归位）。
- **frontmatter**：正文缺 name/description/metadata.type 任一 → 补。
- **索引↔正文对账**：孤儿正文（有正文无索引行）/ 悬空索引（有索引无正文）→ 对账修正。
- **过时 memory**：引用 file:line/运行时行为前先核对当前代码，过时则修正或删除，同步索引。

## D. 机制缺失判定

| 机制 | 存在性检查 | 缺失动作 |
| --- | --- | --- |
| `.claude/rules/`（基础机制文件） | verification-gates / collaboration-contract / known-bad-patterns / memory-convention | 以 `ainmm:ainmm-norms` 各对应 reference 为骨架补建（扫项目技术栈填实） |
| `.claude/rules/versioning.md`（版本模块，选装） | 存在性 | 用户确认启用版本模块才补建（信号作推荐，骨架 `ainmm:ainmm-versioning`）；未确认不装 |
| `.claude/rules/docs-convention.md`（选装） | 存在性 + 是否勾需求流组 | 勾需求流组才补建落点薄索引（模板见 `ainmm:ainmm-knowledge` 的 references/agile-docs-layout.md）；其余组不产 |
| `.claude/pitfalls/` | `<stack>-pitfalls.md` | 以 `ainmm:ainmm-norms` 的 references/pitfalls-layout.md 为结构约定 + 各栈插件 pitfalls reference 为骨架补建（检测到的栈） |
| Gate0 版本门禁（选装） | `scripts/check-version-bump.sh`（+ Maven `check-pom-version-sync.sh`）+ pre-commit 接入 | 用户确认启用版本模块才落地（脚本在 `ainmm:ainmm-versioning`） |
| Gate0 AI 署名门禁 | `scripts/check-ai-signature.sh` + commit-msg 接入 | 落地（与版本无关，默认装；脚本在 `ainmm:ainmm-norms`） |

> 观测无项目侧机制（插件级 hook 全局采集），不在补建表内。已有 → **跳过不覆盖**（同 init 原则），`--force` 才重生成。

## E. 动作风险分级（确认策略）

| 风险 | 含义 | 确认策略 |
| --- | --- | --- |
| **低（推荐）** | 新建缺失文件（AGENTS.md/docs 索引/机制补建） | 可批量确认 |
| **中（建议）** | 移动文档（git mv 可回滚）、收敛 README/CLAUDE.md、memory 归位 | 逐项确认 |
| **高（需特别确认）** | 合并重复文档（涉及删内容方）、修改已有文档内容 | 逐项确认 + 保留原文备查 |

## 自检（reorg 执行后）

- [ ] 所有动作都经用户确认落盘；`--dry-run` 模式未写盘。
- [ ] 未删除任何文档（孤儿只标记）；移动均用 git mv 保历史。
- [ ] 未移动任何源码文件。
- [ ] docs/ 有 README 索引、分层正确；AGENTS.md 是地图、CLAUDE.md 是指向（不双写）。
- [ ] memory 归位（根 MEMORY.md + .claude/memory/ 正文 + frontmatter 齐 + 索引对账）。
- [ ] 缺失机制已补建（rules 基础四件 + pitfalls；versioning 与版本门禁按形态判定），已有机制未覆盖。
- [ ] 跑 ainmm:ainmm-guide 评估对比重组前后（D1 应提升），证明重组有效。
