# 知识检索协议（消费侧：怎么查知识）

> 本文件是 `ainmm:ainmm-knowledge` skill 的 reference（消费侧检索协议）。
> 写作主干见 [knowledge-methodology.md](knowledge-methodology.md)；审计见 [knowledge-audit.md](knowledge-audit.md)。

知识库建好不等于查得准。检索前先分流，按「意图 → 树 → 一跳 → 精排」四步走；不全文乱搜、不做多跳遍历。

## 1. 意图分流（先定目录）

| 问题类型 | 先看 | 不做什么 |
| --- | --- | --- |
| 名词 / 概念是什么 | `domain/`（先读元语消歧） | 不从代码反推业务语义 |
| 为什么这样设计 / 历史裁定 | `decisions/`（ADR） | 不凭现状臆断「该重构」 |
| 规范 / 红线是什么 | 项目 `.claude/rules/`（红线层）→ `.claude/pitfalls/`（完整判例） | 不在 docs 里找编码规则（真相源是 rules） |
| 某主题的开发知识 | `topics/` / 对应业务知识目录 | 不跨主题盲搜 |
| 排错 | `troubleshooting/` → 对应 SOP | 不把排错记录当设计知识 |

## 2. 树收敛（索引即入口）

先读 `docs/README.md` 的目录索引与知识地图，把范围收敛到 1–2 个目录；目录自身有 README 时先读它，再进具体文档。

**不一次加载全库**——层级结构就是上下文预算。

## 3. 一跳引用（只扩一跳）

命中一篇文档后，只沿以下声明扩一跳：

- `metadata.source_files` / `metadata.anchor_commit`（保鲜依赖面）。
- 文档内的显式链接、`refs` / `supersedes` 关系（被取代 / 相关裁定）。
- 目录 README 的索引行。

**不递归多跳**。知识层的关系是「文档 + 声明式一跳」，不是可遍历图。

- 多跳血缘 / 影响面属于代码结构层（`code-review-graph` 的职责）。
- 知识检索不借用该形态，避免两套图混成一张、失去「可派生 / 不可派生」的分界。

## 4. 精排（逐篇读全文）

候选文档逐篇读正文，按三维排序：

1. **覆盖度（硬门槛）**：是否直接回答所问；不覆盖直接淘汰，不论其他维度多高分。
2. **权威性**：`decisions/` ADR 与 `domain/` 高于 `topics/` 与索引行；有 `confirmed` 的已确认文档高于 AI 初稿；`deprecated` 降权并标注「已失效」。
3. **新鲜度**：`anchor_commit` / `confirmed` 较新者优先；与代码 / 规则漂移的文档标注待复核（交 `/ainmm:update`）。

不许「前几篇高分就停」——靠后的候选可能因为覆盖度更高而成为最终答案。

## 5. 冲突与输出

- **知识与知识冲突**：按 [knowledge-methodology.md](knowledge-methodology.md) 回源原则分流（生产行为回代码、业务意图回已确认知识、历史原因回 ADR），不拿一类否定另一类。
- **知识与现状冲突**：标 `outdated` 并提示走 `/ainmm:update`，不静默手改。
- **输出要求**：带引用路径（文档链接）与未知标注（`assumed` / `inferred` / `unknown`）；只读索引行就下结论视为不合格。

> 边界：代码结构问题（谁调用谁、改动影响面）不进入本协议——用 `code-review-graph:code-review-graph` 查图谱；本协议只服务领域知识检索。
