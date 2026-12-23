# Hook 失败静默、运行协议校正与调试

写 hook 脚本、排查 hook 不生效或核对失败策略时读本文件。平台协议（stdin 字段、退出码、stdout JSON 字段与各事件决策控制）加载 `plugin-dev:hook-development` 并按目标版本官方文档核对；本文件维护失败静默策略、解释器解析、输出预算与对官方基线的实测校正。

## 平台实测校正

- `systemMessage` 显示给用户，不进模型上下文；进模型上下文用 `hookSpecificOutput.additionalContext`。
- `hookEventName`、`additionalContext`、`permissionDecision` 与 `permissionDecisionReason` 位于 `hookSpecificOutput` 下；`systemMessage`、`decision` 与 `reason` 位于顶层。
- `decision` 与 `reason` 只在 `PostToolUse`、`PostToolUseFailure`、`Stop`、`UserPromptSubmit` 等可阻止事件使用；`SessionStart` 只支持 `additionalContext`。
- `PostToolUse` 等事件上工具已执行，exit `2` 只把 stderr 交给模型，不撤销已执行动作。
- `Stop` 需要助手最终文本时读 `last_assistant_message`，不读可能滞后的 transcript；`stop_hook_active` 为真表示本次继续已由 Stop hook 触发。
- `tool_response` 的 schema 随工具变化，只解析需要的字段；它可能是对象、序列化字符串或内容块数组。
- `SessionStart` 的 `source` 取 `startup`、`resume`、`clear`、`compact`、`fork`，决定注入内容：启动给环境摘要，压缩给关键状态，恢复给续接提示。
- 把 stdin 当不可信输入：缺字段、坏 JSON、类型不符按失败静默处理，不拼命令、不 eval、不把内容直接写进日志标题。

## 失败静默与门禁

hook 脚本绝不因自身失败阻塞 Claude：

- `set -uo pipefail`，每条命令 `|| true` 兜底，stderr 重定向。
- 配置、凭据、超时、解析失败一律静默 `exit 0`。
- 外部请求加 `--max-time`。
- 观测型与注入型：任何失败都静默放行，不弹 stderr。
- 门禁型：只在确定命中违规时拒绝，附可执行的原因；判定过程本身出错按失败静默放行。
- 阻塞是设计决策，不是错误路径。禁止用异常、超时或解析失败当拒绝理由。
- `onFailure` 只在明确需要失败即阻止的场景设 `block`，常规 hook 设 `continue`。

## 解释器解析与脚本

- 解析链：`command -v python3 || command -v python || command -v py`。
- 逐个 `--version` 探测，跳过 WindowsApps 商店 stub。
- 禁硬编码单名，禁假设 `python3` 一定存在。
- 启动器只做解析与转发，不解析 YAML，不写业务逻辑。
- 解析 JSON、状态机、报告结构放 Python 或 Node，不放 bash。禁 bash 内嵌大段 Python heredoc，禁 bash 解析 YAML。
- hook 日志写入走目标环境提供的日志 CLI 或项目日志约定；插件侧禁带 hook 日志库副本。
- 状态写会话临时目录，不写插件安装目录。插件更新后安装路径会变。

## 输出预算与并行

- 单次 `additionalContext`、`systemMessage`、纯 stdout 合计限 20 行或 2000 字符，超出落日志，注入只留路径与摘要。
- 官方对 `additionalContext`、`systemMessage`、`initialUserMessage` 与纯 stdout 另有 10000 字符上限，本插件预算更严。
- 同一事件的多个 hook 并行执行，返回顺序不保证；汇聚时按事件与 session 键合并，不靠先后。
- 同一事实一次会话只完整注入一次，重复触发补一行状态。
- 超限内容写 `.claude/logs/<来源>/`，注入只留路径与摘要。
- 结论先行，下一步在后；不用内部代号。

## 调试

- 跑 `claude --debug` 看 hook 执行、JSON 解析与匹配器命中。
- 会话记录里出现 `<hook name> hook error` 时，先查脚本退出码与 JSON schema。
- 退出 `0` 的 stderr 模型看不到；要模型看到，改用 `additionalContext` 或 exit `2` 的 stderr。
- hook 不触发时依次查：事件名拼写、matcher、`if` 条件、`shell` 字段、脚本可执行权限、Windows 是否缺少 Git Bash。

## 自检

- [ ] 这条 hook 确实是确定性、事件驱动、无 LLM 判断。
- [ ] 用途判对：观测、注入或门禁，失败语义与用途一致。
- [ ] stdin 当不可信输入，缺字段与坏 JSON 静默处理。
- [ ] 失败静默：`|| true`、stderr 重定向、外部请求有超时。
- [ ] 输出走约定协议，门禁用 `permissionDecision`，不用异常当拒绝。
- [ ] 确定性逻辑在脚本，bash 不解析 YAML、不写大段 heredoc。
- [ ] 每条 hook 行为有包装器用例，正常与失败路径都测。
- [ ] 状态不写插件安装目录，并行 hook 不靠顺序传状态。
