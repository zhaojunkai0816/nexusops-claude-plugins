---
name: plugin-structure
description: "Claude Code 插件工程方法论：组件形态选型（command/skill/agent/hook/CLI）、目录骨架与 manifest、${CLAUDE_PLUGIN_ROOT} 可移植引用、command 调用与交互纪律、agent 结构与字段约束、hook 失败静默与跨平台兼容、校验排障。当用户要「建插件、搭插件骨架、写 plugin.json、写 command/agent/hook、组件不加载、hook 不触发、插件发版前自检」或提到插件结构、manifest、auto-discovery、CLAUDE_PLUGIN_ROOT、matcher、exit 2 时使用。"
user-invocable: false
---

# plugin-structure —— 插件工程方法论

搭插件、写四类组件、过校验的团队口径。skill 本体的写法查 `plugin-dev:skill-design`，存量手术查 `/plugin-dev:skill-optimize`，agent 设计与优化查 `plugin-dev:agent-design`。官方字段全表与协议细节以官方文档为准（索引 https://code.claude.com/docs/llms.txt），这里只写团队差异与高频坑。

## 场景路由（按需跳读）

| 场景 | 读哪节 |
| --- | --- |
| 从零搭一个插件 | 一 → 三顺序读 |
| 写命令 / 收参数 / 弹窗交互 | 四 |
| 写子代理 / 调触发 | 五（设计方法论查 `plugin-dev:agent-design`） |
| 写 hook / 跨平台兼容 | 六 |
| 对照官方实践做全插件评估 | 八（流程细读 [benchmark-eval.md](references/benchmark-eval.md)） |
| 组件不加载 / 发版前自检 | 二、七 |

## 一、形态选型

每个能力先过判据，再定组件类型：

| 能力特征 | 形态 |
| --- | --- |
| 用户敲 `/` 手动触发 | command |
| 模型按语义自动加载的方法论或规范 | skill |
| 编排中可并行的自主执行角色 | agent |
| 事件驱动的确定性检查或注入 | hook |
| 连外部工具或服务 | CLI 型：skill 指令直调标准 CLI |
| 进程内事件处理或界面呈现 | mod 型（仅 Claude Code） |

- 纯手动入口一律 command，不新增 `disable-model-invocation` 的入口 skill。
- 方法论、模块、规范一律 skill。
- command frontmatter 禁带 `disable-model-invocation`：官方口径「只禁模型」，实测 v2.1.332 连用户 `/` 菜单一并藏掉；command 默认进模型 Skill 列表。
- 插件禁自带常驻 MCP server。工具能力用 CLI 型，唯一例外是项目级 opt-in 的图谱读取端。
- 两类能力兼有的场景拆两件：skill 承载方法论，command 做薄入口。

## 二、目录骨架与发现

只建实际用到的目录：

```text
<plugin-name>/
├── .claude-plugin/
│   └── plugin.json      # 必备：缺它整包不识别
├── commands/            # 斜杠命令，文件名即命令名
├── agents/              # 子代理
├── skills/              # 每个子目录一个 SKILL.md
├── hooks/
│   ├── hooks.json       # 事件到脚本的配置
│   └── scripts/         # hook 脚本
└── scripts/             # 插件级共享脚本
```

发现机制在启用或会话初始化时一次性完成：

1. 读 `.claude-plugin/plugin.json`。
2. 扫默认目录 `commands/*.md`、`agents/*.md`、`skills/*/SKILL.md`。
3. 装 `hooks/hooks.json` 或 manifest 内联配置。

硬规则：

- 组件目录放插件根，不进 `.claude-plugin/`。
- 每个 skill 目录必须有 `SKILL.md` 本体，换个文件名不被发现。
- 目录与文件名一律 kebab-case。
- 命令全名是 `插件名:命令名`，跨插件同名靠命名空间共存。
- 组件注册发生在初始化，改完插件要新会话或重启才生效。
- 脚本多时再按用途分子目录。
- 可执行逻辑进 `scripts/`，文档只写调用、出参、退出码。

## 三、plugin.json

最小清单只有 name，其余靠默认目录发现：

```json
{
  "name": "my-plugin"
}
```

分发到 marketplace 时补齐：

| 字段 | 口径 |
| --- | --- |
| `name` | kebab-case，小写字母开头，只含小写字母、数字、连字符 |
| `version` | 三段 SemVer；发版必 bump，消费方只认版本变化 |
| `description` | 一句话：是什么、管什么、分工边界，≤150 字 |
| `author` | 对象或字符串；收录插件署上游作者 |
| `repository` / `license` / `keywords` | 分发时补齐，license 用 SPDX 标识 |

组件路径字段（`commands` / `agents` / `hooks` / `mcpServers`）三条语义：

