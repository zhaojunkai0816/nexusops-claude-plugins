# 需规与详设落项目文档库 —— feature-e2e-dev × ainmm 协同改造

## 问题根因

feature-e2e-dev 的 workflow 按插件自定约定把 spec 落到 `.claude/specs/<specId>/spec.md`，不结合业务项目自己的文档库。实测 nexusops-test-ledger：product-owner 产出的 spec.md（8084 字，纯产品视角：用户故事+GIVEN-WHEN-THEN AC+业务规则+非目标）内容完全合规，却落在 `.claude/specs/` 这个工作空间角落，没进项目需求库 `docs/requirements/epic-xxx/feature-xxx/story-xxx.md`。用户只能手工把内容搬到 `docs/requirements/.../story-dashboard-widgets.md`（8062 字，内容几乎一致）。

真实业务项目（nexusops-test-ledger / nexusops-devops-docs）文档库是规范三层：
- `requirements/epic-*/feature-*/story-*.md` —— 需规（产品视角，做什么）
- `spec/feature-*.md`、`spec/story-*.md` —— 呈现详设（平铺，怎么呈现，文头反向链接 story）
- `architecture/` —— 架构（系统怎么构建）

这套规范本就在 `product-design:product-design-method` 的 references/requirements-lifecycle.md 里，product-owner 已加载——**规范不缺，缺的是 workflow 按项目实际结构落盘**。

## 目标

1. **ainmm init** 产一个"文档库结构索引"文件（`ainmm-docs-contents.md`），描述本项目文档库长啥样、各类产物往哪落、命名规约——作为插件协作的交接点。
2. **feature-e2e-dev workflow** 读这个结构文件，让 product-owner 推断需规落点（返回 `storyPath`）、architect 额外产呈现详设（返回 `specDesignPath` + `specDesignContent`），主会话按路径落项目文档库；工程产物（plan/tasks/review/test）仍落 `.claude/specs/<specId>/`。
3. 不破坏既有架构（feature-e2e-dev 保持独立引擎），不违反红线（agent Grep 现状、不读项目 rules、规则真相源仍在 product-design）。

## 改动清单（两插件协同）

### A. ainmm 插件 —— 产文档库结构索引

#### A1. 新增 reference：`commands/references/docs-contents-template.md`

文档库结构索引的**模板 + 生成判定**（类比现有 context-template.md 的角色）。内容：

- **`ainmm-docs-contents.md` 骨架**：描述本项目文档库结构，分段：
  - `requirements/` —— 需规落点（epic-feature-story 三层，产品视角）
  - `spec/` —— 呈现详设落点（平铺，feature-*.md / story-*.md，文头反向链接 story）
  - `architecture/` —— 架构落点
  - `backlog/` —— 未确认需求池
  - 每段写清：放什么、命名规约、视角、与同级文档怎么互链
  - 明确标注：**详细规约查 `product-design:product-design-method` 的 requirements-lifecycle reference**（不复制规约全文，只描述本项目实际结构 + 指向规约）
- **生成判定**：init 扫项目 `docs/` 现状——
  - 已有 `docs/requirements/`、`docs/spec/` 等 → 按实际结构填实（列实际 epic/feature、命名前缀）
  - 没有 `docs/` → 按规范骨架建空目录 + 本文件写"标准结构约定"（让后续 feature-e2e-dev 照着落）
  - 不臆造、扫不到的留 `<按项目实际填>`

#### A2. 改 `commands/init.md`：新增"生成文档库结构索引"步骤

在现有第 4 步"生成 docs/ 骨架"后/合并，加：
- 读 `references/docs-contents-template.md` 拿模板
- 扫 `docs/` 现状（有无 requirements/spec/architecture/backlog，各目录实际结构）
- 产 `docs/ainmm-docs-contents.md`（项目文档库结构索引）
- 已有则 `--force` 才覆盖，否则跳过（同 init 一贯原则）
- 输出清单加一行：`✓ docs/ainmm-docs-contents.md（文档库结构索引/已存在跳过）`

#### A3. 改 `commands/references/update-checklist.md`：docs 段加结构索引对账

在 `### docs` 段补一条漂移检测：
- `docs/ainmm-docs-contents.md` 是否存在、是否与 `docs/` 实际结构一致（新增了 epic/feature 目录但索引没更新 → 漂移）
- 修正动作：用扫到的实际目录结构更新索引（机械同步，非语义改动，可自动修）

#### A4. 改 `commands/update.md`：第 2 步 docs 扫描提及结构索引

第 2 步 `docs` 项补一句：扫 `docs/ainmm-docs-contents.md` 与实际 `docs/` 目录结构对账。

### B. feature-e2e-dev 插件 —— 读结构索引落盘

#### B1. 改 `workflows/feature-e2e-dev.mjs`（核心）

**阶段 1 product-owner**：
- prompt 增加：读项目 `docs/ainmm-docs-contents.md`（存在则读，拿文档库结构与落点约定；缺失则 Grep `docs/requirements/` 现状推断；都没有则 fallback `.claude/specs/`）+ 读 `product-design:product-design-method` 的 requirements-lifecycle（已加载，确认 epic-feature-story 落点规约）
- 按 specId + 项目既有 epic/feature 结构，推断需规应落路径（如 `docs/requirements/epic-xxx/feature-xxx/story-<specId>.md`），若需新建 epic/feature 则在 pending_questions 提示用户
- schema 加 `story_path`（建议落盘路径）+ `story_path_reason`（推断依据：归到哪个 epic/feature、为什么）
- `landing` 加 `storyPath`（替代原 `specPath` 的需规角色；`specPath` 字段保留为 fallback 用）

