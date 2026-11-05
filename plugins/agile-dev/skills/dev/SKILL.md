---
name: dev
description: 技术开发入口（手动触发）。主会话编排完整技术交付链：前置校验（需规过 product-reviewer 评审，未过先补审）→ architect 技术 spec（落 docs/spec/，自包含详细设计：核心链路叙述+复杂链路配图，域级链路出 flows 设计稿，**必含性能目标与热点路径节**）→ java/python/react/vue-developer 分批编码（每批跑 Gate + **性能影响评估必做**）→ 两段式评审门（product-spec-reviewer spec 合规门 + code-reviewer 工程质量门，FAIL/block 返工）→ devops-engineer 部署 → qa AC 覆盖核对（**有性能目标执行 Gate5 性能验证**；--test 加测试补全：qa 一体补测——按类型分层补测设计 + 直接落单元/接口/UI/BDD e2e 测试码 + 自验，Gate4 红了自修 3 轮上限；全程遵循 autotest-loop 机制判层/ROI/防退化门）→ 风险分级人审 + 收尾（现场清理 + 产物退役仪式——过程态出 docs/flows 校准/契约蒸馏/知识库正向对账 + 知识沉淀判断——ainmm Self-Improving 五类学习事件 + 重复操作识别）+ 交付汇总（带回退说明）。需规与技术 spec 落项目文档库（docs/requirements、docs/spec），过程产物（tasks/review/test/待确认）落 .claude/specs/<specId>/。当需规已定稿、要进入技术方案/编码/自检/交付时使用；需规未定稿先跑 /agile-dev:design。
argument-hint: "<specId> [--stack java|python|react|vue|all] [--skip-deploy] [--test]"
allowed-tools: Agent, Skill, Read, Write, Grep, Glob, Bash, ToolSearch, mcp__code-review-graph
disable-model-invocation: true
---

# /agile-dev:dev —— 技术开发（主会话编排）

从已过评审的定稿需规出发，跑完整技术交付链：前置校验 → 技术方案 → 编码 → 自检 → 部署/健康 → 测试覆盖（--test 加测试补全）。主会话编排（按 architect 的方案与分工调度各角色 agent），阶段门控、产物落盘。**测试（qa 覆盖核对）与运维（devops 部署/健康）都作为本 skill 内的调度环节，不单独开入口**——单角色仍可 `@agile-dev:<role>` 独立调。

## 参数

解析 `$ARGUMENTS`：
- **specId**：需求标识（需规 story 名，如 story-user-login）。用于定位需规源 + 工程产物路径 `.claude/specs/<specId>/`。无则问用户。
- **--stack**：编码范围。`java`=只后端（Java 栈）、`python`=只后端（Python/FastAPI 栈）、`react`=只前端（React 栈）、`vue`=只前端（Vue 栈）、`all`=前后端都跑（默认，按需自动判断前后端栈）。
- **--skip-deploy**：跳过部署/健康验证（devops-engineer 阶段）。
- **--test**：测试补全模式。默认止于 qa AC 覆盖核对（缺口如实报、不落码）；带 `--test` 则真补码——按类型分层补测试（单元测试·基础设施 utils 纯逻辑 / 接口测试 / UI 测试 / BDD e2e）：qa 设计+落码+自验一体（见步骤 7）。补测全程遵循 `autotest:autotest-loop` 机制（必载必循：缺口按分层边界两问判据判层入双链口径、ROI 四区排队、验收过防退化门）；覆盖率数据闭环（store/analyze/suggest）由 loop 机制执行。

## 执行流程

### 0. 定位需规源 + 前置校验

按 specId Grep/Read 找定稿需规：`docs/requirements/` 下 `story-<specId>.md`（或 fallback `.claude/specs/<specId>/spec.md`）。找不到 → 提示先跑 `/agile-dev:design`，不臆造需求。

**任务注册（起跑固定步骤）**：需规定位成功后，主会话发一次任务注册指令（会话内可见、事后可审计）：

```bash
echo "ainmm-task-register start <specId> <需规 story 标题>"
```

