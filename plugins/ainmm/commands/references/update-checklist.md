# update 判定清单

> `/ainmm:update` 执行时参照。各类漂移判定 + 修正动作。借鉴 AINMM 框架，来源 https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g

## 三类文件区分（不互搬，避免反模式一）

| 类别 | 位置 | 性质 | update 怎么维护 |
| --- | --- | --- | --- |
| **消费者项目上下文** | 项目根 `AGENTS.md`/`MEMORY.md`/`docs`、项目 `.claude/memory/` | 项目自己真实在用 | 漂移检测 + 修正 |
| **消费者项目机制 rules** | 项目 `.claude/rules/`（verification-gates/collaboration-contract/known-bad-patterns 红线精选/memory-convention）+ `.claude/pitfalls/`（各栈完整陷阱清单） | 项目自己真实在用 | 增量同步：加新/移除过时/合并重复，**修改前用户确认**（rules + pitfalls 都是项目真相源） |
| **ainmm 插件自带 reference** | `plugins/ainmm/skills/ainmm-guide/references/` + `commands/references/` + SKILL.md/README | 跨项目方法论骨架+常见技术栈范例 | 一致性自动修 + 语义只标记 |

**红线**：插件 reference 不复制全文当项目 rules；项目 rules 不被 update 自动改语义。

---

## A. 消费者项目上下文类

### memory

**位置约定**（统一标准，漂移即错位）：
- 索引：仓库根 `MEMORY.md`（跟 repo 走、git 跟踪、团队共享）。
- 正文：`.claude/memory/<name>.md`（一条一文件，frontmatter: name/description/metadata.type）。
- **不写全局** `~/.claude/projects/.../memory/`（那是 harness 默认，本项目覆盖它）。
- 详细约定见本插件 `ainmm:ainmm-guide` skill 的 [memory-convention.md](../../skills/ainmm-guide/references/memory-convention.md)，**不在此复制**。

**漂移检测**：
- **位置漂移**：`MEMORY.md` 在 `.claude/memory/` 下而非仓库根 → 识别为漂移，建议迁移（根 `MEMORY.md` 索引 + `.claude/memory/` 正文）。
- **frontmatter 缺失**：正文缺 name/description/metadata.type 任一 → 标记补齐。
- **索引↔正文对账**：
  - 孤儿正文：`.claude/memory/` 有文件但根 `MEMORY.md` 索引无对应行 → 标记补索引或删正文。
  - 悬空索引：根 `MEMORY.md` 指向不存在的 `.claude/memory/<name>.md` → 标记删索引行或补正文。
- **过时 memory**：memory 是 point-in-time 观察，引用 `file:line` / 运行时行为前先核对当前代码；过时则修正或删除（不保留"已知错误"的历史 memory），同步根 `MEMORY.md` 索引。

**修正动作**：补 frontmatter、修正/合并/删孤儿、位置漂移迁移、索引对账。

### rules

**增量同步原则**：rules 是项目自定真相源，update **可以加减但修改前必须与用户确认**（不自动改、不臆造）。

- 扫 `.claude/rules/*.md`（无该目录则跳过该类）。
- **过时检测**：判每条是否仍指向项目现状存在的东西——靠 **Grep 当前代码**核对（如 rule 提到某类名，Grep 项目确认该类还在；rule 提到某命令，确认构建配置还在用），**不读 rules 内容当通用知识**。疑似过时项标出让用户确认移除。
- **新增检测**：探索代码库发现新踩坑/新约定未被 rules/pitfalls 覆盖（如新增了技术栈、新出现的陷阱模式），整理成候选条目，**与用户确认后新增**（陷阱尤其需要：随代码演进出新陷阱；新陷阱进对应栈的 `.claude/pitfalls/<stack>-pitfalls.md`，若是致命红线才同时提进 `.claude/rules/known-bad-patterns.md`）。
- **重复检测**：发现 rules 内有条目重复/语义重叠，标出让用户确认合并。
- **所有加减改动修改前与用户确认**——update 提议，用户认可才落盘；不自动改、不臆造。

### docs

