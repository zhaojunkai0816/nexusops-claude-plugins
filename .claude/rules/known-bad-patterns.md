# 插件反模式红线（known-bad-patterns）

> **常驻红线层**（会话自动加载）：只放写/改插件时「照着做」的判定句，目标 ≤150 行；与 `plugin-development.md` / `plugin-authoring.md` 互补。**完整判例**（反例 → 为什么错 → 正例 → 边界，正反成对）在 [`.claude/pitfalls/plugin-authoring-pitfalls.md`](../pitfalls/plugin-authoring-pitfalls.md)（不自动加载，写/改 skill·agent·插件文档或判边界时先 Read）。

> Hook 专属反模式（H01–H30）在 [`.claude/pitfalls/hooks-pitfalls.md`](../pitfalls/hooks-pitfalls.md)。**条目编号稳定**：仓库内多文档按「反模式 N」跨文件引用，改编号须全仓同步。

## 一、通用方法论 skill 自包含（P0）

- 通用方法论 skill（java/react/pytest/playwright/code-review/product-design 等）**不读项目本地 `.claude/rules/`**：规则进自己 reference 或引用自家其他插件 skill；项目专属靠 agent 运行时 Grep/Read 代码现状。
- **对照数据 ≠ 方法论外包**：把项目文件当输入数据读（REVIEW.md、Grep 项目现状）不违反。判据：拿掉项目文件后 skill 还能独立给出完整方法论吗——能就对；不能（只剩流程）就错。
- **例外（agile-dev 编排入口/agent）**：可读项目 `.claude/rules/`（verification-gates / known-bad-patterns / collaboration-contract）拿机制实例化——存在则读、缺失如实标待确认（建议先 `/harness:new-project`）、不凭记忆、不阻塞；只读项目版、**不加载 `harness:project-harness` 骨架**（防双份真相源）。
- **引用方向单向 agent → skill**：skill（含 references）不反向点名消费它的 agent/command；分工说明只放插件 README / plugin.json description，description 不写归属路由（反模式八）。同插件 command↔skill 装配接线可一句带过（同版本同发版，不构成跨插件耦合）。
- **引用用完整 `插件名:skill名`**：禁裸插件名；本 marketplace 已收录同源插件的用自家版；未收录外部 skill 只作可选增强（「已装则载」），MANDATORY 依赖先收录再引用。

## 二、不硬编码具体项目业务名（P0）

需求标识从 `$ARGUMENTS`/`args` 传入；agent prompt 只给方法论框架，项目需求源让 agent 运行时 Grep 找。

## 三、同名 agent 跨插件靠命名空间共存（P1）

`agile-dev:code-reviewer` vs `feature-dev:code-reviewer` 不冲突，别把「删一个」当解冲突手段。

## 四、交付链用入口编排，不用 workflow 脚本（P0）

主会话调 Agent 工具调度角色 agent：按复杂度动态调度、门控失败当场返工；workflow 静态、双份维护。入口形态按 `plugin-authoring.md` 现行规定。

## 五、skill description 必须有触发词（P0）

写用户会自然说的关键词（「当用户要…/或提到…」），否则 Claude 不知道该何时加载。

## 六、SKILL.md 不宜过长（P1）

目标 <500 行；超出时把**条件性细节**移 `references/`——不是为分而分（见十四）。

## 七、hook 脚本静默、不阻塞 Claude（P0）

失败/诊断一律静默 exit 0，不弹 stderr、不阻塞 Claude。实现细节（`set -uo pipefail`、`|| true` 兜底、stderr 重定向、curl 超时）见 [`plugin-authoring.md`](plugin-authoring.md) 失败静默节。

## 八、description 只写正向触发，不写否定边界与归属路由（P0）

- description 写能力 + 正向触发；**不写「不要用于」否定边界，也不写「归 X / 查 X」归属指针**——否定在语义匹配里不构成过滤器，归属信息目标 skill 的 description 已在同一列表，重复只增加常驻成本与漂移面。正文只保留执行/安全约束，不写归属路由。
- 跨 skill / agent 引用只允许两类：顺序/前置状态（`Use AFTER …`）与必须换入口的语义区分（指向具体命令）。
- 路由放编排层：入口 command 正文与 agent 派工表选谁、按什么顺序；description 不承载路由表。
- 误触发治理用评测驱动（should-trigger / should-not-trigger 查询集），不预写否定目录；依据见 [触发评测](../../docs/topics/20261128-skill-description-trigger-eval.md)。

## 九、反模式/规范条目分级（P1）

