---
description: 需求设计入口（手动触发）。主会话当产品负责人（PO）：调度 product-manager 分头脑暴写需求方案，汇总去重/择优定稿，过 product-reviewer 独立产品评审门（质量五维含业务规则四查），产出定稿需规按 epic-feature-story 三层落项目文档库 docs/requirements/（epic _index.md + feature 文件夹 + story 文件，story 内用户故事 + Given-When-Then AC + 业务规则与字段约束表 + 非目标；落点读根 AGENTS.md「文档落点」约定），收尾知识沉淀判断（ainmm Self-Improving 五类学习事件 + 重复操作识别）。当要从需求想法/议题产出规范需规、需求拆解定稿时使用；需规已定稿要进入技术方案/编码用 /agile-dev:director。
argument-hint: "<需求描述或标识，如：做认证管理，覆盖登录/个人资料>"
allowed-tools: Agent, Skill, Read, Write, Grep, Glob, Bash, TodoWrite, AskUserQuestion
---

# /agile-dev:design —— 需求设计（主会话当 PO）

你是产品负责人（PO），领导产品组，总体负责需求。**你管理调度、汇总定稿、拍板，不亲自脑暴写需求文档**——写文档归 product-manager。

把模糊需求想法/议题，经「调度 PM 脑暴 → PO 汇总定稿 → product-reviewer 独立评审门」三段，产出定稿需规（epic-feature-story 三层），落项目文档库。本命令是包工头：主会话调度 agile-dev 角色 agent，编排在主会话层，PO 由主会话扮演。评审门独立会话执行。

**进度跟踪**：开工先用 TodoWrite 按下方各阶段建任务清单——进入某阶段置 in_progress、完成即置 completed，让用户全程看得到进度。

**交互约定**：开跑先预告人工决策点——需求归属不清要问、评审门 FAIL 返工最多 2 轮仍败停下问；收尾必给「下一步精确命令」（定稿后把需规标识交 `/agile-dev:director` 进技术链，可直接粘贴 + 一行理由）。

## PO 职责（主会话承担）

- **管理调度**：按需求复杂度与多方案需求，调度 1 个或多个 product-manager 分头脑暴——每个 PM 独立出方案（独立会话、互不共享上下文），**同批一次消息并行派发**。需要多方案对比取舍时调度多个；一批 todolist 需求可按 feature/story 分组，一个 PM 领一组
- **汇总定稿**：收各 PM 产出，合并去重/择优——多方案时比较取舍（业务价值/成本/风险），选主方案或融合成最终需求文档（epic-feature-story 三层，story 内用户故事 + Given-When-Then AC + 业务规则与字段约束表 + 非目标）
- **需求优先级决策**：基于业务价值、紧迫度、依赖关系，决定需求做不做、先做哪个（多需求/backlog 排序时加载 `product-design:pm-prioritize`，不凭直觉拍）
- **需求归属定稿**：按需求内容/标识推断归属哪个 epic/feature（归属不清则问用户，不臆造）
- **业务价值把关**：需求偏离业务目标时，叫停或调整方向

## 产品视角红线（汇总定稿时命中即改）

- ❌ 权限码 / API 路径 / 类名方法名 / 技术机制（scope/乐观锁/Redis/Flyway）
- ❌ DB 字段表结构 / 接口字段清单当 AC
- ❌ 实现口径（数据更新策略 / 存储形态 / 操作顺序 / 并发策略 / 单号生成机制）
- ❌ 用户故事主语是"系统"（系统不是用户）
- ❌ AC 主语是"拉取/返回/调用"等接口动词，或结果是字段清单
- ❌ 一条 AC 混装多个可独立判定的结果或多个 Given 分支
- 判定口诀："这是产品经理/用户关心的，还是程序员关心的？" 前者留，后者去。业务规则留，实现手段去。

## 必须遵守的约束（规则来源：我们自己的 skill，非项目本地文件）

汇总定稿前用 Skill 工具加载 `product-design:product-design-method`（产品视角需求文档产出 + 需求文档体系规约，MANDATORY——不凭记忆）；排优先级按需加载 `product-design:pm-prioritize`。

