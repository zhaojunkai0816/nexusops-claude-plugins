# 插件反模式完整判例（plugin-authoring-pitfalls）

> 本文件是 `.claude/rules/known-bad-patterns.md` 红线层的**完整版**：每条给反例 → 为什么错 → 正例 → 边界，正反成对。
> **不自动加载**（放 `.claude/pitfalls/` 而非 `.claude/rules/`，不占每会话常驻上下文）：写/改 skill·agent·插件文档，或要判断某条边界时，按需 Read 对应章节。
> 条目编号与红线层一一对应；仓库内跨文件引用「反模式 N」即指这里。

## 一、skill 读项目本地 rules（通用方法论 skill 自包含原则）

> 本反模式约束**通用方法论 skill**（java/react/pytest/playwright/code-review/product-design 等）自包含、跨项目通用，不读项目本地 rules。**agile-dev 编排入口（skill）/agent 是例外**——它们不是通用方法论 skill，跑在已被 harness init 的具体项目里，读项目 `.claude/rules/` 拿项目特化的 Gate 命令/陷阱/契约实例化（见末尾例外条款）。

### 反例

```markdown
# 某 skill 的"何时读规则文件"段
本 skill 只给流程。具体规范读项目本地：
- `.claude/rules/known-bad-patterns.md`（先确认存在再读，缺失跳过不凭记忆）
- `.claude/rules/java-*.md`（若有，以项目本地版为准）
```

```yaml
# 某 skill description
description: ...规则细节读项目本地 .claude/rules/requirements-lifecycle.md + cases-e2e.md。
```

### 为什么错

- **通用方法论 skill 的定义就是自包含、跨项目通用**。读项目本地 `.claude/rules/` 就依赖了具体项目——装到没有那些文件的项目，skill 还在试图读不存在的文件，agent 困惑、出错。
- "先确认存在再读，缺失跳过不凭记忆"听起来容错，实则把规则知识从 skill 里掏空了：有文件的项目靠文件、没文件的项目裸跑，质量随机。
- 公共插件（通用 skill）不该假设项目有任何特定文件。项目特化是项目自己的事，不是通用 skill 的事。

### 正例

规则进 **skill 自己的 reference**（同插件内），或引用**我们自己的其他插件 skill**（命名空间名）。项目专属靠 agent 运行时 Grep 看代码现状。

```markdown
# skill 正文：通用规则自包含，细节指自己的 reference
本 skill 给方法论。具体规范查本 skill 的 references/：
- [requirements-lifecycle.md](references/requirements-lifecycle.md) —— 文档体系
- [cases-e2e.md](references/cases-e2e.md) —— 产品视角判例（正例+反例成对）
```

```yaml
# skill description：不提项目本地文件
description: 产品设计方法论：需求优先级决策、产品视角 spec 产出（用户故事+Given-When-Then AC+业务规则+非目标）。当需求拆解/产品设计需要方法论指引时使用。
```

### 引用方向单向：agent → skill，skill 不反向点名消费者（硬规范）

skill（含 references）**禁止**反向引用「谁在用它」——不写「XX agent 加载本 skill」「XX agent 深审时按它执行」这类消费方描述：

- **为什么错**：skill 的定义是通用自包含。写死消费者 = 消费方改名/合并时 skill 跟着改（ui 评审角色两轮更名都牵连过 skill 文案）；装到没有那个 agent 的环境，描述变死引用、误导触发判断。
- **正例**：SKILL.md description 只写自己是什么、何时触发；不写“谁在用它”，也不写归属路由（反模式八）；正文如「本 skill 是 a11y 审查的可执行检查清单（独立可用）」。
- **反例**：SKILL.md 里「agile-dev:uiux-reviewer（a11y 深审模式）跨插件加载的执行清单」「部署执行（查 agile-dev:devops-engineer）」。
- **分工说明的合法位置**：谁加载本 skill 写在**插件 README / plugin.json description**（插件层分工说明，仓库规范允许）；agent 侧自己声明加载哪个 skill（agent → skill 单向）。**同插件例外**：插件内 command↔skill 的装配接线（如 better-project 命令与 better-project:version-management 的「确认后装配」约定）允许在 SKILL.md 一句带过——同插件同版本同发版，不构成跨插件耦合；禁的是跨插件写死消费者。
- **例外**：专门承担跨插件协作契约的 reference 不在此列（如 `better-project:project-knowledge` 的 SKILL.md——其存在意义就是 knowledge↔agile-dev 的落盘交接约定）；观测数据模型里描述事件来源（「agent 调度——agile-dev 编排路径」）属生态事实陈述，允许。

### 引用优先自家收录版 + 命名空间全称（硬规范）

agent/command 引用 skill 时：

- **必须用完整 `插件名:skill名` 命名空间引用**，禁裸插件名——裸名在多 marketplace 环境有歧义，且读者不知道该调插件里的哪个 skill。
- **本 marketplace 已收录同源插件的，必须引用自家收录版**，不引用外部源——同源 skill 装两份 = 双份真相源，自家版随仓库发版可控（vercel-*、ui-ux-pro-max、frontend-design、playwright-cli 等均已收录，引用一律 `插件名:skill名`）。
- **未收录的外部 skill 只能作可选增强**（「已装则载」+ 未装如实标注回退），不得标必载；某外部 skill 成为角色的 MANDATORY 依赖时，先收录进本 marketplace 再引用。
- **正例**：`vercel-composition-patterns:composition-patterns`（已收录 → 自家版 + 命名空间全称）。
- **反例**：裸名 `vercel-composition-patterns`；我们收录了 vercel-react-best-practices 却去引用外部源。

### 项目专属规则怎么办

通用 skill 不读项目本地 rules 文件，靠 **agent 运行时 Grep/Read 看项目代码现状**解决。例：某项目有特殊的错误响应包装类，agent 不读 `.claude/rules/java-error-response-convention.md`，而是 Grep 项目里现有的响应包装类/全局异常处理器，按项目既有模式写。skill 给通用方法论，agent 负责把通用方法论落到具体项目现状。

**对照数据 ≠ 方法论外包**（2026-10-20 补，判 code-review:code-review 读 REVIEW.md 时立的边界）：通用 skill 把项目既有文件当**输入数据**消费不属本反模式——如审查时读项目根 `REVIEW.md`、Grep known-bad-patterns 现状（存在则读、缺失按通用方法论跑、审查后写回）。判据：**拿掉项目文件后 skill 还能不能独立给出完整方法论**——能（方法论与清单自包含，项目文件只是审查对象/对照物，同 AGENTS.md「存在则读」模式）就是对照数据；不能（skill 只给流程、规范内容依赖项目文件）就是方法论外包，打击的是后者。

**读项目 verification-gates 的合规判例**（2026-11-17 skill 全量评审立的边界，2026-11-17 评审中两批代理判定冲突后统一）：通用方法论 skill 读项目 `.claude/rules/verification-gates.md` 拿真实 Gate 命令，**同时满足以下两条才合规，任一不满足即本反模式**：

1. **缺失可退化**：项目无该文件时按通用命令形态执行（兜底在 better-project 插件门禁底稿「各栈命令形态速查」），不空转不臆造——拿掉项目文件后方法论仍完整；
2. **自述自洽**：skill 自身声明了「自包含 / 不读项目本地文件」的，正文不得再写读项目 rules 的路径——声明与行为矛盾本身即违规。实例：java-coding-style 一处声明自包含、另一处写读 verification-gates.md → 判违规整改；react / vue / python 同类写法因有通用兜底且无自相矛盾的声明 → 判合规。

### 例外条款：agile-dev 编排入口（skill）/agent 读项目 rules

agile-dev 编排入口（`/agile-dev:design`、`/agile-dev:director`，skill 形态手动触发）调度下的角色 agent 是**端到端交付编排**，不是通用方法论 skill——它们跑在"已被 `/better-project:project-new` 初始化的具体项目"里，读该项目的 `.claude/rules/` 拿**项目特化的实例化**是合理的（与读 AGENTS.md/MEMORY 同模式）：

- 读 `.claude/rules/verification-gates.md` 拿项目真实 Gate 命令（比 Grep pom.xml 推断准）
- 读 `.claude/rules/known-bad-patterns.md` 拿项目特有陷阱（约定级坑 Grep 代码发现不了——"不该怎么写"在代码里没有反例）
- 读 `.claude/rules/collaboration-contract.md` 拿项目协作契约（纯约定，Grep 代码看不到）

**这不违反自包含**：栈通用方法论（`java:*` / `pytest:*` 等）仍在各栈 skill 的 reference 里（自包含不丢，agent 调 Skill 加载）；**机制类规则**的生成模板——门禁底稿与 known-bad-patterns 骨架在 `better-project` 的 references / assets，collaboration-contract 骨架在 `better-harness:better-project-harness` 的 references——都是 `/better-project:project-new` 的**生成模板**——init 已将其实例化填实到项目 `.claude/rules/`（Gate 命令填真实值、踩坑填项目实情），agile-dev 角色 agent 运行时**只读项目版、不加载项目 Harness 方法论 skill 骨架**（骨架版命令是占位符，双份加载 = 双份真相源）。模式是**"存在则读、缺失如实标待确认（项目未 init，建议先跑 `/better-project:project-new`）、不凭记忆、不阻塞"**——不静默按记忆跑。

> 判据：**通用方法论 skill**（跨项目、装哪都跑）自包含不读项目 rules；**agile-dev 编排入口/agent**（跑在具体项目里、消费该项目 harness init 产物）读项目 rules 拿实例化。两者各司其职。

## 二、skill/agent 硬编码具体项目业务名

### 反例

```javascript
// workflow 脚本里 agent prompt
'你是 product-manager。读 epic-security-management/_index.md',
'读 feature-current-user 两 story：story-view-current-user.md、story-fetch-context-permissions.md',
'把"当前用户信息拉取"+"上下文权限拉取"合并为"我的身份与可见范围"',
```

### 为什么错

把一个具体项目（nexusops 的 epic-security-management）的需求硬编码进公共插件。装到别的项目，这些文件根本不存在，prompt 全是死引用。