- 扫 `docs/` 下**项目自身文档**（排除 .gitignore 排除的第三方参考目录——如 `docs/superpowers/`/`docs/claude/` 等参考素材）。
- 有无孤儿（无引用的孤立文档）、有无 `docs/README.md` 索引。
- 补 `docs/README.md` 索引骨架（引用 [context-template.md](context-template.md) 的 docs/README.md 段，**不复制**）。
- **文档库结构索引对账**：`docs/ainmm-docs-contents.md`（init 产，feature-e2e-dev 引擎读它落盘需规/详设）与 `docs/` 实际结构对账——新增了 epic/feature 目录但索引没更新、或索引列的目录在 `docs/` 不存在 → 漂移，用扫到的实际结构更新索引（机械同步，可自动修）。索引不存在但 `docs/` 已有结构 → 按 [docs-contents-template.md](docs-contents-template.md) 补生成。
- 标记孤儿，不删第三方参考目录。

### agents

- 根 `AGENTS.md` 是否存在。
- 技术栈/版本（pom.xml/package.json 等）是否与 AGENTS.md 写的一致 → 不一致即漂移。
- 目录结构是否与当前代码现状一致（Grep/Read 核对）。
- 「禁止事项」段是否仍对得上 `.claude/rules/known-bad-patterns.md`（红线精选）与 `.claude/pitfalls/`（完整清单）（若有）。
- **修正**：用扫到的当前现状修正 AGENTS.md 过时段落，保持"地图而非手册"体量（~100-200 行）。

### claude

- 根 `CLAUDE.md` 是否存在。
- **分工原则**：`AGENTS.md` 主体（通用上下文）+ `CLAUDE.md` 指向它（单一真相源，不双写）。
- 若 `CLAUDE.md` 存在且内容重复 `AGENTS.md` → 精简为指向版。
- 若 `CLAUDE.md` 不存在且 `AGENTS.md` 已建 → 可选建最小指向版。

**CLAUDE.md 指向版模板**：

```markdown
# CLAUDE.md

本仓库通用上下文见 [AGENTS.md](AGENTS.md)（项目地图、技术栈、目录、约定、禁止事项）。
本文件只放 Claude Code 专属补充指令（若有），无则仅保留上面这一行。
```

---

## B. 插件自带 reference 类（plugin-refs）

**只体检 ainmm 自己的文档**，不碰消费者项目文件。

### 体检项

- **SKILL.md 对账**：`skills/ainmm-guide/SKILL.md` 的 `description`/「何时读 reference」段与实际 reference 文件对账——引用的 reference 存不存在、描述准不准。
- **交叉链接失效**：reference 间 `[x](y.md)` 指向不存在的文件 → 标记/修。
- **README 表格过期**：`plugins/ainmm/README.md` 的 skill/command 表与实际一致（init 改 command 后、新增 update 后要同步）。
- **AINMM 出处标注一致性**：各文档引用的来源 URL（https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g）是否统一。
- **体量**：reference >500 行 → 提示拆分（反模式六：SKILL.md <500 行，细节移 reference；reference 同样不宜过长）。

### 修正原则

- **自动修机械项**：失效交叉链接、README 表格过期、SKILL.md「何时读 reference」与实际不符、出处标注不统一。
- **语义内容漂移只列清单不改**：规范语义（某条款该怎么写、某陷阱该不该加）是人工定的，update 只列漂移清单供人工决策。

---

## 自检（update 执行后）

- [ ] memory：位置统一（根 `MEMORY.md` + `.claude/memory/` 正文）、frontmatter 齐、索引对账。
- [ ] rules：过时项移除/新陷阱新增/重复合并，每项都已用户确认落盘。
- [ ] docs：有 `README.md` 索引、无孤儿（或已标记）、`ainmm-docs-contents.md` 与实际结构对账（或已补/修）。
- [ ] agents：AGENTS.md 过时段已修正、与当前代码一致。
- [ ] claude：CLAUDE.md 指向 AGENTS.md（不重复）。
- [ ] plugin-refs：交叉链接有效、README 表格同步、出处统一、无 >500 行 reference。
