# 记忆与决策保鲜规范（过时即删）

> 本仓库的记忆与决策档案**不养尸**：过时/无用的直接删除，不留 deprecated 挂着误导。git 历史兜底一切演进轨迹——删了也查得到，挂着的过期知识比没有更害人。存放形态：记忆索引在仓库根 `MEMORY.md`、正文一条一文件在 `.claude/memory/`；设计裁定档案在 `docs/decisions/`（ADR，文件命名 `adr-YYYYMMDD-<slug>.md` 日期制不编号——删篇不重排/不留空洞，裁定见 [adr-20261103-date-filename-convention](../../docs/decisions/adr-20261103-date-filename-convention.md)）。存放格式全文见 `plugins/ainmm/skills/ainmm-norms/references/memory-convention.md`（注：该约定面向 ainmm 消费者项目——memory 为本地个人记忆不入 git；**本仓例外**：团队工具仓，记忆档案与 ADR 跟 repo 走，见开篇）。

## 检查判定（过时/无用即删）

**记忆条目（.claude/memory/）**，满足任一条即删：

- 裁定已沉淀为 `docs/decisions/` ADR——档案职能已被 ADR 接管，记忆里只剩重复（live 的待办/行为指引先并入未决事项记忆再删）。
- 状态过时——待办已解决、已提交已 push、指向的对象已不存在（以仓库现状为准，先核实再删）。
- 猜测性、未验证、无后续动作的内容。
- 仍活跃的 pending（待拍板方向、暂缓待复评）**保留**，不算过时。

**决策档案（docs/decisions/ ADR）**，满足任一条即删：

- 裁定被后续 ADR 取代（新裁定落盘时检查并删掉被取代的旧 ADR，双向同步）。
- 描述的机制/插件/目录已不存在，且无历史参考价值。
- 与 `.claude/rules/` 现行约束矛盾且 rules 是对的（知识过时，走删）。

**索引同步（硬约束）**：删除/重命名记忆条目必须同步改根 `MEMORY.md` 索引；删除 ADR 必须同步改 `docs/README.md` 目录索引——索引指向不存在的文件比没有索引更糟。

## 检查时机

- 会话涉及记忆写入/维护时，随手核一遍相关条目。
- 动 `docs/decisions/` 或发版提交时，顺手过一遍索引 ↔ 文件一致性。
- 引用记忆里的 `file:line` / 运行时行为断言前，先核对当前代码（记忆是 point-in-time 观察）。

## 红线

- **禁**保留「已知过时」的记忆/决策挂置（本仓库选直接删，不选标废留置；deprecated 标记只用于「已确认过时但仍有历史参考价值」的人工保留场景，默认不用）。
- **禁**删后不改对应索引（MEMORY.md / docs/README.md）。
- **禁**把裁定档案只写记忆不落 ADR——记忆是会话经验层，团队级「为什么」进 `docs/decisions/`（分流见 `docs/domain/content-carriers.md`）。
- **禁** tracked 文档（ADR / docs / README）的来源与关联指向 `.claude/todo/`、`.claude/specs/`、`.claude/plans/` 等 gitignore 过程产物——读者 clone 后看不到；改指 ADR / `docs/` 长期文档。

## Checklist（维护记忆/决策时）

- [ ] 判定走上面的「过时/无用」标准，活跃 pending 不误删。
- [ ] 删除后根 `MEMORY.md` / `docs/README.md` 索引同步。
- [ ] 新裁定落 ADR 时检查是否取代旧 ADR，取代则删旧。
- [ ] 存量索引行 ↔ 实际文件一一对应。
- [ ] tracked 文档的来源/关联只指长期载体（ADR / docs/），无 gitignore 过程产物路径。
