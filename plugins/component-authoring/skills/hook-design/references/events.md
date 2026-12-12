# hook 事件与 matcher

## 一、事件表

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

## 二、matcher

- matcher 写工具名或通配，如 `Bash`、`Edit|Write`、`*`。
- 工具事件的 matcher 覆盖 Bash 时必须同时覆盖 PowerShell。
- 不用 matcher 做路径过滤；路径过滤在脚本内。
- 同一个事件的多条 hook 合并到一个 `hooks` 数组，避免重复注册。

## 三、`if` 条件

- `if` 按工具限定，如 `Bash(git commit *)`。
- Bash 与 PowerShell 拆两组各写各的，防某工具忽略 `if` 时双 handler 重复触发。
- `if` 不作为权限边界，权限边界用项目 `permissions.deny`。

## 四、hooks.json 骨架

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

## 五、常见错误

- matcher 只写 `Bash`，Windows 无 Git Bash 时不触发。
- `if` 写在一个 handler 里同时匹配 Bash 与 PowerShell，某工具忽略 `if` 时重复触发。
- 用 matcher 过滤路径，结果每次编辑都 spawn 进程再在脚本里过滤，冷路径开销全量发生。
- 把关键路径建在 `PreCompact` 上，其他工具不触发。
