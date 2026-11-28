---
name: hook-development
description: "Claude Code 插件 hook 开发方法论：事件面与选型（command/prompt 双型）、hooks.json 配置格式、matcher 语法、stdin 输入与 JSON 输出协议、exit 码语义、失败静默纪律、跨工具（ZCode）与 Windows 兼容、调试排障。当用户要「写 hook、加 PreToolUse/PostToolUse/Stop/SessionStart 钩子、拦截危险命令、事件驱动自动化、hook 不触发、hook 调试」或提到 hook 事件、matcher、exit 2、additionalContext 时使用。"
user-invocable: false
---

# hook-development —— 插件 hook 开发方法论

本 skill 给「写好事件驱动 hook」的通用方法论。hook 脚本的语言选型与跨平台红线查 `plugin-dev:plugin-structure`；本 skill 是 hook 的单一方法论文档。

## 场景路由（按需跳读）

| 场景 | 读哪节 |
| --- | --- |
| 从零写一个 hook | 一 → 二 → 三 → 四顺序读 |
| hook 脚本怎么写不阻塞 | 五（失败静默，硬约束） |
| 要在 ZCode / Windows 上也能跑 | 六（兼容，硬约束） |
| 安全校验 / 性能 / 条件激活 | 七 |
| hook 不触发 / 调试 | 八 |

## 一、hook 是什么、类型怎么选

hook 是挂在 Claude Code 事件上的自动化：校验工具调用、注入上下文、收尾把关。事件到点，匹配的 hook 并行执行。

| 型 | 形态 | 适用 |
| --- | --- | --- |
| command 型 | 跑一条 shell 命令 | 确定性检查：模式匹配、文件操作、格式校验；快且零推理成本，默认选它 |
| prompt 型 | 发一段提示给模型判 | 需要语义判断的拦截（「这次写入是否危险」）；每次事件一次 LLM 调用，热路径慎用 |

选型口诀：

- 模式匹配 / bash 能做 → command 型。
- 语义模糊必须推理才判 → prompt 型。
- 能用确定性规则表达的一律不上 prompt 型。

## 二、事件面

| 事件 | 时机 | 典型用途 | 跨工具 |
| --- | --- | --- | --- |
| PreToolUse | 工具执行前 | 门禁：allow / deny / ask、改写参数 | 共有 |
| PostToolUse | 工具执行后 | 反馈、lint 投影、观测 | 共有 |
| PostToolUseFailure | 工具失败后 | 失败兜底、告警 | 共有 |
| UserPromptSubmit | 用户提交提示 | 注入上下文、校验 | 共有 |
| Stop | 主会话将收尾 | 完成度复查、续跑拦截 | 共有 |
| SubagentStop | 子代理将收尾 | 子任务完成校验 | 共有 |
| SessionStart | 会话启动 | 装载上下文、写环境变量 | 共有 |
| SessionEnd | 会话结束 | 清理、日志 | 共有 |
| PreCompact | 压缩上下文前 | 兜底注入关键信息 | 仅 Claude Code |
| Notification | 通知发出 | 记录、联动 | 共有 |

跨工具红线：关键链路只建在两边共有事件上；`PreCompact` 仅 Claude Code 触发，只放不阻塞主链路的兜底注入，禁把核心行为建在其上。

## 三、配置格式与 matcher

插件用 `hooks/hooks.json`，wrapper 格式（`hooks` 键包住事件表，可与 `plugin.json` 的 `hooks` 字段二选一）：

```json
{
  "description": "写入门禁与状态注入",
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "bash \"${CLAUDE_PLUGIN_ROOT}/hooks/scripts/validate.sh\"",
            "timeout": 30,
            "shell": "bash",
            "onFailure": "continue"
          }
        ]
      }
    ]
  }
}
```

settings 直排格式的区别只有一层：settings.json 里事件表直接在顶层，无 wrapper；插件侧必须 wrapper。

matcher 语法（大小写敏感）：

- 精确：`"Write"`。
- 多个：`"Read|Write|Edit"`。
- 全部：`"*"`。
- 正则：`"mcp__.*__delete.*"`。
- 按工具拆组：工具事件覆盖 Bash 命令的 matcher 必须与 PowerShell 分开两组各写各的（防不支持 `if` 的宿主双触发，详见第六节）。

## 四、输入输出协议

stdin 输入为 JSON。公共字段：`session_id` / `transcript_path` / `cwd` / `permission_mode` / `hook_event_name`。

事件附加字段：

- PreToolUse·PostToolUse 带 `tool_name` + `tool_input`（PostToolUse 另有 `tool_result`）。
- UserPromptSubmit 带 `user_prompt`。
- Stop 带 `reason`。

宿主保留 snake_case alias（`tool_input.file_path`、`stop_hook_active`），解析时以它为准。Windows 传来的路径反斜杠先归一正斜杠再用。

环境变量：`$CLAUDE_PROJECT_DIR`（项目根）、`$CLAUDE_PLUGIN_ROOT`（插件根，路径引用一律用它）、`$CLAUDE_ENV_FILE`（仅 SessionStart：往里写 `export KEY=value` 可持久化会话环境变量）。

exit 码语义：

- `0` 成功，stdout 进 transcript。
- `2` 阻塞错误，stderr 回灌给模型，仅 PreToolUse 门禁与 Stop 拦截类用。
- 其他非零为非阻塞失败。

