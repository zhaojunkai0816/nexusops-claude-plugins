---
description: "知识库整理入口（手动触发）——一条命令把 docs/ 整理到规范态：全库审计六维（结构/覆盖/深度/格式/保鲜/过程泄漏）→ 一次确认 → 格式规范化 + 分组归位 + 按域派子代理补全重写 → 自动复核迭代 → 验收记分卡；确认态保护（有 confirmed 的文档只给 diff）；保留 generate/modify/append/rewrite 单文档干预。当用户要「知识库整理/知识库体检/文档太浅/格式乱/docs 重构/补全架构文档/知识库优化/文章分组/文档和代码对不上要更新」时使用。"
argument-hint: "<整理范围或单文档动作，如：全库整理 / 改写 docs/domain/order.md>"
allowed-tools: Agent, Skill, Read, Write, Edit, Glob, Grep, Bash, AskUserQuestion, TodoWrite, ToolSearch, mcp__code-review-graph
---

# /ainmm:organize —— 知识库整理（一条命令到规范态）

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行。

**进度跟踪**：开工先用 TodoWrite 按阶段建任务清单——preflight → audit → confirm → normalize → regroup → deepen → verify → iterate → report，进入置 in_progress、完成置 completed，用户全程看得到进度。

## 不做（转交）

- 文档生命周期去留（该不该留、该归谁）→ 人工决定（本命令只标 `delete-candidate`）
- 纯机械增量漂移（链接 / 规则过时）→ 项目上下文对账
- 老项目整体结构重组 → 项目结构重组
- 根 `README.md` 门面正文与 `AGENTS.md` 地图正文的整篇重写 → 不在本命令；只机械同步 `AGENTS.md` 目录结构段与根 README 的仓库组成行。用户点名要改时先确认职责边界，别把项目门面压成指针索引。

## 模式（按用户意图路由，不解析开关）

- **默认（没特别说）**：全流程——audit → 一次确认 → refactor（全量）→ verify → 不达标迭代（最多 `refactor.max_rounds` 轮，默认 2）→ 验收记分卡。
- **只看诊断**（「先看报告/只审计」）：只读诊断 + 动作表，不改 docs。
- **按既有动作表执行**（「按上次报告执行」/ 指定报告目录）：读该报告的 `actions.json` 执行。
- **单文档干预**（「改写某篇」/ 说 `generate|modify|append|rewrite` + 目标）：走本文末「单文档模式」。
- **只写配置**（「只写配置/先初始化配置」）：只把 `nexusops.knowledge` 配置片段写入项目 `project.yaml`（经确认），不跑整理。
- **不用再问、全做**（用户明确说）：跳过确认按全部执行。

## 阶段 0 · 预检

- 读配置：`nexusops-plugins config knowledge --format json`（旧 CLI / 旧项目回退 `config ainmm`；schema 见本仓库 [project.example.yaml](../../../project.example.yaml)）。缺失 = 内置默认（全库整理），不阻塞；`enabled: false` 提示但允许手动跑（手动入口不因自动消费开关被静默跳过）。
- `git status` 检查工作区；不干净时建议先提交/开分支（重构要可回滚）。
- **方法论可用性**：知识方法论在单一 skill `ainmm:ainmm-knowledge`（references 分结构 / 内容 / 审计三份，按当前阶段读对应 reference）。
  - 不可用时直接 Read 对应 reference（`${CLAUDE_PLUGIN_ROOT}/skills/ainmm-knowledge/references/`；`${CLAUDE_PLUGIN_ROOT}` 不可用时 Glob 定位 `**/ainmm/skills/ainmm-knowledge/references/*.md`）。
  - 跨插件方法论（`architecture:architecture-method` 等）按路由 Skill 加载。
  - 方法论不可用 → 该域降级为 Read 本插件 methodology + 代码证据，报告标「低置信 / 未加载方法论」，**不静默假装用了**。
