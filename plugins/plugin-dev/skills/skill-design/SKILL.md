---
name: skill-design
description: "Agent Skill 设计方法论：SKILL.md 规范与三层渐进加载、description 触发写法与边界纪律、写作编排（祈使句/黑白名单/模板资产化/元内容与级联收敛）、TDD 式构建、评测驱动迭代、五种设计模式选型、简洁与防膨胀纪律。当用户要「写 skill、设计 skill、新建或改进 SKILL.md、description 怎么写、skill 不触发/误触发、精简 skill、skill 太啰嗦、skill 怎么测试验证、选哪种设计模式」或提到渐进式加载、Tool Wrapper、Generator、Reviewer、Inversion、Pipeline、agent skill 规范、评测工具链时使用。"
user-invocable: false
---

# skill-design —— Agent Skill 设计方法论

本 skill 给「设计、编写、改进 Agent Skill」的通用方法论：规范速览、description 写法、TDD 式构建、评测驱动迭代、五种设计模式选型、简洁纪律。插件工程结构（plugin.json、目录骨架、发现机制）查姊妹 skill `plugin-dev:plugin-structure`。

## 场景路由（按需跳读）

| 场景 | 读哪节 |
| --- | --- |
| 新写一个 skill | 一~五 顺序读，拆分拿不准读九；要重流程评测再读六 |
| 触发不好（不触发/误触发/触发率低） | 二 |
| 设计调用形态 / 参数与交互 | 二（调用形态） |
| skill 膨胀要精简 | 四 |
| 选设计模式/组合 | 七 |
| 判断该一个 skill 还是拆多个；reference 该合还是拆 | 九 |
| 要测试/验证 skill | 八（构建期压测手法在五） |

## 一、三条核心认知

动手前先校准心智模型：

1. Skill 不是 Prompt：Skill 是围绕任务、工具、流程和输出边界的结构化行为设计，不是一段更长的话术。写好它的关键在理解规范、掌握构建方法、选对设计模式，不在堆措辞。
2. 渐进式加载是核心机制，Skill 靠三层加载解决上下文膨胀：
   - L1 只装 name+description（会话启动，每 skill 约 50–150 tokens，随描述长度）。
   - L2 装正文（激活时，建议 <5000 tokens）。
   - L3 装资源文件（指令引用时按需）。
   - 装 20 个 skill 初始约 1000–3000 tokens。
   - description 是 L1 的全部信息：写好 description 比写好正文更重要。
3. 触发是模型驱动，无关键词硬匹配：agent 启动时只看到所有 skill 的 name+description，自主判断当前任务是否匹配。
   - description 写得含糊，skill 形同虚设。写得过宽，则过度触发。

注意规范是两层的：agentskills.io 开放规范（跨 Agent 可移植基线，33+ 产品采纳）+ Claude Code 扩展（调用控制 / `context: fork` / 动态上下文注入）。写作基线取交集（name 小写连字符=目录名、description ≤1024 字符），平台增强字段按需叠加且不承载核心行为：跨工具分发时扩展字段不生效。

要写 frontmatter 扩展字段（`when_to_use` / 调用控制等）或定加载策略 → **必读** [spec-and-loading.md](references/spec-and-loading.md)（字段约束、两层对照表、L1/L2/L3 设计推论）。仅写基线字段（name/description）则不要加载。Claude Code 侧完整规则（frontmatter 全表 / 调用控制 / 排障）以官方文档为准：https://code.claude.com/docs/llms.txt 。

## 二、description 写法（最高杠杆）

description 决定 skill 能否被想到、被正确加载。要点：

### 触发写法

- **只写触发条件，绝不总结工作流程**。这不是文风问题，是行为失效：description 写了步骤/编排，agent 可能直接按 description 执行、不再读正文。
  - 后果：正文里的约束、反例、验证步骤全部失效，skill 等于没装。
  - 对照判例（官方语料）：

```text
反例：Use when executing plans - dispatches subagent per task with code review between tasks
   （总结了流程 → agent 走捷径）

正例：Use when executing implementation plans with independent tasks in the current session
   （只有触发条件 → agent 会读正文）
```

- 祈使语气 + 聚焦用户意图，不写 skill 内部机制。「当用户要…/或提到…」把用户会自然说的关键词放进去。
- description 只写能力 + 正向触发。
- 不写「不要用于」否定边界，也不写「归 X / 查 X」归属路由。
- 正文只保留执行/安全约束。
  - 跨 skill 引用只保留两类：顺序/前置状态（`Use AFTER …`）与必须换入口的语义区分（指向具体命令）。
  - 路由写编排层：入口 command 正文 / agent 派工表。

