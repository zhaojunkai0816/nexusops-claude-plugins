# Hook 事件、matcher 与跨工具兼容

选事件、写 matcher、搭 hooks.json 或做跨工具兼容时读本文件。平台事件字段与行为以目标版本官方文档和宿主实测为准。

## 事件表

| 事件 | 何时触发 | 跨工具 | 典型用途 |
| --- | --- | --- | --- |
| `SessionStart` | 会话启动 | 是 | 环境体检、记忆保鲜、清理过期占位 |
| `UserPromptSubmit` | 用户提交 prompt | 是 | 注入上下文、前置提醒 |
| `PreToolUse` | 工具调用前 | 是 | 拦截危险命令、权限门 |
| `PostToolUse` | 工具调用后 | 是 | 格式化、lint、观测采集 |
| `PostToolUseFailure` | 工具调用失败 | 是 | 失败提醒、补采 |
| `Stop` | 本轮结束 | 是 | 强制交接、收尾检查 |
| `PreCompact` | 上下文压缩前 | 仅 Claude Code | 兜底保存，不承载关键路径 |
| `Notification` | 通知事件 | 仅 Claude Code | 提示 |

跨工具共有事件：`PostToolUse`、`SessionStart`、`Stop`、`PreToolUse`、`PostToolUseFailure`、`UserPromptSubmit`。跨工具 hook 只用这几个事件；仅 Claude Code 的事件只承载兜底，不承载关键路径。

## matcher

- matcher 写工具名或通配，如 `Bash`、`Edit|Write`、`*`。
- 工具事件的 matcher 覆盖 Bash 时必须同时覆盖 PowerShell。无 Git Bash 的 Windows 不注册 Bash 工具。
- `if` 按工具限定，如 `Bash(git commit *)`。Bash 与 PowerShell 拆两组各写各的，防某工具忽略 `if` 时双 handler 重复触发。
- 不用 matcher 做路径过滤；路径过滤在脚本内。
- 同一个事件的多条 hook 合并到一个 `hooks` 数组，避免重复注册。
- `if` 不作为权限边界，权限边界用项目 `permissions.deny`。

## hooks.json 结构

- `hooks` 键下按事件分组，每组一个 `matcher` 与 `hooks` 数组。
- 每条 hook 写 `type: command`、`command`、`timeout`、`shell`、`onFailure`、可选 `statusMessage`。
- 路径用 `${CLAUDE_PLUGIN_ROOT}` 双引号包住，禁绝对路径。
- Windows 加 `"shell": "bash"` 与 `"onFailure": "continue"`。
- 命令走薄启动器，启动器只做解释器解析，不解析 YAML、不写业务逻辑。
- 同一事件的多个 hook 并行执行，不保证顺序。不要靠 hook 顺序传状态，状态写会话键控的临时文件。
- `async: true` 只用于不阻塞的观测；门禁与注入不能用 async，否则结果来不及生效。
- `once` 只在 skill frontmatter 声明的 hooks 上生效，插件 hooks 用会话状态自己去重。

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "bash \"${CLAUDE_PLUGIN_ROOT}/hooks/scripts/run.sh\" check.mjs",
            "timeout": 10,
            "shell": "bash",
            "onFailure": "continue"
          }
        ]
      }
    ]
  }
}
```

## 跨工具差异

- 两边 deny 都用 `permissionDecision` JSON，协议同形。
- Claude Code 侧可用 exit `2` 加 stderr；ZCode 的 `PostToolUse` 没有 exit `2` 语义，改用 `additionalContext` 加 exit `0`。
- ZCode 读同一 `hooks.json`，stdin 保留 snake_case alias：`tool_input.file_path`、`stop_hook_active`、`cwd`。
- 需要用户开 `~/.zcode/cli/config.json` 的 `hooks.enabled`。
- 路径反斜杠归一正斜杠后再用。
- mod 仅 Claude Code：入口在 `hooks/hooks.json` 的 `modules` 键，`export function register(on)`，配 `tests/*.test.ts`。跨工具插件在 README 标注 ZCode 侧降级。

## 常见错误

- matcher 只写 `Bash`，Windows 无 Git Bash 时不触发。
- `if` 写在一个 handler 里同时匹配 Bash 与 PowerShell，某工具忽略 `if` 时重复触发。
- 用 matcher 过滤路径，结果每次编辑都 spawn 进程再在脚本里过滤，冷路径开销全量发生。
- 把关键路径建在 `PreCompact` 上，其他工具不触发。

## 自检

- [ ] 跨工具 hook 只用共有事件。
- [ ] deny 在 Claude Code 与 ZCode 两侧语义都写对。
- [ ] stdin 保留 snake_case alias，路径已归一。
- [ ] 仅 Claude Code 的机制在 README 标了降级。
- [ ] 关键路径不建在仅 Claude Code 的事件上。
- [ ] Bash 与 PowerShell 的 matcher 都覆盖，`if` 分组写对。
- [ ] 路径用 `${CLAUDE_PLUGIN_ROOT}` 双引号，没有绝对路径。
