---
paths:
  - "plugins/**"
  - "external_plugins/**"
  - "marketplace.json"
  - ".claude-plugin/**"
---

# 插件编写团队约束

> 按路径条件加载。通用结构（目录、manifest、hooks、commands、agents、skills、MCP、可移植路径）以官方 `plugin-dev` 插件为准；组件设计判据按类型查 `component-authoring:skill-design` / `command-design` / `agent-design` / `hook-design` / `rules-design`，载体与引用判据查 `component-authoring:carrier-placement`，操作手册文体查 `writing-style:operational-writing`，中文表达查 `writing-style:chinese-prose`。本文件只写团队约束，以及和通用规范冲突时的裁定。
>
> - 仓库级流程：[`plugin-development.md`](plugin-development.md)；配置载体：[`plugin-config.md`](plugin-config.md)
> - 裁定史：`docs/topics/20261021-plugin-development-notes.md`

## 形态与选型

模式匹配 / bash 能做 → hook 型；纯手动入口 → command 型；LLM 语义、需被 agent 或流程加载 → skill 型；工具 / 服务读写 → CLI 型（skill + `scripts/`，不注册 MCP）；进程内事件 / 界面 / 交互确认 / 遥测 → mod 型；兼有则混合。

- 手动入口一律 command 形态，frontmatter 禁带 `disable-model-invocation`（实测连用户 `/` 菜单一并藏掉）。
- 禁插件自带常驻 MCP server；唯一例外是项目 `.mcp.json` opt-in 的 CRG 读取端。
- 禁 npm 包式结构；mod 型只配纯 `tsconfig.json` 供编辑器检查。
- CLI 型 skill 开头 `command -v <tool>` 前置检查，缺失给安装指引，不静默跳过、不伪造结果。
- 连接信息从项目配置载体读取，不进仓库；需要 MCP 的用户按上游文档自行在项目 `.mcp.json` 配置，插件 README 指路。

## hook 型团队约束

- `hooks/hooks.json` 引脚本用 shell 形式，`${CLAUDE_PLUGIN_ROOT}` 双引号包路径，禁绝对路径；Windows 加 `"shell": "bash"` + `"onFailure": "continue"`。
- 工具事件（PreToolUse / PostToolUse / PostToolUseFailure）的 matcher 覆盖 Bash 命令的必须带 PowerShell——无 Git Bash 的 Windows 不注册 Bash 工具。`if` 按工具限定，Bash / PowerShell 拆两组各写各的，防 ZCode 忽略 `if` 时双 handler 重复触发。
- 解释器走解析链：`command -v python3 || python || py` 后逐个 `--version` 探测（WindowsApps 的商店 stub 会让 `command -v` 误命中），禁硬编码单名；stdin JSON 的路径反斜杠归一正斜杠再用。
- 跨工具 ZCode：事件只用两边共有的 `PostToolUse` / `SessionStart` / `Stop` / `PreToolUse` / `PostToolUseFailure` / `UserPromptSubmit`；deny 用 `permissionDecision` JSON，两边协议同形；ZCode 的 PostToolUse 无 exit 2 语义，红线降级为 `additionalContext` + exit 0，Claude Code 侧保持 exit 2 + stderr；`PreCompact` 仅 Claude Code，只可承载不阻塞主链路的兜底，禁把关键路径建其上。
- ZCode 读同一 `hooks.json`，stdin 保留 snake_case alias（`tool_input.file_path` / `stop_hook_active` / `cwd`）；需用户开 `~/.zcode/cli/config.json` 的 `hooks.enabled`；mod 仅 Claude Code，README 标注降级。
- lint 规则实现与文档收编独立仓 nexusops-plugins-cli，本仓只留 hook 装配（薄启动器只做解释器解析）与消费入口；新增规则在 CLI 仓走「skill 文档化 → 实现 + 规则文档 + 测试 → 消费侧登记」；规则 ID 全局唯一 `<stack>-<规则名>`。
- 不重复 L2 工具链：格式化 / 通用 lint 归项目 Gate，度量（crapper / mutator / dryer）归 `code-quality:quality-metrics`。
- hook 包装器预检分支与引擎检查一一对应；每条 hook 行为配一条经过包装器的用例（喂 payload 给 `.sh`，断言退出码），见 `hooks-pitfalls` H30。机制与裁定见 `docs/topics/20261111-hook-reliability-and-gates.md`。

## mod 型团队约束

- `hooks/hooks.json` 的 `"modules": ["./<entry>.ts"]` + 入口 `export function register(on)` + `tests/*.test.ts`，可与 settings hooks 的 `hooks` 键共存。
- observe 型必须 `next(e)` 直通 + `.catch` fail-open；全程 try/catch，UI 状态静默清理，禁阻塞事件链。
- 遥测 hook 必须 `{ to: 'collector' }` matcher；`$` 只能传给模块顶层声明的函数。
- README 注明版本基线（CLI v2.1.287+ / Desktop v2.1.286+ / VS Code v2.1.299+）；ZCode 无进程内 mod，标注该侧降级；改完 `claude plugin test` 全绿。
- 范式与坑见 `docs/topics/20261021-mod-development-notes.md`（开发前必读）。

## skill / command 团队约束