- 自定义路径追加默认目录，两边组件都注册。
- 同名路径冲突报错。
- 路径相对插件根，以 `./` 开头、用正斜杠。
- 禁绝对路径与 `../` 上跳。
- hooks 与 MCP 配置小可内联，大则外置 JSON 文件。

装载期校验不通过整包不装：JSON 合法、name 格式、版本三段、路径前缀、引用目标存在。手动校验用 `claude plugin validate <plugin-dir>`。

## 四、command

command 是用户敲 `/插件:命令名` 手动触发的 Markdown 指令文件。正文写给 Claude，写祈使句，不写用户向话术。

### frontmatter

frontmatter 团队口径：

| 字段 | 口径 |
| --- | --- |
| `description` | 一句话能力，给 `/help` 与命令列表用；不写路由与边界矩阵 |
| `argument-hint` | 只写「命令后跟一段什么」的人话示例；禁 `--flag` 选项清单 |
| `allowed-tools` | 按需收窄；Bash 用前缀白名单；多阶段命令加 TodoWrite |
| `disable-model-invocation` | 禁带：实测 v2.1.332 连用户 `/` 菜单一并藏掉，命令无法调用 |
| `model` | 缺省继承会话；重分析任务才显式指定 |

### 调用与交互

调用形态是「命令 + 一段描述」：

- `$ARGUMENTS` 当自由文本理解，从用户话里提取目标、范围、约束。
- 禁设计 `--flag` 语法。位置参数只用于天然离散的 PR 号、文件路径。
- 缺信息先分析再问：能按项目现状取默认的，取默认并在开工时报一句。
- 用户拍板的选项用 AskUserQuestion 弹窗，单次 ≤4 题，超了分批。
- 整份命令正文单职责，只写本命令。
- 正文不写跨入口职责矩阵，需要转交时只写一句重定向命令。
- 分工写 description 一句加插件 README 一处。
- 多阶段命令开头用 TodoWrite 按阶段建任务，进入置 in_progress、完成置 completed。
- 编排类命令开跑先预告人工决策点。
- 重操作报预估量与耗时。
- 收尾必给「下一步精确命令」，可直接粘贴并附一行理由。

### 上下文注入

上下文注入：

- `!` 前缀内联 bash，触发时执行并注入输出。
- 内联命令要快、只读优先。
- `@<路径>` 触发即读文件。
- 插件内资源用 `@${CLAUDE_PLUGIN_ROOT}/...`。
- 派 agent 写清干什么、返回什么、主会话怎么用返回值。
- 加载方法论写完整 `插件名:skill名`，不裸名。

## 五、agent

agent 是独立上下文的执行者：按自己的 system prompt 干完活、返回结果，不做门控与调度。设计判据、description 写法、system prompt 结构、frontmatter 字段口径、评审与优化一律查 `plugin-dev:agent-design`。本节只留插件工程侧的结构约束。

最小骨架：

```yaml
---
name: code-reviewer
description: 代码审查执行者。当用户要「审查这段代码、过一遍变更、合并前把关」或提到 code review、变更审查时使用。Use AFTER 实现完成、测试通过。
model: inherit
color: blue
tools: Read, Grep, Glob
disallowedTools: Write, Edit
---
```

硬规则：

- 必填 `name` 与 `description`，其余字段按需给。
- `name` kebab-case、3 至 50 字符、与文件名一致、不含冒号。
- 插件子代理忽略 `permissionMode`、`hooks`、`mcpServers`、`initialPrompt`，写了不生效也不报错。
- 只读约束落工具层，不靠提示词自觉。
- 方法论引用完整 `插件名:skill名`，不写裸名。
- 校验用 `claude plugin validate` 过结构。
- 触发与任务试派按 `plugin-dev:agent-design` 第八节。

## 六、hook

### 类型与事件面

hook 挂在事件上做自动检查或注入。选型：

- 模式匹配、bash 能做 → command 型，快且零推理成本，默认选它。
- 语义模糊必须推理才判 → prompt 型。
- prompt 型每次事件一次 LLM 调用，热路径慎用。

事件只用多宿主共有的集合：

| 事件 | 时机 | 典型用途 |
| --- | --- | --- |
| PreToolUse | 工具执行前 | 门禁 allow/deny/ask、改写参数 |
| PostToolUse | 工具执行后 | 反馈、lint 投影、观测 |
| PostToolUseFailure | 工具失败后 | 失败兜底、告警 |
| UserPromptSubmit | 提交提示时 | 注入上下文、校验 |
| Stop | 主会话收尾 | 完成度复查、续跑拦截 |
| SessionStart | 会话启动 | 装载上下文、写环境变量 |

`PreCompact` 仅 Claude Code 有，只放不阻塞主链路的兜底注入，禁把关键路径建在它上面。

### 配置与 matcher

