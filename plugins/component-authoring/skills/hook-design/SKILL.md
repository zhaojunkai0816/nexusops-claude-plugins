---
name: hook-design
description: "用户要「写 hook、hooks.json、PreToolUse、PostToolUse、SessionStart、Stop、matcher、失败静默、跨工具 hook、hook 脚本、hook 输入输出」时加载。hook 的写法与结构：事件、matcher、输入输出协议、失败静默、跨工具兼容、脚本接线与测试。"
user-invocable: false
---

# hook 写法

hook 是事件驱动的确定性自动化。它不做语义判断；观测与注入型不阻塞事件链，门禁型只在确定违规时拒绝；自身失败一律静默。需要模型理解的判断写成 skill，确定性的检查与路由写成 hook 加脚本。

## 一、先判是否该用 hook

- 事件发生就必须自动跑，结果可机械判定，才用 hook。
- 需要 LLM 语义判断、文案质量、架构取舍，写成 skill 或评审，不写成 hook。
- hook 只做事件路由与解释器解析，确定性逻辑进脚本。
- 先判用途：观测型只记录与提醒，注入型给模型补上下文，门禁型在确定违规时拒绝。三者失败语义不同。
- 不为「可能有用」注册常驻 hook。hook 在每次事件都 spawn 进程，静默退出不等于零成本。

## 二、事件与 matcher

- 跨工具共有事件：`PostToolUse`、`SessionStart`、`Stop`、`PreToolUse`、`PostToolUseFailure`、`UserPromptSubmit`。
- 仅 Claude Code：`PreCompact`、`Notification`。关键路径不建在仅 Claude Code 的事件上。
- 工具事件的 matcher 覆盖 Bash 命令时必须同时覆盖 PowerShell。无 Git Bash 的 Windows 不注册 Bash 工具。
- `if` 按工具限定。Bash 与 PowerShell 拆两组各写各的，防忽略 `if` 时双 handler 重复触发。
- matcher 写工具名或通配，不用路径过滤。路径过滤在脚本内做。
- 事件与 matcher 的完整表读 [events.md](references/events.md)；跨工具差异读 [cross-tool.md](references/cross-tool.md)。

## 三、hooks.json 结构

- `hooks` 键下按事件分组，每组一个 `matcher` 与 `hooks` 数组。
- 每条 hook 写 `type: command`、`command`、`timeout`、`shell`、`onFailure`、可选 `statusMessage`。
- 路径用 `${CLAUDE_PLUGIN_ROOT}` 双引号包住，禁绝对路径。
- Windows 加 `"shell": "bash"` 与 `"onFailure": "continue"`。
- 命令走薄启动器，启动器只做解释器解析，不解析 YAML、不写业务逻辑。
- 同一事件的多个 hook 并行执行，不保证顺序。不要靠 hook 顺序传状态，状态写会话键控的临时文件。
- `async: true` 只用于不阻塞的观测；门禁与注入不能用 async，否则结果来不及生效。
- `once` 只在 skill frontmatter 声明的 hooks 上生效，插件 hooks 用会话状态自己去重。

## 四、输入协议

- stdin 一次读完再解析。公共字段有 `session_id`、`hook_event_name`、`cwd`、`transcript_path`、`permission_mode`。
- 工具事件另有 `tool_name`、`tool_input`、`tool_use_id`、`tool_response`。
- `Stop` 与 `SubagentStop` 用 `stop_hook_active` 防重入，需要助手输出时读 `last_assistant_message`，不依赖可能滞后的 transcript。
- `SessionStart` 按 `source` 区分启动、恢复、清空、压缩、分叉。
- 把 stdin 当不可信输入：缺字段、坏 JSON、类型不符按失败静默处理，不拼命令、不 eval、不把内容直接写进日志标题。
- Windows 路径反斜杠归一正斜杠后再用。
- 事件字段与 payload 示例读 [protocol.md](references/protocol.md)。

## 五、失败静默与门禁

hook 脚本绝不因自身失败阻塞 Claude：

- `set -uo pipefail`，每条命令 `|| true` 兜底，stderr 重定向。
- 配置、凭据、超时、解析失败一律静默 `exit 0`。
- 外部请求加 `--max-time`。
- 观测型与注入型：任何失败都静默放行，不弹 stderr。
- 门禁型：只在确定命中违规时拒绝，附可执行的原因；判定过程本身出错按失败静默放行。
- 阻塞是设计决策，不是错误路径。禁止用异常、超时或解析失败当拒绝理由。
- `onFailure` 只在明确需要失败即阻止的场景设 `block`，常规 hook 设 `continue`。
- 单次注入不超过 20 行或 2000 字符，只放结论与下一步；超限落日志，注入只留路径与摘要。

细则读 [fail-open.md](references/fail-open.md)。

## 六、输出协议

- 退出码：`0` 成功；`2` 阻止，仅对支持阻止的事件有效；其他按非阻塞错误处理。
- 要结构化控制就走 stdout 单行 JSON 并退出 `0`。stdout 除该 JSON 外不打印其他内容。
- 通用字段：`systemMessage` 给用户看，`hookSpecificOutput.hookEventName` 标识事件，`additionalContext` 注入模型上下文。
- `PreToolUse` 拒绝用 `hookSpecificOutput.permissionDecision` 的 `deny`，原因写 `permissionDecisionReason`。允许用 `allow`，不确定交回用户用 `ask`。
- 跨工具优先用 `permissionDecision` JSON。ZCode 的 `PostToolUse` 没有 exit 2 语义，红线降级为 `additionalContext` 加 exit `0`。
- 输出字段、各事件可用的决策控制与预算读 [protocol.md](references/protocol.md)。

## 七、脚本与 stdin

- 解释器走解析链：`command -v python3 || python || py`，逐个 `--version` 探测，跳过商店 stub。禁硬编码单名。
- stdin JSON 保留 snake_case alias：`tool_input.file_path`、`stop_hook_active`、`cwd`。
- 解析 JSON、状态机、报告结构放 Python 或 Node，不放 bash。禁 bash 内嵌大段 Python heredoc，禁 bash 解析 YAML。
- hook 日志走 CLI（`nexusops-host` 内置），插件侧禁带 hook 日志库副本。
- 状态写会话临时目录，不写插件安装目录。插件更新后安装路径会变。

## 八、测试

- 每条 hook 行为配一条经过包装器的用例：喂 payload 给 `.sh`，断言退出码与输出。
- 覆盖正常路径、缺字段、坏 JSON、超时、权限不足。
- 门禁型补一条「判定过程失败仍放行」的用例。
- 包装器预检分支与引擎检查一一对应，不留未测分支。

## 九、自检

- [ ] 这条 hook 确实是确定性、事件驱动、无 LLM 判断。
- [ ] 用途判对：观测、注入或门禁，失败语义与用途一致。
- [ ] 事件在跨工具共有集合内，仅 Claude Code 的事件没有承载关键路径。
- [ ] Bash 与 PowerShell 的 matcher 都覆盖，`if` 分组写对。
- [ ] 路径用 `${CLAUDE_PLUGIN_ROOT}` 双引号，没有绝对路径。
- [ ] stdin 当不可信输入，缺字段与坏 JSON 静默处理。
- [ ] 失败静默：`|| true`、stderr 重定向、外部请求有超时。
- [ ] 输出走约定协议，门禁用 `permissionDecision`，不用异常当拒绝。
- [ ] 确定性逻辑在脚本，bash 不解析 YAML、不写大段 heredoc。
- [ ] 每条 hook 行为有包装器用例，正常与失败路径都测。
- [ ] 状态不写插件安装目录，并行 hook 不靠顺序传状态。