### 正例

需求标识从 `$ARGUMENTS`/`args` 传入，agent prompt 只给方法论框架，让 agent 按需 Grep 找项目里的需求源。

```javascript
const specId = args.specId  // 从参数传入，不硬编码
// agent prompt
`你是 product-manager。对需求「${specId}」做产品需求对齐。`,
'按 specId 用 Grep/Read 找项目本地需求源（backlog/requirements 下相关文档）；若主会话已说明需求，按说明做。',
```

## 三、同名 agent 重复定义冲突（误区）

### 反例认知

"agile-dev 有 code-reviewer，官方 feature-dev 也有 code-reviewer，重复了，删一个。"

### 为什么是误区

同名 agent 跨插件靠**命名空间区分**不冲突（`agile-dev:code-reviewer` vs `feature-dev:code-reviewer`）。官方 feature-dev 和 pr-review-toolkit 都有 code-reviewer，共存。删了反而损失——交付入口要自包含（自带 agent），原子插件要独立可调（也带 agent），两者服务不同场景。

### 正例

两边都留，各用命名空间。交付链用 `agile-dev:code-reviewer`；通用独立审查走 `code-review:code-review` skill（该插件纯方法论、刻意不带 agent）——别把「删一个」当成解冲突手段。

## 四、交付链用 workflow 脚本编排（本仓库已放弃 workflow 形态）

### 反例

```javascript
// workflow 脚本编排整个交付链（调度 5 个 agent），命令只触发它
Workflow({ scriptPath: 'delivery.mjs', args: {...} })  // 445 行 mjs 编排一条线性流水线
```

### 为什么错

- **本仓库已放弃 workflow 形态**：交付链本质是线性链路，workflow 的强项是确定性控制流（并行 fan-out、循环、静态 stage），线性链路恰好是它最没发挥的场景。
- 入口 command 编排（主会话调 Agent 工具）更灵活：按复杂度动态调度（PO 当场决定调度几个 PM）、门控失败当场返工/问用户。workflow 是静态的，得写死并行数、跑完再看 return。
- 双份维护：同一批 agent 在 workflow 里调度一遍、在入口 command 里又能调度一遍，改角色分工要动两处。

### 正例

交付链用入口 command（`commands/<name>.md`，仅 `/插件:名` 手动触发，见 `plugin-development.md`）：主会话调 Agent 工具调度角色 agent，阶段门控、产物落盘。参见 `/agile-dev:design`、`/agile-dev:director`。

```markdown
# /agile-dev:director —— 主会话调 Agent 工具顺序调度角色 agent
用 Agent 工具调 agile-dev:architect → 业务规则审查 + 技术方案
门控 PASS 后调 agile-dev:java-developer / react-developer 写码
再调 agile-dev:code-reviewer 自检门，block 返工重审
```

若仍要用 workflow，遵守官方约束：嵌套只能一层，`workflow()` 在 child workflow 里再调 workflow 会 throw；复用 agent（跨插件调 agent 是原生支持）不复用 workflow 脚本。

## 五、skill description 缺触发词

### 反例

```yaml
description: Java 日志规范。
```

### 为什么错

Claude 靠 description 决定何时自动加载 skill。缺触发词（用户会自然说的关键词），Claude 不知道何时该用它，skill 形同虚设。

### 正例

```yaml
description: Java 日志规范。当用户要「打日志、日志级别怎么选、SLF4J、@Slf4j、TraceId/MDC、@OperateLog、日志脱敏」，或提到日志规范、日志分级、链路追踪时使用。
```

把用户会自然说的关键词放进「当用户要…/或提到…」。

## 六、SKILL.md 过长（>500 行）

### 反例

一个 SKILL.md 写了 800 行，所有细节都塞主文件。

### 为什么错

skill 一旦加载，内容全程在上下文，每行都是重复 token 成本。官方建议 <500 行，细节移 reference。

### 正例

SKILL.md 只给方法论骨架（<200 行），详细规范移 `references/*.md`，SKILL.md 里链接指向。Claude 按需读 reference，不一次全加载。

## 七、hook 脚本弹 stderr / 阻塞 Claude

### 反例

```bash
# hook 脚本里向 stderr 打印诊断
echo "[my-plugin] config missing, skipping" >&2
```

### 为什么错

公共插件的 hook 红线：失败/诊断一律静默 exit 0，不弹 stderr、不阻塞 Claude。诊断该留给用户主动调的 command（如 /guardian:status）。

### 正例

hook 绝对静默；诊断逻辑移到独立 command（用户主动调时才输出）。详见 `plugin-development.md` 五、失败静默。

## 八、skill description 写归属路由 / 长否定清单（已废除两段式强制）

> 承接反模式五（缺触发词）。五讲“必须有触发词”；八讲“边界不是路由表”——description 只写能力与正向触发，不写“某个能力归谁”。

### 反例

```yaml
description: Go 并发与生命周期纪律：……当用户要「写 Go 并发、goroutine 泄漏、context 取消」时使用。不要用于：数据访问事务（查 go:go-data-access）、HTTP 中间件与路由（查 go:go-api-design）、通用编码规范（查 go:go-coding-style）、性能压测（查 go:go-performance-profiling）。
```

### 为什么错

- **信息冗余**：目标 skill 的 description 就在同一个 skill 列表里，模型本来就能看到；“归 X”不增加任何新信息。
- **否定不构成过滤器**：把“数据访问 / HTTP 路由”等词写进本 skill 的 description，反而让本 skill 与这些意图共享词汇面，可能拉高误触发。
- **漂移面**：跨引用随改名、拆分、停用悬空；99+ 指针就是 99+ 个维护点。
- **常驻成本**：边界尾巴全量常驻 skill 列表；本仓曾累计约 1.64 万字符。
- **实证**：官方 34 个 skill 归属路由 0 条、37 个 agent 同级归属路由 0 条；本地三臂 A/B/C 126 次真实调用，删指针与删整段边界后触发选择零变化。见 [触发评测](../../docs/topics/20261128-skill-description-trigger-eval.md) 与 [ADR](../../docs/decisions/adr-20261128-skill-description-boundary.md)。

### 正例

```yaml
description: Java 日志规范。当用户要「打日志、日志级别怎么选、SLF4J、@Slf4j、TraceId/MDC、@OperateLog、日志脱敏」，或提到日志规范、日志分级、链路追踪时使用。
```

- 正向触发在前、能力一句话收尾；**不写否定边界与归属路由**；正文只保留执行/安全约束。
- 跨引用只允许两类：顺序/前置状态（`Use AFTER …`）与必须换入口的语义区分（指向具体命令）。
- 路由写编排层：入口 command 正文、agent 派工表。

## 九、反模式/规范条目全强校验，不分级

### 反例

```markdown
# 某 skill 的陷阱清单
本文档所有条目都是必须拦截的硬约束：
- ❌ 不写 xxx（必须）
- ❌ 不写 yyy（必须）
（16 条全标"必须"）
```

### 为什么错

范式过严（全条目强校验）让开发者觉得「用 skill 比手写还累」——业务有点点偏离就要绕，落地率下降。文章教训：「严」和「好用」冲突，需要持续微调。

### 正例

按严重度分级，P0 拦截、P1 提醒、P2 review 建议：

```markdown
## 陷阱分级
- **P0（必须拦截）**：绕过网关直连后端端口、Node 直推 GUI —— 不知道就会写错且后果重，放 known-bad-patterns 红线（自动加载）
- **P1（提醒不强拦）**：日志不打 TraceId、对象映射手写 —— 该注意但不致命，放完整清单（按需读）
- **P2（仅 review 建议）**：命名倾向、注释风格 —— review 检查项
```

分级粒度随观测数据微调（`better-project:observation` 报告反馈：过严降使用率、过松漏拦截）。

### 机检边界

机检只判事实，不判语感。风格类规则（粗体比例、emoji、破折号、表格单格、伪标题、标题字数、正文体量）不进硬门，交 `better-harness:better-writing` 与组件评审。官方语料是文风基线；规则大面积报官方语料 ERROR 时，按团队偏好降 WARN 或删除。

## 十、生成文档引用项目内文件用绝对路径或不可跳转的行内代码

### 反例

agent 写 spec / 审查报告 / memory / 知识文档时，把工具输出里的路径原样照抄进文档：

```markdown
详见 /Users/zhangsan/Code/nexusops/src/main/java/com/x/OrderService.java:42
```

路径写对了（相对项目根），但包成行内代码——文档里只有一段等宽文本，点不动：

```markdown
关联：`docs/spec/feature-order.md`、`docs/domain/order.md`
```

### 为什么错

绝对路径：文档进了 git，换一台机器 / 换一个克隆位置，所有路径死链。而且这条 agent 不会自己想到，必须在产文档的 agent/command 里显式写明。

行内代码包路径：相对路径本身没错，但引用不能跳转——读者要手动复制、拼目录、再找文件。文档里的文件引用是路标，路标不可点击等于没写。agent 默认把路径当「标识符」包反引号，不显式要求链接就会产出这种形态。

### 正例

引用项目内已存在文件一律 **markdown 相对链接**，链接目标相对当前文档（markdown 语义），链接文本保留项目根相对路径方便阅读：

```markdown
- 关联：[`docs/spec/feature-order.md`](../spec/feature-order.md)、[`docs/domain/order.md`](../domain/order.md)
- 证据：[`src/main/java/com/x/OrderService.java:42`](../../src/main/java/com/x/OrderService.java#L42)
```

在产文档的 agent/command 里显式写明这条约束（知识库正文审计的 inline-path 候选会标出路径形态行内代码，判据见 `better-project:project-knowledge` 的 prose-audit）。

**行内代码仍用于**：代码标识符、接口名、命令、目录（`docs/spec/`）、不存在的示例占位（`story-<标识>.md`）。**仓库外/环境专属路径不受限**：`.mcp.json` 的 command（MCP spawn PATH 坑）、CRG `repo_root` 传参、服务器部署路径、sibling 仓机器位置——那些本来就是机器本地实情，绝对才是对的。

### 边界：AI 加载内容不按本条