宿主差异：部分宿主的 PostToolUse 无 exit 2 反馈语义。跨工具 hook 的「红线提醒」在 PostToolUse 上一律降级为输出 `additionalContext` JSON + exit 0，只有 PreToolUse 门禁保留 exit 2。

结构化输出（stdout JSON）：

- 门禁裁决：`hookSpecificOutput.permissionDecision` = `allow` / `deny` / `ask`。
- 可带 `updatedInput` 改写参数。
- 拦截续跑：`decision` = `approve` / `block` + `reason`（Stop 类）。
- 上下文注入：`hookSpecificOutput.additionalContext`（字符串）。
- 通用：`systemMessage`（给模型的说明）、`continue`（false 中止）、`suppressOutput`（隐藏 stdout）。

用户可见文案纪律：deny reason / 弹窗第一句说结论，第二句说下一步；不写内部代号与档位词。

## 五、失败静默（硬约束）

hook 绝不阻塞、绝不吵。任何失败（配置缺失、命令不存在、超时、解析错）一律静默 exit 0：

```bash
# !/usr/bin/env bash
set -uo pipefail

main() {
  command -v jq >/dev/null 2>&1 || exit 0
  input=$(cat)
  echo "$input" | jq -r '.tool_input.file_path // empty' || exit 0
}
main "$@" || exit 0
```

- 兜底层 `|| true` / `|| exit 0` 包住全函数。
- stderr 重定向 `/dev/null`（或只在 Claude Code 侧门禁里用）。
- 网络调用加 `--max-time`。
- 配置项缺失或 `enabled: false` 直接 exit 0。
- 诊断信息不弹给用户：诊断逻辑移到独立 command，用户主动调时才输出。
- 解释器不硬编码：bash 走 `command -v python3 || python || py` 解析链逐个 `--version` 探测。
- 探测要跳过 Windows 商店 stub。
- curl 带 `--max-time`。

## 六、跨工具与 Windows 兼容（硬约束）

要同时在多宿主跑的 hook（插件hooks 默认要求）：

1. 事件只用共有集（见第二节表格）。
2. 仅单宿主交付的 mod/进程内 hook 不受此限，README 标注降级。
3. hooks.json 引脚本用 shell 形式：`bash "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/x.sh"` 双引号包路径，配 `"shell": "bash"` + `"onFailure": "continue"`。
4. 禁写死绝对路径。
5. Bash 工具的 matcher 必须拆组：覆盖 Bash 命令的检查给 Bash 与 PowerShell 各一组 matcher（无 Git Bash 的 Windows 宿主不注册 Bash 工具，只写 `Bash` 永不触发）。
6. `if` 条件按工具限定，防双 handler 重复触发。
7. ZCode 差异：读同一 hooks.json、stdin 同形、输出同 `additionalContext`。
8. PostToolUse 无 exit 2（见第四节）。
9. 宿主侧需开启 hooks 开关，README 写明装机要求。
10. 脚本内路径：stdin JSON 反斜杠归一，临时目录 `mktemp -d`。
11. 禁 GNU 专属命令（`readlink -f` / `stat -c` 等）与 bash 4+ 语法。

## 七、安全、性能与条件激活

安全：

- stdin 输入不可信：字段值先校验格式再用。
- 变量一律双引号包裹（注入面）。
- 路径检查：`..` 穿越与敏感文件（凭据、`.env` 类）在 PreToolUse 门禁里 deny。
- 凭据只进项目本地配置载体。
- hook 不落敏感信息进日志。

性能：

- 同事件命中多个 hook 并行执行：互不可见输出、顺序不确定，hook 之间禁依赖。
- 快检查用 command 型，热路径少 I/O。
- prompt 型留冷路径语义判断。
- `timeout` 按需设置（command 默认 60s、prompt 默认 30s），长任务 hook 是体验事故。

条件激活（临时开关）：flag 文件或项目配置判断，不满足静默 exit 0：

```bash
FLAG="$CLAUDE_PROJECT_DIR/.strict-mode"
[ -f "$FLAG" ] || exit 0
```

激活机制写进插件 README（用户要知道怎么开关）。

## 八、调试与生命周期

- 装载时机：hook 配置在会话启动时装载，改完 hooks.json / 脚本必须重启才生效，无热更新。
- 会话内 `/hooks` 命令查当前已装载 hook。
- `claude --debug` 看注册、执行、输入输出 JSON 与耗时。
- 管道直测脚本（不进会话）：

```bash
echo '{"tool_name":"Write","tool_input":{"file_path":"/tmp/x"}}' | bash hooks/scripts/validate.sh; echo "exit=$?"
```

- 输出必须是合法 JSON：`./hook.sh < test-input.json | jq .` 验证。
- 装载期校验：hooks.json 非法 JSON 整包装载失败。
- 脚本缺失告警，debug 模式可见语法错。

## 九、发版前自检

- `claude plugin validate <plugin-dir>` 过（hooks.json schema、变量引号）。
- 每条 hook 管道直测：正常、缺 jq、坏 stdin、超时四分支全 exit 0 或预期裁决。
- 跨平台扫一遍：无 GNU 专属、无 bash 4+ 专属、解释器走解析链。
- README 写明：hook 干什么、怎么开关、跨宿主降级口径。