配置用插件 `hooks/hooks.json` 的 wrapper 格式：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "bash \"${CLAUDE_PLUGIN_ROOT}/hooks/scripts/validate.sh\"",
            "shell": "bash",
            "onFailure": "continue"
          }
        ]
      }
    ]
  }
}
```

matcher 大小写敏感，支持精确、`A|B`、`*`、正则。覆盖 Bash 命令的 matcher 必须与 PowerShell 拆成两组，各写各的：无 Git Bash 的 Windows 不注册 Bash 工具，只写 `Bash` 永不触发。

### 输入输出协议

stdin 输入 JSON，公共字段有 `session_id`、`transcript_path`、`cwd`、`hook_event_name`。宿主保留 snake_case alias，以 `tool_input.file_path` 为准；Windows 路径反斜杠先归一正斜杠。

exit 码语义：

- `0` 成功，stdout 进 transcript。
- `2` 阻塞错误，stderr 回灌模型，仅 PreToolUse 门禁与 Stop 拦截用。
- 其他非零为非阻塞失败。

结构化输出：门禁用 `hookSpecificOutput.permissionDecision`，改参数用 `updatedInput`，注入上下文用 `hookSpecificOutput.additionalContext`。跨工具时 PostToolUse 没有 exit 2 反馈语义，红线提醒一律降级为 `additionalContext` 加 exit 0。

Stop hook 三种效果，共用循环保护：

- `decision: block` 阻止停止，模型必须继续。
- `hookSpecificOutput.additionalContext` 不阻止停止，但会唤醒模型多跑一轮响应。
- `systemMessage` 只显示给人，不唤醒模型。

用 `additionalContext` 必须先判 `stop_hook_active`，为真直接静默退出。

同步与异步：

- 纯写日志与清理类注册设 `"async": true`，立即放行不阻塞事件。
- 要给人看消息或当下注入上下文的保持同步：异步输出不显示给用户，下一轮才到模型。

`plugin.json` 的 `userConfig` 每项写 `default`，hook 进程经 `CLAUDE_PLUGIN_OPTION_<KEY>`（键名大写）读取。

### 失败静默

失败静默是硬约束，任何失败一律 exit 0：

```bash
set -uo pipefail

main() {
  command -v jq >/dev/null 2>&1 || exit 0
  input=$(cat)
  echo "$input" | jq -r '.tool_input.file_path // empty' || exit 0
}
main "$@" || exit 0
```

- 兜底层包住全函数，stderr 重定向，网络调用加 `--max-time`。
- 配置缺失或 `enabled: false` 直接退出。
- 常驻观测类 hook 先读开关再干活：关闭即首行短路退出，不起子进程。
- 诊断类提示加节流，不每次会话重复弹。

### 跨平台与调试

- 解释器不硬编码，按 `command -v python3 || command -v python || command -v py` 解析链探测。
- 逐个 `--version` 探测，跳过 Windows 商店 stub。
- 禁 GNU 专属命令与 bash 4+ 语法。
- 临时目录用 `mktemp -d`。
- 调试：改完重启生效，`/hooks` 查已装载 hook，`claude --debug` 看输入输出与耗时，脚本可用管道直测。

## 七、校验与排障

组件不加载按序查：

1. 文件在正确目录，扩展名对。
2. skill 目录名与 `SKILL.md` 本体齐。
3. frontmatter YAML 可解析，必填字段在。
4. 插件在 settings 里已启用（显式 `false` 才是关）。
5. 改完是否重启或新会话。

路径报错：脚本、hook、MCP 引用一律 `${CLAUDE_PLUGIN_ROOT}`，禁绝对路径、禁 `~/`、禁相对当前目录。manifest 路径确认 `./` 前缀与目标存在。

发版前自检：

- `claude plugin validate <plugin-dir>` 通过。
- 干净环境装一遍，组件可发现、可执行。
- README 与 LICENSE 齐备。
- 借鉴的上游出处写在 README。
- 跨平台扫一遍：无硬编码绝对路径、无 bash 4+ 专属语法、无 CRLF。

## 八、对标官方评估

自研插件对照官方实践做全插件评估、修复与沉淀，完整流程读 [benchmark-eval.md](references/benchmark-eval.md)。骨架：

1. 基线：先跑全部机检记数字，不改文件。
2. 三层对照：官方技能快照给检查面，现行文档给字段语义，实际发布物给基线数字。冲突以现行文档与发布物为准。
3. 逐组件三桶分类：优势保持。有意差异先查 ADR 与提交历史再定性。真缺口按 P0 直接错、P1 结构契约漂移、P2 体验排版分级。
4. 先报告后动手：每条发现带位置、依据、影响、修法。待拍板项列清，授权与裁定回写。
5. 修复三阶段（P0 → 架构 → 排版），每阶段跑同一套机检对比基线。
6. 沉淀三问：每个发现问本体 skill 判据、机检、rules 与 pitfalls 三处各要不要动。机检先全仓试跑标定误报面再落地。
7. 发版后自查一遍，另列运行期实测清单；静态全绿不等于修对。
