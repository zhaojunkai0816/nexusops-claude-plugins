---
description: 需求设计命令。产品负责人（PO）负责：调度产品经理（product-manager）分头脑暴写需求方案 + requirements-auditor 独立规范审查门，PO 汇总定稿，产出定稿需规 story（用户故事 + Given-When-Then AC + 业务规则 + 非目标），落项目文档库 docs/requirements/（读 .claude/rules/docs-convention.md 决定落点，ainmm init 产，仅敏捷需求流形态项目有）。当要从需求想法/议题产出规范需规、需求拆解定稿时使用；需规已定稿要进入技术方案/编码用 /agile-dev:dev。
argument-hint: "<需求简述或标识> [--pms 1|2|3]"
allowed-tools: Agent, Read, Write, Grep, Glob, Bash
---

# /agile-dev:design —— 需求设计（PO 负责）

把模糊需求想法/议题，经「PM 脑暴 → PO 汇总定稿 → requirements-auditor 独立审查门」三段，产出定稿需规 story，落项目文档库。本命令是"包工头"：主会话调度 agile-dev 角色 agent，PO 负责产品决策，审查门独立会话执行（对抗确认偏差）。

## 参数

解析 `$ARGUMENTS`：
- **需求**：第一个非 `--` 参数。需求简述或标识（如 epic/feature 名、一句话需求）。无则问用户。
- **--pms**：调度几个 product-manager 分头脑暴。默认 1-2 个（按复杂度判断）；需求要多方案对比取舍时用 2+（如 `--pms 2`）。

## 执行流程

### 1. 读文档库落点约定

读 `.claude/rules/docs-convention.md`（存在则读/随 rules 自动加载，缺失跳过不凭记忆；旧版路径 `docs/ainmm-docs-contents.md` 检测到也读并提示用 `/ainmm:update` 迁移）拿文档库结构（requirements/spec/architecture/backlog 各放什么 + 路径形态）——这是 `ainmm:init` 产的落点薄索引，决定需规落 `docs/requirements/<epic>/<feature>/story-<id>.md` 还是别的形态。项目无 ainmm init（无此文件、无 docs/）→ 询问用户需求归属，或 fallback 落 `.claude/specs/<id>/spec.md` 并说明。

### 2. 调度 PO 汇总定稿（Agent 调 agile-dev:product-owner）

用 Agent 工具调 `agile-dev:product-owner`（同步），把需求 + 文档库落点约定传给它。PO 按需用其 Agent 工具调度 `agile-dev:product-manager`（--pms 个数）分头脑暴出需求方案，汇总去重/择优定稿。要求它返回：
- 定稿需规 content（用户故事 + Given-When-Then AC + 业务规则 + 非目标，从产品/用户视角，禁掺代码实现）
- 建议落点（归哪个 epic/feature；归属不清标注待确认，不臆造）

### 3. requirements-auditor 独立审查门（主会话调，不由 PO 控制）

用 Agent 工具调 `agile-dev:requirements-auditor`（独立会话，不共享 PO/PM 上下文），审定稿需规：
- **四维规范**：技术描述污染 / AC 是否用户行为 / 用户故事主语 / 命名
- **边界**：非目标是否划清、业务规则是否产品级（不掺实现手段）
- 结论：PASS / CONDITIONAL_PASS（仅命名建议，可过）/ FAIL

**FAIL** → 把违规清单喂回 PO（再调一次 product-owner，让它修）→ 重审。最多 2 轮，仍 FAIL 则停下问用户（人工判断是规范过严还是需规真有问题）。

### 4. 落盘

主会话统一写文件（PO/auditor 只返回内容、不碰文件——后台 agent 的 Write 权限提示无法交互确认会被拒）：
- 定稿需规 → 项目文档库 `docs/requirements/.../story-<id>.md`（按步骤 1 的落点约定；无文档库则 fallback `.claude/specs/<id>/spec.md`）

> 呈现详设（spec design）不在本命令产——它归 dev 命令的 architect（技术侧）。本命令只到产品侧需规定稿。

### 5. 输出

落盘路径 + 需规摘要 + verdict（auditor 结论）+ 下一步提示（`/agile-dev:dev <specId>` 进入技术方案/编码）。

## 执行规则

1. **审查门独立**：requirements-auditor 由主会话调，不被 PO 控制，保证局外人判定。
2. **主会话落盘**：agent 只返回内容，主会话 Write。
3. **不臆造**：落点约定缺失 / 需求归属不清 → 问用户，不猜。臆造的需求归属/落点会让整份需规落进错误的文档体系，下游 plan→编码→测试全跟着错位，越往下游返工成本越高。
4. **门控**：auditor FAIL 不落盘定稿，返工后重审。

## 相关

- 角色：`agile-dev:product-owner`（汇总定稿/拍板）、`agile-dev:product-manager`（脑暴写方案）、`agile-dev:requirements-auditor`（规范审查门）
- 方法论：`product-design:product-design-method`（需求优先级 / spec 产出 / 文档体系分流）——PO/PM/auditor 自行加载
- 下一步：`/agile-dev:dev <specId>`（技术方案 + 编码 + 自检 + 部署 + 测试覆盖）
- 文档库落点：`.claude/rules/docs-convention.md`（ainmm:init 产，仅敏捷需求流形态项目有）
