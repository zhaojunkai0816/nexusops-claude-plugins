# hook 输入输出协议

正文已写协议要点。本文件放字段表、各事件差异与调试入口，写脚本或排查 hook 不生效时读。

## 一、通用输入字段

命令 hook 从 stdin 读一个 JSON 对象。公共字段：

| 字段 | 含义 |
| --- | --- |
| `session_id` | 当前会话标识 |
| `hook_event_name` | 触发的事件名 |
| `cwd` | 当前工作目录 |
| `transcript_path` | 会话记录路径，异步写入可能滞后 |
| `permission_mode` | 当前权限模式 |
| `prompt_id` | 当前提示词标识，首个输入前不存在 |
| `agent_id` / `agent_type` | 在子代理内触发时的代理标识与类型 |

事件附加字段：

| 事件 | 附加字段 |
| --- | --- |
| `PreToolUse` | `tool_name`、`tool_input`、`tool_use_id` |
| `PostToolUse` | 工具字段加 `tool_response` |
| `PostToolUseFailure` | 工具字段加 `error`、`is_interrupt` |
| `UserPromptSubmit` | `prompt` |
| `SessionStart` | `source`，取值见下文 |
| `Stop` | `stop_hook_active` 与最终文本字段 |

- `SessionStart` 的 `source` 取 `startup`、`resume`、`clear`、`compact`、`fork`。

- `tool_response` 的 schema 随工具变化，只解析需要的字段；它可能是对象、序列化字符串或内容块数组。
- `Stop` 需要助手最终文本时读 `last_assistant_message`，不读可能滞后的 transcript。
- `stop_hook_active` 为真表示本次继续已由 Stop hook 触发，防死循环。
- `SessionStart` 的 `source` 决定注入内容：启动给环境摘要，压缩给关键状态，恢复给续接提示。
- 事件专用字段以本机 `docs/references/claude/hooks.md` 或官方文档为准；版本升级后先核对再写。

## 二、退出码

| 退出码 | 含义 | 后续 |
| --- | --- | --- |
| `0` | 成功 | 应用 stdout JSON 字段，除阻止类字段外继续 |
| `2` | 阻止 | 在支持阻止的事件上停止动作，stderr 作为原因 |
| 其他 | 非阻塞错误 | 继续动作，`onFailure` 为 `block` 时按阻止处理 |

- 只有支持阻止的事件认 exit `2`。在 `PostToolUse` 等事件上，工具已经执行，exit `2` 只把 stderr 交给模型，不撤销已执行的动作。
- 要结构化控制时退出 `0` 并只打印一个 JSON 对象。混入其他 stdout 会被当成纯文本或解析失败。
- 失败静默的 hook 任何路径都退出 `0`，用 JSON 的 `additionalContext` 或日志表达结果。

## 三、stdout JSON 字段

```json
{
  "systemMessage": "给用户看的一句话",
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": "原因与改法",
    "additionalContext": "注入模型上下文的内容"
  }
}
```

| 字段 | 作用 | 注意 |
| --- | --- | --- |
| `systemMessage` | 显示给用户 | 不进模型上下文 |
| `hookEventName` | 标识事件 | 与触发事件一致 |
| `additionalContext` | 注入模型上下文 | 包装成系统提醒 |
| `permissionDecision` | 允许、拒绝、询问或延后 | 仅 `PreToolUse` |
| `permissionDecisionReason` | 拒绝或询问的原因 | 写可执行的下一步 |
| `decision` 与 `reason` | 顶层阻止 | 事件见下方 |
| `updatedInput` | 工具执行前替换参数 | 仅 `PreToolUse` |

- `hookEventName`、`additionalContext`、`permissionDecision` 与 `permissionDecisionReason` 位于 `hookSpecificOutput` 下。
- `systemMessage`、`decision` 与 `reason` 位于顶层。
- `decision` 与 `reason` 只在 `PostToolUse`、`PostToolUseFailure`、`Stop`、`UserPromptSubmit` 等可阻止事件使用。

各事件的决策控制：

| 事件 | 可用的决策 | 备注 |
| --- | --- | --- |
| `PreToolUse` | `permissionDecision` | 允许、拒绝、询问、延后 |
| `PostToolUse` | 顶层 `decision` + `reason` | 工具已运行，只能反馈 |
| `PostToolUseFailure` | 顶层 `decision` + `reason` | 同上 |
| `UserPromptSubmit` | 顶层 `decision` + `reason` | 拒绝提示词，不替换内容 |
| `Stop` | 顶层 `decision` + `reason` | 阻止停止，继续对话 |
| `SessionStart` | 仅 `additionalContext` | 无阻止能力 |

## 四、跨工具差异

- 两边 deny 都用 `permissionDecision` JSON，协议同形。
- Claude Code 侧可用 exit `2` 加 stderr；ZCode 的 `PostToolUse` 没有 exit `2` 语义，改用 `additionalContext` 加 exit `0`。
- ZCode 读同一 `hooks.json`，stdin 保留 snake_case alias；需用户开 `~/.zcode/cli/config.json` 的 `hooks.enabled`。
- 跨工具只用共有事件，仅 Claude Code 的事件不承载关键路径。

## 五、输出预算与并行

- 单次 `additionalContext`、`systemMessage`、纯 stdout 合计限 20 行或 2000 字符，超出落日志，注入只留路径与摘要。
- 官方对 `additionalContext`、`systemMessage`、`initialUserMessage` 与纯 stdout 另有 10000 字符上限，团队预算更严。
- 同一事件的多个 hook 并行执行，返回顺序不保证；汇聚时按事件与 session 键合并，不靠先后。
- 同一事实一次会话只完整注入一次，重复触发补一行状态。

## 六、调试

- 跑 `claude --debug` 看 hook 执行、JSON 解析与匹配器命中。
- 会话记录里出现 `<hook name> hook error` 时，先查脚本退出码与 JSON schema。
- 退出 `0` 的 stderr 模型看不到；要模型看到，改用 `additionalContext` 或 exit `2` 的 stderr。
- hook 不触发时依次查：事件名拼写、matcher、`if` 条件、`shell` 字段、脚本可执行权限、Windows 是否缺少 Git Bash。
