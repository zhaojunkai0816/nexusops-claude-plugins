---
name: command-development
description: "Claude Code 斜杠 command 开发方法论：frontmatter 字段、$ARGUMENTS 与参数交互纪律、@file 引用与内联 bash 执行、多阶段进度与 AskUserQuestion 交互、command 与 agent/skill 集成、组织与排障。当用户要「写命令、加 slash command、做手动入口、命令参数怎么收、命令里弹问题、命令派子代理」或提到 command 开发、argument-hint、allowed-tools、交互命令时使用。"
user-invocable: false
---

# command-development —— 斜杠 command 开发方法论

本 skill 给「写好一个 `/` 手动入口 command」的通用方法论。command 与 skill 的边界、形态选型查 `plugin-dev:plugin-structure`；调用交互的团队口径以本 skill 第三、四节为准。

## 场景路由（按需跳读）

| 场景 | 读哪节 |
| --- | --- |
| 新写一个 command | 一 → 四顺序读 |
| 收参数 / 缺项处理 / 弹窗问用户 | 三 |
| 多阶段长流程命令 | 四（TodoWrite 与三件套） |
| 命令里跑脚本 / 注入状态 | 五 |
| 派 agent / 触发 skill | 五（集成） |
| 命令不出现 / 参数失效 | 六 |

## 一、command 是什么、何时用

command 是用户敲 `/插件:命令名` 手动触发的 Markdown 提示文件，触发时全文注入模型上下文作为指令。

形态边界（硬规则）：

- 纯手动入口一律 command：用户主动敲 `/` 触发、不需要模型自动调的场景。
- command 不能被模型自动或程序化调用：这是它与 skill 的硬边界。
- 需要被 agent/流程按语义加载的方法论、模块、规范一律做成 skill，不要做成 command。
- 两者兼有的场景拆两件：skill 承载方法论（可被加载），command 做薄入口（编排、门控、派工）。

正文写给 Claude（祈使句指令），不写给用户看：command 内容在触发后成为 Claude 的任务指令，「本命令将为你…」式用户向话术是废正文。

## 二、frontmatter 字段

```yaml
---
description: 审查指定 PR 的代码质量
argument-hint: <PR 号或分支名，如：#123>
allowed-tools: Read, Grep, Bash(git status:*), Bash(git diff:*)
---
```

| 字段 | 语义 | 团队口径 |
| --- | --- | --- |
| `description` | `/help` 与命令列表展示 | 一句话能力描述；不含路由与边界矩阵 |
| `argument-hint` | 输入框自动补全提示 | 只写「命令后跟一段什么」的人话示例；禁写 `--flag` 选项清单 |
| `allowed-tools` | 本命令可用工具面 | 按需收窄；Bash 用前缀白名单 `Bash(git:*)` 而非 `Bash(*)`；多阶段编排命令加 TodoWrite、AskUserQuestion |
| `model` | 指定执行模型 | 缺省继承会话；重分析任务才显式指定 |
| `disable-model-invocation` | 禁止 SlashCommand 工具程序化调用 | 纯手动入口按需加；一般不需要 |

文件名即命令名：`commands/review-pr.md` → `/插件名:review-pr`，kebab-case、动宾结构（review-pr、fix-issue）。

## 三、参数与交互纪律

默认调用形态 = 命令 + 一段描述：用户敲 `/命令 <自由文本>`，`$ARGUMENTS` 拿到整段，按语义理解。这是第一选择，覆盖绝大多数命令。

- 禁 `--flag` 选项语法：调用是自然语言不是 CLI。需要开关场景让模型从描述里判断，或弹窗问。
- 位置参数 `$1` / `$2` / `$3` 机制存在，仅用于天然离散参数（PR 号、文件路径），其余一律自由文本。
- 缺项处理：能按现状取默认的取默认并开工报一句。
- 必须用户拍板的用 AskUserQuestion 弹窗问。

AskUserQuestion 纪律：

- 选择题用弹窗、不用聊天文本。
- 单次 ≤4 题，超了分批。
- 选项给真实可选项，推荐项放第一个并标注。
- headless / 交互不可用时取默认值继续，记 open items 进产物，不卡死。
- 用户说「你看着办」仍要给具体推荐方案做一次显式确认。
- 模糊授权不跳门。

文件引用：

- 正文用 `@<路径>` 让触发即读文件。
- 插件内资源用 `@${CLAUDE_PLUGIN_ROOT}/templates/report.md` 引用。
- 参数传路径写作 `@$1`。

## 四、正文写法

- 单职责：一个命令只干一类事，正文只写本命令。
- 禁跨入口职责矩阵（分工写 description 一句 + 插件 README 一处）。
- 多阶段命令开头建 TodoWrite 进度：按阶段建任务清单，进入置 in_progress、完成置 completed。
- `allowed-tools` 带 TodoWrite；单步查询类命令不加。
- 交互三件套（编排类命令）：开跑先预告人工决策点（哪些位置要拍板，不搞突然袭击）。
- 重操作（fan-out、跑批、采集）开工报预估量与耗时。
- 收尾必给「下一步精确命令」：可直接粘贴 + 一行理由。
- 验证与错误处理前置：需要外部条件的（文件存在、环境可用）先查再走，失败给修复指引。
- `!` 内联命令失败用 `|| echo FAILED` 兜住再分支。
- 正文长度与复杂流程成正比：薄命令几十行，编排命令给足阶段指令但不复制方法论细节（细节放 skill，命令里触发对应 skill）。

## 五、执行与上下文注入

内联 bash（`!` 前缀）：正文里 `` !`git status --short` `` 会在提示处理前执行，输出注入上下文。用途：开工前注入仓库状态、环境信息。

```markdown
当前变更：!`git diff --name-only HEAD`

逐文件审查以上变更，输出分级结论。
```

- 命令要快（阻塞触发）、只读优先。
- `allowed-tools` 用前缀白名单收窄。
- Windows 兼容的脚本调用细节查 `plugin-dev:hook-development`（解释器解析链）。

派工给 agent：正文点名 `agents/` 里的 agent 让主会话经 Agent 工具调度；写清 agent 干什么、返回什么、主会话怎么用返回值。审查类 agent 的产物由主会话落盘（agent 不调 Write 的口径在编排层定）。

触发 skill：正文写「按 `插件名:skill-name` 的方法论执行」即可让对应 skill 被加载；引用一律完整 `插件名:skill名`，不裸名。

## 六、组织与排障

- 扁平优先：命令少全放 `commands/` 顶层。
- 需要分组用子目录（子目录成为命名空间段，`commands/admin/manage.md` → 带命名空间的命令名）。
- 随命令分发的参考文件放插件根 `references/`，正文 `../references/<文件>` 引用。
- 禁放 `commands/` 子目录（会被解析成命名空间命令）。
- 命令不出现：文件在 `commands/` 且 `.md` 后缀、frontmatter 可解析、插件已启用、改完重启/新会话。
- 参数失效：`$ARGUMENTS` / `$1` 拼写检查、argument-hint 与实际用法一致、无多余空格。
- 内联 bash 失败：确认 allowed-tools 覆盖、命令本机可执行、失败分支有兜底输出。

## 七、发版前自检

- `claude plugin validate <plugin-dir>` 过（frontmatter schema、路径存在）。
- 正文过机检：无跨入口边界矩阵、块长与列表合规、命令进代码块。
- 手动触发一遍全流程：参数齐全、缺项、弹窗、失败分支各走一次。