- **CRG 可用性**：可用则先 `get_minimal_context_tool`（显式 `repo_root`）；不可用回退 Grep/Glob 并显式告知。
- 确保 `.claude/reports/.gitignore` 存在（`*` + `!.gitignore`）。
- **续跑检测**：目标报告目录已有 `job.json` 且未完成项 > 0（`"${CLAUDE_PLUGIN_ROOT}/scripts/job-ledger.py" summary --file <目录>/job.json`）→ AskUserQuestion 问「续跑（从 pending 继续，跳过已完成）还是重来」——重来须先删旧账本；续跑不重跑 done 项、不重复写盘。

## 阶段 1 · 审计（只读）

确定性检查复用，不重造：

```bash
nexusops-knowledge docs check -f json   # 结构/文头/链接/墓碑
nexusops-knowledge docs drift -f json   # 保鲜
nexusops-knowledge audit --root <项目根> --format json
```

nexusops-knowledge 不可用时按团队 CLI 分发安装（需 ≥ 0.1.0，含 `docs` / `audit` 命令）。脚本的 `--exclude` 由命令从 `nexusops.knowledge.audit.exclude` + `freshness.exclude` 读取后传入（配置解析交 CLI，脚本不解析 YAML）。

**覆盖分析**：用 CRG（`get_minimal_context_tool` / `list_communities_tool` / `list_flows_tool`）取模块/链路清单，对照 `docs/services/` 契约语义、`docs/flows/`；端点/字段/列字典/模块树以代码/OpenAPI/迁移脚本/CRG 为准，不算文档缺口。CRG 不可用则扫 Controller/Facade、migration、路由/页面、deploy/compose、MQ/定时任务等代码信号。

**语义评审**（默认关；用户要求或变更面大时提议做，跑前报预估量）：逐篇读正文 + 一跳引用，只报四类——矛盾、过期、双真相源、越界；`confirmed` 文档只给 diff。

**产出** `.claude/reports/knowledge/audit-<YYYYMMDD>/`：

- `audit.md`：六维摘要 + 逐项证据（`file:line`）+ 评分
- `actions.json`：动作表（schema 见下）
- `job.json`：可续跑账本——`"${CLAUDE_PLUGIN_ROOT}/scripts/job-ledger.py" init --file <报告目录>/job.json --id <YYYYMMDD>-<slug> --kind knowledge-refactor --baseline "$(git rev-parse --short HEAD)" --item <动作id>（逐个）`，项 ID 与 `actions.json` 的动作 id 一一对应
- 配置缺失时附可粘贴的 `nexusops.knowledge` 片段

### 审计六维

| 维度 | 判定 | 证据 |
| --- | --- | --- |
| 结构 | 规范目录/命名/落位；自造目录、错位文件、spec 镜像、ADR 命名 | `docs check` + Read `ainmm:ainmm-knowledge` |
| 覆盖 | 模块/服务/表/域/链路/UI/基础设施/运维/SOP 是否有对应文档；covered / thin / missing | CRG + 代码扫描 + `documents[]` 目标计划 |
| 深度 | 按文档类型深度契约逐项核（权威表见 `ainmm:ainmm-knowledge` 第 2 节） | 脚本指标 + 语义复核 |
| 格式 | frontmatter schema、保鲜字段、状态枚举、相对链接、docs/README 目录表与知识地图、正文结构（块 >300 字 / 嵌套括号 / 标题跳级 / 超长小节） | `docs check` + 脚本（`nexusops-knowledge audit` 的 prose 指标） |
| 保鲜 | `source_files`/`anchor_commit` 缺失或过期、`confirmed` 久远且代码大改、未纳管 | `docs drift` |
| 过程泄漏 | `.claude/specs|todo|plans|reports` 引用、本机绝对路径、墓碑句 | 脚本 + `docs check` |

### 动作表 schema（`actions.json`）

```json
{
  "version": 1,
  "generated_at": "<ISO>",
  "repo_root": "<abs>",
  "summary": {"total": 0, "by_severity": {}, "by_action": {}},
  "actions": [
    {
      "id": "K-001",
      "action": "normalize-header|replace-process-ref|move|merge|split|generate|rewrite|expand|delete-candidate",
      "target": "docs/domain/<domain>.md",
      "doc_type": "domain",
      "severity": "P0|P1|P2",
      "reason": "一句话",
      "evidence": ["file:line 或命令输出摘要"],
      "route": "architecture:architecture-method",
      "confirmed": false,
      "depends_on": [],
      "verification": "docs check 零命中 / 深度契约逐项核"
    }
  ]
}
```