SKILL.md、references、commands、agents 的读者是模型，不是点击者。引用写法：

- 行内代码路径加决策点触发句，例如「需要完整字段表时读 `references/frontmatter.md`」。
- 入口（SKILL.md / command / agent）指向 reference，单向可达；reference 不互链、不回指 SKILL.md。
- 跨插件引用写 `插件:skill` 行内代码。
- 两边都要指向对方时，选一个 owner，另一边只留单向指针；共享内容抽到公共 reference。

官方语料 248 个 md 只有 34 条内部 Markdown 链接、0 双向；本仓按官方实践走。

### 链接方向：单向无环

站内引用是一张有向无环图，不是关系网。三类合法方向：

- 入口到细节：SKILL.md / command / agent 指向 reference。
- 消费者到 owner：引用共享契约的一方指向 owner。
- 索引到页面：README / docs 索引指向页面。

反例：

- A 的 reference 写「详见 B」，B 的 reference 写「详见 A」——双向绑定。
- A 指向 B、B 指向 C、C 指向 A——三个互指，谁都不是 owner。
- reference 回指自身 SKILL.md，入口又链向该 reference，形成回环。

正例：

- A 和 B 都需要同一段契约：抽到 `references/contract.md`，A、B 都单向指向它。
- 两边都要提对方：选 owner 写事实，另一边写一句文字「由 X 负责」，不加链接。
- 文档：story 指向 feature 基线或需规，单向追溯；基线不反向挂 story。

处理顺序：先判事实归谁，再删非 owner 一侧的回链；共享内容抽公共 owner；只保留导航需求时，由索引单向指向页面。

---

## 十一、skill 落地不接线（有内容、交付链没人加载）

### 反例

```markdown
# 新 skill（如 java:java-api-doc）写完了：@Tag/@Operation/@Schema 纪律三处齐备
# 但交付链两端都没接：
#   java-developer 装配清单 —— 没有它（写接口层时永远不加载）
#   code-reviewer 审查对照 —— 没有它（漏标了门禁也拦不住）
# 结果：生成代码裸奔没 @Schema，纪律形同虚设
```

### 为什么错

skill description 的触发词只管**主会话自动触发**；角色 agent 是 subagent，不共享主会话的自动触发，只按自己定义里的装配清单用 Skill 工具加载——清单里没有 = 交付链上永远不可达（除非用户恰好说出触发词）。「内容写了」≠「会被读到」。2026-10-31 实证：@Schema 纪律三处齐备（专项 skill + 核心 skill Gate 自检 + reference 铁律），生成代码仍裸奔，根因就是 java-developer / code-reviewer 两端都没接 `java:java-api-doc`。

### 正例

新 skill 落地时同步检查两端接线：

- **生产端**：哪个角色 agent 干这活？把 skill 加进它的必载/按需清单（带触发判定：什么批次加载，如「凡落接口层即载，不等用户提『文档』」）。
- **审查端**：纪律类 skill 对应的审查门（code-reviewer 等）加对照条目——开发端漏了审查端要能拦住（两道门独立，别指望一道）。
- **中继可达**：自包含方法论 skill 经核心 skill 的规则来源索引中继也算接线（如 java-coding-style 规则来源列全插件专项），但中继 ≤ 一跳，别指望三级传递。
- **判定要不要接**：工具型/直驱型不接——用户主动调的（/better-project:project-new）、事件驱动的（incident）、主会话 paths 自动触发已覆盖的（python-quality-gates）、vendored 家族靠自身 description 触发的（ui-ux-pro-max 子 skill）。判据：**交付链角色干活时需要这份纪律吗？** 需要就必须出现在某个消费 agent 的装配清单或核心 skill 索引里。

---

## 十二、插件文案与具体项目关联（来源归属 / 项目文档锚点）

### 反例

```yaml
# plugin.json description / SKILL.md description
description: Python 编码规范 skill：……（……，提炼自 bosssoft-autotest 格式化实践）。
```

```markdown
<!-- SKILL.md 正文 / 插件 README -->
素材提炼自 nexusops-base 15 个模块的装配实践（含踩坑）。
素材提炼自团队 base 库装配模块族的实践（含踩坑）。 ← 泛化到团队同样错：归属句该删，不是换词
技术锚点见本仓库 `docs/requirements/epic-project-task-ledger/_index.md`。
## 三、base 依赖处理（项目若有 nexusops-base）
```

### 为什么错

- **marketplace 插件是团队公共资产，装进哪个项目就该像为哪个项目而生**。文案写「提炼自 XX 项目」= 主动声明与某项目绑定：装到别的项目的用户看到无关项目名只会困惑；项目改名/下线，插件文案变死关联，还得回头清插件。
- 来源归属对用户没有信息价值——用户要的是「这条规范管什么、何时触发」，不是「从哪提炼的」。**正确动作是整句删除，不是换词泛化**——「提炼自团队实践」同样无价值（「团队实践」不构成任何信息，句子还在占上下文）。溯源价值进 git commit message 与 `docs/topics/` 笔记（仓库文档层），不进插件文案。
- 与反模式二分工：二管**行为层**硬编码项目业务名（prompt/脚本里写死 epic/story 文件名）；本条管**文案层**的项目来源归属与项目文档锚点——不写死行为，也会让插件显得「属于某个项目」。

### 正例

- 来源归属整句删除：正文直接从「本 skill 讲…怎么写」开始，不写从哪提炼——项目名、团队泛化都删。
- 技术锚点指向自家插件/skill：「技术锚点见 `better-project:observation`」，不指向任何项目的文档库路径。
- 条件关联用泛称保留价值：「项目若有团队 base 库」而非「项目若有 nexusops-base」——条件结构留着（存在则用、缺失跳过），具体库名不进插件。
- 机器/环境专属配置示例不受限（承接反模式十仓库外路径豁免）：CRG yaml 示例里的 repo 清单、`.mcp.json` command 绝对路径——那是环境实情，不是项目归属。

### 边界

- 团队/组织名作语境合法（「nexusops 团队网络环境惯例」），但「提炼自 …」归属句式一律不出现。**外部开源/官方文档的借鉴引用只放插件 README**（尊重开源）：「借鉴 AINMM 框架」+文章链接、「流程借鉴 CodeBuddy」这类外部上游引用——**description（plugin.json/marketplace/SKILL.md frontmatter）不写**，描述是触发面，归属字样是纯污染。
- `docs/` 参考文章（docs/references、第三方源码参考等本地资料）不在此列——参考资料本来就该如实标注来源。

---

## 十三、skill 文档内嵌完整脚本（可执行逻辑该是文件不是文档段）

### 反例

````markdown
### 四类文件判别脚本

```bash
python3 - <<'EOF'
import re, pathlib
d = pathlib.Path('src/main/resources/db/migration')
（……40 行完整脚本……）
EOF
```

````

### 为什么错

- reference 一加载，脚本全文跟着进上下文——每次调用都重复烧 token，而脚本本可以是磁盘上读一次就够的文件。
- 脚本写文档里 = LLM 每次照文档现敲 heredoc，易抄错、无法单测、出参不稳定；逻辑改了文档跟着改，双份维护。
- 脚本是**可执行资产**（可测试、可复用、出参可契约化），不是文档里的代码段。

### 正例

脚本落 skill 的 `scripts/`（随插件分发），文档只写**怎么调 + 出参长什么样 + 退出码**：

````markdown
### 四类文件判别

```bash
python3 <skill目录>/scripts/classify_migrations.py src/main/resources/db/migration
```

- 出参：四段清单（版本化/Repeatable/callback/散落）+ `!! 版本冲突` 行
- 退出码：0 正常 / 2 冲突需人工裁决
````

（实例：`java:flyway-consolidate` 的 `scripts/classify_migrations.py`、`scripts/table_migration_map.py`、`scripts/replay_verify.py`——文档三行，逻辑全在文件里。）

### 边界

- **模板即产物豁免**：代码段若「执行者是人拿去改、不是 agent 当场跑」（产物模板，如 devops `deploy-script-templates.md` 部署脚本、java 各 `-templates.md`、db 回滚脚本模板——参数占位、配纪律说明），可留文档；**agent 执行的流程脚本才落 `scripts/`**。判据一句话：谁执行——人适配 = 模板留文档，agent 跑 = 逻辑进脚本文件。
- 收录插件（有 upstream.json）内容禁改，本条不适用。

---

## 十四、必读内容强拆 reference（薄壳 skill / reference 无人点开）

> 三种表现同源：必读/高频内容放错了层——拆分依据本该是条件性（只有部分触发场景才读），它们违反了它。

### 变体 A：单场景 skill 为分而分

#### 反例

一个单用途 skill（一个场景、一条流程），SKILL.md 五步流程每步都写「详见 references/playbook.md」——而 playbook 装的是推导规则/命令/模板这类**不读就干不了活**的操作细节。

#### 为什么错

- reference 的价值是**按需加载**：只有「部分触发场景才需要」的内容拆出去才省 token。必经路径的内容拆出去，AI 每次触发仍必读它——多一次 Read 往返 + 链接跳转间接层，总 token 反而更多，纯开销。
- 「篇幅长了就拆 reference」是把篇幅当拆分依据的误解：拆分依据是**条件性**，不是行数。为分而分 = 假模块化。

#### 正例

- 单场景 skill：流程 + 操作细节 + 命令 + 模板全在 SKILL.md 本体（总行数 <500 即可，如 `java:flyway-consolidate`）。
- 真正适合 reference 的：条件性分支内容（多数触发用不到，如 a11y 的读屏走查只在深审模式用）、多场景各取所需的大规范（java-coding-style 按主题分文件按需读）。
- 判据一句话：**这个文件会被每次触发都读吗？** 会 → 合并进本体；只有部分场景读 → 才值得 reference。

#### 边界

- 与上一条不矛盾：长正文拆出去的是**条件性细节**；本条管「必读细节也拆」。拆分与否只看内容是否条件性，不看行数。
- scripts/ 不受本条影响（反模式十三）：脚本是磁盘资产不进上下文，与文档分合无关。

### 变体 B：薄壳 SKILL.md，reference 没人点开