**阶段 2 architect**：
- prompt 增加：产 plan.md（工程方案，落 `.claude/specs/`）之外，**若 spec 涉及呈现/交互/字段细节**，额外产一份呈现详设（落 `docs/spec/story-<specId>.md` 或 `feature-<name>.md`，平铺，文头反向链接 story），按 requirements-lifecycle §五规约
- schema 加 `spec_design_path`（呈现详设落点）+ `spec_design_content`（呈现详设内容；无呈现细节则空）
- `landing` 加 `specDesignPath` / `specDesignContent`
- architect agent 定义同步加"呈现详设"职责（见 B3）

**阶段 6 汇总 / return**：landing 带 `storyPath` / `specDesignPath`，主会话据此落盘。

#### B2. 改 `commands/start.md`：落盘说明分需规/详设/工程产物三路

"落盘产出"段重写：
- **需规**（product-owner 产）→ 落 `storyPath`（项目 `docs/requirements/epic-xxx/feature-xxx/story-xxx.md`）；项目无文档库则 fallback `.claude/specs/<specId>/spec.md`
- **呈现详设**（architect 产，若有呈现细节）→ 落 `specDesignPath`（项目 `docs/spec/story-xxx.md` 或 `feature-xxx.md`）
- **工程产物**（plan/tasks/review/test，architect/code-developer/code-reviewer/tester 产）→ 落 `.claude/specs/<specId>/`（工作空间，工程过程产物，不入文档库）
- 加一句：文档库结构来源 `docs/ainmm-docs-contents.md`（ainmm init 产），插件协作。

#### B3. 改 `agents/architect.md`：加呈现详设职责

职责"第二件：技术方案"后加"第三件：呈现详设（按需）"：
- spec 涉及 UI/界面/交互/字段/状态机/文案时，产呈现详设（呈现视角，落项目 `docs/spec/`，平铺，文头反向链接 story）
- 红线：呈现详设不含权限码/类名/CSS 实现（只到字段规格/交互结构/状态机/文案层）
- schema 输出加 `spec_design_path` + `spec_design_content`

#### B4. 改 `agents/product-owner.md`：加文档库落点推断

工作流程加：
- 读 `docs/ainmm-docs-contents.md`（存在则读）+ requirements-lifecycle 确认落点规约
- 推断需规落点（归哪个 epic/feature），返回 `story_path`
- 不确定归属时在 pending_questions 提示，不臆造路径

#### B5. 改 `hooks/scripts/e2e-scan.sh`：四硬指标调整

spec.md 迁出 `.claude/specs/` 后，"四硬指标"不再含 spec.md：
- 改扫 plan.md / tasks.md / check_reports/ 三项（工程产物完整性）
- spec.md 不在 `.claude/specs/` 是预期行为（迁到项目文档库），不算 missing
- 扫描结果 JSON 字段对应调整

#### B6. 改 `skills/e2e-loop/SKILL.md`：完整性维度同步

4 硬指标说明改为 3 硬指标（plan/tasks/check_reports），spec 完整性维度改为"追踪 storyPath 落盘"（读 landing 或扫描项目 docs/requirements/）。

### C. marketplace.json + README —— 版本 bump

- ainmm version 0.2.0 → 0.3.0（marketplace.json + plugin.json 两处同步）
- feature-e2e-dev version 0.2.0 → 0.3.0（两处同步）
- 根 README 的 ainmm / feature-e2e-dev 描述行同步措辞（ainmm 加"产文档库结构索引"、feature-e2e-dev 加"需规与详设落项目文档库"）

## 不做（避免范围蔓延）

- **不合并插件**：feature-e2e-dev 保持独立引擎，ainmm 保持治理定位。合并代价（删注册项/改命名空间/重写架构叙事）与一个落盘问题不成比例。
- **不在 ainmm 重复建 requirements-lifecycle**：文档体系规约仍在 product-design，ainmm-docs-contents.md 只描述"本项目文档库长啥样/往哪落"，指向规约不复制。
- **不改 product-design**：requirements-lifecycle 规范已正确且被执行，不动。
- **不动其他原子插件**：java/react/pytest 等不受影响。

## 红线遵守

- agent 不读项目本地 `.claude/rules/`（读 `docs/ainmm-docs-contents.md` 是项目文档库结构描述，不是 rules；且缺失 fallback、不凭记忆）。
- 规则真相源仍在 product-design skill（requirements-lifecycle），ainmm-docs-contents.md 不复制规约。
- hook 静默 exit 0 不变。
- 不臆造：ainmm init 扫不到结构留占位符；workflow 推断不出落点 fallback + pending_questions。

## 验证

改完后在 nexusops-test-ledger 实跑一次 `/feature-e2e-dev:start <某需求>`：
- product-owner 返回 storyPath 指向 `docs/requirements/.../story-xxx.md`
- 主会话把需规落到该路径（而非 `.claude/specs/spec.md`）
- architect 若产呈现详设，落 `docs/spec/story-xxx.md`
- plan/tasks/review/test 仍落 `.claude/specs/<specId>/`
- e2e-loop hook 扫描三项工程产物完整性正常
