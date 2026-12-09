---
description: 对存量插件组件（skill、command、agent）做优化手术的手动入口：基线机检 → 分析报告 → 用户确认 → 逐项手术 → 复验 → 下一步命令
argument-hint: <组件文件或插件名，如：plugins/java/skills/junit；plugins/agile-dev/agents/vue-developer.md>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
---

# 插件组件优化手术

对存量插件组件做优化：判定组件类型 → 定位与基线 → 分析报告 → 用户确认 → 逐项手术 → 复验 → 下一步精确命令。未经用户确认不动手改。

## 开工

- 用 TodoWrite 建五阶段任务：基线、分析、确认、手术、复验。进入置 in_progress，完成置 completed。
- 向用户预告需要拍板的决策点：手术范围、是否连带相邻组件、删除类改动。
- 对象按 `$ARGUMENTS` 自由文本理解，组件文件或插件名皆可。缺项用 AskUserQuestion 问一句：优化哪个组件或插件。
- 收录插件（有 `upstream.json`）如实报告禁改，只做只读评审。插件级批量手术开工前报组件数与单文件耗时。
- 新组件设计不在本命令 → `/plugin-dev:design`。

## 一、判定组件类型

按路径判断：`skills/*/SKILL.md` 是 skill，`commands/*.md` 是 command，`agents/*.md` 是 agent。对象是插件名时，先列出插件内的组件，再问用户要优化哪一类。

判断不了就问一次 AskUserQuestion，给三个选项：skill、command、agent。

## 二、定位与基线

### skill

- Read 目标 SKILL.md 与 references，记录行数、结构、每份 reference 的行数和被正文引用次数、孤儿文件。
- 跑三机检基线：

```bash
python3 <plugin-dir>/scripts/prose-style-check.py <对象>
python3 <plugin-dir>/scripts/skill-dup-check.py <对象>
python3 <plugin-dir>/scripts/skill-vocab-check.py <对象>
```

### command

- Read 目标 command，记录入口类型、交互三件套、步骤表、门控与收尾契约的现状。
- 跑 command-check 基线：

```bash
python3 <plugin-dir>/scripts/command-check.py <对象>
```

- 有真实触发记录或用户反馈就收集，没有就向用户要一个典型使用场景。

### agent

- Read 目标 agent，记录 frontmatter、职责边界、工具面、输出契约和正文体量。
- 跑 agent-check 基线：

```bash
python3 <plugin-dir>/scripts/agent-check.py <对象>
```

- 有真实派发记录或输出样本就收集，没有就向用户要一个典型任务。
- 做语义交叉核对：逐条抽取正文的机制断言，回被引 skill 原文核对阈值、节名、references 路径、CLI 子命令、枚举与协作归属。每条给「对得上、不一致、无法验证」，报告列已核清单，不能只列问题。

- 记录每项 ERROR / WARN 数为基线，作为复验对照。

## 三、分析报告与确认

产出一份分析报告，先给用户看，确认后才动文件。每项发现三栏：症状（原文行号证据）、优化方法（动手术清单哪一条、怎么动）、风险（语义漂移与保守选项，拿不准标「建议保留」）。

按组件类型过手术清单：

### skill 手术清单

- 拆分边界：按 `plugin-dev:skill-design`「九、skill 拆分判据」判该不该是一个 skill；拆错先报合并或拆分建议。
- reference 结构：按行数与引用次数出拆合候选：孤儿文件、必读回迁、高频小份并回正文、相邻小文件对合并、按消费者拆分、单消费者下沉。
- 内容：E/A/R 三分类逐段扫。E 专家知识保留，A 激活压一行，R 冗余删。
- description：删工作流总结、否定边界、归属路由、内容清单。
- 公共库 API 禁列举：删 API 对照表、库收益枚举、方法名罗列；留团队裁定、结构约定和真陷阱。
- 元内容删除：文头三键信封、节尾红线速览、复述正文的 Checklist、归属声明、目录复述、编辑方针自述。
- 解释纪律：留推不出的踩坑因果；删可推导解释、安装说明、基线版本号、教科书段、论证句和口号。
- 复述收束：同一规则全文一份；正文已给禁令的红线节删；Checklist 只留产物验证或最易跳的闸门。
- 必读回正文：判定标准、阈值、模板留 SKILL.md；references 只放条件性细节；禁「必读/先读」预载。
- 判例瘦身：几十行 Good/Bad 对改对照表加紧凑判例，保留判别信息。
- 机制解释删除：不留 why 段落；一行踩坑标签留 skill，其余归 git 或 ADR。
- 结构重组：策略、分类、触发器表格化；单节直属段落块超 20 行拆子节；搬迁下沉先立目标文件骨架再灌内容。
- 生成类任务：产物改成模板加脚本，正文只留调用。
- 写法：按 `plugin-dev:plugin-writing-style` 的评审对照顺序逐项过；拿不准的段落对照它的 `examples.md`。

