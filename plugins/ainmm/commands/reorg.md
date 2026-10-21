---
description: AINMM 老项目结构重组——一次性把散乱的老项目收敛到标准 AI Native 形态。扫全貌识别组织问题（散乱文档/碎片化上下文/memory 散落/机制缺失/孤儿文件）→ 出重组方案（目标结构 + 每项动作表）→ 用户确认后落盘：docs/ 分层（知识库既有优先 + 证据驱动推导，同 /ainmm:initialize 2.5 证据收集 + 2.6 确认；多模块形态——multi 工作区/monorepo——知识库集中根 docs/）+ AGENTS.md 地图（旧形态 CLAUDE.md 收敛退役）+ .claude/memory/ 归位 + 补建机制（rules/pitfalls，复用 initialize 逻辑，版本模块经用户确认选装同 initialize 2.6）。当用户要「重组项目结构/整理老项目/老项目上车/文档太乱/上下文碎片化/重新组织 docs/重新规划项目结构」时使用。
argument-hint: "[--dry-run] [--only docs|context|memory|mechanism]  # 默认先出方案需确认；--dry-run 只报告不落盘"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit
---

# /ainmm:reorg —— AINMM 老项目结构重组

老项目（没 initialize 过、有一堆散乱现有内容）的一次性结构化重组。扫全貌识别组织问题，出重组方案，用户确认后把散乱结构收敛到标准 AI Native 形态。**只重组文档/上下文/机制，不碰源码。**

## 何时用这个 vs /ainmm:initialize vs /ainmm:update

| 命令 | 场景 | 动作 |
| --- | --- | --- |
| `/ainmm:initialize` | 空/新项目 | 冷启动全量建骨架 |
| `/ainmm:reorg` | **老项目**（有散乱内容、没标准结构） | 一次性结构重组：识别组织问题 → 方案确认 → 收敛到标准形态 |
| `/ainmm:update` | 已 initialize 项目 | 演进后增量同步漂移 |

> 判据：**结构标准、内容漂移** → update；**结构散乱、从没 initialize 过** → reorg；**啥都没有** → initialize。

## 执行流程

### 1. 结构体检（扫全貌，收集证据，不臆造）

用 Glob/Grep/Read/Bash 扫：
- **目录树**：项目根关键目录 + 一句话用途；`docs/` 现状（有无、分层、有无 README 索引）。
- **文档分布**：根目录/模块目录散落的 `.md` 文件（哪些是知识文档该进 docs/、哪些是临时/过程产物该留原处）。
- **上下文**：根有无 `AGENTS.md`、`CLAUDE.md`、`README.md`；三者各自承载什么（职责是否混淆——README 是否塞满了 AGENTS.md 该有的地图知识、CLAUDE.md 是否与 AGENTS.md 重复）。
- **memory**：根 `MEMORY.md`、`.claude/memory/`、散落在别处的记忆文件。
- **机制**：`.claude/rules/`（机制文件存在性：verification-gates/collaboration-contract/known-bad-patterns/memory-convention + versioning 按形态）、`.claude/pitfalls/`（观测为插件级全局采集，项目侧无产物，不查）。
- **git 状态**：是否干净（重组动作能否被 git 跟踪、好回滚）。

### 2. 识别重组点（问题清单，分类）

按 [references/reorg-checklist.md](references/reorg-checklist.md) 逐类判定：