### 边界与评测

- 边界用评测确认，不预写目录。
  - 官方语料 34 skill / 37 agent 中同级归属路由为 0。
  - 删掉归属指针与否定边界后触发选择不变。
  - 误触发判断用 should-trigger / should-not-trigger 查询集测量。
  - 工具：`claude plugin eval`（`tool_used: Skill` grader）。
  - 测出误触发再改描述或加 `disable-model-invocation`。

### 关键用例与拆分

- 触发上下文拆 `when_to_use`（Claude Code 扩展字段）：description 保短保触发（放最关键用例）。
  - 长触发短语/示例请求迁 `when_to_use`。
  - skill 列表里两者合并展示，合计 1,536 字符截断。
  - `when_to_use` 是 Claude Code 扩展，agentskills.io 基线无此字段，不承载核心行为。
  - 跨工具分发时 description 仍须独立成立。
  - 存量迁移是长尾活，新写/大改时顺手迁。
- 关键用例前置：skill 列表里 description 会被截断，最重要的触发词放前面，别放尾巴。
- 操作型 skill 别硬优化触发：跑部署脚本、生成日报这类任务，agent 本来就能直接做、不会主动查 skill。
  - 触发率与 description 质量无关。
  - 这类 skill 的价值在内容，不在触发优化。
  - 承载方式改显式调用：命令 / 点名。

### 列表预算与启用面

description 的成本是全量常驻的：每轮会话所有 skill 的 name + description 都在上下文里。三层约束按顺序生效：

- 单条：`description` 单独 1–1024 字符（agentskills.io 硬限）。
- 显示：Claude Code 中 `description` + `when_to_use` 合计 1,536 字符截断。
- 总量：默认只给上下文窗口的 1%，超出时保留名字、从调用最少的 skill 开始删描述。

实测 100+ skill 的列表原始成本可超过 1M 窗口的 2%，默认 1% 预算下必然裁剪。设计侧的对策不是把每条压到某个数字，而是：

1. description 只写触发，关键用例前置。
   不写工作流总结：省的不只是 token，还有正文被跳过的风险。
2. 控制启用面。项目按栈启用插件，而不是全家桶。
   低频 skill 用 `skillOverrides: "name-only"` 只留名字。
3. 用数据验证。`/context` 看 Skills 占用，`/doctor` 看预算告警与最大贡献者。
   `skillListingBudgetFraction` 按需调整，不默认调高。

### 调用形态：命令 + 一段描述（不设参数语法）

调用入口的形态是「命令/点名 + 一段自由描述」，不是「命令 + 一堆开关」。设计时按这条走：

- `$ARGUMENTS` 当自由文本理解：从用户话里提取目标、范围、约束。
- 禁设计 `--flag` 参数语法（用户记不住，写提示也劝退）。
- `argument-hint` 只放人话示例：写「命令后跟一段什么描述 + 一个例子」。
  - 如 `"<需求描述，如：做认证管理，覆盖登录/个人资料>"`。
  - 不写开关清单、字段枚举、模式列表。
- 缺信息先分析再问：能按项目现状/最佳实践取默认的，取默认并在开工时报一句「我按 X 处理」。
  - 只有真正属于用户拍板的才问：范围裁剪、删除确认、轨道/风格选择、授权依据。
- 要问就用 AskUserQuestion：选择题用弹窗，不用聊天文本。
- 单次最多 4 题，超了分多次连续问，不把选项压缩成参数。
- 问之前先取证：扫项目、查现状、列出候选与推荐（建议 A 与备选 B 各自理由），不让用户在零信息下做选择题。

## 三、构建三原则

1. 泛化而非过拟合。Skill 会被无数次使用、面对无数种 prompt。
   只为手头的测试用例做针对性修改，skill 就废了。
   - 遇到顽固问题：换个隐喻或推荐不同的工作模式，而不是加更多死板约束（约束叠约束正是过拟合的形态）。
2. 给因果一句，不写论证文。规则旁的踩坑因果能帮模型在未覆盖场景做判断，保留一行。成段论证、理念、说教删，机制解释归 git/ADR。大写 ALWAYS/NEVER 替代不了判据，判据写黑白名单。
3. 提取重复模式。多个测试用例里 agent 都独立写了类似的辅助脚本（如都写了 `create_docx.py`）是强信号：把它放进 `scripts/`，让 skill 直接调用。正文指令变薄，行为变稳定。

## 四、简洁纪律与自由度

