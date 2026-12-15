---
name: spec-design
description: "当要划契约与交付设计的边界、记有备选的技术决策（ADR）、或判断技术约束该落哪时使用。"
user-invocable: false
---

# 技术设计边界与 ADR

契约只装需求与验收（见 `product-design:requirements-design` 与 `references/requirements-lifecycle.md`）。技术约束和实现选择不进 `contract.json`：落代码 / OpenAPI / DDL / `docs/decisions/` ADR / 交付 `DESIGN.md`。

## 放哪

| 内容 | 落点 |
| --- | --- |
| 可验收行为与精确取值 | `contract.json` 的 AC（唯一验收边界，取值并入 Given / Then） |
| 技术约束（接口 / 数据模型 / 枚举） | 代码、`openapi.json`、DDL（唯一真相源） |
| 有备选、被拍板的长期决策 | `docs/decisions/adr-YYYYMMDD-<slug>.md` |
| 本次实现链路 / 分层 / 组件 / 文件落位 | 交付 `DESIGN.md` |

## 禁

- 不把范围边界、结果锚点、D 决策表、验收锚点、文案表、共享基线写进 `contract.json`（与 AC 重复 / 会过期 / 已由代码承载）。
- 不建 `docs/spec/` 镜像，不生成 `spec.md`。
- 不把实现叙事写进契约。
- 不重复抄 AC 已表达的规则。

## ADR 准入

只有「有备选、被拍板、跨 story 或跨 feature 长期约束」才写 ADR；常规实现细节进代码注释或交付设计。ADR 用日期制 ID `adr-YYYYMMDD-<slug>`，不用短号；与需求层 AC 编号空间分开。