档位按**标准性质**判定，不按检测可数性：字符级 / 结构级事实（合规改写无损信息）一律 **ERROR 拦截**（命中退 1），不存在「提醒 / 建议 / 不全强校验」的降档。**误报用作用域、AST/语义解析、项目配置解决，不靠降档**；标准本身是语感判断的（即使存在可数 proxy，如分号数、条目字数）不得升 ERROR——落 WARN 或不机检，判据交方法论承载（判定口诀：合规改写无损信息才可拦，必须拆结构才合规的不拦）。启发式 WARN 在规则头注释写明为什么无法确定性判定（不放宽标准本身）。

## 十、产文档引用项目内文件用可跳转相对链接（P0）

引用仓库内已存在文件一律 markdown 相对链接——链接目标相对当前文档解析（markdown 语义），链接文本可保留项目根相对路径（如 ``[`docs/spec/x.md`](../spec/x.md)``），禁绝对路径；行内代码只给代码标识符/接口名/命令/目录，包住真实文件路径 = 不可跳转 = 不合格。仓库外/环境专属路径、不存在的示例占位不受限。产文档的 agent/command 必须显式写明这条（`nexusops-knowledge docs check` 的 `docs-file-link` 拦截）。

## 十一、新 skill 落地要接线（P0）

- **生产端**：活由哪个角色 agent 干 → 进它的装配清单（必载/按需 + 触发判定）。
- **审查端**：纪律类 skill 同步进审查门对照条目（两道门独立）。
- **中继 ≤ 一跳**（经核心 skill 索引可达）；工具型/直驱型不接。判据：交付链角色干活时需要这份纪律吗？

## 十二、插件文案不写项目来源归属（P0）

「提炼自 XX」整句删（项目名与「团队实践」泛化都删，删除不是换词）；不写项目文档锚点、不绑定项目专属库名（用「团队 base 库」泛称）。外部开源借鉴只放插件 README，不进 description。

## 十三、可执行脚本落 `scripts/`，不内嵌文档（P0）

文档只写调用方式 + 出参 + 退出码；脚本逻辑进 `scripts/`（随插件分发）。**模板即产物豁免**（人拿去改的产物模板可留文档）；收录插件（upstream.json）禁改。语言选型与跨平台约束见 [`script-conventions.md`](script-conventions.md)。

## 十四、必读内容不拆 reference（薄壳 skill / reference 无人点开）（P1）

- 拆分依据是**条件性**（只有部分触发场景才需要）不是行数；单场景 skill 的流程 + 操作细节 + 命令 + 模板全留 SKILL.md 本体（<500 行）。
- **核心可交付物不能只活在 reference**：SKILL.md 只剩流程壳、判定标准/阈值/模板全在 reference，模型照流程走完不点开 = 必读内容被藏起来；reference 只在**决策点**给加载触发，不能只在文末清单列名字。机检 `repo-skill-reference-linked`（ERROR，references/ 文件必须从 SKILL.md 链达）；完整判例见 pitfalls 十四。
- **高频小 reference 并回正文 / 相邻场景小文件对合并**：阈值与禁忌判据查 `component-craft:component-design` 的「结构与引用」；完整判例见 pitfalls 十四·变体 B/C。

## 十五、正文不写死环境专属命令流水线（P1）

方法论（引擎无关）留正文，可变执行参数化进 `scripts/`（引擎等为参数）；文档只写调用 + 出参 + 退出码。参数化模板与单行示例豁免。

## 十六、目录结构跟随生态/框架约定（P0）

Vue `views/`、React/TS `pages/`、Umi/Next/Nuxt 路由目录；页面域私有代码就近（`views/<domain>/components/`），≥2 业务域共用才提顶层共享层。不硬推 `features/` 等自造体系；仅在无约定时给默认骨架。

## 十七、文档索引层不堆料（P0）

marketplace 与 plugin.json description：一句话说明（是什么 → 管什么 → 分工边界，≤150 字）；表格只做索引（单格 10 秒读不完即 monster cell），流程性内容用列表；明细沉插件 README，表格只放不腐烂事实。

- 插件 README 只描述本插件，不链接其他插件文件；跨插件分工一句话，索引在 marketplace。

## 十八、插件内容只放执行事实，不放讨论（P0）

无「暂缓 / 待定 / 待实测 / 预研 / EOL 讨论」等不确定表述；暂不升级只写当前 pin、不加注释；讨论与迁移路线落 `docs/topics/`，插件与 docs 不互相引用。

## 十九、skill description 短、祈使语气、正向触发在前（P0）