#### 反例

```markdown
# 某 skill 正文（全文只有流程步骤名）
1. 打开 references/checklist.md 逐条核。
2. 按 references/report-template.md 出报告。
```

`checklist.md` 装的是判定阈值、必查项、分级规则——不读就无法产出；正文只有步骤名，没有判定标准。更隐蔽的形态：reference 只在文末「references 清单」列文件名，流程正文里没有任何加载触发。

#### 为什么错

- 渐进加载的前提是模型会打开 reference；正文不给触发条件，模型常按流程走完就交——reference 等于没写，必读内容被藏起来。
- 薄壳正文没有可判定的产出标准，模型只能自由发挥；阈值/模板/判据这些**核心可交付物**不是「条件性细节」，不该下沉。
- 与变体 A 的区别：A 是「拆了但每次必读，纯开销」；B 是「拆了且没人读，能力直接丢失」。

#### 正例

- SKILL.md 本体保留：主流程 + 判定标准/阈值/分级 + 交付物骨架 + 关键命令；reference 只放部分场景才需要的扩展（完整长清单、大模板、栈专属细节）。
- 每个 reference 链接放在**决策点**，写清触发与反触发：「设计 schema 前必读 X；只做迁移、不动 schema 时不读」。
- 判据：拿掉 references 后，SKILL.md 仍能正确完成核心任务；reference 只做细化，不承载唯一版本的标准。
- reference 不得是孤儿：`references/` 下每个文件必须能从 SKILL.md 链达（直接链接，或经已链达的 reference 一跳）；机检 `repo-skill-reference-linked`（ERROR）。

#### 边界

- 真正的大清单（如 243 行 WCAG 清单）可以放 reference，但 SKILL.md 必须在流程步骤里点名「审查时必须打开」，不能只在文末列一行。
- 收录插件（upstream.json）内容禁改，机检跳过；发现孤儿 reference 记给上游，不在本仓改。

### 变体 C：高频小 reference 拆过细（tdd green-strategies 判例）

#### 反例

tdd 把 GREEN 三策略表、RED 失败三分类、临时实现交接规则、判例拆进 `references/green-strategies.md`——**66 行小文件被正文引用 4 次**（「选用判据见 green-strategies 一」「失败三分类判定见 green-strategies 四」「临时实现见 green-strategies 三」），每次红绿循环都可能要跳这个文件：主场景高频内容被当成了条件性内容。

#### 为什么错

- 拆分的合法依据是**条件性**；高频引用 = 条件性失效。小文件本身 <100 行，读入成本低于跳转往返成本，拆出去是纯开销。
- 判据两问：单份 <100 行吗？正文引用 ≥3 处吗？——双占即并回正文（合并后 <500 行仍安全）。粒度参照：superpowers 原版 TDD 正文 330 行只配 1 份 reference；官方 plugin-dev references 单份 400-900 行——主流粒度远比 66 行粗。

#### 正例

- 三策略表、失败三分类、临时实现规则并回 tdd SKILL.md 对应节（132→175 行），删该文件、引用跳转清零。
- 相邻场景的小文件对可合并：同一条工作流的两段（构建+评测、选型+编排）各 100 行上下，合并成一份 200-250 行（skill-design references 6→4 份），跳转次数减半。

#### 边界

- 大文件（>200 行）被高频引用不适用本条——那是变体 B（决策点触发写法问题）。
- 条件性真实的小文件（仅 opt-in 模式才读的协议文件）不并。

---

## 十五、正文写死环境专属命令流水线（可变量进文档）

### 反例

```bash
# SKILL.md 正文整段写死 MySQL 回放验证流水线
docker run -d --name mig-replay-old -e MYSQL_ROOT_PASSWORD=replay -p 33061:3306 mysql:8.0
docker exec mig-replay-old mysqldump --no-data --compact ... | grep -v 'AUTO_INCREMENT=' | sed ... > /tmp/old.sql
diff /tmp/old.sql /tmp/new.sql && echo SCHEMA-EQUAL
（……十几行 docker/mysqldump/sed 流水线……）
```

### 为什么错

- 命令流水线是**环境可变量**：换 PG/Oracle、无 docker、端口被占，整段作废——写进每次必载的正文 = 大概率错误知识常驻上下文。
- 十几行命令里不变的只有几行方法论（双库回放→dump→归一化→diff），命令本体占的 token 全是为可变量付的。

### 正例

不变量与可变量分离：**方法论（引擎无关）留正文**，可变执行参数化进 `scripts/`（引擎为参数），文档只写调用+出参+退出码；脚本不覆盖的引擎按方法论现生成命令。

```bash
python3 <skill目录>/scripts/replay_verify.py --engine mysql --old-dir <旧目录> --new-dir <新目录>
```

判据一句话：**这段命令在所有目标环境都成立吗？** 不成立 → 方法论与执行分离，别把可变量写进正文。（实例：`java:flyway-consolidate` 的 `replay_verify.py --engine mysql|pg`，正文 12 行替代原 40 行命令。）

### 边界

- 与十三分工：十三管形式（逻辑该是脚本文件不是文档段）；本条管内容（写死的流水线含环境可变量——即使已放进脚本，引擎等维度也必须参数化，不能写死）。
- 与反模式十互补：十说仓库外/环境专属路径「绝对才是对的」——那指配置示例记录机器实情；本条管 skill 正文教条（skill 跨项目通用，正文只能装不变量）。
- 参数化模板与单行示例豁免：`${VAR}` 占位的产物模板（devops 部署/Dockerfile 模板类）、带占位符的单行示例（`curl -s http://localhost:<port>` 健康探测）不是「写死流水线」——打击的是整段无可适配点的可执行流水线。

---

## 十六、skill/agent 规定目录结构硬套自造体系（feature-first 反模式）

### 反例

```markdown
# 某前端 skill 的目录组织段
## 一、feature-based 组织

按业务 feature 而非技术类型组织代码：feature 内自含其页面、组件、API、类型。
src/features/<domain>/{pages,components,api.ts,types.ts}
（并断言 views/ 是 Vue CLI 遗留、pages/ 是文件路由约定，都不是架构）
```

### 为什么错

- **违反生态与框架约定**：Vue 项目页面惯例是 `views/`，React/TS 是 `pages/`；Umi（`src/pages/`）、Next（`app/`）、Nuxt（`pages/`）的路由目录是框架契约。插件硬推 `features/` = 在开发者心智和框架契约之外造第二套体系。
- **两套域划分**：文件路由框架下路由目录本身就是页面边界，再建平行的 `src/features/` 树，路由与实现脱节，改一个业务要跨两棵树找。
- **共享无处安放**：自造体系常把共享挤进 feature 内部或另开 `shared/`；而生态惯例本来就是「页面目录 + 顶层共享层（components/api/hooks/stores/utils）」——顶层共享目录是常规，不是缺陷。
- **目录组织是项目特化**：通用 skill 只该给判定原则（页面放哪、共享何时提升），不能一刀切规定目录名；名字按生态/框架/项目现状定。
- 实证：`/better-project:project-new` 按该段落盘，页面被初始化到 `features/` 下，与 Vue `views/`、React `pages/` 惯例冲突，直接判为反模式。

### 正例

页面按生态/框架约定放，页面专属就近、跨域共享才提顶层：

```
# Vue（Vite）
src/views/<domain>/<Page>.vue
src/views/<domain>/{components,api.ts,composables.ts,types.ts}   # 页面域私有
src/{components,api,composables,stores,utils,types}/             # 跨域共享层

# React/TS（Vite）
src/pages/<domain>/<Page>.tsx
src/pages/<domain>/{components,api.ts,hooks.ts,types.ts}         # 页面域私有
src/{components,api,hooks,stores,utils,types}/                   # 跨域共享层
```

- 判定口诀：只有本业务域用 → 留页面域目录；≥2 个业务域共用 → 提顶层共享层。复用事后确认，不预判。
- 文件路由框架（Umi `src/pages/`、Next `app/`、Nuxt `pages/`）沿用其路由目录，域名目录就地组织，不另建 `views/` / `features/` 并行体系。
- 目录细节按项目既有（Grep 现状）；skill 只给原则与默认骨架，不发明体系。

### 边界

- 打击的是**通用 skill 硬推自造目录体系**，不是禁止按域组织。页面域目录内就近放私有代码（`views/<domain>/components/`）是生态常规，允许且推荐。
- 框架/项目已有约定时跟随现状；只在无约定（Vite SPA 新建项目）时给默认骨架（Vue `views/`、React `pages/` + 顶层共享层）。
- 与反模式二分工：二管业务名硬编码；本条管目录体系与生态/框架约定冲突。

---

## 十七、文档堆料塞表格（monster cell / 索引层复述明细）

> 本反模式管**仓库与插件的文档层**（根 README / 插件 README / marketplace.json 与 plugin.json description）：文档要简洁、切中要点、易阅读。与反模式十二分工：十二管文案里**不该出现什么**（来源归属/项目锚点），本条管**该装多少**——堆料本身也是反模式。

### 反例

```markdown
| 插件 | agent | skills / references |
| --- | --- | --- |
| [java](plugins/java/) | （规范 skill + lint hook） | ddd-architecture（+ mybatis-plus ref）+ java-coding-style（+ …ref——控制流结构与分支密度：三轴复杂度预算（嵌套深度/圈复杂度/重复模式）+ 五手法（卫语句/提取降维/表驱动…））+ java-autoconfigure（…装配姿势三档（默认/惰性/@Enable）…）（……一格 2000+ 字，整份组件清单塞进一个表格 cell） |
| [agile-dev](plugins/agile-dev/) | **交付命令**：/director（智能调度总入口：…升格全链门控——agent 嵌套调度子代理不可用…）/ /design（…质量五维含业务规则四查+规范质检…）…（一行塞一整条流水线说明，表格当文章写） |
```

（变体：说明列塞配置路径/规则清单/安装命令；表格中间插空行把一张表截成两截；cell 里堆「84 风格/192 配色/19 条规则」式数字明细；marketplace 描述写成千字组件清单。）

### 为什么错

