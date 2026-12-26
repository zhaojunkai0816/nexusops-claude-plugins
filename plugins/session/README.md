# session

会话上下文压缩与交接：状态行常显上下文占用与会话 ID，超限提醒/拦截；把当前会话上下文压缩成 Handoff，新会话粘贴续做提示词即可接续，并自动记录接手会话。

## 安装

```bash
claude plugin install session@nexusops-plugins --scope user
```

装后重启 Claude Code 生效。运行时需 Node.js ≥ 24。

## 行为

- **上下文水位**：状态行常显占用与完整会话 id；60% 提醒、70% 硬门要求先写交接、85% 将满预警；压缩前兜底拦截；子代理水位 60/70/85 分档收敛。
- **交接**：`/session:handoff` 生成交接文件（frontmatter 仅 `from` / `to`）；`handoff validate` 校验并发布为当前待接手交接；`handoff prompt` 输出带 `[HANDOFF_CONTINUE]` 标记的续做提示词。
- **接手**：用户在 new 会话粘贴提示词时，`UserPromptSubmit` 识别标记与路径，原子写入 `to` 并清除当前引用；`SessionStart` 不认领、不注入。
- **恢复**：接手会话异常中断时，用户显式执行 `handoff release <file>` 清空 `to` 并重新发布。
- **历史**：缺少有效 Frontmatter（`from` / `to`）的旧文件只保留为历史，不自动认领。

交接文件落用户级 `~/.nexusops/handoff/<项目>/`；当前待接手引用为项目目录下 `current-handoff.json`；提醒去重状态落 `~/.nexusops/session/states/<项目>/`（24h TTL，不写项目仓库、不写日志流水）。

> 窗口口径（钩子与状态行共用）：`SESSION_CONTEXT_WINDOW` → `CLAUDE_CODE_MAX_CONTEXT_TOKENS` → `SESSION_MODEL_WINDOWS` / 内置模型表 / `[1m]` → 1M，并与 `CLAUDE_CODE_AUTO_COMPACT_WINDOW` 取小。

## 命令

| 命令 | 用途 |
| --- | --- |
| `/session:handoff` | 生成、填写、校验交接并输出续做提示词 |
| `handoff release <file>` | 清空 `to` 并重新发布（已有其它待接手交接时不覆盖） |
| `handoff status` | 列出交接文件、`from`/`to` 与当前引用 |

## 配置

全部走 Claude Code 自身的 `settings.json` `env` 段（项目 `.claude/settings.json`、个人 `.claude/settings.local.json`、用户 `~/.claude/settings.json`）。

| 键 | 默认 | 语义 |
| --- | --- | --- |
| `SESSION_CONTEXT_MODE` | handoff | Stop/PreCompact/子代理干预档位：`off` / `warn` / `handoff`（状态行显示常开） |
| `SESSION_CONTEXT_WARN` | 60 | 水位提醒阈值（%） |
| `SESSION_CONTEXT_HANDOFF` | 70 | 交接硬门阈值（%） |
| `SESSION_CONTEXT_CRITICAL` | 85 | 临界阈值（%） |
| `SESSION_CONTEXT_WINDOW` | 按模型 | 显式上下文窗口 tokens（钩子与状态行同源） |
| `SESSION_MODEL_WINDOWS` | — | 模型别名窗口映射，如 `my-gateway-alias=1m` |
| `SESSION_HOME` | `~/.nexusops/session` | 会话去重状态根目录 |
| `SESSION_HANDOFF_DIR` | `~/.nexusops/handoff` | 交接文件根目录 |
