# spec 契约规则

> spec 是长期契约，不是本次实现设计。文头与骨架由 `nexusops-knowledge docs new spec-story` / `docs new spec-baseline` 生成。

## 一、三层边界

- story：做什么（用户故事 / AC / R / 字段约束取值）。
- story 契约：长期怎么约束（范围边界 / 结果锚点 / D 决策 / 债索引 / 验收锚点）。
- 交付设计 `DESIGN.md`：这次怎么实现（链路 / 分层 / 组件 / 文件 / API / 数据 / 性能）。
- 一句话：story 定值与行为，契约定长期约束，交付设计定本次实现。

## 二、目录与命名

- 镜像 requirements：`docs/spec/epic-<kebab>/feature-<kebab>/`。
- story 契约 `story-<同名>.md`；基线 `_baseline.md`。
- 禁平铺；`docs/spec/` 根下禁放 `story-*.md` / `feature-*.md`。

## 三、何时建与内容

- story 契约每 story 必产，进技术设计时落盘。
- feature 基线仅当 ≥2 story 共享非平凡设计时建。
- 交付设计代码交付必产，落调用方工作空间。
- story 契约只装长期事实：范围边界、结果锚点、D 表、债索引、验收锚点；禁实现叙事。
- 基线装跨 story 稳定的呈现 / 状态机 / 契约 / D；不装 story 级落位与单 story 决策。
- 字段呈现卡片引用 story 的 `R<n>`，不重抄取值。

## 四、技术决策 D

- 一次「有备选、被拍板」的技术选择一条 D；常规实现细节不编号。
- story 级 `<STORY-ID>-D<n>`；域级 `<DOMAIN>-D<n>`，全域连续编号。
- 定义在 story 契约或基线；上收 / 下沉只换位置、ID 不变；换前缀同批重映射。
- 固定行 `| 编号 | 结论 | 理由与被否备选 | 关联 |`；ID 不抄进 frontmatter。
- 代码 / 测试引用 D 编号，禁章节号。

## 五、单源与协同

- 共享内容只在基线写一次；story 契约引用基线节锚点，重抄 = 双源。
- spec → 需规只走 frontmatter `sources`；正文不写「对应需规」，需规不反向挂 spec 链接。
- spec 不写 status；契约与实现不一致登记 debt。
- 机械样板放 `docs/spec/README.md`，基线只留一行指针。

## 六、红线

- story 契约禁写实现叙事；交付设计禁写长期语义与 D。
- spec 禁平铺；story 契约每 story 必产。
- 字段约束取值单源在 story；D 定义唯一。
