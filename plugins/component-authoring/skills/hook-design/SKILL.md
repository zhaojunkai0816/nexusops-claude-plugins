---
name: hook-design
description: "用户要「写 hook、hooks.json、PreToolUse、PostToolUse、SessionStart、Stop、matcher、失败静默、跨工具 hook、hook 脚本」时加载。hook 的写法与结构：事件、matcher、失败静默、跨工具兼容、脚本接线与测试。"
user-invocable: false
---

# hook 写法

hook 是事件驱动的确定性自动化。它不做语义判断，不阻塞事件链，失败静默。需要模型理解的判断写成 skill，确定性的检查与路由写成 hook 加脚本。

## 一、先判是否该用 hook

- 事件发生就必须自动跑，结果可机械判定，才用 hook。
- 需要 LLM 语义判断、文案质量、架构取舍，写成 skill 或评审，不写成 hook。
- hook 只做事件路由与解释器解析，确定性逻辑进脚本。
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

## 四、失败静默

hook 脚本绝不阻塞 Claude：

- `set -uo pipefail`，每条命令 `|| true` 兜底，stderr 重定向。
- 配置、凭据、超时、解析失败一律静默 `exit 0`。
- 外部请求加 `--max-time`。
- 不弹 stderr，不返回非零退出码，不阻塞事件链。
- 单次注入不超过 20 行或 2000 字符，只放结论与下一步；超限落日志，注入只留路径与摘要。

细则读 [fail-open.md](references/fail-open.md)。

## 五、脚本与 stdin

- 解释器走解析链：`command -v python3 || python || py`，逐个 `--version` 探测，跳过商店 stub。禁硬编码单名。
- stdin JSON 保留 snake_case alias：`tool_input.file_path`、`stop_hook_active`、`cwd`。
- Windows 路径反斜杠归一正斜杠后再用。
- 解析 JSON、状态机、报告结构放 Python 或 Node，不放 bash。禁 bash 内嵌大段 Python heredoc，禁 bash 解析 YAML。
- hook 日志走 CLI（`nexusops-host` 内置），插件侧禁带 hook 日志库副本。

## 六、测试

- 每条 hook 行为配一条经过包装器的用例：喂 payload 给 `.sh`，断言退出码与输出。
- 覆盖正常路径、缺字段、坏 JSON、超时、权限不足。
- 包装器预检分支与引擎检查一一对应，不留未测分支。

## 七、自检

- [ ] 这条 hook 确实是确定性、事件驱动、无 LLM 判断。
- [ ] 事件在跨工具共有集合内，仅 Claude Code 的事件没有承载关键路径。
- [ ] Bash 与 PowerShell 的 matcher 都覆盖，`if` 分组写对。
- [ ] 路径用 `${CLAUDE_PLUGIN_ROOT}` 双引号，没有绝对路径。
- [ ] 失败静默：`|| true`、stderr 重定向、静默 exit 0、外部请求有超时。
- [ ] 解释器解析链与 stdin 路径归一写对。
- [ ] 确定性逻辑在脚本，bash 不解析 YAML、不写大段 heredoc。
- [ ] 每条 hook 行为有包装器用例，正常与失败路径都测。