官方三层约束：单条 `description` 1–1024 字符（agentskills.io 硬限）；Claude Code 中 `description` + `when_to_use` 合计 1,536 字符截断；列表默认只用上下文窗口的 1%，超出从最少调用的 skill 删描述。

写法：祈使语气（「用户要…时加载」），正向触发在前，能力至多一句概括、不铺目录式内容清单，触发短语 ≤10、关键词 ≤8。**只写触发，不写工作流总结**——agent 会照 description 直接执行、跳过正文，skill 等于没装。不堆长负向清单；**不写否定边界**（不做什么、换哪个入口放正文），不写归属路由（反模式八）。**不设固定字符 KPI**，按「关键用例前置、无工作流总结、无负向清单」判断；存量按新写/大改顺手收。完整判例见 pitfalls 十九。

## 二十、正文可读性与结构化（P0）

- **单块 ≤500 字**（一个段落或列表项，含续行）；超长拆小节或精简，拆到语义边界为止，禁为过检拆碎。
- **标题**：H1 每篇一个；层级不跳级；写名词短语（目标 ≤20 字、机器上限 50），不写句子、不带句号、不把正文塞标题。
- **列举选型**：逐条独立取用的才列表（步骤/优先级用有序列表），连贯叙述（因果/语序/条件上下文）留段落，两项并列可不列表；拆条判据 = 拆开后各条独立成立，禁为过机检拆分（完整判据查 `component-craft:writing-style` 的「列表的拆和并」）。条件分叉用缩进子项，禁嵌套全角括号；列表层级 ≤3。
- **小节体量**：单个小节直属**段落/引用块** >20 拆子节；叶子小节 >150 行拆文件。子标题下的块不计入父节——容器节有子节不算超标；列表项不计数，长清单按行数与单条长度管。
- 表格只做二维对照、单格 ≤1 句（同十七）；代码块标语言；站内文件用相对链接；加粗不充当标题。机检：`repo-prose-structure` / `repo-command-boundary-matrix`（ERROR）、`repo-prose-layout`（WARN）；消费项目 `docs-prose-structure` / `docs-prose-layout`（CLI ≥ 7.1.0）；完整判例见 pitfalls 二十。
- **md 排版四律**：正文句中破折号焊接分句 = 0（换冒号句号；标题分隔符除外）；粗体 ≤10 处/百正文行；可执行命令/代码判例进代码块，不塞行内反引号；表格单格只装短语。条目长度与分号串联是语感判据，不机检（裁定见 [`docs/decisions/adr-20261206-style-check-boundary.md`](../../docs/decisions/adr-20261206-style-check-boundary.md)）；疑似伪列表（连贯句拆成碎条：项尾接续标点收尾或项首顺序连接词开头，同一列表 ≥2 项命中）机检 WARN（启发式）。基线为官方语料实测（代码块、粗体、破折号），完整判据见 `component-craft:writing-style` 的「机检兜底的硬口径」。

## 二十一、command 正文不写跨入口边界矩阵（P0）

- command 只能 `/` 手动触发，description 里的边界措辞管不住命令选择；skill 侧同样不写归属路由（反模式八）。职责分工写 description 一句 + 插件 README 一处，正文只保留可执行重定向句（「不在本命令做 X → `/plugin:cmd`」），不列其他命令能力矩阵。
- 机检：`repo-command-boundary-matrix`（ERROR）；完整判例见 pitfalls 二十一。

## 二十二、reference 按消费者拆分，不按章节平铺（P1）

- 一个 reference 服务多种互不相干工作流、各取不同章节 → **按消费者拆文件**，每个文件只承载一类工作流；跨文件引用写「文件名 + 节名」，**禁「第 N 节」脆引用**（拆一次全失效）。
- 阈值判据（≥3 工作流、拆后每文件 ≤200 行、reference 表逐文件列「管什么」）查 `component-craft:component-design` 的「结构与引用」；判据一句话：写文档的人需要读后端部署流程吗？不需要就拆。完整判例见 pitfalls 二十二。

## 二十三、配置 schema 只写一处（P0）

- schema 真相源 = `project.example.yaml`；消费方命令只写「它读哪些键、怎么解释」；方法论 / README 不复制字段表与示例 yaml——同一字段表出现两处以上 = 漂移源，第二处起只写一行指针。方法论只写「配置如何影响方法论」，不写运行参数清单。完整判例见 pitfalls 二十三。

## 二十四、用户可见文本说人话（P0）