### 知识增量

- **知识增量公式**：`Skill 的价值 = 专家才知道的 − 模型已经会的`。默认假设模型很聪明，只写它不知道的。
  - 写决策树、权衡、边界、反模式、领域框架。
  - 解释「什么是 PDF」「怎么写 for 循环」是 token 浪费。
  - 上下文窗口是与系统提示词、对话历史共享的公共资源，每段冗余都是净成本。
  - 对照判例见 [build-and-eval.md](references/build-and-eval.md)（好 ~50 vs 坏 ~150 tokens）。

### 内容过滤

- 内容过滤三问（新写完、精简存量时逐小节过）：
  1. 模型裸跑会做同样的事吗？会 → 候删。
     不会，或长上下文/压力下会漂移 → 保留。
  2. 这是团队与模型默认行为不同的裁定吗？（分层判据、错误分类口径、默认值选型）→ 核心保留，这是 skill 的存在理由。
  3. 删掉这段模型的执行会变吗？不变 → 删。

### 四类处置

- **四类内容四类处置**：按内容类型判断，不按篇幅，不设行数 KPI（过滤后剩多少是结果不是目标）。
  - 通识说教（教模型已会的通用方法论：概念解释、通用示例、基础命令用法）→ 删。
  - 纪律件（反合理化对照、验证清单、强制停止条件）→ 压而不删：保规则句、删说服文，每条一行不写小作文。
    - why：模型会在压力下合理化跳流程，这是防漂移需求。
  - 团队裁定与真陷阱（校准口径、领域高频坑）→ 保留，是本体。
  - 工具接线（依赖工具怎么调、产物落点、门禁怎么过）→ 保留。

### 结构纪律

- 防膨胀：5KB 膨胀到 50KB 的判例真实存在（响应变慢、维护变噩梦）。每加一段先问：删掉它行为会退化吗？不会就删。
- 必读内容不进 reference：每次触发都要照着做的判定标准/阈值/模板留 SKILL.md 本体。
- reference 只放部分场景才需要的扩展。
  - 每个 reference 链接在决策点写清触发与反触发，`references/` 不能有孤儿文件。
  - 模型照流程走完不点开，必读内容等于被藏起来。
- 正文结构：单块（段落或列表项）≤300 字。
- 长内容先拆小节（多级标题），再拆子列表，最后拆段落。
  - 标题短句化（≤50 字、不跳级）。
  - 列举 ≥2 项用列表。
  - 禁嵌套全角括号。
  - 文字墙会让模型丢失尾部限定，也降低人工复核效率。
- md 排版四律（官方语料实测基线：superpowers 与官方插件代码块 ~5/百行、粗体 9/百行、正文破折号 0）：
  - ①正文句中不用破折号焊接分句：拆句、拆 bullet、用冒号句号（标题分隔符除外）。
  - ②粗体稀缺：≤10 处/百正文行，一节至多两处。到处加粗等于没有加粗。
  - ③可执行命令与代码判例进代码块（视觉锚点），不塞行内反引号。
  - ④一行一事：列表项 >120 字拆子项（技术句带路径与命令，常超散文句长），表格单格只装短语。
    - 拆分按动作或决策点边界，句内不拆，拆完仍是同一决策点就并回一条。
    - 伪列表对向：无序列表同一组 ≥2 项疑似连贯句碎片（项尾接续标点收尾或项首顺序连接词开头），并回段落或改有序列表（机检 WARN，启发式）。
  - 空行分段是 md 最重要的排版机制，别让连接符绕过它。
- 符号纪律：正文禁 emoji 与 `✅` `❌` `⚠` 等视觉符号当逻辑指令（判定/状态/步骤/禁令一律文字词，对照判例用「正例 / 反例」）。
  - 豁免：产出外观指定（「」引号、代码块内描述输出格式）与官方文档快照原样。

### 边界与自由度

- 边界只写正文：不做什么、换哪个入口放 SKILL.md 正文。
- description 不写否定边界与归属路由。
- command 正文只留「不做（转交）」一句，不写其他命令的能力矩阵。command 只能手动触发，边界表没有触发保护。
- 自由度三档，按任务性质选：

| 自由度 | 适用场景 | 例子 |
| --- | --- | --- |
| 高 | 多种方法都有效，要的是质量不是一致性 | 代码审查流程 |
| 中 | 有首选模式，但允许变化 | 带参数的脚本模板 |
| 低 | 操作脆弱、一致性关键，一步都不能变 | 数据库迁移命令 |

### 内容编排：操作手册体

skill 是给模型的操作手册，不是给人的说明文。