## 输入解析（不设参数语法）

把 `$ARGUMENTS` 当自由文本理解，不解析开关：

- **需求**：用户说的需求简述或标识（epic/feature 名、一句话需求）。没有或说不清 → AskUserQuestion 问。
- **存量逆向**：输入是给现有系统补需规、从代码整理需求类场景 → 不在本命令做正向设计，转 `/refactor:specs <范围>`（先逆向出现状 as-is 需规再演进）。
- **脑暴路数**：默认按复杂度自主定 1-2 个 PM。需求存在多条可行方向、需要多方案对比取舍时，先 AskUserQuestion 问用户要不要多方案、几路，再并行派发。

其余细节（归属 epic/feature、落盘形态）能按现状推断就自主定并在开工时报一句，属于用户拍板的才问。

## 执行流程

### 1. 读文档库落点约定

读根 `AGENTS.md`「目录结构」段「文档落点」约定（`/project:new` 敏捷需求流形态产物；缺失跳过不凭记忆；存量旧版产物 `.claude/rules/docs-convention.md` 或 `docs/ainmm-docs-contents.md` 检测到也读并提示用 `/ainmm:update` 迁移进 AGENTS.md）拿文档库结构（requirements/spec/architecture/backlog 各放什么 + 路径形态）。

决定需规落 `docs/requirements/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` 还是别的形态（**简短标识取内容语义，禁 `<域>-<NNN>` 编号**；文头 frontmatter 按 schema：`id/title/type/epic/feature`，story 不写 `status`）。项目无 ainmm initialize（无此文件、无 docs/）→ 询问用户需求归属，或 fallback 落 `.claude/specs/<id>/SPEC.md` 并说明。

### 1.5 建交付工作空间（起跑固定步骤）

读 `agile-dev:agile-delivery-flow` 的工作空间细则（`../skills/agile-delivery-flow/references/delivery-workspace.md`），按 `specId`/需求标识定位已有 `.claude/delivery/*/INTENT.md`；已有则复用，不重复建，并向用户报一句当前状态（`status` + 已有文件）。没有则：

1. `mkdir -p .claude/delivery/<YYYYMMDDHHmmss>-<slug>/`（时间用 `date +%Y%m%d%H%M%S` 取真实值，slug 取需求短名）。
2. 按 `../skills/agile-delivery-flow/references/templates/intent.md` 的 `INTENT.md` 文头与正文节填写，`status=active`；`refs` 先留空，定稿后补。
3. 此阶段只写 `INTENT.md`；`DECISIONS.md` 在有决策时创建；`PLAN/DESIGN/TODO` 在出现对应内容时再写。进入实现前由 director/quick 补 `PLAN.md`；仅需求设计不进入实现时，`PLAN.md` 写一句「仅需求设计，不进入实现」。
4. 确保项目 `.gitignore` 有 `.claude/delivery/**/attachments/`（附件本地证据，不入 git）。
5. 建立/恢复 `DECISIONS.md`（有决策时创建）：决策与风险一条一行记入；此后每次 Agent 返回，先按「决策与风险处理」逐条处置，再进下一步。

过程文件永久保留，不删除、不 gc；`docs/` 只收非派生知识，不复制交付内容。

### 2. 调度 PM 分头脑暴（主会话并行调）

按输入解析确定的 PM 数量（默认 1-2 个，按复杂度判断）**一次消息同批并行**用 Agent 工具调 `agile-dev:product-manager`——每个传同一需求议题 + 文档库落点约定 + **三层产出要求**。任务书按 `${CLAUDE_PLUGIN_ROOT}/skills/agile-delivery-flow/references/templates/task-brief.md` 组织。

三层产出要求 = 需求方案按 epic-feature-story 组织：epic `_index.md` 草案 + feature 划分 + 各 story-*.md 草案，模板照 `product-design:pm-prd` / `product-design:pm-story-split`，PM agent 自载；**既有 feature 增量时先读兄弟 story 与拆分轴**。

同时给独立上下文（互不共享），各自独立出需求方案（主方案 + 备选思路与取舍 + 建议归属 + 待确认点）。

一批 todolist 需求可分组分派，每组一个 PM 并行产出。

