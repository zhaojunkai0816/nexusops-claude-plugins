---
name: plugin-structure
description: "Claude Code 插件结构与 manifest 方法论：目录骨架与 auto-discovery、plugin.json 字段逐项与校验、组件组织与自定义路径、${CLAUDE_PLUGIN_ROOT} 可移植引用、MCP 取舍。当用户要「建插件、搭插件骨架、写 plugin.json、组件不加载、组织 commands/agents/skills/hooks、插件命名、决定用不用 MCP」或提到插件结构、manifest、CLAUDE_PLUGIN_ROOT、auto-discovery 时使用。"
user-invocable: false
---

# plugin-structure —— 插件结构与 manifest 方法论

本 skill 给「搭好、组织好一个 Claude Code 插件」的通用方法论。skill 本体的写法（SKILL.md 规范、description、渐进加载）查姊妹 skill `plugin-dev:skill-design`；hook 事件协议与脚本纪律查 `plugin-dev:hook-development`。

## 场景路由（按需跳读）

| 场景 | 读哪节 |
| --- | --- |
| 从零搭一个插件 | 一 → 六顺序读 |
| 改 plugin.json / 加字段 | 二；逐字段语义查 [manifest-fields.md](references/manifest-fields.md) |
| 组件变多要组织 / 拆目录 | 三 |
| 决定要不要上 MCP | 四 |
| 组件不加载 / 路径报错 | 五 |
| 发版前自检 | 六 |

## 一、目录骨架与发现机制

标准骨架（只建实际用到的目录，空的不要建）：

```text
<plugin-name>/
├── .claude-plugin/
│   └── plugin.json      # 必备：插件清单
├── commands/            # 斜杠命令（*.md，文件名即命令名）
├── agents/              # 子代理（*.md）
├── skills/              # skill 集合（子目录，各含 SKILL.md）
├── hooks/
│   ├── hooks.json       # 事件 → 脚本配置
│   └── scripts/         # hook 脚本
└── scripts/             # 插件级共享脚本
```

发现机制（启用/会话初始化时一次性完成，不是持续扫描）：

1. 读 `.claude-plugin/plugin.json`（没有它整包不识别）。
2. 扫组件默认目录：`commands/*.md`、`agents/*.md`、`skills/*/SKILL.md`。
3. 装 `hooks/hooks.json`（或 manifest 内联配置）与 `.mcp.json`。

硬规则：

- plugin.json 必须在 `.claude-plugin/` 下。
- 组件目录放插件根，不进 `.claude-plugin/`。
- 每个 skill 必须有 `SKILL.md` 本体，叫别的名字不发现。
- 目录与文件名一律 kebab-case。
- 命令全名 = `插件名:命令名`，组件名跨插件靠命名空间共存，起名不用抢全局唯一。
- 组件注册发生在初始化：装好/改完插件要新会话（或重启 Claude Code）才生效。

## 二、plugin.json 字段

最小可用清单只有 name，其余全靠默认目录发现：

```json
{
  "name": "my-plugin"
}
```

要分发（进 marketplace）时补齐元数据：`version`（SemVer）、`description`（一句话：是什么 → 管什么，≤150 字）、`author`、`repository`、`license`、`keywords`。逐字段语义、正反例与校验错型查 [manifest-fields.md](references/manifest-fields.md)，此处只写高频关键语义：

- name 校验口径：小写字母开头，只含小写字母/数字/连字符，形如 `^[a-z][a-z0-9]*(-[a-z0-9]+)*$`。
- 组件路径字段（`commands` / `agents` / `hooks` / `mcpServers`）三条语义：
  - 自定义路径追加默认目录而非替换，两边组件都会装。
  - 必须相对路径且以 `./` 开头、正斜杠、禁 `../` 上跳、禁绝对路径。
  - `commands` / `agents` 接受字符串或数组（多路径）。
  - `hooks` / `mcpServers` 接受文件路径或内联配置对象。

## 三、组件组织

- 扁平优先：组件总量不大时全放默认目录，零配置最好。
- 超过 15 个命令或职责明显分类再拆目录，用 manifest 数组路径声明。
- commands 子目录按命名空间解析（`commands/<ns>/<name>.md` 成为带前缀的命令）。
- 随命令分发的参考文件放插件根 `references/`，命令正文以 `../references/<文件>` 引用，不放 commands 子目录。
- skill 内资源子目录各管一类：
  - `references/`：条件性深读文档。
  - `scripts/`：可执行脚本，文档只写调用 + 出参 + 退出码。
  - `examples/`：可拷样板。
  - `assets/`：模板资产。
- 条件性才拆 reference（反模式判据：只有部分触发场景需要的内容才外置，必读内容留正文）。
- 共享脚本：跨组件复用的脚本放插件根 `scripts/`，组件内以 `${CLAUDE_PLUGIN_ROOT}/scripts/<file>` 引用。
- 脚本多再按用途分子目录。
- 同名组件跨插件共存：`A:code-reviewer` 与 `B:code-reviewer` 不冲突，解冲突不靠删对方。

## 四、MCP 取舍（默认不上 MCP）

判据一句话：CLI 能干的不要上 MCP。agent 本来就会用 `mysql` / `docker` / `curl` / `gh` 这类标准命令，包一层 MCP 只多一个常驻进程。

- MCP 真正合适的场景：外部服务需要复杂认证流（OAuth 回调）、多工具聚合面、跨项目复用的自有基础设施 server。
- 插件级 MCP 的代价：`plugin.json` 的 `mcpServers` 或插件 `.mcp.json` 会在每个装了该插件的会话拉起常驻子进程。
- 装的人越多机器越重，server 崩了整包工具面缺失。
- 项目级 opt-in 是正解：插件不带 `.mcp.json`。
- 真需要 MCP 的消费项目自己在项目 `.mcp.json` 配置，插件 README 指路不代配。
- 配套交付 `.mcp.json.example`（模板用标准命令如 `uvx`，禁绝对路径、禁明文 token）。
- 凭据：MCP env 用 `${ENV_VAR}` 引用宿主环境变量，连接串/token 只进项目本地配置载体，禁进插件仓库。

## 五、排障

组件不加载，按序查：

1. 位置与扩展名：文件在正确目录、`.md` 后缀；skill 是 `SKILL.md` 本体。
2. frontmatter 语法：YAML 可解析、必填字段在（description 等）。
3. 插件启用状态：settings 里 enabledPlugins 是否为 true（删条目回到默认启用语义，显式 false 才是关）。
4. 重启/新会话：组件注册在初始化完成，改完不重启不生效。

路径报错：

- 脚本/hook/MCP 引用一律 `${CLAUDE_PLUGIN_ROOT}`，禁硬编码绝对路径、禁 `~/`、禁相对当前工作目录的路径。
- manifest 里的路径确认 `./` 前缀、正斜杠、目标存在。
- Windows 下注意 Git Bash 路径与反斜杠归一（hook 细节查 `plugin-dev:hook-development`）。

命名冲突：确认冲突双方是否真在同 marketplace（跨 marketplace 同名合法）；同 marketplace 内改自己组件名，不动别人。

## 六、发版前自检

- `claude plugin validate <plugin-dir>` 过（manifest schema、组件路径、hooks 变量引号）。
- 干净环境装一遍：无开发依赖时组件可发现、可执行。
- README 与 LICENSE 齐备。
- 收录/借鉴的上游出处写在 README（尊重开源）。
- 跨平台扫一遍：无硬编码绝对路径、shell 脚本无 bash 4+ 专属语法、无 CRLF。
