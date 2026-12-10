---
name: requirements-design
description: "产品设计方法论：需求优先级、产品视角 story、spec 契约边界、独立质检。当用户要「需求拆解、产品设计、写 story/spec、用户故事、验收标准 AC、story 拆分、需求文档放哪」或提到 epic-feature-story 时使用。"
user-invocable: false
---

# requirements-design —— 产品设计方法论

本 skill 只给方法论与决策判据。文头、目录、状态台账由 `nexusops-knowledge` CLI 生成与校验，不手写模板。

## 一、先判定：需求进哪条链

按需求成熟度路由，输出带理由（做 / 不做 / 先做 / 后做）：

- 还在脑暴、方案飘忽：`pm-brainstorm` 产创意清单入 `backlog/`，不提前结构化。
- 有需求池要排序或规划 Sprint：`pm-prioritize`，结果入 `backlog/`。
- 可写成产品规格：进 `requirements/`，走 `pm-prd` + `pm-story-split`。
- story 进入技术设计：补 `spec/` 契约（边界见第三节）。
- 跨多个 epic / feature 的系统架构：`architecture/`。

单个 PM 动作直接调对应 pm-* skill；本 skill 管路由、边界与独立质检。

## 二、产出工作流

- `/product-design:pm-brainstorm`：产创意清单，入 `backlog/`。
- `/product-design:pm-prd`：写 epic `_index.md`；先跑 `docs new epic` 生成骨架。
- `/product-design:pm-story-split`：拆 `story-*.md`；先跑 `docs new story`，同批自动登记 `status.yaml` 为 `planned`。
- `/product-design:pm-prioritize`：排 backlog 优先级、规划 Sprint。

文头、目录与状态由 CLI 创建；pm 技能只填产品内容。

## 三、story / 契约 / 交付设计边界

- story 讲「做什么」：用户故事、AC、业务规则、字段约束取值。
- story 契约讲长期约束：范围边界、结果锚点、D 决策、债索引、验收锚点。
- 交付设计 `DESIGN.md` 讲本次实现：链路、分层、组件、文件落位、API、数据、性能。
- story 契约每 story 必产，进 `docs/spec/`；基线仅当 ≥2 story 共享非平凡设计时建。
- D 定义在契约或基线，不进交付设计。
- 详细判据见 [spec-contract.md](references/spec-contract.md)。

## 四、状态与目录

- 状态只在 feature `status.yaml`；四态 `planned / in_progress / blocked / implemented`。
- `in_progress` 必填 `remaining`（未完成项数组）；`implemented` 必填 `evidence`（证据数组）。
- 不新增「部分实现」状态；部分完成用 `in_progress` + `remaining` 表达。
- 写入口：`nexusops-knowledge docs status set <story-id> <status> --evidence <...> --remaining <...>`。
- 目录、文头、生命周期与迁移见 [requirements-lifecycle.md](references/requirements-lifecycle.md)。

## 五、质检

独立会话质检，不共享上下文：

- 业务规则：遗漏分支？矛盾规则？未覆盖边界？含输入的 story 有字段约束表吗？
- 产品视角：AC 是用户行为还是接口契约？story 是否掺了实现细节？
- 单源：字段约束取值只在 story；spec 只引用 `R<n>`；共享设计只在基线。
- 输出违规清单（位置 + 证据 + 改法）+ 漏洞 + 判定（PASS / CONDITIONAL_PASS / FAIL）。

## 参考文件（按决策点加载）

- 写 story / AC / 字段约束 / 文档风格 → [writing-rules.md](references/writing-rules.md)。
- 写 spec / D 决策 / 基线 / 交付设计边界 → [spec-contract.md](references/spec-contract.md)。
- 目录 / 生命周期 / 状态台账 / 文头 → [requirements-lifecycle.md](references/requirements-lifecycle.md)。
- AC / R / BR / INV / D / ADR 编号 → [identifiers.md](references/identifiers.md)。
- 存量迁移 → [migration.md](references/migration.md)。
- 产品视角正反判例 → [cases-e2e.md](references/cases-e2e.md)。
