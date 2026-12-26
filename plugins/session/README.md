# session

会话上下文压缩与交接：状态行常显上下文占用与会话 ID，超限提醒/拦截；把当前会话上下文压缩成 Handoff，新会话粘贴续做提示词即可接续，并自动记录接手会话。

## 安装

```bash
claude plugin install session@nexusops-plugins --scope user
```

装后重启 Claude Code 生效。运行时需 Node.js ≥ 24。

## 行为

- **上下文水位**：状态行常显占用与完整会话 id；60% 提醒、70% 强制交接、85% 将满预警；压缩前兜底拦截；子代理水位 60/70/85 分档收敛。
- **交接**：`/session:handoff` 生成交接文件（frontmatter 仅 `id` / `from` / `to`，`id` 与文件名主干一致，格式 `handoff-<yyyyMMddHHmmssSSS>-<16位随机hex>`）；`handoff validate` 校验并发布为当前待接手交接；`handoff prompt` 输出带交接 id 的续做提示词（含“遇到歧义/缺失先 AskUserQuestion 确认”要求）。
- **接手**：用户在 new 会话粘贴提示词时，`UserPromptSubmit` 按提示词里的交接 id 全局查找交接文件（支持跨目录），原子写入 `to` 并清除该文件所在目录的当前引用；`SessionStart` 不认领、不注入。
- **恢复**：接手会话异常中断时，用户显式执行 `handoff release <file>` 清空 `to` 并重新发布。
- **历史**：缺少有效 Frontmatter（`id` / `from` / `to`）的旧文件只保留为历史，不自动认领。

数据全部落在用户级 `~/.nexusops/plugins/<dir-key>/`，不写项目仓库、不写日志流水：

```text
~/.nexusops/plugins/
  <dir-key>/
    handoff/                    # handoff-*.md + current-handoff.json + .lock
    sessions/                   # <session-id>.json（24h TTL）+ 锁
```

`<dir-key>` 是目录 key：git 仓库取仓库根目录（多 worktree 共用），非 git 目录取当前目录，格式为「目录名-绝对路径 sha1 前 8 位」，所以随便在哪个目录开会话也有独立的数据桶。

> 上下文窗口固定按 1M 计算，不按模型或环境变量推断。

## 命令

| 命令 | 用途 |
| --- | --- |
| `/session:handoff` | 生成、填写、校验交接并输出续做提示词 |
| `handoff release <file>` | 清空 `to` 并重新发布（已有其它待接手交接时不覆盖） |
| `handoff status` | 列出交接文件、`id`/`from`/`to` 与当前引用 |

## 配置

配置声明在 `.claude-plugin/plugin.json` 的 `userConfig`：启用插件时按需填写，之后可在 `/config` 面板（行名 `session.<字段>`）或 `claude plugin configure session` 修改；值存于 `settings.json` 的 `pluginConfigs.session.options`，改动在下次会话生效。

| 字段 | 默认 | 语义 |
| --- | --- | --- |
| `SESSION_CONTEXT_MODE` | `handoff` | 上下文快满时的干预强度：`handoff` 到交接阈值必须写 Handoff，未写拦截本轮结束；`warn` 只提醒不拦截；`off` 关闭 Stop / PreCompact / 子代理的提醒与拦截（状态行水位显示始终常开） |
| `SESSION_CONTEXT_WARN` | 60 | 水位提醒阈值（%）：占用达到后状态行加 `[WARN]`，钩子给出一次温和提醒，不拦截 |
| `SESSION_CONTEXT_HANDOFF` | 70 | 强制交接阈值（%）：占用达到后状态行追加「建议交接」，`handoff` 档位下未写交接会拦截本轮结束 |
| `SESSION_CONTEXT_CRITICAL` | 85 | 临界阈值（%）：占用达到后状态行显示「上下文将满」或估算剩余轮数并弹一次提示；子代理达到该水位拒绝扩展类工具 |
| `SESSION_DATA_ROOT` | `~/.nexusops/plugins` | 插件市场产物根目录：其下按 `<dir-key>` 分目录，每个目录含 `handoff/`（交接文件与当前待接手指针 `current-handoff.json`）和 `sessions/`（提醒去重与子代理水位状态，24 小时过期）；留空用默认，支持 `~` |

> 旧的 `SESSION_*` 环境变量仍作为 CLI / CI 场景的兜底（hook 内 `userConfig` 优先；手动执行 `session.mjs` 时可用 `CLAUDE_PLUGIN_OPTION_<字段>` 或 `SESSION_*` 传入）。