- skill frontmatter：`name` / `description` / `allowed-tools`，可选 `argument-hint`（只写人话示例，禁开关语法）。
- 可见性：用户会主动敲 `/` 的留可调；Claude 写代码时该自动引用的设 `user-invocable: false`；自闭环方法论可双角色（自动加载 + 留 `/` 调并配 `argument-hint`），不另造薄 command。
- skill 不自带知识副本：项目规则真相源在项目 `.claude/rules/`，只写流程指令。
- 插件根 `references/` 只放 ≥2 个 skill 共读的契约 / 口径文件；单消费者配方下沉该 skill 自己的 `references/`。
- `references/` 只放按需读进上下文的文档；模型不读、由脚本复制或写进产物的模板、图片、样板代码与配置放 `assets/`。跨 skill / 跨 command 共享的资产放插件根 `assets/`，单消费者资产下沉该 skill 的 `assets/`。
- command frontmatter：`description` / `argument-hint` / `allowed-tools`，文件名即命令名；调用形态 = 命令 + 一段自由描述，`$ARGUMENTS` 当自由文本，禁 `--flag` 语法。
- 多阶段 command 正文要求 TodoWrite 进度跟踪；编排类 command 开工预告人工决策点与重操作预估量，收尾给可直接粘贴的下一步命令；AskUserQuestion 单次 ≤4 题，headless 取默认并记 open items。
- 随命令分发的参考文档放插件根 `references/`，随命令产出或由脚本复制的资产放插件根 `assets/`；两者都不放 `commands/` 子目录（会被解析成命名空间命令）。
- 正文写任务与意图（探索代码库、定位实现、追踪调用链），工具名只进 frontmatter 或必须说明工具行为差异之处；禁「用 Grep / Glob 做 XX」式工具流水账。
- 插件隔离：本插件正文不写其他插件的调用规程、参数与注意事项；项目级使用约定归项目 `AGENTS.md`（第三方工具 install 注入的受管块原样保留起止标记）。跨插件只保留必要的 `插件:skill` 名称引用。

## 第三方收录

- 一个第三方 skill = 一个独立插件（`external_plugins/<上游 skill 名>/`）；同仓库 skill 家族用 `skills_root: true` 全家收录；`skills/` 内禁混装自研。
- 非 skill 数据 / 资产库用 `target` 声明插件内落点，`exclude` / `flatten_files` 做机械变换。
- 收录 = 整目录原样拷贝，内容禁改；适配只走 `upstream.json` 的 `replacements` 或插件层（plugin.json / README / 插件级 hooks），禁手改 skill 目录内文件又不登记。
- 可见性默认保持上游原样，禁自作主张加 `user-invocable` 等字段。
- `upstream.json` 必备：`upstream_repo` / `upstream_ref` / `upstream_path` / `vendored_sha`（path 级）/ `vendored_date` / `mirror` / `copy_extra`（LICENSE 必收）/ `replacements`。
- 上游同步只用 `scripts/upstream.py`（check / update / diff），禁手工下载覆盖；更新后 bump + marketplace 逐字同步。
- `author` 署上游作者（附 URL），LICENSE 随目录保留；README + plugin.json description 写明管什么、与哪些自研插件分工。
- 收录后项目侧使用约定走官方 install 写入项目 `AGENTS.md` 的受管块（起止标记原样保留），不在插件正文或其他插件重复写。

## 上下文注入预算

- hook 单次注入 ≤20 行 / 2000 字符，只放结论与下一步；超限落 `.claude/logs/<来源>/`，注入只留路径与摘要。
- 同一事实一次会话只完整注入一次，重复触发补一行状态。
- skill / command 读长日志、截图、DOM 只带回结论与路径。
- 工具输出先截断，全文落文件按需读，截断长度按工具定。

## 失败静默（硬约束）

hook 脚本绝不阻塞 Claude：`set -uo pipefail` + `|| true` 兜底 + stderr 重定向；配置 / 凭据缺失、失败、超时一律静默 exit 0；curl 加 `--max-time`。

## 配置载体

见 [`plugin-config.md`](plugin-config.md)，此处不复述字段与语义。

## 红线（团队特有）

- 禁 hook command 写死绝对路径；禁 hook / mod 阻塞事件链。
- 禁 frontmatter 列表用内联数组。
- 脚本 / CLI 判定行只用两类徽章：结论 `[PASS]` / `[WARN]` / `[FAIL]`，发现 `[ERROR]` / `[WARN]`；说明行不戴徽章，用语义前缀；表格状态项用对齐状态列（`PASS` / `FAIL` / `WARN` / `NOTE`）。禁 `[INFO]` 徽章、emoji 与对勾 / 叉号 / 三角（`repo-output-badge` 机检）。
- 禁第三方收录插件手改上游内容或手工下载覆盖（只走 `upstream.py` + `replacements`）。
- 禁栈 / UI / 测试插件把 Gate 编号写进正文：门禁理论只属 `harness:project-harness` 与 `harness:project-scaffold`，其他插件用通用语义（编译门、lint 门、单测门、接口门）。
- 其余写作、结构、引用、配置红线见 [`known-bad-patterns.md`](known-bad-patterns.md) 与 [`plugin-config.md`](plugin-config.md)。

## Checklist

组件自查门查对应类型设计 skill 的「自检」节；本仓提交前清单见 [`plugin-development.md`](plugin-development.md)「Checklist（提交前）」。此处只加三项：

- [ ] `claude plugin validate plugins/<name>` 通过；manifest 与 marketplace 逐字一致。
- [ ] 语料类改动先在单个组件上实测（重启后看 `/` 菜单与触发），再铺开。
- [ ] 改动的 rules 未超 150 行；超出的明细已下沉 `.claude/pitfalls/`。