指令由 ainmm 观测 mod 解析后落任务台账（token 三维归集与按任务找回会话用，技术锚点见 `ainmm:ainmm-observation`）；指令失败静默、不阻塞交付链。

**决策台账（起跑固定步骤）**：建立/恢复 `.claude/specs/decisions.md`（按 specId 分组；旧 `.claude/specs/<specId>/pending.md` 读入并并入后删除）。此后每次 Agent 返回，先按下方「决策与风险处理」逐条处置，再进下一步。

**前置校验**：需规是否已过 product-reviewer 评审（含业务规则四查）——有评审 verdict 痕迹则过；外部来的需规无评审痕迹 → 先调 `agile-dev:product-reviewer` 补一轮评审（FAIL 喂回修复重审，同 design 入口返工环，最多 2 轮仍 FAIL 停下问用户），过了才进技术方案。

### 1. architect：技术方案（Agent 调 agile-dev:architect）

调 `agile-dev:architect`（同步），传入定稿需规全文 + 要求：

出**技术 spec**（每 story 必产、落 `docs/spec/story-<specId>.md`）：**自包含详细设计**（规约见 `ainmm:ainmm-knowledge` 的 agile-docs-layout「技术 spec 产出规约」）——核心链路叙述自包含（编排顺序/失败分支/状态转换讲完整）、复杂链路（跨层 ≥3 跳/异步/状态机/跨域）配时序图或状态表，字段级才引用知识库路径；分层落位 / 契约与模型引用 / 技术决策一行一项自包含（结论+理由+被否备选） / 前后端分工 / **性能目标与热点路径（必含一节：有指标照抄来源，无指标且命中热点列待确认，确认无敏感链路明写）**，按需附呈现详设附录节。**flows**：域级多 story 共享的关键链路命中触发规则 → 设计稿时序图落 `docs/flows/`。**全局架构篇**（`docs/architecture/`）有则令其对齐，缺失则令其按 `ainmm:ainmm-knowledge` 的 agile-docs-layout「全局架构篇产出规约」先补产（业务全景 + 技术标准）。