- **表格是扫视结构**：每格 10 秒内读完才有意义。塞千字长文后列对齐失效、渲染成一堵字墙，读者「不知道咋看」——可读性成本直接转嫁给每个读者。
- **索引层复述明细 = 双份真相源**：根 README cell 写一遍组件清单、插件 README 再写一遍，必漂移（增删不同步的实证已发生）。
- **易变数字会腐烂**：规则条数/风格数/组件数堆在文档里，上游一升级全成错信息。

### 正例

**文档分层，索引层只做索引**：

- `marketplace.json`：**一句话说明**（是什么 → 管什么 → 分工边界，≤150 字），点插件名跳插件 README 看明细。
- **插件 README**：组件清单/配置格式/规则明细/安装——明细的承载层。
- **SKILL.md / references**：方法论正文。

```markdown
| 插件 | 形态 | 说明 |
| --- | --- | --- |
| [java](plugins/java/) | skill + lint hook | Java 后端编码规范 skill 集：DDD 分层/校验/日志/…/性能取证 + PostToolUse lint hook 两档分流。由 agile-dev 开发 agent 加载 |
```

- **流程性内容用列表不用表格**：命令说明/步骤链路是线性文本，用列表小节分段读；表格只留给真正的多对象对照（如收录表「插件 | 上游 | 说明」）。
- **表格里只放不腐烂的事实**：上游署名/license（收录表上游列）合法；易变数字明细沉到插件 README。
- 长文档开头加**「怎么读这份文档」导航**（找插件/装更新/理解设计各跳哪节），胜过大段背景铺陈。

### 判据

一句话：**这个格子/这段话读者 10 秒能读完吗？** 读不完 → 明细下沉到对应 README、索引层放链接。写索引层时先问「读者在这里要做什么决定」——只服务「用哪个插件/怎么装」，服务不了的信息链出去。

---

## 十八、插件内容混入暂缓/不确定/预研（讨论内容该进 docs/）

### 反例

```markdown
# plugins/better-project/skills/project-scaffold/references/java.md
## 五、大版本迁移预研（暂缓，生态就绪再动）
> 结论：当前基线留在旧版本……但部分按需依赖未跟上，迁移需专项排期。
- 待生态就绪再动
- 某依赖可能可用，需实测
```

```toml
# 插件模板
"pytest-bdd>=8.1,<9",   # 9.x 仍太新，暂不跟进
"pytest-check>=2.10,<3", # 3.x 仍太新，暂不跟进
```

### 为什么错

- **插件是分发给所有项目/agent 的执行依据，必须直接可信、可直接照做**。写「暂缓 / 待定 / 待实测 / 可能可用 / 仍太新」，执行者无法判断到底按什么做——到底是现在能用，还是不能用？
- 这些是**团队讨论过程与决策理由**，会随讨论变化，写进插件就随插件版本分发、还容易和基线漂移（今天暂缓、明天启用，插件文档两处不同步）。
- 与反模式十二（文案不写来源归属）同源：插件文案只对「使用者怎么用」负责，不对「我们讨论过什么」负责。

### 正例

**执行内容进插件，讨论内容进 `docs/`**：

- 插件 reference 只写**选定基线 + 怎么用**。某项暂不升级就只写当前 pin，不加「暂不跟进」注释：`"pytest-bdd>=8.1,<9"`。
- 兼容性预研、迁移路线、暂缓原因、EOL 时间线、候选替代方案 → `docs/topics/<主题>.md`（如 `docs/topics/20261106-java-boot4-migration-readiness.md`），并在 `docs/README.md` 索引登记。
- 插件与 docs **不互相引用**：插件不链仓库内 docs（装到别的项目是死链），docs 可以引用插件基线作为「现状」。

### 判据

一句话：**这段话是执行者照着做的，还是团队讨论用的？** 执行 → 插件；讨论/不确定/待定 → `docs/`。插件里出现「暂缓 / 待确认 / 待实测 / 可能 / 预研」就该挪走。

---

## 十九、skill description 写成一大段或工作流总结（长触发词表 + 长「不要用于」+ 步骤摘要）

### 反例

```yaml
description: 某方法论：A、B、C、D、E、F、G……当用户要「触发1、触发2、触发3、触发4、触发5、触发6、触发7、触发8、触发9、触发10」，或提到……时使用。不要用于：X（用 skill-a）、Y（用 skill-b）、Z（用 skill-c）、W（用 skill-d）、V（用 skill-e）。
```

### 为什么错

- **description 每轮都在上下文**（skill 列表），不是加载后才付费；长触发词表 + 长负向清单持续占 token，还稀释真正的关键触发词。
- Claude Code 对 `description` + `when_to_use` 合计有 **1,536 字符截断**；把关键用例放后面 = 被截掉 = 永远不会触发。
- skill 列表还有**总预算**（默认上下文窗口的 1%）；全量加载超出时，从调用最少的 skill 开始删描述——关键用例不前置，会先被裁掉。
- **写工作流 = 送走正文**：description 里写步骤/编排，agent 可能直接按 description 执行、不再读 SKILL.md，正文的约束、反例、验证步骤全部失效。判例：`Use when executing plans - dispatches subagent per task with code review between tasks`（流程型 → 走捷径）vs `Use when executing implementation plans with independent tasks in the current session`（只写触发 → 会读正文）。
- 官方写法：plugin description 35–405 字符，多数一句话；skill description 多数 400–900 字符，第三人称「This skill should be used when the user asks to …」，正向触发短语在前，最后一句概括能力；**不堆几十个触发词 + 一长串「不要用于」**。
- 把工作流写进 description 还有额外风险：agent 可能照 description 走捷径、跳过正文（见 `better-harness:better-skill` 的 `team-authoring-criteria.md`「description 硬口径」）。

### 正例

```yaml
description: 本 skill 用于<能力一句话>。当用户要<关键用例1>、<关键用例2>、<关键用例3>，或提到<关键触发词>时使用。
```

- 关键用例/正向触发放最前；**不写否定边界**（内容放正文），不写归属路由（反模式八）。
- 官方硬限：`description` 单独 1–1024 字符；Claude Code 中与 `when_to_use` 合计 1,536 字符截断。不设固定字符 KPI——复杂编排 skill 可以更长，判据仍是关键用例前置、无工作流总结、无长负向清单。
- `when_to_use` 是 Claude Code 扩展字段，跨工具分发时 description 仍须独立成立。

### 边界

- 操作型 skill（跑脚本/发通知/部署）触发率与 description 质量无关，价值在内容，用显式命令/点名承载（见 `better-harness:better-skill` 的 `team-authoring-criteria.md`「description 硬口径」）。
- 官方 400–900 是观察值不是硬上限；判据是「关键用例在前、无工作流总结、无长负向清单」，不是逐字卡数字。

### 判据

一句话：**删掉一半触发词和负向清单，关键场景还能被正确触发吗？** 能 → 删；不能 → 把关键用例前移，详细边界移正文。

---

## 二十、正文写成文字墙（长块 + 嵌套括号 + 标题当句子）

### 反例

```markdown
- **文档落点对账**：AGENTS.md「目录结构」段的目录清单与 `docs/` 实际结构对账——新增目录但 AGENTS.md 没更新、或 AGENTS.md 列的目录在 `docs/` 不存在 → 漂移，用扫到的现状回填（多模块形态——multi 工作区/monorepo——集中根 docs/；模块目录按需薄建（含 monorepo 模块级 AGENTS.md（仅用户确认后建）））……
```

（实测 1816 字一条；同文件另有 5 条 >500 字。变体：整段用 `；` 串 6 个条件、标题写成 60 字句子、连续三段「**加粗编号**：」当标题。）

### 为什么错

- **单块承载多个决策点**：模型容易只执行主干、丢掉尾部限定；限定语归属在括号套破折号后无法可靠解析。
- **渲染层是字墙**：一段 1000 字在终端/网页都是十几行连续文本，读者（人和 AI 复核者）无法扫视。
- **标题不承担结构**：长句标题 + 正文继续展开，等于没有目录；多级标题本可以把长内容切成可跳读的小节。
- 换行与列表是免费的；不拆只是「一次写完整」的惯性，没有任何收益（拆分按动作或决策点边界，同一决策点拆成碎条就并回）。

### 正例

```markdown
### 文档落点对账

- **对账对象**：AGENTS.md「目录结构」段 ↔ `docs/` 实际目录。
- **漂移判定**：新增目录未登记，或登记目录不存在。
- **回填方式**：用扫描到的现状回填，不凭记忆。
- **多模块形态**：知识库集中根 `docs/`，模块目录按需薄建。
```

- 拆分顺序：**拆小节（`###`）→ 拆子列表 → 拆段落**。
- 标题写名词短语（≤20 字），不写句子、不带句号。
- 列举逐条独立取用的才列表，连贯并列留段落（碎片律查 `better-harness:better-writing` 的 `operational-writing.md`「列表的拆和并」）；条件分叉用缩进子项；嵌套全角括号能改写就改写，不为过检硬拆。
- 机检：只判结构事实（标题跳级、围栏、编号、引用解析）；块长、括号、标题字数只报计数，不判 PASS/FAIL。

### 边界

- 代码块、表格、frontmatter、URL 不受字数限制；表格单格优先装短语，reference 矩阵允许长格。
- 单条引文/命令示例可以长；判据是「是否承载多个决策点」，不是逐字卡字数。
- 收敛目标是可读，不是把一句话硬拆成三行；拆完仍是同一决策点就合并。
- 对向红线（为过检拆碎）：条目长度与分号不机检（语感判据归 `better-harness:better-writing` 的 `operational-writing.md`「列表的拆和并」）；带正反两面的判据写一条（如「退出 0 才算过；超限退 1」），拆成两条半句条目丢判定语义，伪列表机检 WARN 会提示并回。
- 官方语料是文风基线；块长 500 字、标题 50 字、括号深度都按语感判，不设硬门。

### 判据

一句话：**读者能在 10 秒内扫完这一块并说出它要求做什么吗？** 不能 → 拆小节或拆子项。

---

## 二十一、command 正文写跨入口边界矩阵