### command 手术清单

- 交互失效：决策点预告、进度跟踪、下一步精确命令缺失。
- 结构缺失：步骤无完成判据、门控无三态、返工无上限。
- 边界失守：正文列其他命令能力矩阵。
- 文风超标：破折号焊接、伪列表、粗体饱和、内部代号。
- 内容手术：开工块补齐 TodoWrite、决策点预告和自由文本口径；每步补完成判据；门控补三态和返工上限；收尾补固定步骤和下一步；跨入口矩阵删成一句重定向；description 收窄；argument-hint 改人话；allowed-tools 收到最小权限；编号收敛；用户可见文本翻人话；墓碑句和讨论语汇删除。
- 写法：按 `plugin-dev:plugin-writing-style` 逐条改。

常见症状与手术：

| 症状 | 手术 |
| --- | --- |
| 用户不知道哪里要拍板 | 开工块补决策点预告 |
| 长流程没有进度感 | 开工加 TodoWrite 阶段清单 |
| 做完不知道接着干嘛 | 收尾给下一步精确命令 + 一行理由 |
| 步骤做完不知过没过 | 每步补完成判据 |
| 失败没有处置 | 补门控三态、返工上限、停条件 |
| 正文列其他命令能力 | 删矩阵，留一句重定向 |
| 输出满屏内部代号 | 翻人话，枚举留产物文件 |
| argument-hint 写开关语法 | 改人话示例 |
| 重编号、标题跳级、双标题 | 收敛为一个骨架，小节连续编号 |
| 墓碑句、变更史注记 | 删句，演进归 git 与 ADR |
| 长输出整段贴会话 | 落盘引用，只带结论与路径 |

### agent 手术清单

- 顺序：不触发、误触发、输出漂移、越权、返回过长、提示词膨胀、写法。
- description 收窄到触发条件，删流程总结、否定边界和归属路由。
- system prompt 补齐职责、输入、流程、输出契约、边界与失败五件。
- 只读约束从提示词移到 tools 或 disallowedTools。
- 插件忽略字段 `permissionMode`、`hooks`、`mcpServers`、`initialPrompt` 删除。
- memory 与 omitClaudeMd 的副作用写进正文。
- 大块产物改为落盘，回复只带路径和摘要。
- 条件性知识移进 skill，正文只留必读流程和判定标准。
- 职责超过一句能说清的范围时拆角色，不靠加长提示词硬压。
- 写法：按 `plugin-dev:plugin-writing-style` 逐条改。

常见症状与手术：

| 症状 | 手术 |
| --- | --- |
| 不触发 | description 前置场景词，补对象与动作 |
| 误触发 | 收窄场景，删泛化能力词，不写否定句 |
| 输出格式漂移 | 输出契约字段化，加状态码与示例 |
| 越权写文件 | `tools` 或 `disallowedTools` 收紧 |
| 记忆导致写面变大 | 去掉 memory 或接受记忆写入 |
| 返回一大段 | 大块产物落盘，契约改为路径加摘要 |
| 提示词过长 | 条件性知识移 skill，或拆角色 |
| 独立审查被锚定 | 不读实现，必要时 `omitClaudeMd: true` |

### 确认

- AskUserQuestion 逐项确认，单次 ≤4 题，超了分批：按报告逐项拍板做或不做。
- 只修目标组件还是连带相邻组件，按报告问清。
- 删除类改动逐项拍板，不打包在「优化」里顺手删。
- 用户认可范围后开手术；未确认项保持原样并在收尾列出。

## 四、逐项手术

- 按确认过的范围逐项改。逐文件 Read 后 Edit，禁脚本批量替换。
- 语义、阈值、裁定、落点逐处人工判断，不因「精简」误删。
- 拿不准的内容保留，并在收尾列为待确认，不静默删除。
- 每完成一项更新 TodoWrite。

## 五、复验

- skill 重跑三机检；command 重跑 command-check；agent 重跑 agent-check 并重做语义交叉核对。
- 有 ERROR 当场修到零；WARN 按「大改顺手收」处理。
- md 语法层跑 `nexusops-plugins md --check <对象>`，不可用则跳过并标注。
- command 的交互改动重走真实 `/` 触发；agent 重做双向试派和真实任务。
- 插件发版前跑 `claude plugin validate <插件目录>`。

## 收尾

报告第一句给结论：已优化、修后可过或还有 ERROR。随后给改动清单、语义核对已核清单（对得上、不一致）、机检前后数字和下一步精确命令，可直接粘贴并附一行理由。
