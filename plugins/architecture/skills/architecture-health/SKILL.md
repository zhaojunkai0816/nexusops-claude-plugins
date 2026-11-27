---
name: architecture-health
description: 架构产物健康与一致性检查。当用户要「架构文档/图是否过期、和代码/配置/运行时/ADR 是否一致、架构产物能否追溯和再生、diff 架构变化、CI 式架构检查、维护架构文档」时使用。输出一致性检查、过期清单、diff 与维护建议。不要用于：架构风险评审（查 architecture:risk-review）、现状建模（查 architecture:system-modeling）、演进规划（查 architecture:evolution-planner）、代码级审查（查 code-review:code-review-method）。
user-invocable: false
---

# architecture-health —— 架构产物健康

回答：**这些架构产物可信吗？还能维护吗？** 本 skill 同时是场景 skill 和支撑验证 skill：既可以被用户独立调用，也可以被其他场景 skill 用来校验产物。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

场景 references 按工作流步骤条件触发加载，不必全读。

## 场景边界

用于：

- 架构文档/图与代码、配置、运行时、ADR 的一致性检查。
- 过期产物检测（节点/边/边界/技术栈是否已变）。
- 架构产物溯源：图中每个节点/边能否追到源码或文档。
- 架构 diff：两次提交/两个版本之间架构怎么变。
- CI 式架构检查：可重复的校验规则与命令。
- 维护建议：哪些产物该合并、拆分、删除、再生。

不用于：架构评审与风险（`risk-review`）、现状建模（`system-modeling`）、演进路线（`evolution-planner`）、代码审查（`code-review`）。

## 检查维度

| 维度 | 检查什么 | 失败信号 |
| --- | --- | --- |
| 存在性 | 引用的文件/节点/边是否还在 | 图里的模块已删除/改名 |
| 一致性 | 图与代码/配置/ADR 是否一致 | 图说 A 技术栈，代码是 B |
| 完整性 | 关键节点/关系是否缺失 | 新服务上线但图里没有 |
| 溯源性 | 每个断言能否追到证据 | 节点没有 sourceRefs |
| 确定性 | 图是否比正文更确定 | 未知项被画成确认 |
| 可维护性 | 源文件是否可 diff/再生 | 只有 PNG，没有源文件 |
| 时效性 | 产物日期与最近代码变更；带保鲜协议（frontmatter `source_files`/`anchor_commit`）的知识文档跑漂移检测拿确定性过期清单（协议与工具见 `knowledge:knowledge-audit` 保鲜协议节） | 图半年未更新，服务已重构 |
| 唯一性 | 同一事实是否多处重复 | 图/文档/spec 三处各说一套 |

## 工作流

1. **定检查范围**：哪些产物（模型/图/报告/ADR）？对应哪些代码/配置范围？
2. **建对照表**：产物断言 ↔ 证据路径 ↔ 当前状态（一致/过期/缺失/无法验证）。
3. **跑机械检查**：文件存在性、sourceRefs 可解析、图源语法、引用链接、命名稳定性；做本步前必读 [references/consistency-validation-recipes.md](references/consistency-validation-recipes.md)（逐条校验规则与报告格式）。
4. **做语义检查**：技术栈、模块边界、所有权、外部依赖、部署拓扑是否仍成立。
5. **出过期清单**：按「断言 → 期望 → 实际 → 证据 → 建议动作」列。
6. **给维护建议**：更新/删除/合并/拆分/再生；能自动再生的给命令，不能的给人工步骤；必读 [references/living-architecture-recipes.md](references/living-architecture-recipes.md)（更新触发器、所有权、再生与 diff、过期归档）。
7. **交付**：健康报告 + 过期清单 + 可重复检查命令。

## 机械检查建议（按项目实际可用工具）

```bash
# 图源文件存在与引用链接（示例，按实际路径调整）
find docs/architecture -name '*.dot' -o -name '*.dsl' -o -name '*.mmd'

# DOT 语法（已装 graphviz 时）
dot -Tcanon docs/architecture/system-model.dot > /dev/null

# Structurizr DSL 校验（已装 CLI 时）
structurizr-cli validate -w docs/architecture/workspace.dsl

# 最近代码变更 vs 架构产物更新时间
git log --oneline --since='90 days ago' -- src/ services/ | head
```

规则：机械检查只证明「文件存在/语法正确」，不证明「语义正确」；语义一致性必须对照代码/配置/ADR。

## 过期判定

- **过期**：产物断言与当前代码/配置/ADR 明确冲突。
- **缺失**：当前系统有关键结构但产物没有。
- **无法验证**：证据不可得（权限/环境/人员），标待验证，不判过期。
- **一致**：断言有当前证据支持。
- 不确定时标「待验证」，不武断判过期或一致。

## 规则

- **不为了「健康」而掩盖未知**：未知项照实列。
- **不重复报同一问题**：按类合并。
- **不把机械检查当语义检查**：语法通过 ≠ 架构正确。
- **不擅自改产物**：本 skill 检查并建议；更新归对应场景 skill 或调用方。
- **引用项目内文件用相对项目根路径**。

## 产物

- `architecture-health-report.md`：范围、检查维度、对照表、过期清单、维护建议、可重复命令、未知项。
- `architecture-diff.md`（按需）：两次版本之间的节点/边/边界变化。
- 维护建议按「立即 / 短期 / 长期」排序。
- 引用项目内文件用相对项目根路径。

## 自查

- [ ] 检查范围与对照证据明确。
- [ ] 机械检查与语义检查分开。
- [ ] 过期/缺失/无法验证/一致四态区分。
- [ ] 每条过期项有证据与建议动作。
- [ ] 没有擅自修改产物。
- [ ] 给出了可重复执行的检查命令。