返回：spec 全文（可整体落盘）+ flows 设计稿（命中时）+（缺失时）全局篇全文 + 待确认点/遗留风险。**待确认点与风险不进 docs/**——由主会话按「决策与风险处理」逐条处置：能自主定的直接定并记台账（理由+回退），业务规则/产品语义开放点等确实必须用户拍的汇总问清；进入编码前每条都必须已处置，不留无人管的条目。

**图谱投喂（CRG 已接入项目，派 architect 前主会话先跑）**：项目 `.claude/rules/code-exploration.md` 存在（repo_root 速查表）→ 主会话先 ToolSearch 载入 `mcp__code-review-graph` 工具（deferred 不在直接可调列表，`select:` 工具名），跑 `get_minimal_context_tool(task="<specId> 技术方案", repo_root=...)` + `detect_changes_tool(repo_root=...)`，结果摘要 + repo_root 随 prompt 传给 architect——图谱先行，不空手 Grep。未接入项目按 agent 侧降级走，不阻塞。

### 2. 主会话落盘

- **spec 全文 → 项目文档库 `docs/spec/story-<specId>.md`**（读 .claude/rules/docs-convention.md 决定落点，缺失 fallback `.claude/specs/<specId>/spec.md`）——技术 spec 是文档资产（spec 合规门对照基准），**必须落盘，不是可选项**
- **知识产物同批落盘（spec 是交付件不是沉淀，与 spec 同批落、不排期）**：architect 返回的领域模型 → 项目地图声明的域知识载体（`docs/domain/` 等）、契约设计期全文 → 契约载体（`docs/services/` 或等价）、数据模型知识文档 → 数据模型载体（`docs/data-model/` 或等价；DDL 全文走工程侧）——落点以 `.claude/rules/docs-convention.md`/AGENTS.md 目录段为准（目录未建落盘即建 + README 索引行）；**文件名 = 内容语义**（域/主题/story 标识），禁里程碑/版本标签（`mvp-v1.md` 这类）
- （命中时）flows 设计稿 → `docs/flows/<链路名>.md` + README 索引行（目录未建落盘即建）
- （缺失时）全局篇全文 → `docs/architecture/`（目录未建则首篇落盘即建）
- **待确认点/遗留风险 → `.claude/specs/decisions.md`**（按 specId 分组，一条一行，不进 docs/）——主会话自主决定的记「结论+理由+回退」；要用户拍板的汇总问；拍板后结论折进归属载体（域语义→契约卡片/数据形态→data-model/横切→全局篇或 ADR），台账补一句结论
- 过程产物（tasks/review/test）→ `.claude/specs/<specId>/`（工作空间，不进 docs/）

### 3. 编码：java/python/react/vue-developer（Agent 调，按 --stack）

按 spec 调度 `agile-dev:java-developer` / `agile-dev:python-developer` / `agile-dev:react-developer` / `agile-dev:vue-developer`（后端按项目技术栈选 java/python-developer，前端按 spec 定的栈选 react/vue-developer，可并行）写码：
- 直接改项目代码（其工具含 Edit/Write/Bash，与独立调用一致）
- **图谱投喂**：派工 prompt 带 `repo_root`（速查表）+ 步骤 1 的 `detect_changes` 风险评分——developer Gate2「优先用主会话投喂的评分」要喂得上（子代理调 CRG 要过 deferred 载入 + 权限门，主会话先跑最省）
- **每批按 `tdd:tdd-method` 分层走**：核心逻辑必 test-first（先写失败测试【红】→ 最小实现【绿】→ 重构，留红-绿证据）；胶水/CRUD/接口/UI 可 code-first（事后补测试过变异检查，留测试证据）。改动清单含每批测试证据
- 每批跑各自 Gate（`java:java-coding-style` 的 java-gates / `python:python-quality-gates` 的 Gate1-4 / `react:react-coding-method` 的 react-gates / `vue:vue-coding-method` 的 vue-gates），踩坑即返工
- **每批性能影响评估必做**：按各栈核心 skill 的「性能影响评估」节过三/四问并留结论（无 / 有已处理 / 待确认）；判定为「有」加载对应性能 skill（java-performance-coding / vue-performance / vercel-react-best-practices:react-best-practices / python 数据访问·异步）处理
- 返回：改动清单（文件:行 + 改了什么 + 每批红-绿证据 + 每批性能评估结论）

主会话记 `.claude/specs/<specId>/tasks.md`（任务分解 + 改动清单）。

### 4. 两段式评审门（独立会话，顺序不可倒）

先 spec 合规、后工程质量——合规没过，质量评审是白做（要删的功能审得再好也得删）：

**4a. product-spec-reviewer 合规门（Agent 调 agile-dev:product-spec-reviewer）**

投喂：需规 story + 技术 spec（docs/spec/story-<specId>.md）全文 + 编码改动清单（不让 agent 自己找文件，见执行规则 6）。产出 Missing / Extra / Deviation 三张清单，结论 **FAIL** → 把清单喂回对应 developer 返工（补漏/删多余/改走样）→ **重审**（重审只核上轮问题点 + 抽查修复未引入新 Extra）。PASS 才进 4b。落 `.claude/specs/<specId>/check_reports/spec-review.md`。同一合规问题返工重审最多 **3 轮**，仍 FAIL 停下问用户（多半是 spec 内部矛盾或方案要重议，不是改代码能解）。

**4b. code-reviewer 质量门（Agent 调 agile-dev:code-reviewer）**

投喂：diff/改动文件 + `detect_changes` 风险评分（CRG 可查时主会话先跑，与步骤 1 同源）+ 相关 spec 节选。审 diff → PASS / block（问题清单带 文件:行 + 为什么 + 改法）。审查含**测试质量检查**（对照 `tdd:tdd-method` 的 writing-good-tests：测试命名破坏、断言真行为、无镜像断言/变化探测器、非事后补测凑数）。**block** → 把问题清单喂回对应 developer 返工 → 重审。**重审收敛**：只核上轮问题点修复验证 + 新增 diff，不重复报已报问题（pre-existing 存量问题单列不计入）；同一段代码审改最多 **3 轮**，仍 block 停下问用户，不无限烧轮次。落 `.claude/specs/<specId>/check_reports/code-review.md`。

### 5. devops-engineer：部署/健康（--skip-deploy 跳过）

调 `agile-dev:devops-engineer` 部署 + 环境健康验证（服务起没起 / 端口通不通 / 依赖连没连上 / 健康检查端点过没过），返回健康证据。不落盘（或记运维摘要到 check_reports/）。

### 6. qa：AC 覆盖核对（质量门）

调 `agile-dev:qa` 逐条 AC 核对覆盖 / 设计用例 / 跑项目 Gate4（命令以项目 `.claude/rules/verification-gates.md` 为准，如 pytest）。Gate4 全绿才允许交付。**spec 有性能目标或改动命中热点路径时补 Gate5**：qa 先载 `performance:performance-testing`（k6 负载 / 判定 / 基线），再按触达面载栈专项（`java:java-performance-testing` / `python:python-performance-testing` / `performance:web-performance-testing` / `db:db-performance-testing`），结果带环境/数据量/场景；工具或环境不可用如实标未验证，不伪造。主会话落 `.claude/specs/<specId>/test-coverage.md`。

### 7. 测试补全（--test 时；不带跳过）

默认链止于步骤 6——缺口如实报、不落码（行/分支覆盖率债指路 `autotest:autotest-loop` 补测闭环，与本步互不替代）。带 `--test` 则补**业务面向测试层**，三棒闭环：

1. **qa 补测设计**：步骤 6 的 qa 派工在 --test 时即声明**补测模式**——AC 覆盖核对与补测设计一轮产出（不必两轮派工）：按类型分层设计——**单元测试**（基础设施 utils 纯逻辑，对照 `autotest:pytest-unit-test`；Java 侧对照 `java:junit`；Python 后端侧对照 `python:python-testing`）、**接口测试**（pytest AO 四层，对照 `autotest:pytest-api-autotest` 八步推导；多请求业务流程用 BDD 风格场景测试）、**UI 测试**（playwright，对照 `autotest:playwright-ui-autotest`）、**BDD e2e**（pytest-bdd，跨步骤业务流程，先过其适用边界）。范围以 spec 触达面为界（本单新增/改动的 API、页面、业务流程、基础设施工具），AC 缺口并入；不适用类型如实标注跳过原因（纯后端 spec 不硬凑 UI 用例）。每条用例给全前置数据/步骤/断言。
2. **qa 落码 + 自验（同一 agent 会话继续）**：设计定稿随即落码——复用既有 AO/Service/Factory/Model，缺基建按 `autotest:pytest-api-autotest` dev-workflow「搭四层基建」模板补；逐条对照设计断言意图实现，Allure 装饰齐；自验 `py_compile` + `pytest --collect-only`，可本地跑通的跑通（不凭感觉凑码——落码对照 case-design 模板与断言纪律）。qa 的 Write 被拒 → 返回代码内容，主会话落盘（同执行规则 4）。
3. **Gate4 收口**：qa 跑 pytest（含新落码用例）收结果——断言失败对照设计意图自修，**3 轮上限**仍红停下问用户；接口/UI 测试需服务在跑（--skip-deploy 且环境起不来则如实标 pending，不造假绿）；Gate4 全绿才算闭合。

补测设计 / 实现清单 / Gate4 结论由主会话追加到 `.claude/specs/<specId>/test-coverage.md`（「测试补全」节）。

### 8. 输出交付汇总

**状态回写 + 现场清理 + 任务结项 + 知识沉淀判断（收尾固定步骤，未做不算交付）**：

- **回写需求状态**：按本轮产物推导并回写 epic `_index.md` 三态——编码已动 → 「实现中」；product-spec-reviewer PASS + code-reviewer PASS（block 已清）+ qa Gate4 全绿 + test-coverage.md 落盘 → 「已实现」。状态锚定客观事实，原状态留 git 历史；项目无 requirements 体系则跳过。
- **现场清理**：清点本轮产出的废弃物，列清单征用户确认后清理——未进最终 diff 的调试/试验文件与临时脚本、备份副本、被替换的旧版 spec 附录或作废段落、方案调整后已失准的过期文档。代码废弃物可借 CRG 影响面 / LSP 未引用检测辅助识别，文档废弃物对照最终 spec 逐段核。先列后删（删除是敏感操作），拿不准是否废弃的列待确认点，不擅自删；无废弃物也显式记一行「无清理项」。
- **产物退役仪式（知识库防污染收尾，与现场清理并行）**：①**过程态出 docs**——待确认处置/批次计划/决策前调研基线从知识文档清出或删（git 留底），知识文档零「待确认」字样；**台账对账**——`.claude/specs/decisions.md` 中本 specId 的条目逐条核：已拍板的折进归属载体（域语义→契约语义卡片/数据形态→data-model 决策节/横切→全局篇或 ADR）后补一句结论，仍未决的产品级开放题转 `docs/backlog/`、实现细节级删；②**flows 校准**——本轮触达的链路设计稿按码校准（类名/配置/分支核对）翻「已校准（日期）」，欠账链路在交付汇总显式列出；③**契约蒸馏**——实现后字段级以代码/OpenAPI 为准，本轮触达的契约文档瘦身（规则见 `java:java-api-design` 契约产出物组织节）；④**取舍理由蒸馏**——spec 里值得长期记的取舍按去向分账落位（规约同 agile-docs-layout「技术 spec 产出规约」技术决策节）；⑤**知识库正向对账**——本轮产出该沉的知识（决策/概念/领域规则/机制详设/契约/数据结构）逐项核已落归属载体（分流判据同 agile-docs-layout「产出按载体分流」），锁在 spec/全局篇单体里的搬移归位、「本文件已承担后续补产」式排期承诺不认，地图声明了却空转的知识目录如实列出。仪式各项无涉及也显式记一行，不静默跳过。
- **任务结项**：

```bash
echo "ainmm-task-register end <specId>"
```

- **知识沉淀判断（Self-Improving 收尾）**：用 Skill 工具加载 `ainmm:ainmm-self-improving`（MANDATORY——不凭记忆），**素材两路汇总判定**——①各角色 agent 报告的「学习事件候选」固定末节（agent 定义已强制，报告缺该节按 Red Flags 退回重报）；②你自己在编排全程的第一手观察（用户对编排的纠正、门控轮次与返工升级原因、Gate 报错与证伪路径、技术决策依据）。按五类学习事件（correction / refuted 全量沉淀、verified 过判据宁缺毋滥、insufficient / outdated 照 skill 判据）+ 重复操作识别（固定 ≥3 步、跨会话重复的流程）判定——有则主会话落既有载体（项目 memory / known-bad-patterns / `.claude/todo/<YYYYMMDD>-<slug>.md`（日期在前），落点路由照 skill，零新载体）；无则在交付汇总记一行「本轮无沉淀项」（显式记录，不静默跳过）。skill 未装/加载被拒 → 按上列事件形状执行并列为待确认点，不冒充已加载。项目 `.claude/rules/collaboration-contract.md` 的 SOP ⑧ 有项目特化约定则从之（存在则读；缺失如实标「项目未 init，建议先跑 /ainmm:initialize」，不阻塞）。

各阶段结论（前置校验/补审 verdict（若有）、spec 就绪、product-spec-reviewer / code-reviewer / qa 的 verdict、Gate5 性能结论（触发时））+ 补测结果（--test 时：各类型补测条数 / 闭合轮次 / 不适用类型及原因）+ 落盘路径清单（区分文档库 / 工作空间）+ 沉淀结果（沉淀项落点 / 「本轮无沉淀项」）+ **决策与风险（自主 N / 待你确认 M / 遗留 K）**——待你确认逐条列（问题 + 为什么必须你定 + 建议），自主决定逐条列（结论 + 理由 + 回退），遗留风险逐条列（风险 + 影响 + 回退），并给台账路径 `.claude/specs/decisions.md`；**M>0 时明确「停在这里等你拍板」，不说已交付**。**每个变更附一行「如何回退」**（revert 提交 / 关 flag / 回滚 migration，一句话可执行——说不出怎么回退的变更不交付）。

**风险分级人审（按改动内容定档，不按提出人）**：自动化门全绿后按改动触达面定档——

- **敏感路径（必须用户确认后才算交付）**：支付/资金、鉴权/权限、文件上传、外部系统调用、DB 结构变更（migration）、CI/发布配置、依赖升级、删改既有公共 API（八类敏感面，与 code-reviewer 的 security 必载清单同一份定义、改一处两处同步）；
- **低风险（门全绿即过，汇总告知）**：纯新增文件、文案/样式、配置新增、内部工具调整。

敏感路径改动即使全绿也**停下来等用户拍板**，不默认放行。

## 决策与风险处理（每次 Agent 返回后必做）

子代理只负责报待确认点/遗留风险（按「问题｜为什么需要决策｜建议（含推荐）｜回退」给，缺决策要素退回重报），**决策由主会话做**（默认自主决策，但要求可见、可追溯；用户可随时改口径/叫停）：

- **能自主决定的** → 直接定，记一行到 `.claude/specs/decisions.md`（按 specId 分组）：`- 决定：<结论>（理由：<一句>；回退：<一句>）`
- **需要用户拍板的** → 一次汇总问清（不逐条打断）；敏感/不可逆项（支付/资金、鉴权/权限、DB migration、依赖升级、删改公共 API、部署/删除）必须问，不默认放行。
- **遗留风险** → 记一行：`- 风险：<一句>（影响：<面>；回退：<一句>）`，交付汇总里告知。
- **有确实需要用户拍板且未解决的项** → 不宣称交付；汇总单列「待你确认」并说明为什么必须你定。其余能自主定的主会话直接定、不阻塞。用户明确说「按你的建议走」→ 按建议执行，记一行「用户授权」。
- 台账保持简短：一条一行，不写长篇；已拍板项补一句结论即可。

## 执行规则

1. **门控顺序**：前置校验不过（需规未过评审）不进技术方案；product-spec-reviewer FAIL 返工重审；code-reviewer block 返工重审；qa Gate4 不绿不交付；有性能目标时 Gate5 未过（或未验证且无正当原因）不交付。
2. **审查独立**：product-spec-reviewer / code-reviewer 独立会话，不共享编码者上下文。
3. **落盘分两路**：需规 + 技术 spec（必产）/呈现详设（按需附录）→ 项目文档库（docs/requirements、docs/spec）；过程产物（tasks/review/test）→ `.claude/specs/<specId>/`。落盘内容里引用项目内文件的路径一律**相对项目根**（agent 稿带绝对路径的落盘前改写——文档进 git、跨机器可读）。
4. **权限兜底**：dev 角色直接写码；若遇 subagent 的 Write/Edit 权限被拒，改为主会话落盘（agent 返回代码内容，主会话应用）。
5. **不臆造**：需规找不到 / 落点约定缺失 → 问用户。臆造的需规源头会让 spec→编码→测试建在错误地基上，越往下游返工越贵（阶段越深，返工要重跑的门越多）。
6. **上下文投喂**：调度 subagent 时，主会话预先提取该阶段需要的材料**全文随 prompt 传入**（需规 story、技术 spec、任务分解、上轮审查清单、CRG 图谱查询结果——repo_root + detect_changes 评分），不让 subagent 自己满盘找文件——找不到/找错版本是返工主源；文件路径只作补充索引。
7. **返工闭环**：评审发现问题 → 喂回**同一个** developer 修（不是换人/不是主会话顺手修）→ 原审查 agent **重审**——跳过重审等于没审。**3 轮上限**：同一问题审改 3 轮仍不过 → 停下问用户（多半方案要重议），不开第 4 轮。**判例记录（评审 eval 埋点，不阻塞）**：重审通过后在对应 check_reports 末尾追加「判例记录」小节，本轮每个 finding 一行：摘要 + 处置（修复后通过 / push back 成立 / 存疑未决）+ 轮次——这是评审 eval 集的原始样本（修复后通过=正样本，push back 成立=噪音负样本），被动积累，供 reviewer skill/prompt 变更后回放对比。
8. **补测闭环（--test）**：qa 一体补测（设计+落码+自验），Gate4 红了对照设计意图自修，3 轮上限仍红停下问用户；范围以 spec 触达面为界，不适用类型如实标注不硬凑；补测全程遵循 `autotest:autotest-loop` 机制（必载必循：缺口判层入双链口径 unit-/autotest-、ROI 四区排队、验收过防退化门）；覆盖率数据闭环（.exec→store→analyze）由 loop 机制执行，与本单补测互不阻塞。

### Red Flags（出现即停，纠正后再走）

- 跳过任一段评审（spec 合规或工程质量），或先质量后合规（顺序倒了）
- 评审发现问题未修复就进下一阶段，或「差不多了」放过 spec 合规 FAIL
- developer 自查替代独立评审（两个都要）
- 并行调度多个 developer 改同一模块（冲突）
- subagent 报「找不到需规」却不追问、凭想象继续
- 修复后不重审直接进下一阶段
- 同一问题返工超 3 轮还在烧轮次、不升级问用户
- 敏感路径改动门全绿后不等用户确认就算交付
- 子代理返回的待确认点/遗留风险未逐条处置（漏读、只挑容易的、攒到收尾），或台账有未处置项 / 确实需用户拍板且未解决的项却进下一阶段或宣称交付
- 自主决定没记理由与回退，或交付汇总缺「决策与风险」清单
- 收尾跳过知识沉淀判断（状态回写/结项做了、沉淀没判，或不判就静默略过），或 agent 报告缺「学习事件候选」末节未退回重报
- 收尾跳过现场清理（调试/试验废弃物未清点征确认就交付）
- 收尾跳过产物退役仪式（过程态滞留知识库/pending 未对账清零/flows 欠校准不显式列出/契约文档未蒸馏/正向对账没跑——该沉淀的知识锁在 spec 或单体文件里未搬移归位），或待确认点写进了 docs/ 知识文档
- 架构产出塞单体（技术决策/业务规则/字段级镜像/批次计划混进 spec 或全局架构篇一个文件兜底），或知识文档文件名用里程碑/版本标签（mvp-v1.md、xxx-v2.md 这类）
- `--test` 时补测停在用例设计、不落码就进汇总（补测要真落码过 Gate4），或不适用类型硬凑用例
- qa 落码不加载对应方法论 skill、凭感觉凑码

## 相关

- 角色：`agile-dev:architect`（技术方案）、`java-developer` / `python-developer` / `react-developer` / `vue-developer`（编码）、`product-spec-reviewer`（spec 合规门，两段式第一段）、`code-reviewer`（工程质量门，两段式第二段）、`devops-engineer`（部署/健康）、`qa`（覆盖核对）
- 调研支持：`agile-dev:general-agent`（兜底）——需规已定稿但要先摸清现有代码在哪/怎么串时，可先派它广搜取证，把结论随上下文投喂给 architect（它只调研不判定，架构方案仍归 architect）
- 方法论：`java:java-coding-style`、`python:python-coding-method`、`python:python-quality-gates`、`react:react-coding-method`、`vue:vue-coding-method`、`code-review:code-review-method`、`autotest:pytest-api-autotest`、`tdd:tdd-method`、`autotest:pytest-api-autotest`、`autotest:pytest-bdd`、`autotest:playwright-ui-autotest`（--test 补测用）——dev 角色自行加载；覆盖率债补测走 `autotest:autotest-loop`
- 上游：`/agile-dev:design`（产定稿需规）
- 观测/成熟度：`ainmm:ainmm-guide`、`ainmm:ainmm-observation`（自进化观测报告，不依赖本 skill）
- 知识沉淀：`ainmm:ainmm-self-improving`（收尾五类学习事件提取 + 重复操作识别的判据与落点路由真相源，收尾固定步骤调用）