- **文档散乱**：散落的知识性 `.md` → 就近归位或建议归入 `docs/` 对应子目录——按 2.6 确认的知识目录归位（先例词表见 `ainmm:ainmm-knowledge`；项目既有结构优先遵循），**不硬造需求目录**（信号收集同 `/ainmm:initialize` 2.5）。
- **上下文碎片**：无 `AGENTS.md` / README 塞满地图知识 / CLAUDE.md 与 AGENTS.md 职责不清 → 收敛（生成 AGENTS.md 地图、CLAUDE.md 合并退役——独有内容并入后删除、不保留任何形态，判定表见 reorg-checklist B 节）。
- **memory 散落**：记忆在根/全局/散落 → 归 `.claude/memory/` + 根 `MEMORY.md` 索引（存放约定见 `ainmm:ainmm-norms` 的 references/memory-convention.md）。
- **机制缺失**：`.claude/rules/`（verification-gates/collaboration-contract/known-bad-patterns/memory-convention）、`.claude/pitfalls/` 缺 → 补建（**同 `/ainmm:initialize` 2.5/5.5/5.6 逻辑**，跨引用不复制：2.5 收集信号、2.6 用户确认可选模块、5.5 机制 rules 填实、5.6 Gate0 门禁按装配方案——版本模块经用户确认选装、AI 署名门禁默认装；观测为插件级全局采集，无需项目产物）。
- **孤儿/重复/过时文档**：无引用的孤立文档、语义重叠的重复文档 → 标记或合并（**移动不删除**）。

### 3. 出重组方案（目标结构 + 动作表）

输出目标结构图 + 动作表，每项：**当前路径 → 目标路径 / 动作类型（移动|合并|新建|标记）/ 风险等级（低=推荐、中=建议、高=需特别确认）**。`--dry-run` 到此为止，只给方案不落盘。

```
结构体检：
- docs/ 不存在，根目录散落 5 个知识文档（xxx.md / yyy.md / ...）
- 无 AGENTS.md，README.md 承担了 60% 地图职责
- memory 无索引，记忆散落

重组方案（--dry-run 止步于此）：
| 动作 | 当前 | 目标 | 风险 |
| 新建 | —— | AGENTS.md（从 README+扫到的技术栈提炼，~100-200 行地图） | 低 |
| 移动 | xxx.md / yyy.md | docs/requirements/ 或 docs/architecture/ | 低 |
| 收敛 | README.md | 只留项目入口，地图知识移 AGENTS.md | 中 |
| 归位 | 散落记忆 | .claude/memory/ + MEMORY.md 索引 | 中 |
| 补建 | —— | .claude/rules/ + pitfalls/（同 initialize 2.5/5.5-5.6，版本模块经用户确认选装；观测为插件级全局采集，无需项目产物） | 低 |
| 标记 | 孤儿文档 | 不动，标孤儿 | 中 |
```

### 4. 用户确认 → 执行（默认落盘）

- 逐项确认后执行（可批量确认：低风险项一起，中高风险逐项）。
- **移动不删除**：老文档是资产，只移动/合并/标记，不删；目标路径已存在则不覆盖（合并前给方案）。
- 机制补建：按步骤 2 判定，缺失项按 `/ainmm:initialize` 2.5（信号收集）/2.6（可选模块用户确认）/5.5-5.7 逻辑补建（已有则跳过，同 initialize 原则）。

### 5. 验证（重组是否有效）

重组后跑 `ainmm:ainmm-guide`（评估分支）对比重组前后 ML 等级/五维分数——docs 结构化、上下文收敛、机制补建应带来 D1（上下文工程）显著提升，证明重组有效。输出重组后结构地图 + 评估对比。

## 红线

- **移动不删除**：老文档不丢（孤儿只标记不删），一切移动/合并前用户确认。
- **不动源码**：只重组文档/上下文/机制（AI Native 结构），不移动任何代码文件。
- **不覆盖已有机制**：rules/pitfalls 已有则跳过（同 initialize 原则），`--force` 才重生成。
- **不臆造**：扫不到就留建议/占位符，不编文档归属和技术栈。
- **失败不阻塞**：单项扫不到/拿不准就标记待人工确认，不报错中断。

## 何时读 reference

本命令给流程骨架。各类「组织问题」的识别判定 + 目标结构 + 动作模板 + 风险分级在 [references/reorg-checklist.md](references/reorg-checklist.md)，执行时必读。memory 归位约定在 `ainmm:ainmm-norms` 的 references/memory-convention.md；机制补建逻辑在 `/ainmm:initialize` 的 2.5/5.5-5.7（跨引用，不在此复制）；验证用 `ainmm:ainmm-guide` 评估分支。
