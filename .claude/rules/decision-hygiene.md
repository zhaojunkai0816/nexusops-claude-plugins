# 决策档案保鲜规范（过时即删）

> 本仓库的决策档案**不养尸**：过时/被取代的直接删除，不留 deprecated 挂着误导。git 历史兜底演进轨迹——挂着的过期知识比没有更害人。

> 存放形态：设计裁定档案在 `docs/decisions/`（ADR，文件命名 `adr-YYYYMMDD-<slug>.md` 日期制不编号——删篇不重排/不留空洞；族谱与准入判据见 [知识库与文档载体规范 D2/D10](../../docs/decisions/adr-20261117-knowledge-carriers.md)）。

## 检查判定（过时/无用即删）

`docs/decisions/` ADR 满足任一条即删：

- 裁定被后续 ADR 取代（新裁定落盘时检查并删掉被取代的旧 ADR，双向同步）。
- 已被合并进族谱 ADR（保留 `D<n>` 编号与原文件名）或降级为 rules/README 的纯约定，且存活指针与索引已更新。
- 描述的机制/插件/目录已不存在，且无历史参考价值。
- 与 `.claude/rules/` 现行约束矛盾且 rules 是对的（知识过时，走删）。

## ADR 分级与准入

族谱判据见 [知识库与文档载体规范 D10](../../docs/decisions/adr-20261117-knowledge-carriers.md)：

- **全文 ADR**：有备选、跨模块或跨时间约束现状、以后会被反复问「为什么」的决策。一篇一个文件，永久保留（仅按上条删）。
- **族谱 ADR**：同一主题的一簇决策合并进一篇族谱文件，每个决策保留 `D<n>`、原始日期、原文件名与完整正文；新决策往既有族谱加 D，不新开文件。
- **纯约定**：结论已进 `.claude/rules/` 或 README 的单点约定不单独建 ADR，在族谱索引或对应规则里留一行即可。
- **准入门槛**：没有备选、不约束未来、只记录一次执行过程的，不进 `decisions/`——执行记录进 todo/交付台账，研究过程进 topics。

## 墓碑句

一切 living 文档（AGENTS.md / 根 README / 插件 README 与 skill·command 正文 / plugin.json description / rules）命中即删句：

- 描述本仓**自身的演进史**而非现状——「已退役 / 已删除 / 已迁移 / 已并入 /（原 X）」式注记。
- 判据一句话：**删掉这句后，文档仍完整描述现状 → 它是墓碑，直接删**。记得旧状态的人有 git，不记得的人只被墓碑困惑——墓碑没有任何受众。
- 合法历史只有四个 append-only 的家：git 提交、`docs/decisions/` ADR、`docs/topics/` 文末状态段、自研插件 `CHANGELOG.md`（`scripts/generate-changelog.sh` 生成）；living 文档只写现状。
- 边界（功能性内容，不是墓碑）：对外部世界的弃用知识（`datetime.utcnow()` 3.12 弃用、Vue 2 `/deep/` 废弃、WCAG 4.1.1 移除）、面向消费项目的迁移操作指令（update 清理旧 MCP 条目）、领域语义（软删除数据的「已删除」）。

## 索引同步

硬约束：删除 ADR 后跑 `python3 plugins/ainmm/scripts/knowledge-docs.py index` 同步 `docs/README.md` 生成索引（禁手改标记段）——索引指向不存在的文件比没有索引更糟。

## 检查时机

- 动 `docs/decisions/` 或发版提交时，顺手过一遍索引 ↔ 文件一致性。
- 引用 ADR 里的 `file:line` / 运行时行为断言前，先核对当前代码（ADR 是 point-in-time 观察）。

## 红线

- **禁**保留「已知过时」的决策挂置（本仓库选直接删，不选标废留置；deprecated 标记只用于「已确认过时但仍有历史参考价值」的人工保留场景，默认不用）。
- **禁**living 文档写墓碑句——删/迁对象时同步删光全部引用句，不写「已退役/已迁移/（原 X）」式变更史注记（演进史只进 git / ADR / 状态段 / 插件 CHANGELOG）。
- **禁**删后不改对应索引（`docs/README.md` 生成段跑 `knowledge-docs.py index` 重生成）。
- **禁**把裁定档案只写记忆不落 ADR——团队级「为什么」进 `docs/decisions/`（分流见 `docs/domain/content-carriers.md`）。
- **禁** tracked 文档（ADR / docs / README）的来源与关联指向 `.claude/todo/`、`.claude/specs/`、`.claude/plans/` 等 gitignore 过程产物——读者 clone 后看不到；改指 ADR / `docs/` 长期文档。

## Checklist（维护决策档案时）

- [ ] 判定走过时/无用标准，被取代的旧 ADR 已删并双向同步。
- [ ] 新裁定落 ADR 时先过准入门槛：够格写全文；同族加 `D<n>`；纯约定进 rules/README 不新建文件。
- [ ] 合并/降级删除旧 ADR 前，族谱或 rules/README 已有存活指针，旧文件名进族谱索引，git 保留全文。
- [ ] 删除后 `docs/README.md` 生成段跑 `python3 plugins/ainmm/scripts/knowledge-docs.py index`。
- [ ] tracked 文档的来源/关联只指长期载体（ADR / docs/），无 gitignore 过程产物路径。
- [ ] 删/迁对象时引用句全删，改动过的文档无墓碑句。