### 反例

```markdown
## 何时用 / 边界

| 入口 | 管什么 | 不管什么 |
| --- | --- | --- |
| `/better-project:knowledge organize`（本命令） | 知识库内容质量…… | 生命周期去留（→ clean）、纯增量漂移（→ update） |
| `/better-project:project-sync` | 增量漂移、索引、链接…… | 内容深度重写 |
| `/better-project:project-sync` | 老项目一次性结构收敛…… | 单篇内容深度 |
| `/better-project:knowledge curate` | 该不该留、该归谁…… | 新增/改写内容 |
```

（同一张矩阵在 organize / curate / update 三个 command 正文各写一遍；无任何机检保证一致。）

### 为什么错

- **机制错配**：description 的触发措辞只作用于 skill 自动触发（反模式八）；command 只能 `/` 手动触发，正文矩阵管不住任何触发行为。
- **n² 复制**：每个命令描述其他 3-4 个命令的职责，改一处要同步 3-4 个文件，必漂移。
- **上下文成本**：执行本命令的模型被塞入无关命令的能力清单，对完成任务零收益。
- **description 已有一份**：命令菜单里的触发摘要才是选择入口时需要的那一份。

### 正例

```markdown
## 不做（转交）

- 生命周期去留（该不该留、该归谁）→ `/better-project:knowledge curate`
- 纯机械增量漂移（索引/链接）→ `/better-project:project-sync`
```

- 正文只留**可执行的重定向句**，一行一个去向。
- 命令族的分工总览只写一处（插件 README 的命令表）；description 只写触发与一句必要区分。
- 边界矩阵属语义判断，交组件评审，不机检。

### 边界

- 「定位与边界」里描述**本命令自己做/不做**（如 eval 的「不做：不自动删改」）合法，不在禁止范围。
- 单个重定向句（「漂移交 update」）合法；被禁的是成表、成段地描述其他命令的能力。

### 判据

一句话：**删掉这张表，本命令还能正常执行吗？** 能 → 删，分工写进 description 与插件 README。

---

## 二十二、reference 按章节平铺（一个文件服务五种工作流）

### 反例

```text
skills/<skill>/references/
└── methodology.md   # 423 行、12 个 H2：
    # 分流矩阵 / 沉淀三问 / 文档写法 / 知识组织 / 知识地图 /
    # 反向填实 / 回源 / 保鲜 / 配置计划 / 检索协议 / 深度契约
```

（写文档的人被迫加载后端部署流程；查知识的人被迫加载 SOP 写法；`/better-project:knowledge organize` 只为读深度契约也要读全篇。）

### 为什么错

- **加载成本按最宽消费者计**：reference 是按需加载的，但一个文件只能整体加载。混装后每次加载都付全量 token。
- **导航失效**：12 个并列 H2 没有主次，读者不知道从哪读起；节号引用（「第 9 节」）一旦拆文件全部失效。
- **修改耦合**：改部署流程和改写文档写法落在同一文件，diff 互相干扰，评审也要读无关内容。

### 正例

按**消费者**拆，不按章节拆：

```text
skills/project-knowledge/references/content.md    # 写作主干：分流 / 沉淀 / 写法 / 回源
skills/project-knowledge/references/structure.md  # 结构 / 多模块落位 / 需求流目录
skills/project-knowledge/references/audit.md      # 保鲜 + 深度契约 + 审计
```

- 每个 SKILL.md 开头写清边界与兄弟 skill，核心方法论留在本文件。
- 跨 skill 引用写完整 `插件:skill` + 节名，不写「第 N 节」。
- 共用基础（分流矩阵、写法）留在对应 skill 主干，不复制到分册。

### 边界

- 同一工作流的流程 + 细节 + 模板不拆（条件性不是行数）。
- 文件 <200 行且只有一个消费者时不拆；拆开只增加跳转成本。

### 判据

一句话：**这类消费者需要读另一类的内容吗？** 不需要 → 拆。

---

## 二十三、配置 schema 抄多份（模板 / 命令 / 方法论各一份）

### 反例

同一份 `nexusops.knowledge` 字段表同时存在于三处：

```text
project.example.yaml        # schema + 占位符（真相源）
commands/<cmd>.md           # 完整字段表（消费方）
skills/<skill>/SKILL.md     # 又一份完整表 + yaml 示例
```

（改一个字段要同步三处；yaml 示例是模板副本，必然漂移。）

### 为什么错

- **schema 是契约，不是内容**：模板定义可配置面，命令定义读取语义，方法论讲「怎么写知识」——三者职责不同，字段表只属于前两者。
- **复制即漂移**：三份表没有机检保证一致，和命令边界表同一类问题。
- **误导读者**：方法论里出现 `batch_size` / `depth_threshold` 这类运行参数，读者会以为写作时要关心它们。

### 正例

- `project.example.yaml`：唯一 schema 真相源（字段 + 注释 + 占位符）。
- 消费方命令：只写它读哪些键、缺省值、如何解释。
- 方法论：只写「配置如何影响方法论」的三项（如写作引导 / 目标文档计划 / 模块卡范围），其余一行指针。
- README：只给入口链接，不复制字段表。

### 边界

- 外部工具原生配置（MCP `.mcp.json`、CRG 配置）不纳入统一，各自文档各自写。
- 示例片段可保留，但必须是模板的**引用**而非副本；模板变更时同步。

### 判据

一句话：**这份字段表删掉后，读者能从别处找到它吗？** 能 → 删，留指针。

---

## 二十四、用户可见文本堆内部代号（读者看不懂）

> 规范正文（写法、术语替换、分面要求、验收清单）：[`docs/topics/20261120-user-facing-text.md`](../../docs/topics/20261120-user-facing-text.md)。

用户看得见的文本分两类：**直接显示**（deny reason、stderr、状态行、toast、面板、command/agent 的汇报、报告）与**注入给模型**（`additionalContext`，模型可能转述）。两类都要先说人话；直接显示类零内部代号。

### 反例一：hook 弹窗以内部档位开头

```text
guardian 失败循环提醒（W，非阻塞）：同一失败已连续 3 次。
```

**为什么错**：`W`、`非阻塞` 是给维护者看的实现属性；用户不知道 W 是什么，也不关心阻不阻塞。第一句没有告诉他发生了什么、该做什么。

**正例**：

```text
同一个操作已经连续失败 3 次。先停下同向重试：写下已验证/已排除的内容，再换一个方向。
```

**边界**：`additionalContext` 里模型执行所需的命令/变量可保留，但句首必须是同一句人话结论，去掉装饰性档位。

### 反例二：把环境变量直接甩给用户

```text
② project.local.yaml 调大 RETRY_LIMIT；③ RETRY_ALERT_MODE=quiet 降为提醒档。
```

**为什么错**：用户要的是「怎么让这个提示别再出现」，不是变量名清单。

**正例**：

```text
可选：回一条消息让本会话继续；在 project.local.yaml 把上限调大；或先分批提交已改文件。
```

**边界**：当这条文本是给模型执行时，变量名保留在动作句里（「在 project.local.yaml 把上限调大（RETRY_LIMIT）」），不要单独裸列。

### 反例三：工具输出用团队黑话当标题

```text
java lint 红线（必须修复）：2 条
lint：命中 1 处红线、1 处提醒（检查 7 个文件）。
[ERROR] / [MISS] / [WARN]
```

**为什么错**：`红线`、`命中`、`挡位徽章` 是团队内部词；用户只知道「有问题要修」或「只是建议」。

**正例**：

```text
Java 检查发现 2 个必须修复的问题：
lint：发现 1 个必须修复的问题、1 条建议修复的提示（检查 7 个文件）。
[FAIL] / [WARN]
```

**边界**：机器可解析的行格式（`[ERROR]\tfile:line: [规则ID] 提示`）是契约时不要改；改摘要行与人类可读标题即可。规则 ID 可留在行内供 `explain` 查询。

### 反例四：交付汇总让模型照抄流程黑话

```text
按棒次序给——各阶段 verdict（含 Gate6 结果与敏感单元 self-audit 记录）、SKIP...
决策与风险（自主 N / 待你确认 M / 遗留 K）
```

**为什么错**：模型会照抄模板词，用户读到「Gate6」「verdict」「SKIP」「M>0」，不知道交付到底能不能用。

**正例**：

```text
先给结论（做了什么、结果如何），再给可复核的证据，再列没做或跳过的项与原因，最后列需要你拍板的事。
每一步的结果（通过 / 返工 / 跳过；含 AC 样例变异结果与敏感单元自审记录）。
决策与风险（自主决定 N 项 / 待你确认 M 项 / 遗留风险 K 项）。
```

**边界**：命令正文其余部分（给模型看的执行细节）可保留内部阶段名；只约束「对用户怎么说」与汇总模板。

### 反例五：报告从机器细节开始

```text
REPORT.md：范围与覆盖 → 发现总览 → 分级发现 → needs-runtime → 覆盖缺口 → 结论
```

**为什么错**：用户打开报告先看到范围和计数，要翻到末尾才知道「能不能上线、最该先修什么」。

**正例**：报告开头先写 3–5 行：

```text
结论：不建议现在上线。最高风险 3 条：…
建议下一步：先修 A、B，再跑一次运行时验证。
（以下为范围、分级发现与证据明细）
```

**边界**：证据表、规则 ID、`file:line` 不删，放摘要之后；摘要不得改变原有判定。

### 反例六：状态看板用英文徽章与内部字段

```text
[MISS] bin-node: node 不在 PATH
doctor：存在缺失项，见上方 [MISS]。
where=guardian
```

**正例**：

```text
STATUS  DETAIL
FAIL    node 不在 PATH
[FAIL] 检查未通过：有必需项缺失，见上方 STATUS 为 FAIL 的条目。
来源：guardian
```

**边界**：JSON 输出字段名（`id` / `status` / `path`）是机器契约，不改；只改 text 展示层。

### 反例七：评审结论把内部枚举当人话

```text
四仓都判 request_changes，没有 critical，不需要 block 发布
```