- 用户可见文本（hook 弹窗 / deny reason / stderr / 状态行 / toast / 汇报 / 报告摘要）第一句说结论，第二句说下一步，不以内部组件名开头；禁裸内部代号（档位 W/B、非阻塞、Gate 编号、规则 ID、脚本名、环境变量、内部枚举、团队缩写），需要指代时换成结果语言，机器细节只留产物文件。评审枚举（approve/request_changes/block、critical/important/suggestion、PASS/FAIL）先翻成人话（可以合并/先修完再合并/现在不能合并），只留技术结论字段。
- 配置项/命令只在「用户可执行的修复」处出现，写成动作句（「在 project.local.yaml 把上限调大」）；`additionalContext` 可保留模型执行所需的命令与变量，但要先给人话结论、去掉装饰性档位。
- 报告先写 3–5 行人话摘要（结论 + 最高风险 + 下一步），表格、规则 ID、证据路径放后半段；翻译只换语言层，不改判定、不隐藏失败。
- 规范正文：[`docs/topics/20261120-user-facing-text.md`](../../docs/topics/20261120-user-facing-text.md)；机检：`repo-user-facing-copy` / `repo-user-facing-verdict`（WARN，启发式：字符串字面量与摘要契约识别）；完整判例见 pitfalls 二十四。

## 二十五、上下文载体卫生（P0/P1）

同一事实在同一加载域只留一份：AGENTS（地图/事实）、rules（约束）、pitfalls（判例）、docs（why/长尾）、skill 与 README（消费面）。完整判据见 `harness:project-harness` 的 `references/collaboration/context-layering.md`。

- **常驻双写（P0）**：AGENTS.md 与 `.claude/rules/` 都自动加载，同一事实写两处 = 每会话过两次；只留一处，另一处写指针、不复述值。
- **文件内不重复自述（P0）**：正文已给判据的 skill，不再用「常见合理化表 / 红旗 / 验证清单 / 最终规则」换词重述同一规则——同一规则全文只写一份，收束语并进最相关的验证节。重复不提升遵守度，只稀释注意力；删副本前先把副本独有的阈值/落点并入正文。判例见 pitfalls 二十五·反例六。
- **checklist 仅两种合法形态（豁免）**：①**产物验证**——正文无内联验证时机、条目全为可独立观测的产物状态断言（官方 plugin-dev 仅有的两处均此形态）；②**纪律收尾闸门**——skill 的失败模式是「压力大时合理化跳步」，条目挑最易被跳的环节（过程断言）且配「逐项建 todo 执行」机制句。两形态都不占的清单是换向复述，删。判据三问与四语料实测见 [skill-checklist-forms](../../docs/topics/20261128-skill-checklist-forms.md)。
- **每会话层只放判定（P0）**：判例、why、长尾下沉 pitfalls / docs / ADR；常驻层只留红线与地图。
- **跨域副本声明投影（P0）**：消费项目看不到本仓文件，插件 README / SKILL 只复制最小集，首行写 `投影：canonical=<相对路径>`，只改正典。
- **其余（P1）**：条件加载按场景用 `paths`（提交/凭据/发版/安全常驻）；执行 skill 只写 canonical 条件句（不复述 rules 条目、不描述加载过程、不写路径噪音）；memory 不单独建 rule（本地不入库，AGENTS 三行说清分流向）；正文不写变更史日期（日期归 git，ADR 文件名 ID、外部出处、格式示例例外）。

## 二十六、living 文档只写现状（P0）

删/迁对象时引用句一并删光，不写「已退役 / 已迁移 /（原 X）」式变更史；判据：删掉该句后文档仍完整描述现状 → 墓碑，直接删。完整判据与红线见 [`decision-hygiene.md`](decision-hygiene.md)。

## 二十七、AI 读物禁视觉符号（P0）

skill / agent / command 正文禁 emoji 与 `✅ ❌ ⚠ ✓ ✗` 等视觉符号当逻辑指令（判定、状态、步骤、必填/禁令）；一律文字词：对照判例用「正例 / 反例」、步骤用「第 N 步」、禁令用「禁」字句。豁免：产出外观指定（「」引号 / 代码块内，如报告模板「⚠ 可能永远不会被触发」）与官方文档快照原样；报告、终端输出等产出端不受限。机检：`plugins/component-craft/scripts/prose-style-check.py`（ERROR，字符集判定）。完整判例见 pitfalls 二十七。

---
**完整判例**：[`.claude/pitfalls/plugin-authoring-pitfalls.md`](../pitfalls/plugin-authoring-pitfalls.md) —— 每条的反例 / 为什么错 / 正例 / 边界成对给出；改具体条目前必读。