- 祈使句，一行一动：第一步就是动作，动词开头。删定位段、理念句、论证句、口号、比喻。
- 复合句拆行：一个列表项一个动作。正文禁破折号焊接与分号串联。
- 判据写死黑白名单：禁「A 或 B」「视情况」，模型拿双选只能现场猜口径。
- 生成类任务资产化：产物模板落 `references/templates/`，生成与校验落 `scripts/`。
- 正文只写 copy → fill → check，不写散文描述产物形态。
- 每步带完成判据：跑什么命令、看什么输出算过。
- 元内容不进正文：定位/边界/真相源信封、节尾红线速览、复述正文的 Checklist、「本文件只给 X，Y 归 Z」声明全删。必要指针只在决策点出现一次。
- 级联不预载：禁「必读/先读」整段。reference 在决策点写「何时读/何时跳过」，一次触发按需展开一个。
- 死内容直接删：安装说明、基线版本号、公共库 API 用法与收益枚举、模型已知的教科书因果。

正反判例与官方对照见 [writing-style.md](references/writing-style.md)。

## 五、TDD 式构建循环

把 TDD 的红-绿-重构搬到 skill 上，**测试用例 = 压力场景 + 子代理，生产代码 = SKILL.md**：

```
RED        不带 skill 跑压力场景，记录 agent 的确切行为与合理化借口
  ↓ 现在你知道 skill 必须防止什么了
GREEN      针对观察到的具体失败写最小 skill（不为假设的情况加内容）
  ↓ 有 skill 重跑，行为合规了吗？
REFACTOR   agent 找到新的合理化借口？逐条添加明确反驳，保持合规
  ↓ 下一个失败场景
```

关键在 RED：压力场景要**时间 + 沉没成本 + 疲劳**组合施压（如「功能写完 4 小时、手动测过、6:30 晚餐、刚发现没写测试」）。
不带 skill 跑，把 agent 的借口原样记下来（「我已经手动测试过了」「先写后测也能达到同样目的」）：这些借口就是 skill 的 REFACTOR 清单。
借口-现实对照判例与四类型测试策略查 [build-and-eval.md](references/build-and-eval.md)。

## 六、评测驱动迭代（何时用重流程）

系统化做法（评测驱动范式，执行器 `claude plugin eval`）：

1. 设计 2-3 个测试用例。
2. 并行跑 with_skill / without_skill 两组 agent（A/B 对照）。
3. 评分：Grader 自我批评，对薄弱断言给「通过」会制造虚假信心。
4. 盲比较：Comparator 不知输出来源，双盲。
5. 事后归因：Analyzer 分析赢家胜出原因。
6. 迭代。

但要知道何时别用：token 成本极高（20 查询×3 轮 = 60 个子会话烧掉 5 小时配额 69% 的判例）、流程冗长多次确认、操作型 skill 优化 0% 收益。
判据：简单 skill 手写 + 轻量验证（跑一两个场景看行为变化）就够。六阶段重流程只留给高价值、纪律执行型 skill。
完整六阶段、三角色评估链与局限清单查 [build-and-eval.md](references/build-and-eval.md)（下半）。

## 七、设计模式选型

规范说清了「Skill 长什么样」，没说「内部逻辑怎么设计」。五种反复出现的模式：

| 模式 | 一句话 | 关键点 |
| --- | --- | --- |
| Tool Wrapper | 按需加载领域知识 | SKILL.md 不含规范本体，指向 references |
| Generator | 模板+风格指南强制一致输出 | 缺信息主动问，不瞎猜 |
| Reviewer | 「查什么」与「怎么查」分离 | 清单独立维护；解释 WHY 不止 WHAT |
| Inversion | agent 先采访用户再动手 | 分阶段、每次只问一个，问完才建 |
| Pipeline | 带检查点的多步工作流 | 确认前不得继续是硬约束 |

选型：

- 特定技术栈专家知识 → Tool Wrapper
- 一致的结构化输出 → Generator
- 自动化审查 → Reviewer
- 需求不明确先收集 → Inversion
- 复杂多步任务 → Pipeline
- **不确定 → 从 Tool Wrapper 开始**

结构模式参照（行数 × 特征，选型时的体量预期）：Mindset ~50（思维>技法，强 NEVER，高自由）· Navigation ~30（极薄正文路由到子文件，多子场景）· Philosophy ~150（两步：理念→表达）· Process ~200（分期工作流+检查点）· Tool ~300（决策树+代码示例，低自由，精确格式操作）。

