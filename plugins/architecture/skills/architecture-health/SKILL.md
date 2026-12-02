---
name: architecture-health
description: "架构产物健康与一致性检查。当用户要「架构文档/图是否过期、和代码/配置/运行时/ADR 是否一致、架构产物能否追溯和再生、diff 架构变化、CI 式架构检查、维护架构文档」时使用。"
user-invocable: false
---

# architecture-health —— 架构产物健康

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

场景 references 按工作流步骤条件触发加载，不必全读。

## 检查维度

| 维度 | 检查什么 | 失败信号 |
| --- | --- | --- |
| 存在性 | 引用的文件/节点/边是否还在 | 图里的模块已删除/改名 |
| 一致性 | 图与代码/配置/ADR 是否一致 | 图说 A 技术栈，代码是 B |
| 完整性 | 关键节点/关系是否缺失 | 新服务上线但图里没有 |
| 溯源性 | 每个断言能否追到证据 | 节点没有 sourceRefs |
| 确定性 | 图是否比正文更确定 | 未知项被画成确认 |
| 可维护性 | 源文件是否可 diff/再生 | 只有 PNG，没有源文件 |
| 时效性 | 产物日期 vs 最近变更，保鲜文档跑漂移 | 图半年未更新，服务已重构 |
| 唯一性 | 同一事实是否多处重复 | 图/文档/spec 三处各说一套 |

保鲜协议文档的漂移检测按 `ainmm:ainmm-knowledge` 执行。

## 工作流

1. 定检查范围：列出要检查的产物（模型/图/报告/ADR），对应哪些代码/配置范围。
2. 建对照表：产物断言对齐证据路径与当前状态（一致/过期/缺失/无法验证）。
3. 跑机械检查：文件存在性、sourceRefs 可解析、图源语法、引用链接、命名稳定性。做本步前必读 [references/consistency-validation-recipes.md](references/consistency-validation-recipes.md)（逐条校验规则与报告格式）。
   按项目实际可用工具执行：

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

   完成判据：每条检查有命中/未命中记录。机械检查通过不等于语义正确，必须继续第 4 步，不得凭命令全过交付健康结论。
4. 做语义检查：技术栈、模块边界、所有权、外部依赖、部署拓扑是否仍成立。
5. 出过期清单：按「断言 → 期望 → 实际 → 证据 → 建议动作」列。
6. 给维护建议：更新/删除/合并/拆分/再生，能自动再生的给命令，不能的给人工步骤。必读 [references/living-architecture-recipes.md](references/living-architecture-recipes.md)（更新触发器、所有权、再生与 diff、过期归档）。
7. 交付：健康报告 + 过期清单 + 可重复检查命令。

## 过期判定

- 过期：产物断言与当前代码/配置/ADR 明确冲突。
- 缺失：当前系统有关键结构但产物没有。
- 无法验证：证据不可得（权限/环境/人员），标待验证，不判过期。
- 一致：断言有当前证据支持。
- 不确定时标「待验证」，不武断判过期或一致。

## 规则

1. 机械检查通过不等于语义正确（主线红线）。
   - 命令只证明文件存在与语法正确。
   - 技术栈、边界、所有权冲突必须对照代码/配置/ADR。
   - 跳过语义检查会把过期图带上「检查通过」的背书交给读者。
2. 不保留「已知过期」的产物挂主目录。
   - 已知过期就更新、删除或归档到明确位置。
   - 挂在主目录会被当现状读，比没有这份产物更误导。
3. 不为了「健康」掩盖未知，未知项照实列。
   - 证据不可得标「待验证」，不判过期也不判一致。
   - 把未知洗成确认，后续决策会建立在假事实上。
4. 不擅自改产物，只检查并建议。
   - 更新归对应场景 skill 或调用方。
   - 边查边改会让报告的「当前状态」失去基线，也变成自己审自己。
5. 删除/重命名产物时同步修正引用链接。
   - 指向不存在文件比没有链接更糟。
   - 读者追到断链后不再信任架构目录。
6. 不重复报同一问题，按类合并。
   - 同一根因的多条重复会淹没真正的高优先级项。
   - 过期清单失去排序价值，整改顺序被噪声带偏。

## 产物

- `architecture-health-report.md`：范围、检查维度、对照表、过期清单、维护建议、可重复命令、未知项。
- `architecture-diff.md`（按需）：两次版本之间的节点/边/边界变化。
- 维护建议按「立即 / 短期 / 长期」排序。
- 产物中引用项目内文件用相对项目根路径。