**为什么错**：`request_changes` / `critical` / `block` 是审查流程的内部枚举；用户不知道 request_changes 是什么，也分不清「没有 critical、不 block」到底能不能发布。

**正例**：

```text
四个仓库暂时都不能合并：都还有要改的问题，但没有必须先修才能发布的严重问题；修完各处列出的问题再合并。
```

**边界**：报告的技术结论字段可保留枚举；摘要首句、聊天汇报与多仓汇总必须用结果语言。同类映射：approve → 可以合并，request_changes → 先修完再合并，block → 现在不能合并；critical / important / suggestion → 必须修 / 继续前修 / 可以后修。

### 判据

一句话：**把这段文本给一个没读过插件源码的同事看，他能否在 10 秒内说出「发生了什么、我该做什么」？** 不能 → 改成结果语言。

## 二十五、上下文载体卫生（双写 / 路径噪音 / 记忆规则 / 日期）

### 反例一：AGENTS.md 与 rules 双写

- ❌ AGENTS.md「禁止事项」写「commit 禁夹带无关改动」，`.claude/rules/known-bad-patterns.md` 再写一遍；两处都自动加载。
- ❌ 技术栈/版本在 AGENTS.md 写一遍，规则文件又写「Vue 2.6.14，见 AGENTS.md」——值 + 指针双份。
- ✅ 每条事实只留一个载体：通用红线归 rules，AGENTS.md 只写项目特有红线 + 一行指针；版本事实只写 AGENTS.md，规则文件不重复值。

### 反例二：给自动加载规则写路径

- ❌「以 `.claude/rules/verification-gates.md` 为准（存在则读）」——rules 已自动加载，路径与「读」都是噪音。
- ❌「执行前读项目 `.claude/rules/` 拿项目特化」——主会话已加载，重复指令只增加 token。
- ❌ 在 README/agent 里长篇写「执行 agent 读 AGENTS.md/MEMORY + 项目 rules 拿项目特化」——一句「加载项目 rules」带过，加载细节是 harness 的事。
- ✅「项目真实 Gate 命令优先（项目规则自动加载，未定义按通用形态）」；只有非自动加载载体（`.claude/pitfalls/`、`docs/`）才写路径。

### 反例三：为本地记忆单独建 rule

- ❌ 生成 `.claude/rules/memory-convention.md`：记忆本地 gitignore、不团队共享，却占一条常驻规则。
- ✅ AGENTS.md「记忆」段三行：放哪（`MEMORY.md` + `.claude/memory/`）、团队知识往哪分流（docs/rules/pitfalls）、过时即删。

### 反例四：正文写变更史日期

- ❌「2026-11-05 起 dev 入口退役并入」——git 已有提交时间，living 文档只写现状。
- ✅「技术链入口在 director」；变更史留在 git / ADR / docs 状态段。
- 边界：`adr-YYYYMMDD-*.md` 是 ID 不是变更史；外部文章出处日期、ISO-8601/SQL 格式示例保留。

### 反例五：README / 表格堆明细

- ❌ 一个表格单元格塞 1000 字实现细节，整行无法扫读。
- ✅ 表格只做索引（一句话 + 链接），明细下沉小节或 `references/`。

### 反例六：SKILL.md 内同一规则换词重述（tdd 判例）

- ❌「删就是删」写五遍：铁律节「别留作参考、别改一对测试」→ 常见合理化表「留着当参考」→ 红旗节「以上全部 = 删代码重来」→ 验证清单「勾不全？跳了 TDD，从头来」→ 最终规则块把铁律原文再贴一次。
- ❌ 红旗节三条全是别处子集：「测试一跑就过」RED 验证节已说，「说不出为什么失败」失败三分类已覆盖，「以后再加测试」合理化表首行。
- ❌ 验证清单 10 条逐条映射回正文（分层判据 / GREEN 三策略 / 受影响范围 / 重构触发器 / 收尾硬门），正文讲完再列一份副本。
- ❌ 铁律「没有例外」与分层表「CRUD/接口/UI 可 code-first」字面冲突——模型读到只会二选一：推翻分层，或降权整份文档。
- ✅ 一条规则只写一份，「跳了 TDD → 回铁律重来」并进最相关的验证节一句；清单里独有的落点（交付记录 + 代码注释）并入正文对应段后整节删；铁律补辖域句「辖域 = 分层表判为 test-first 的代码」。

### 为什么错

常驻内容（AGENTS.md / rules / MEMORY.md 索引）每会话都进上下文：双写让同一条过两次；路径复述与变更史日期是模型不需要的噪音；记忆规则把个人态抬成团队制度，增加维护面。表格巨型单元格让索引失去扫读价值，明细也难以定位。文件内同理：正文 + 合理化表 + 红旗 + 验证清单 + 最终规则 = 同一条事实的五个载体，读者每处都要重新判断「这是新信息还是回声」，真判据反而被稀释。

### 正例

- 写前先问：这条事实的唯一载体是谁？其他载体只留指针。
- rules 是机制约束，AGENTS.md 是事实与地图，pitfalls 是按需完整判例，docs 是细节；`SKILL.md` 只留触发与主干，条件细节进 `references/`。
- 同一文件内：一条规则只写一份，收束语（「跳了就从头来」）并进最相关的验证节；删副本前先把副本独有的阈值/落点并回正文。
- 日期只出现在 ID、外部出处与格式示例里。

### 边界

- 子代理上下文不保证自动加载项目规则：agile-dev 角色 agent 的「状态恢复读 `.claude/rules/`」是功能指令，不算路径噪音。
- `.claude/pitfalls/` 与 `docs/` 不自动加载，指向它们的路径必须保留。
- 「写入目标」路径（initialize 生成到哪个文件）是操作事实，保留；删的是「读取/为准」路径。
- **checklist 两种合法形态豁免**（四语料实测与判据三问见 [skill-checklist-forms](../../docs/topics/20261128-skill-checklist-forms.md)）：①**产物验证**（官方 plugin-dev 仅有的两处均此形态）——正文无内联验证时机 + 条目全为可独立观测的产物状态断言（「MCP 配置是合法 JSON」「工具出现在 `/mcp` 输出」）；②**纪律收尾闸门**（superpowers TDD 判例）——skill 的失败模式是「压力大时合理化跳步」的纪律执行类，条目挑最易被跳的环节（过程断言）且配「逐项建 todo 执行」机制句，放宣告完成前。两形态都不占的清单仍是换向复述，删。

### 判据

一句话：**删掉这句话/这条路径/这个日期后，读者仍能通过指针到达同一事实 → 它就是重复或噪音，删。** 文件内没有指针机制——同一规则第二次出现且不带新阈值/落点 → 直接删副本，不留「再强调一次」的豁免。清单三问：条目是产物断言还是过程复述？正文有没有内联验证时机？skill 的失败模式是不是合理化跳步？——形态一占「产物断言 + 无内联」、形态二占「纪律类 + todo 机制」；都不占的清单删。

机检：`nexusops-insight harness`（`/better-harness:harness-optimize` 调用）输出 `always-loaded-duplicate` / `rule-path-noise` / `memory-rule` / `prose-date` / `monster-table-cell` / `summary-duplication`；命中逐条按本节判。

## 二十六、living 文档只写现状（墓碑句 / 填充标签 / 跨插件样板段）

### 反例一：相对旧状态的否定句（墓碑句）

- ❌「性能测试执行者（performance 插件，交付链外独立可调）」——性能验证从 Gate5 移出后，用「链外」描述新位置。
- ❌ ADR：「敏捷团队装配面不引入 debug/incident；交付链不内建」——用否定句记录决策，frontmatter description 读起来像反向清单。
- ❌「initialize 不再装 `.claude/observation/` 脚手架」「原 changelog 能力并入的括注」「全文已抽成真模板，不再内联代码块」。
- ✅「性能测试执行者（`@performance:performance-tester`）」；「敏捷交付链的装配面由交付角色与栈/域 skill 组成；调试与事故响应方法论由独立插件按用户直接调用提供」；「模板在 `nexusops-template-library`」。

### 为什么错

读者没有旧状态，差分只会增加解码成本；跨插件归属一变，否定句就腐化；ADR description 写差分会被索引自动放大；同一句复制进 N 个 agent 还会让改一处变成改 N 处。

### 边界

- skill description 的归属指针不再合法（反模式八）；分工清单只放 README 一处。
- README 的「不归本插件」分工清单合法，但只放 README 一处。
- 迁移指令（旧版文件怎么处理）、外部世界弃用知识（Spring Boot starter 改名、`@Deprecated`）、ADR / topics 状态段合法。
- 「不设大批量门槛」这类当前规则删了会变义，保留。

### 判据

删掉这句话后，文档是否仍完整描述现状？是 → 墓碑，删或改写为「现状 + 归属」。

### 反例二：无信息量的自证标签与填充括号

- ❌「性能测试执行者（performance 插件，独立可调）」——插件名由命名空间给出，`@performance:performance-tester` 已说明可调。
- ❌「攻击性渗透/红队/完整复验归 security:pentester（security 插件，授权三要素门槛）」——前半句重复 `security:pentester`。
- ❌「（`@security:auditor`，只读）」——只读由 `disallowedTools` 与正文「不攻击、不改码」承担。
- ✅「性能测试执行者（`@performance:performance-tester`）」；「项目安全审查 agent（`@security:auditor`）——…；不攻击、不改码」。

### 为什么错

填充标签把真正约束淹没在自证词里；读者无法区分「工具层强制的约束」与「作者顺手的形容词」，复制到 README / 索引后还会放大。

### 边界

角色约束若未被工具层或正文表达，文案里必须保留；面向用户的调用入口（`@plugin:agent`）保留；重复插件名、重复调用形式、重复已声明约束删。

### 判据

删掉括号/标签后，语义与执行约束是否不变？不变 → 删。

### 反例三：同一事实复制进 N 个 agent/skill（跨插件样板段）

