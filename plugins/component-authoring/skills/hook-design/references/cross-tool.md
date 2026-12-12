# 跨工具 hook

## 一、共有事件

ZCode 与 Claude Code 共有：`PostToolUse`、`SessionStart`、`Stop`、`PreToolUse`、`PostToolUseFailure`、`UserPromptSubmit`。跨工具 hook 只用这几个事件。

仅 Claude Code：`PreCompact`、`Notification`、mod。只在这些事件上承载兜底，不承载关键路径。

## 二、deny 协议

- 两边 deny 都用 `permissionDecision` JSON，协议同形。
- Claude Code 侧可保持 exit 2 加 stderr。
- ZCode 的 `PostToolUse` 没有 exit 2 语义，红线降级为 `additionalContext` 加 exit 0。

## 三、stdin 兼容

- ZCode 读同一 `hooks.json`，stdin 保留 snake_case alias：`tool_input.file_path`、`stop_hook_active`、`cwd`。
- 需要用户开 `~/.zcode/cli/config.json` 的 `hooks.enabled`。
- 路径反斜杠归一正斜杠后再用。

## 四、mod

- mod 仅 Claude Code，进程内事件与界面。
- 跨工具插件在 README 标注 ZCode 侧降级。
- mod 入口在 `hooks/hooks.json` 的 `modules` 键，`export function register(on)`，配 `tests/*.test.ts`。

## 五、自检

- [ ] 跨工具 hook 只用共有事件。
- [ ] deny 在 Claude Code 与 ZCode 两侧语义都写对。
- [ ] stdin 保留 snake_case alias，路径已归一。
- [ ] 仅 Claude Code 的机制在 README 标了降级。
- [ ] 关键路径不建在仅 Claude Code 的事件上。
