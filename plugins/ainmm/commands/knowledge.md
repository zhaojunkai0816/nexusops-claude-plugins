---
description: AINMM 知识干预入口（手动触发）。对项目知识库做四类干预：generate 产新知识页/模块卡片草稿、modify 局部修订、append 追加内容、rewrite 整页重写。全程按 ainmm-knowledge 方法论起草，**确认态保护**——有 `confirmed` 的文档只给修订建议（propose diff）不直接改；产出一律 AI 初稿待人工确认，保鲜协议字段（source_files/anchor_commit/confirmed）随确认动作落上。当用户要「生成知识文档/补一张模块卡片/改这篇 docs 文档/追加一节/重写这篇/文档和代码对不上要更新/按设计稿写知识文档」时使用。
argument-hint: "[generate|modify|append|rewrite] <目标文档路径或模块名> [--ref <参考文件>]  # 目标示例：docs/modules/server-pcx-domain.md、docs/flows/下单链路.md"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, Skill, TodoWrite
---

# /ainmm:knowledge —— 知识干预（generate / modify / append / rewrite）

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行。

**进度跟踪**：开工先用 TodoWrite 按下方各阶段建任务清单——进入某阶段置 in_progress、完成即置 completed，让用户全程看得到进度。

## 执行流程

### 1. 定方向（生成计划优先）

- 读项目 `project.yaml` 的 `nexusops.ainmm`：存在且 `enabled: true` → 按 `template` / `notes` / `documents` 白名单 / `knowledge_cards.scope` 对齐方向（格式与解析规约见 `ainmm:ainmm-knowledge` 的 knowledge-methodology「生成计划」节）；缺失/语法错 → 按用户口述与知识库现状走，**白名单提供了就严格按白名单**（防生成范围膨胀）。
- 判断动词（缺省按用户描述推断：「补一张卡」= generate，「这段过时了」= modify）：generate 产新页/新卡 · modify 局部修订 · append 追加节 · rewrite 整页重写。

### 2. 定目标与取证

- Read 目标文档（generate 先定落点：主题页按知识库既有轴、模块卡按 `docs/modules/<slug>.md`——布局见 `ainmm:ainmm-knowledge` 组五）。
- **架构内容分流**：目标落 `docs/architecture/` 或内容为全局架构篇/子系统蓝图 → 先加载 `architecture:explore`，按其强制共享门（`architecture-contract` + `evidence-model` + `diagramming:diagram-format-selection`）与场景路由产出；本命令只负责文头/保鲜/索引，不用通用知识写法替代架构方法论。architecture / diagramming 未启用或加载失败 → 不硬写，告知用户需启用插件或交 architect 补产。
- **确认态检查**：目标 frontmatter 有 `confirmed` → 本命令降级为**修订建议模式**（只产 diff/建议文本随返回，不直接写盘）；无 `confirmed`（AI 初稿）→ 可直接写。
- 涉及「代码上是什么」的断言先取证：结构性问题查 CRG 图谱（已建时；`get_minimal_context_tool` 先行、显式 `repo_root`），再 Read 代码现场——**不凭旧文档臆断现状**（回源原则见 knowledge-methodology 第 7 节）。

### 3. 起草与落盘

- 写法对照 `ainmm:ainmm-knowledge` 的 knowledge-methodology：文头元数据（frontmatter + 保鲜协议字段）、断言带 `file:line`、结构配 mermaid、未知显式标注。
- **落盘规则**：
  - **generate**：直接落盘，frontmatter **不写 `confirmed`**（AI 初稿态），正文首行标 `> AI 初稿，待人工确认`；告知用户确认动作 = 核对后补 `confirmed` 日期与 `anchor_commit`（取当前 HEAD）。
  - **modify / append / rewrite**：目标未确认 → 直接改写；已确认 → 只产修订建议（原文/建议文对照 + 理由），用户批后落盘并刷新 `confirmed` 与 `anchor_commit`。
- `--ref <参考文件>`：设计稿/API 文档等外部参考作输入，引用其结论时标来源，不整篇搬运。

### 4. 收尾

- 新落盘文档同步 `docs/README.md` 索引行与知识地图（命中既有段时）；模块卡同步 `docs/modules/_index.yaml`。
- 文档较多时跑一次 `nexusops-rules docs drift --repo <项目根>`（≥ 0.14.0）给用户看保鲜现状（可选）。

## 红线

- 有 `confirmed` 的文档禁直接覆盖——propose diff 是唯一通路（确认态保护）。
- 产出一律标 AI 初稿待确认；业务规则语义（为什么）不凭代码臆断，留白人工补。
- 架构内容禁绕过 `architecture:explore` 裸写——无证据模型（`state` / `confidence` / `sourceRefs`）、无 L1/L2 视图、图只在回复里 = 不合格。
- 过程态（待确认点/批次计划）不进 docs/；引用项目内文件一律相对项目根，禁绝对路径。