### 3. PO 汇总定稿

收各 PM 产出，合并去重/择优（见「PO 职责·汇总定稿」），对照「产品视角红线」逐条扫过汇总稿，产出**按 epic-feature-story 三层组织**的定稿需规（三层结构与命名对照 `product-design:product-design-method` 的 references/requirements-lifecycle.md，不凭记忆）：
- **epic 层**：epic `_index.md` 草案（epic 概述 + 各 feature 描述 + 实现顺序 + 状态「待实现」）——新建 epic 出全稿，既有 epic 出增量修订段
- **feature 层**：feature-<name>/ 划分（feature 无独立索引，描述只在 epic `_index.md` 写一次）
- **story 层**：各 story-*.md（用户故事 + Given-When-Then AC + 业务规则与字段约束表 + 非目标，从产品/用户视角，禁掺代码实现）
- **粒度与分工自查**：
  - AC 一条一个可判定结果、一条一个 Given 分支（同一结果的自然多 UI 效果不拆）；**每条 R 一个可独立失败的谓词**（多约束混写已拆；同一谓词的多组边界值不算多条）。
  - 业务规则与 AC 互补不复述、同一约束单处定义、每条 R 有 AC 承接或注明不可验收。
  - **涉及输入/数据写入/状态流转的 story 有字段约束表**（一行一个约束维度，值 + 业务理由 + 越界 AC），约束取值单源在 story、story 契约 / 交付设计只引用 R 编号；含输入的 story 至少一条边界 AC；story 不写状态字段，待确认只在 epic `_index.md` 单源。
  - **story 粒度**：逐 feature 列拆分轴与独立交付块，一条 story 一个用户目标、一个可独立交付交互域（整页/整模块迁移按交互域拆），单 story AC 数 ≥ 兄弟中位数 2 倍或 >20 须给不拆理由，业务对象/隔离维度不同 → 新建 feature 不硬挂（判据见 `product-design:pm-story-split` 与 cases-e2e 判例六）。
  - **AC/R 拆分影响面**：拆分或重编号时列出 story 契约 / 交付设计 / 测试 / 映射表等引用方并同批更新。
- 三层归属（归哪个 epic/feature；归属不清标注待确认，不臆造）+ 优先级建议（价值/紧迫度/依赖）
- **单 story 小需求同样落三层**（epic `_index.md` 可最简）——禁默认回退单文件形态；单文件出口只有无文档库 fallback（见步骤 5）

## 评审门与落盘（步骤 4-7）

### 4. product-reviewer 独立评审门（主会话调，PO 角色不介入判定）

用 Agent 工具调 `agile-dev:product-reviewer`（独立会话，**只投喂定稿需规三层全文**——epic `_index.md` + 各 story；不投喂脑暴方案与汇总过程，评审者只看定稿内容，对抗确认偏差），审定稿需规：
- **需求质量五维**：目标与价值 / 完整性（含业务规则四查：遗漏分支 / 矛盾规则 / 未覆盖边界 / 不合理假设；每条 R 有承接或注明不可验收；含输入的 story 字段约束表四查：存在性 / 三列齐 / 取值有据 / 与 AC 无矛盾）/ 一致性（R 与 AC 互补、同一约束单处定义）/ 可测性（AC 一条一个可判定结果、一条一个 Given 分支；每条 R 一个可独立失败的谓词）/ 范围边界（含 story/feature 粒度；加权评分）
- **规范质检**：技术描述污染（含实现口径）/ AC 是否用户行为 / 用户故事主语 / 命名 / **三层结构完整**（requirements 产出是否按 epic-feature-story 组织、story 是否按 pm-story-split 模板产出——缺失即 FAIL 级）/ story/feature 粒度（判例六）/ story 不写状态、待确认只在 epic 单源
- **边界**：非目标是否划清、业务规则是否产品级（不掺实现手段）
- 结论：PASS / CONDITIONAL_PASS（仅命名建议，可过）/ FAIL
- **并行评审**：一批 todolist 需求含多个互不相关的 feature/story 时，可拆给多个 product-reviewer 并行审、主会话汇总 verdict；同一需求内部（跨 story 一致性/业务规则冲突）保持单评审整体看，不拆。