## 阶段 2 · 一次确认

汇总：P0/P1/P2 数量、按目录分布、预计子代理数/批次/耗时、是否写配置。用 `AskUserQuestion` **一次**问范围：**全部整理（推荐）** / 仅 P0 / 选目录 / 先看报告。用户明确说「不用问了，全做」时跳过确认按全部执行。不逐条骚扰。

**阶段 3–5 逐项过账**（`"${CLAUDE_PLUGIN_ROOT}/scripts/job-ledger.py"`，`--file <报告目录>/job.json` 下同）：每个动作执行前 `item --file … claim <动作id>`、落盘且回归通过后 `complete <动作id>`、失败 `fail <动作id> --reason "<一句话>"`（**不中断其余，继续下一项**）、范围外确认不做 `skip <动作id> --reason`。中断后重入走阶段 0 的续跑检测，重放只做未完成项。

## 阶段 3 · 格式规范化（全量，不只修命中的）

对 `docs/` 下的知识文档统一；根 `docs/README.md` 与目录 README 是导航载体，不写 frontmatter（直接 `#` 标题开头，不补 `name` / `description` / `originSessionId`）：

- frontmatter 标准键：`name` / `description` / `metadata.type` / `metadata.status` / `originSessionId`（`nexusops-host session-id` 取真实值，禁照抄存量）/ `confirmed` / `source_files` / `anchor_commit`（按文档类型取舍）。
- blockquote 只放 frontmatter 装不下的叙述性溯源；同一字段不两处重复。
- 站内文件引用一律 markdown 相对链接；`file:line` 文本 + 目标指文件。
- docs/README 维护目录表 + 知识地图 + 跨目录约定，不逐目录建 README。
- 根 `docs/README.md`：知识库怎么用 + 目录表 + 知识地图 + 跨目录全局约定；不列逐文件清单。
- 找具体文件用 `rg` 搜文件名或 frontmatter `title` / `description`，不维护生成索引。
- 正文结构：长块按「拆小节 → 拆子列表 → 拆段落」拆分；标题短句化、不跳级；列举即列表；嵌套全角括号清零。命中用 `nexusops-knowledge audit` 的 prose 指标定位。

`confirmed` 文档：格式改动同样只给 unified diff，逐篇批准后落盘并刷新 `confirmed` + `anchor_commit`。

## 阶段 4 · 分组归位

按 `nexusops-knowledge docs new` 的类型清单与项目 `docs/README.md` 对账目标结构：

- 错位文档移动：执行计划/任务清单 → 根 `TODO.md` 或 `backlog/`；前端呈现 → `ui/`；机制详设 → `architecture/<子系统>/`；需求资产留 `requirements/spec/backlog`。
- **存量 `data-model/`**：数据架构设计（ER / 约束 / 索引推导 / 取舍）并入 `architecture/<子系统>/`；字段字典 / DDL 直接读模型代码 / 迁移脚本，不迁移清单；清空后删目录。数据架构新产出同样落 `architecture/`，不重建独立目录。
- 重复/语义重叠文档合并（保留信息全的一份，另一份加指向）。
- 单文件 >500 行或单目录 >10 文件 → 按「总览 + 每域一文件」拆分。
- 缺失目录/主题文档 → `generate`；派生清单（端点/字段/列/依赖）不生成文档，直接读代码/DDL/OpenAPI/CRG。
- 自造顶层目录 → 归拢进规范目录，不保留平行结构。
- 移动用 `git mv` 保历史；移动后同批修正文内相对链接。

## 阶段 5 · 深度补全（子代理直派）

按文档域分组，每批最多 `refactor.batch_size`（默认 3）个 `general-purpose` 子代理并行。**不使用外部编排角色 agent**——architect 的前置是过审需规，反向补知识文档会越界拒绝；方法论由子代理按路由表加载。

