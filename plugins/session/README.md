# session

上下文水位监控与 Handoff 会话交接插件。

- 状态行常显上下文占用与完整会话 id
- 占用达到阈值时提醒、要求写交接或预警将满
- 把当前会话压缩成 Handoff，新会话粘贴续做提示词即可接续，支持跨目录认领

## 安装

```bash
claude plugin install session@nexusops-plugins --scope user
```

重启 Claude Code 后生效，运行时需要 Node.js ≥ 24。

## 使用

### 生成交接

在需要压缩上下文的会话里执行：

```text
/session:handoff
```

插件会创建 Handoff 文件、供你填写内容，然后校验并发布为“当前待接手交接”，最后输出一段续做提示词。

交接文件 frontmatter：

```yaml
---
id: "handoff-<yyyyMMddHHmmssSSS>-<16位随机hex>"
from: "<来源会话>"
to: ""
---
```

文件名主干与 `id` 一致。

### 新会话接续

在新会话里直接粘贴续做提示词。第一句包含 Handoff id，例如：

```text
你正在接手一份会话交接（handoff-20261226113100407-bebc66b7fd76bfcd），请按以下要求继续：
```

插件会按 id 找到交接文件，写入 `to` 并清除待接手指针。不要求新会话与来源会话在同一目录。

续做提示词里还要求：遇到歧义、缺失、前后矛盾或与实际环境不一致时，先用 AskUserQuestion 与用户确认。

### 手动命令

| 命令 | 用途 |
| --- | --- |
| `handoff new` | 创建交接骨架 |
| `handoff validate <file>` | 校验结构，并在 `to` 为空时发布为当前待接手交接 |
| `handoff prompt <file>` | 输出续做提示词 |
| `handoff release <file>` | 清空 `to` 并重新发布（已有其他待接手交接时不覆盖） |
| `handoff status [dir]` | 查看当前引用与交接列表 |

## 行为

- 上下文窗口固定按 1M 计算
- 达到提醒阈值时输出提醒，达到强制交接阈值时在 `handoff` 档位下要求先写交接，达到临界阈值时弹出将满提示（子代理达到该水位时拒绝扩展类工具）
- 上下文快满且尚无交接时，压缩前会拦截一次
- 缺少有效 frontmatter（`id` / `from` / `to`）的文件只作为历史保留，不参与认领

状态行示例：

```text
session plugin：上下文 320k/1M（32%） · 1e714889-d4b8-415b-a79f-fa8b4ffa1990
```

## 配置

配置声明在 `.claude-plugin/plugin.json` 的 `userConfig`，可在 `/config`（行名 `session.<字段>`）或 `claude plugin configure session` 修改，下次会话生效。

| 字段 | 默认 | 说明 |
| --- | --- | --- |
| `SESSION_CONTEXT_MODE` | `handoff` | `handoff` 先写交接，`warn` 仅提醒，`off` 不干预 |
| `SESSION_CONTEXT_WARN` | 60 | 占用达到该百分比时提醒 |
| `SESSION_CONTEXT_HANDOFF` | 70 | 占用达到该百分比时要求先写交接 |
| `SESSION_CONTEXT_CRITICAL` | 85 | 占用达到该百分比时预警将满 |
| `SESSION_DATA_ROOT` | `~/.nexusops/plugins` | 插件数据存放目录，支持 `~` |

CLI / CI 场景可用 `CLAUDE_PLUGIN_OPTION_<字段>` 或同名环境变量传入。

## 数据目录

```text
~/.nexusops/plugins/
  <dir-key>/
    handoff/      # handoff-*.md、current-handoff.json、.lock
    sessions/     # <session-id>.json（24h TTL）、锁
```

`<dir-key>` 由目录生成：git 仓库取仓库根目录（多 worktree 共用），非 git 目录取当前目录，格式为“目录名-绝对路径 sha1 前 8 位”。