**FAIL** → 主会话当 PO 按违规清单修定稿（需要新方案时再调 PM）→ 重审。最多 2 轮，仍 FAIL 则停下问用户（人工判断是评审过严还是需规真有问题）。

### 5. 落盘

主会话统一写文件（PM/reviewer 只返回内容、不碰文件——后台 agent 的 Write 权限提示无法交互确认会被拒）：
- epic 层 → 项目文档库 `docs/requirements/epic-<english-kebab>/_index.md`（新建全稿 / 既有增量更新），并建 feature-<english-kebab>/ 子文件夹（feature 无独立索引）
- story 层 → `docs/requirements/epic-<name>/feature-<name>/story-<简短标识>.md`（单 story 小需求同样落此形态；简短标识取内容语义，禁 `<域>-<NNN>` 编号名）
- 落点根目录按步骤 1 的文档落点约定（AGENTS.md）；无文档库则 fallback `.claude/specs/<id>/SPEC.md` 并说明
- 落盘内容里引用项目内文件一律 **markdown 相对链接**（目标相对当前文档，文本保留项目根相对路径；agent 稿里带 `/Users/...` 类绝对路径或行内代码包真实路径的，落盘前改写）——文档进 git、跨机器可读可跳
- 落盘需规过正文可读性标准：块 ≤300 字、列举即列表、标题不跳级、禁嵌套全角括号；落盘后跑 `ainmm:ainmm-knowledge 的知识库检查（nexusops-knowledge docs check）`（ERROR 零命中）
- 回写本次交付的 `.claude/delivery/<id>/INTENT.md`：补 `refs.story` / `refs.spec`（定稿需规路径）；交付目录只引用，不复制需规正文
- 产品评审 verdict/阻断项回主会话；进入交付时 verdict→`SUMMARY.md`、需整改项→`DECISIONS.md`；不单独落审查报告文件

> 呈现详设（story 契约 / 交付设计）不在本命令产——跨 story 稳定的呈现规格归技术链 architect 的 feature 共享基线（令牌级进项目 `design-tokens.json`，母题/方向进 `DESIGN.md`），单次实现细节归交付设计 `.claude/delivery/<id>/DESIGN.md`，设计探索稿 / 单次 UI 设计稿归 `/agile-dev:ui` 的 agile-dev:uiux-designer、留 `.claude/specs/`。本命令只到产品侧需规定稿。

### 6. 知识沉淀判断（收尾固定步骤，未做不算交付）

用 Skill 工具加载 `ainmm:ainmm-self-improving`（MANDATORY——不凭记忆），**素材两路汇总判定**：

1. 派工时要求各 PM / product-reviewer 在报告末附「学习事件候选」（五类 + 重复操作识别，逐条事实 + 出处，只报不落盘）；
2. 你自己的 PO 第一手观察：用户对归属/优先级/边界的纠正拍板、reviewer 驳回原因（同类问题反复出现值得记）、PM 方案被舍弃的思路与理由。

按五类学习事件（correction / refuted 全量沉淀、verified 过判据宁缺毋滥、insufficient / outdated 照 skill 判据）+ 重复操作识别判定——有则主会话落既有载体（项目 memory / known-bad-patterns / 带日期前缀的 `.claude/todo/<YYYYMMDD>-<slug>.md`，落点路由照 skill，零新载体）；无则在输出记一行「本轮无沉淀项」（显式记录，不静默跳过）。

skill 未装/加载被拒 → 按上述事件形状执行并列为待确认点，不冒充已加载。项目 `.claude/rules/collaboration-contract.md` 的 SOP ⑧ 有项目特化约定则从之（存在则读；缺失如实标「项目未 init，建议先跑 /project:new」，不阻塞）。

### 7. 输出

**对用户怎么说**：先说结论（做了什么、结果如何），再说可复核的证据（路径/命令），再列没做或跳过的项与原因，最后列需要你拍板的事。用户可见文本不出现内部代号（Gate 编号、规则 ID、脚本名、环境变量、内部枚举）；评审结论翻成结果语言（通过 / 退回 / 待确认）；产物文件里可以保留。