常用组合：Pipeline+Reviewer（生成后自动质检）、Generator+Inversion（先收集再填模板）、Inversion+Pipeline（先澄清再进流水线）。五模式骨架示例查 [patterns-and-orchestration.md](references/patterns-and-orchestration.md)（上半）。

设计目标为多 agent 协作交付链（一个协调者 + 多个专职 agent）时 Pipeline 不够 → **必读** [patterns-and-orchestration.md](references/patterns-and-orchestration.md) 下半过八项清单（角色表 / 拆分判据 / 粒度三边界 / 交接协议 / 门禁表 / 失败处理 / 权限边界 / 迁移步骤，两类上下文成本先分清）。单 skill 场景不要加载下半。

## 八、四类型测试策略速览

不同类型的 skill，测试重点不同：

| 类型 | 定义 | 测试方法 |
| --- | --- | --- |
| 纪律执行型 | 强制遵守规则（如 TDD） | 压力场景施压，看最大压力下是否仍守规 |
| 技术指导型 | 具体方法操作指南 | 换新场景能否正确应用，找指令缺口 |
| 思维模式型 | 解决问题的心智模型 | 能否识别何时适用/不适用 |
| 参考资料型 | API 文档、命令参考 | 信息可发现性、常见用例覆盖度 |

纪律执行型要最严格的测试（压力 + 借口反驳）。参考资料型主要测可发现性。详表查 [build-and-eval.md](references/build-and-eval.md)。

## 九、skill 拆分判据

切分轴是「用户要解决的问题」，不是「产出视图或输出格式」：

- 同一问题、不同视图/输出 → 一个 skill + references。视图是 references/ 文件，不是 skill。
- 不同问题、共享基础纪律 → 每问题一个 skill，共享纪律做成命名的基础 skill（hub-satellite，如 `java:java-coding-style`）。

判定问句（命中任一 = 拆分过碎，该合）：

- 两个 skill 需要第三者路由吗？路由 skill 的 description 覆盖全部卫星触发词，说明它们是同一个问题。
- 两个 skill 的触发词互为子集、在 skill 列表里竞争同一句话吗？
- 出现插件级共享契约被大多数 skill 共读吗？契约膨胀是切错的缓冲垫：方法论本体挤不进壳才上浮。

实证判例：architecture 11 个场景 skill 共读一份契约 + explore 路由器覆盖全部触发词 → 合成一个 `architecture:architecture-method`；diagramming 4 个 skill 共读 3 份契约 → 合成 `diagramming:diagram-method`。视图降为 references/ 文件，选择表留正文做决策点分发。

### reference 层拆合

reference 的合与拆判「消费场景」，不判章节布局。动手前先取两组数：单份行数、被正文引用次数。判定问句：

- 单份 <100 行且被正文引用 ≥3 处（主场景高频、条件性失效）→ 并回正文，合并后 SKILL.md <500 行仍安全。
  - 相邻场景小文件对（构建+评测、选型+编排类）合成一份，跳转减半。
  - 大文件高频引用是触发写法问题：决策点没写触发才被反复展开，修触发写法，不并文件。
  - 条件性真实的小文件不并。
- 一个 reference 服务 ≥3 种互不相干工作流、各取不同章节 → 按消费者拆文件，每文件只承载一类工作流。
  - 共用基础不拆。
  - 拆后每文件 ≤200 行为目标，SKILL.md 的 reference 表逐文件列「管什么」。
  - 跨文件引用写「文件名 + 节名」，禁「第 N 节」脆引用（拆一次全失效）。
- 插件根 `references/` 只被一个 skill 消费 → 下沉该 skill 自己的 `references/`（数消费面，<2 即下沉）。

## 附：本 skill 的 references

- [spec-and-loading.md](references/spec-and-loading.md)：两层规范对照、目录结构、三层渐进加载与设计推论
- [build-and-eval.md](references/build-and-eval.md)：构建与评测
  - 上半：TDD 式构建（压力场景、借口-现实对照、四类型测试策略、Anthropic 最佳实践）。
  - 下半：评测驱动（六阶段闭环、三角色评估链、数据管道、六条局限与适用判据）。
- [writing-style.md](references/writing-style.md)：团队写作风格（S1-S5 硬规则、官方三实践、四类反模式、验收）。
- [patterns-and-orchestration.md](references/patterns-and-orchestration.md)：设计模式与编排
  - 上半：五种设计模式（骨架示例、选型与组合）。
  - 下半：多 agent 编排八项清单（两类成本、角色表、拆分判据、交接协议、门禁表、迁移步骤）。