- ❌ 10 个 agile-dev agent 各自复制同一段：「`/better-project:project-new` 已把 project-harness 的方法论骨架实例化填实…——不再加载 project-harness skill 骨架（防双份真相源）」。
- ❌ 同一「怎么加载 project-harness」的解释同时出现在 agent 正文与 harness README。
- ✅ 装载规则只在 `plugins/agile-dev/skills/agile-delivery-flow/references/` 一个文件或 README 写一次；agent 只留「机制规则读项目 rules」一句。

### 为什么错

一份事实 N 份副本，改机制要改 N 处，旧措辞残留成墓碑；每个 agent 的常驻 prompt 被跨插件内部实现占位，抢注意力；副本之间会漂移，读者无法判断哪份权威。

### 边界

每个 agent 独立运行时必须成立的短指令（如「加载纪律」「缺失不阻塞」）可保留；判据是角色特有且一两句。通用方法论 skill 的 references 仍按消费者拆分（反模式二十二）；本条针对跨插件样板段，不针对角色专属细节。

### 判据

同一段文字在 ≥3 个 agent/skill 出现 → 找唯一载体，其余改指针或删除。

## 二十七、视觉符号替代文字判定（emoji / ✅❌⚠）

**反例**：

```markdown
| ✅ | 进 GREEN |
| ❌ | 修测试 |
🚀 一键搞定
```

**为什么错**：符号本身不承载足够语义。单独一个 `✅`，读者不知道是「通过」「允许」还是「必填」；装饰性 emoji 增加 token 不增加信息。判定词、状态、动作、后果必须用文字写全。

**正例**：

```markdown
| 缺实现 | ✅ 进 GREEN |
| 测试自身错 | ❌ 修测试 |
✅ **DO:** 用 `.claude/plugin-name.local.md`
❌ **DON'T:** 用不带 `.local` 的 `.md`
```

符号只做二元判定、正反例、必填 / 可选标记；同一文档同一套符号。官方 `plugin-dev` 以 `✅ DO` / `❌ DON'T` 为标准写法。

**边界**（不是违规）：①符号旁始终有文字判定，符号只做视觉辅助；②装饰性 emoji 不做判定用；③产出外观指定与官方快照原样（内容禁改）。机检不拦字符，语义由评审判。

## 二十八、照文档给 command 加 disable-model-invocation（实测连用户菜单一并藏掉）

**反例**：

```yaml
---
description: 智能调度总入口。当用户丢一个任务要一站式从需求做到交付时使用。
disable-model-invocation: true
---
```

依据是官方 skills 文档的调用控制表格（`disable-model-invocation: true` 行写着 You can invoke: Yes），推断「只禁模型、用户照常 `/` 调用」，一次加到全 marketplace 33 个命令上发版。

**为什么错**：文档口径不等于宿主实测。v2.1.332 实测插件命令带该键后，模型 Skill 列表与用户 `/` 菜单同时消失，直接输入 `/插件:命令` 也不可用——手动入口全部失效，只能回退发版。官方表格描述的是意图行为，插件 command 在该版本的实现与之不符；而这次滚动没先在一个命令上加键实测就全量铺开。

**正例**：

```yaml
---
description: 智能调度总入口。当用户丢一个任务要一站式从需求做到交付时使用。
---
```

手动命令 frontmatter 不带该键；模型侧可见的代价用 description 场景词收窄、正文门控兜底。确要控制调用面时，先在单个命令上加键、重启实测 `/` 菜单与直输都可用，再考虑铺开。

**边界**（不是违规）：①skill 载体加该键（官方表格对 skills 成立，仍按「先单点实测再铺开」执行）；②用 `skillOverrides` 在 settings 侧控可见性（不改文件）；③上游版本行为与文档对齐后重新评估加键，评估前以实测为准。

## 二十九、skill 内容压缩（通识 / 尺度 / 结构 / 引用 / 格式 / agent）

> 来源：栈插件整插件压缩试点与多轮校准（vue / python / go / java）。逐条对照，避免同类问题复发；红线判定见规则二十九。

### 内容选择（该不该写）

1. **通识填充**：把模型已知的教科书内容写进 skill（v-if/v-show 判定、computed 缓存、asyncio 事件循环、slog 用法、Pinia 语法）。修法：做删句测试，删掉后模型仍会做对就删。实例：vue-performance 初版约 80% 是通识。
2. **纪律未压缩**：模型知道但压力下会跳过的纪律写成教科书解释。修法：压成一句祈使句并保留后果（async 路径禁同步阻塞；捕获 CancelledError 必须重抛）。判据：删掉后模型会在真实任务里跳过就留，只是解释原理就删。
3. **裁定被稀释**：团队特有决策和陷阱混在通用解释里。修法：裁定单独成条，写清边界和后果（testid 命名、千条级阈值、日志字段白名单）。
4. **越界内容**：写别的域的事（vue-coding-style 里的提交约定）。修法：提交、发版、仓库流程归项目规则或对应插件。
5. **描述目录化**：description 铺能力清单或工作流总结。修法：触发词前置，能力一句概括，不写「不要用于」和归属路由（规则八 / 十九）。
6. **机制叙述与来源声明**：reference 写「本文件是主文 X 层的展开」「提炼自 X」。修法：删；删掉后仍完整描述现状，就是墓碑或机制噪音（规则十二 / 二十六）。

### 压缩尺度（删多少）

7. **压缩过狠**：只留结论句，删掉非显然判断和后果句。实例：vue-performance 初版删分流表、v-for 与 v-if 并用、shallowRef 根因、待确认纪律，被打回。修法：逐句问「删掉后模型会不会做错」，会就留。
8. **骨架与判据错位**：保留通用语法演示骨架，删掉体现团队约定的骨架。修法：骨架只留最小团队形（Pinia 骨架体现异步三态和 readonly 导出；Vitest 骨架用 data-testid 触发，不摸 wrapper.vm 内部）。
9. **后果句丢失**：规则留了，不这样做的后果删了。修法：易错规则旁留一句后果（禁静态 import 进路由表，否则全部页面打进首屏 bundle）。
10. **把行数当拆分轴**：去通识后不足 40 行就并入 hub，条件内容常驻、抢触发。修法：按「每次写该栈是否用到 + 触发词是否与 hub 竞争」判定，行数只作复核提示。

### 结构（怎么拆）

11. **段落墙**：步骤、判据、后果混在一大段。修法：步骤用有序列表，判据用列表，一节只讲一件事；段落只承载因果或条件关系（规则二十）。
12. **拆碎 skill**：通识撑起独立 skill，粒度比用户问题还细。修法：按「用户问题」评估合并，不按主题名合并。
13. **小 reference 高频引用**：不足 100 行却被正文引用 3 次以上。修法：并回正文；条件性真实的模板除外（规则十四）。
14. **互引成环**：A 引 B、B 引 A，或一组 skill 互相点名。修法：hub-satellite 保持单向，hub 做决策表，satellite 只留一句边界（规则一）。
15. **重复指针**：正文同一行多次指向同一目标。修法：留一处。skill 的 reference 索引表、「何时读 reference」、逐决策证据与变更同步清单是导航与映射语义，保留，不按重复处理；agent 正文的核心 skill 加载句是 ZCode 等不支持 frontmatter 预载时的跨工具回退，保留。

### 引用（怎么指）

16. **裸「见 X」**：只写「详见 X」，不要求加载、不说明什么时候读。为什么错：正文引用不会加载目标 skill，裸指针不改变行为。修法：只允许决策点加载、顺序交接、边界排除三类；自动加载 / 触发中的载体已在上下文，不写引用。
17. **内部代号未定义**：Gate3、CRG 这类内部编号或缩写在另一个 skill 裸用。修法：第一次出现时定义，或改成动作语言；跨 skill 使用时尤其要自包含。
18. **reference 回指自身 SKILL.md**：reference 写「主文某节定义 X」或做落点表指回主文。为什么错：读 reference 时主文已在上下文。修法：删回指，判据内联。
19. **自指链接**：链接目标就是文件自身，或族谱合并后旧文件名被批量替换成当前文件名。为什么错：点击原地跳转，链接文字与被指决策还对不上。修法：删链接，保留纯文本旧文件名。
20. **装饰性点名**：只写「由 `插件:skill` 负责」或「见 `插件:skill`」，不给加载动作。为什么错：名字不会触发加载，只占 token。修法：补动作（「加载 `插件:skill` 判 X」）或删。
21. **拷贝件相对链接**：reference 会被原样拷进消费项目，内部却用 `../SKILL.md` 指主文，拷贝后是死链。修法：拷贝件自包含。
22. **引用未说明加载**：「红绿证据按 tdd:tdd」只给名字不给动作。修法：写「加载 tdd:tdd」或删。

### 格式

23. **表格怪物**：单格塞整句或整段。修法：单格只装短语；要写句子就改成小节或列表（规则十七 / 二十）。
24. **视觉符号当指令**：emoji 或对勾、叉号表示判定、状态、步骤。修法：用文字词，对照写「正例」「反例」（规则二十七）。
25. **破折号焊接分句**：正文句子中间用破折号连接分句。修法：换成冒号、句号，或拆成两句；标题分隔符例外（规则二十）。
26. **agent 碎片化与大表格**：标签加清单、无主句、斜杠加号焊接、十几行 skill 大表、自查门复述工作流。为什么错：agent 正文是系统提示，模型要逐句照着执行，碎片和表格让它自己补语义。修法：按官方结构写（角色 / Core Responsibilities / Process / Quality Standards / Output Format / Edge Cases），第二人称完整句子；skill 加载用短段落条件句；自查门只写可观测产物状态。

### 已知执行错误（判例）

- **按行数合并后回退不彻底**：曾把 vue-performance、vue-state-management 按「<40 行」并入 coding-style，hub 从 224 涨到 320 行；回退后栈 skill 仍残留对 project-scaffold / project-harness 的回指，与 standards 形成双向环。修法：栈方法论自包含，编排 skill 单向消费栈 skill。
- **register 来回摆**：先写成「碎」→ 改成「段落墙」→ 再改成「口语」→ 最后才到操作手册口吻。别来回摆，按规则二十九的写法一次到位。

---

> 红线层（会话常驻，只放判定句 + 索引）：[`.claude/rules/known-bad-patterns.md`](../rules/known-bad-patterns.md)。