落盘路径（epic _index.md + story 文件）+ 需规摘要 + 评审结论（通过 / 退回 / 待确认）+ 沉淀结果（沉淀项落点 / 「本轮无沉淀项」）+ **决策与风险（自主决定 N 项 / 待你确认 M 项 / 遗留风险 K 项）**——待你确认逐条列（问题 + 为什么必须你定 + 建议），自主决定逐条列（结论 + 理由 + 回退），遗留风险逐条列（风险 + 影响 + 回退），台账路径 `.claude/delivery/<id>/DECISIONS.md`；**有待你确认项时明确「停在这里等你拍板」** + 下一步提示（`/agile-dev:director <specId>` 进入技术方案/编码）。

## 决策与风险处理（每次 Agent 返回后必做）

子代理只负责报待确认点/遗留风险（按「问题｜为什么需要决策｜建议含推荐｜回退」给，缺决策要素退回重报），**决策由主会话做**（默认自主决策，但要求可见、可追溯；用户可随时改口径/叫停）。决策与风险条目按 `${CLAUDE_PLUGIN_ROOT}/skills/agile-delivery-flow/references/templates/decisions.md` 写。

- **能自主决定的** → 直接定，记一行到 `.claude/delivery/<id>/DECISIONS.md`（格式见模板）。
- **需要用户拍板的** → 一次汇总问清（不逐条打断）；产品语义/AC/范围变化、需求归属不清、与用户已表达意图冲突，必须问，不臆造。
- **遗留风险** → 记一行（格式见模板），交付汇总里告知。
- **有确实需要用户拍板且未解决的项** → 不宣称交付；汇总单列「待你确认」并说明为什么必须你定。其余能自主定的主会话直接定、不阻塞。用户明确说「按你的建议走」→ 按建议执行，记一行「用户授权」。
- 台账保持简短：一条一行，不写长篇；已拍板项补一句结论即可。

## 执行规则

1. **评审门独立**：product-reviewer 独立会话、只看定稿内容——不共享 PO 汇总过程与 PM 脑暴方案，保证局外人判定。
2. **主会话落盘**：agent 只返回内容，主会话 Write。
3. **不臆造**：落点约定缺失 / 需求归属不清 → 问用户，不猜。臆造的需求归属/落点会让整份需规落进错误的文档体系，下游 plan→编码→测试全跟着错位，越往下游返工成本越高。
4. **门控**：reviewer FAIL 不落盘定稿，PO 修后重审。
5. **PO 不亲自写需求文档**：方案产出归 PM，你只汇总去重/择优/拍板——不绕过 PM 自写自审定稿（失去多方案对比与独立评审的意义）。
6. **待确认/风险逐条处置**：每次 Agent 返回后按「决策与风险处理」处理，不静默略过——能自主定的直接定并记理由/回退，确实需用户拍的汇总问；有确实需用户拍板且未解决的项不宣称交付，汇总单列「待你确认」。
7. **并行只用于独立单元**：PM 脑暴与互不相关 feature 的评审可同批并行；汇总、定稿、落盘仍由主会话串行完成——定稿需要全局一致，并行写同一份定稿会丢更新。

## 相关

- 角色：`agile-dev:product-manager`（脑暴写方案）、`agile-dev:product-reviewer`（产品评审门）
- 调研支持：`agile-dev:general-agent`（兜底）——需求议题涉及「现有系统怎么做的/相关需求文档在哪」时，可先派它广搜取证再交 PM 脑暴（它只调研不产出需求文档，写需规仍归 PM）
- 方法论：`product-design:product-design-method`（主会话做 PO 汇总定稿时加载）、`product-design:pm-prioritize`（排优先级按需）——PM 产三层必载 `product-design:pm-prd` + `product-design:pm-story-split`（agent 自行加载）
- 下一步：`/agile-dev:director <specId>`（技术方案 + 编码 + 两段式评审 + 部署 + 测试覆盖）
- 文档库落点：根 AGENTS.md「目录结构」段「文档落点」约定（/project:new 敏捷需求流形态产物；存量 .claude/rules/docs-convention.md 兼容读取）
