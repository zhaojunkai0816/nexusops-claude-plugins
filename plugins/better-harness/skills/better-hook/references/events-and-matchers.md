# Hook 事件、matcher 与 hooks.json

选事件、写 matcher 或搭 hooks.json 时读本文件。平台事件字段与行为以目标版本官方文档和宿主实测为准。

## 事件表

| 事件 | 何时触发 | 典型用途 |
| --- | --- | --- |
| `SessionStart` | 会话启动 | 环境体检、记忆保鲜、清理过期占位 |
| `UserPromptSubmit` | 用户提交 prompt | 注入上下文、前置提醒 |
| `PreToolUse` | 工具调用前 | 拦截危险命令、权限门 |
| `PostToolUse` | 工具调用后 | 格式化、lint、观测采集 |
| `PostToolUseFailure` | 工具调用失败 | 失败提醒、补采 |
| `Stop` | 本轮结束 | 强制交接、收尾检查 |
| `PreCompact` | 上下文压缩前 | 兜底保存，不承载关键路径 |
| `Notification` | 通知事件 | 提示 |

## matcher

- matcher 写工具名或通配，如 `Bash`、`Edit|Write`、`*`。
- 工具事件的 matcher 覆盖 Bash 时必须同时覆盖 PowerShell。无 Git Bash 的 Windows 不注册 Bash 工具。
- `if` 按工具限定，如 `Bash(git commit *)`。Bash 与 PowerShell 拆两组各写各的，防某工具忽略 `if` 时双 handler 重复触发。
- 不用 matcher 做路径过滤；路径过滤在脚本内。
- 同一个事件的多条 hook 合并到一个 `hooks` 数组，避免重复注册。
- `if` 不作为权限边界，权限边界用项目 `permissions.deny`。

## hooks.json 结构

- `hooks` 键下按事件分组，每组一个 `matcher` 与 `hooks` 数组。
- command 型 hook 写 `type: command`、`command`、`timeout`、`shell`、`onFailure`、可选 `statusMessage`；其他处理器类型按目标版本文档核验。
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
        "matcher": "Bash|PowerShell",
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

## 平台差异与注意点

- 事件名、可用决策字段和 stdin 字段名以目标 Claude Code 版本的官方文档为准。
- 路径反斜杠归一正斜杠后再用。
- mod 入口在 `hooks/hooks.json` 的 `modules` 键，`export function register(on)`，配 `tests/*.test.ts`。

## 常见错误

- matcher 只写 `Bash`，Windows 无 Git Bash 时不触发。
- `if` 写在一个 handler 里同时匹配 Bash 与 PowerShell，导致重复触发或漏触发。
- 用 matcher 过滤路径，结果每次编辑都 spawn 进程再在脚本里过滤，冷路径开销全量发生。
- 把关键路径建在 `PreCompact` 上，压缩未触发时关键逻辑漏跑。

## 自检

- [ ] 事件名与可用决策字段按目标 Claude Code 版本核实。
- [ ] deny 使用 `permissionDecision` JSON，退出语义按目标事件写对。
- [ ] stdin 字段按目标版本读取，路径已归一。
- [ ] 关键路径不建立在不可靠的兜底事件上。
- [ ] Bash 与 PowerShell 的 matcher 都覆盖，`if` 分组写对。
- [ ] 路径用 `${CLAUDE_PLUGIN_ROOT}` 双引号，没有绝对路径。