- `<methodology-file>` = `${CLAUDE_PLUGIN_ROOT}/skills/ainmm-knowledge/references/content.md`
- `<layout-file>` = `${CLAUDE_PLUGIN_ROOT}/skills/ainmm-knowledge/references/structure.md`
- `<audit-file>` = `${CLAUDE_PLUGIN_ROOT}/skills/ainmm-knowledge/references/audit.md`
- 不可用时 Glob 定位对应 `**/ainmm/skills/ainmm-knowledge/references/*.md`；按阶段优先 Skill 加载，不可用时 Read 对应 reference。

子代理 prompt 模板：

```
你是知识文档作者（不是评审者）。目标：<path>；文档类型：<type>。
MANDATORY：先按域 Skill 加载 `ainmm:ainmm-knowledge`（写法与深度契约）；
结构/落点按 `ainmm:ainmm-knowledge`，按「知识文档深度契约」与写法节执行；
再按路由 Skill 加载 <route skill>（若可用），按其方法论与证据模型执行。
证据：<代码路径 / CRG 查询 / ADR / 需求>。
现有文档：<path>（<confirmed? 已确认 → 只输出 unified diff；否则可整体重写>）。
审计发现：<findings>。
约束：不引用 .claude/specs|todo|plans|reports；站内引用用相对链接；未知标
unknown/assumed；业务 why 不凭代码臆断；正文块 ≤300 字、列举即列表、禁嵌
套全角括号、标题 ≤50 字；输出完整 markdown（frontmatter + 正文）
或 unified diff；不写盘。
```

主会话统一落盘（避免后台 agent Write 权限被拒）；每批落盘后跑 `docs check` + `docs drift`，回归即修。业务 why 代码里没有 → 标 `unknown` 并在报告列「待人工补充」，不编造。

### 子代理路由表

| 文档域 | 子代理加载的方法论 | 证据来源 |
| --- | --- | --- |
| `architecture/**`、`flows/**` | `architecture:architecture-method`（图加 `diagramming:diagram-method`） | 代码、CRG、ADR、需求 |
| `services/**` | `ainmm:ainmm-knowledge`（契约语义写法）+ `architecture:architecture-method`（若可用，补服务边界 / 所有权） | Controller/Facade、OpenAPI、代码（只产契约语义，不抄端点/字段清单） |
| `domain/**` | `ainmm:ainmm-knowledge` 写法节 + `architecture:architecture-method`（若可用）证据模型 | 枚举/状态机、需求、ADR |
| `sop/**`、`troubleshooting/**` | `devops:deploy` / `devops:docker` | deploy/compose、脚本、CI、故障现场 |
| `ui/**` | `impeccable:impeccable`（document 模式）；设计系统深查可加 `ui-ux-pro-max:design-system` | 路由/页面/组件、截图 |
| `requirements/**`、`spec/**`、`backlog/**` | 不改写内容，只审计格式/过程泄漏；内容归产品链 | — |
| `decisions/**` | `ainmm:ainmm-knowledge` ADR 节 + `architecture:architecture-method`（若可用） | git 历史、代码、既有 ADR |

## 阶段 6 · 复核与迭代

跑验收记分卡。未达标且轮次 < `refactor.max_rounds` → 只针对剩余缺口再走一次阶段 4–5（缺口清单 = `"${CLAUDE_PLUGIN_ROOT}/scripts/job-ledger.py" pending` 的 failed / pending 项）；仍不达标 → 如实列残留项与原因，不硬凑。

收尾同步（只做机械对账，不重写正文）：

- `AGENTS.md`「目录结构」段：移动改变了顶层结构时对账。
- `docs/README.md` 知识地图：与实际目录一致。
- 根 `README.md`：仓库组成变化时只同步「仓库里有什么」一行，门面正文不重写。
- 根 `CLAUDE.md` 存在 → 按 `ainmm:update` 的合并退役口径处理（独有内容并入 `AGENTS.md`、Claude Code 专属移 `.claude/rules/`）后删除，不新建。

### 验收记分卡（Definition of Done）

| 维度 | 通过标准 |
| --- | --- |
| 格式 | `docs check` 的 docs-* ERROR 零命中；知识文档 frontmatter/保鲜字段符合标准（入口 README 免文头）；docs/README 目录表与知识地图齐全；正文块 ≤300 字、标题不跳级 |
| 分组 | 无规范外顶层目录；无错位文档；重复文档已合并；超大文档已拆分；应有目录/主题文档不缺 |
| 深度 | 每篇应存在的文档满足深度契约（必含小节齐全、结构性断言带证据、链路/架构有图）；`depth_score` ≥ `audit.depth_threshold`（默认 0.7） |
| 保鲜 | 纳管文档有 `source_files` + `anchor_commit`；`docs drift` 无未处理命中（例外在报告注明） |
| 过程泄漏 | 零 `.claude/specs|todo|plans|reports` 引用；零本机绝对路径；零墓碑句 |
| 目录 | docs/README 目录表 + 知识地图与实际目录一致 |
| 规范 | `nexusops-knowledge docs check` 零 ERROR；WARN 逐条复核并在报告说明保留理由 |

## 阶段 7 · 收尾

**对用户怎么说**：先说结论（知识库整理到什么程度、主要改了什么），再给报告路径与验收记分卡，最后列残留项与下一步精确命令；用户可见文本不出现内部代号（脚本名、内部枚举），报告文件里可以保留。

- 报告落 `.claude/reports/knowledge/refactor-<YYYYMMDD>.md`：改了什么、验收记分卡、残留项、下一步精确命令；附账本摘要（`"${CLAUDE_PLUGIN_ROOT}/scripts/job-ledger.py" summary`——done/failed/skipped 计数与降级记录），收尾 `phase --set report` 关账。
- 删除/归档动作不在本命令执行：标 `delete-candidate`，由人工核对存活副本 / 证据后处置（归位优先）。
- 改动不自动提交；提示在分支上 review 后提交。

## 配置

配置在 `project.yaml` 的 `nexusops.knowledge` 段（旧 `ainmm` 兼容）。命令读取：

- `enabled` / `notes` / `documents`
- `index` / `freshness.exclude` / `audit.exclude` / `audit.depth_threshold`
- `refactor.max_rounds` / `refactor.batch_size`

字段语义与默认值见项目根 `project.example.yaml`（schema 真相源），本命令只解释消费方式。无配置 → 内置默认，不阻塞；全流程确认时可选写入 `enabled: true` + `index.root_mode: directories`。**改配置后需重新触发整理才生效。**

## 单文档模式（generate / modify / append / rewrite）

- `generate`：产新知识页草稿（只写不可推导的语义/决策/规则；派生清单不生成）；落点按既有轴。
- `modify` 局部修订 · `append` 追加节 · `rewrite` 整页重写。
- 目标 frontmatter 有 `confirmed` → 降级为**修订建议模式**（只产 diff，不直接写盘）；无 `confirmed` → 可直接写。
- 写法对照 `ainmm:ainmm-knowledge`：文头元数据、断言带 `file:line`、结构配 mermaid、未知显式标注。
- **外部参考文件**（设计稿/API 文档等，用户提供时）：作输入，引用其结论时标来源，不整篇搬运。

## 红线

- 有 `confirmed` 的文档禁直接覆盖——propose diff 是唯一通路（确认态保护）。
- 方法论加载失败要显式降级并标注「低置信 / 未加载方法论」，不静默假装；跨插件 skill 不可用时用代码证据兜底。
- AI 起草、尚未人工确认的知识文档标「AI 初稿待人工确认」（spec/需规用 `metadata.status`，不标此句）；业务规则语义（为什么）不凭代码臆断，留白人工补。
- 架构内容禁绕过 `architecture:architecture-method` 裸写——无证据模型（`state` / `confidence` / `sourceRefs`）、无 L1/L2 视图、图只在回复里 = 不合格。
- 过程态（待确认点/批次计划）不进 docs/；引用项目内文件一律相对链接，禁绝对路径。
- 入口 README（`docs/README.md`、目录 README）不写 frontmatter；根 `README.md` 是项目门面、`AGENTS.md` 是地图，只同步目录行，禁整篇重写成指针索引。
- 删除/归档不执行（交人工核对存活副本 / 证据）；移动用 `git mv`；不自动提交。
