# agent 的结构、字段与返回契约

## 什么时候派 agent

子代理从空上下文开始，看不到主会话历史、已读文件和已加载的 skill。

- 主会话自己做的信号：频繁往返、多阶段共享上下文、快速小改、延迟敏感。
- 派 agent 的信号：读一批文件只要结论、执行结果很长、必须限制工具面、工作自成一体验收。
- 反馈循环紧的环节合在主会话做，松的环节拆出去。拆的本质是让读取发生在子代理的上下文里。
- 一个 agent 只承担一类职责。职责超过一句能说清的范围，先拆角色或拆 skill。
- 不为显得有结构而派 agent。每个 agent 的 description 进所有项目所有会话的调度预算，全局常开的插件少加 agent。

## system prompt 正文

正文是子代理的系统提示词，用第二人称祈使句写给模型。固定结构：

1. 角色段：一句话说清它是谁、在什么上下文里做事、负责什么、不负责什么。
2. 核心职责：3 至 6 条。
3. 输入：主会话必须提供什么。缺了返回 `BLOCKED` 或按现状取证，不猜。
4. 流程：有序步骤，标出决策点、停止条件与返工条件。
5. 质量标准：产出前逐项自查，条目写成可观测的产物状态。
6. 输出格式：字段、状态码、首行人话结论、产物落点。
7. 边界情况：不做什么，范围外怎么办，失败怎么报。
8. 记忆：启用 memory 时写清何时读、何时写、写什么。

写作约束：

- 只写模型不知道的程序性知识：团队裁定、内部流程、字段契约、真实踩坑。
- 项目专属信息不写死，让 agent 运行时用 Grep 或 Read 取现状。
- 必载方法论用 frontmatter `skills:` 预载。跨工具兜底句写完整 `插件名:skill名`，不写裸名。
- 简单角色控制在 500 至 3000 字符。超出时先看能否拆角色，或把条件性知识移进 skill。
- 禁形容词式要求。写「输出字段 X，取值枚举 A、B、C」，不写「认真检查」。
- 角色段用一段完整句子，职责、流程和质量标准用完整句子列表。禁标签加清单，比如 `类型检查：...`；禁无主句，比如 `只查改动面。`；禁斜杠加号焊接，比如 `读方案 + UI 设计`。条件、例外和完成标准写进主句。
- 禁十几行的 skill 加载大表。加载条件写成短段落条件句，比如「写组件测试时加载 X，同时加载 Y 补通用层」。
- 自查门只写可观测的产物状态，不复述流程步骤。

### 委派信息自包含

子代理拿不到主会话的任何上下文，正文里出现的每个外部资源都要有它能定位的方式：

- 必载的方法论用 frontmatter `skills:` 预载。
- 机检脚本写完整命令行，脚本位置用 `${CLAUDE_PLUGIN_ROOT}/scripts/check.py`，并附一句变量不可用时用 Glob 定位。
- reference 用预载内容自带的 Base directory 拼相对路径，不靠搜索。
- 任一资源找不到就返回 `BLOCKED(缺什么)`，不换版本，不猜路径。

## frontmatter 字段口径

字段以官方文档为准，下列只写团队口径与高频坑。

| 字段 | 口径 |
| --- | --- |
| `name` | kebab-case，3 至 50 字符，与文件名一致 |
| `description` | 只写触发，不写流程总结与否定边界，写法见本文件「description 的正反例」 |
| `model` | 缺省 `inherit`，能力或延迟确有差异才指定 |
| `tools` | 允许列表，省略即继承全部工具 |
| `disallowedTools` | 拒绝列表，先于 `tools` 应用 |
| `skills` | 启动时预载完整 skill 内容，最多 32 个 |
| `memory` | 可选，不设即无记忆，启用时 project 是推荐作用域 |
| `omitClaudeMd` | `true` 时不加载 CLAUDE.md 与 AGENTS.md |
| `maxTurns` | 停止前的最大轮次，长任务按需设 |

- 插件子代理会忽略 `permissionMode`、`hooks`、`mcpServers`、`initialPrompt`，写了不生效也不报错。权限边界用 `tools` 与 `disallowedTools` 表达，hook 放插件级 `hooks/hooks.json`。
- `tools` 允许列表全部无法解析时子代理启动失败。写 `Bash(git push *)` 这类说明符仍会移除整个 Bash，要拦单条命令走项目 `permissions.deny`。
- `disallowedTools` 与 `tools` 重复的条目会被移除。两个字段都写时，先算拒绝再算允许。
- 需要保留 MCP 又要最小权限时，允许列表写整台服务器通配 `mcp__<server>__*`。服务器名含双下划线时写全名加 `__*`。
- 审查型走拒绝列表时连 Agent 一起禁。只禁 Edit 与 Write 挡不住写入，Bash 能改文件，Agent 还能派一个有全部工具的子代理。Bash 留着时，正文写明审查不改文件。
- `skills` 注入的是全文，不是描述。只有每轮都要用的方法论才预载，预载之外不再运行时自行找方法论。预载拿不到 `disable-model-invocation: true` 的 skill。
- 预载内容自带 `Base directory for this skill`，skill 引用的 references 用该目录拼相对路径直接读，不必再调 Skill 工具或搜全仓。改 agent 的 `skills` 列表后，新派生的子代理即按新定义预载，不必等整会话重启。
- 预载与引用单向：agent 指向 skill 或 reference；skill 不反向点名 agent，reference 不回指 agent。共享契约抽到公共 reference，两侧都单向指向它。
- ZCode 子智能体 frontmatter 白名单不含 `skills`，未知字段静默忽略。跨工具的 agent 不能只靠这个字段：工具面保留 Skill，正文写一句「不认该字段的运行时用 Skill 工具加载」。
- `memory` 依赖自动记忆。自动记忆关闭时该字段不生效，子代理也拿不到记忆工具。启用后 Read、Write、Edit 自动开启，只读审查角色要么不设 memory，要么接受这个写面。
- `omitClaudeMd: true` 会丢项目规则与 AGENTS.md，托管策略文件仍加载。独立审查想避开锚定时使用，但要在委派提示里补齐需要的规则。
- 未识别字段被静默忽略。怀疑拼错时跑 `claude --debug`，搜 `does not recognize or apply`。

## 输出契约的字段与边界

- 返回体分三段：首行结论、技术字段、明细证据。
- 技术字段保留状态码、产物路径、计数；内部枚举不翻译。
- 明细证据写到 `file:line` 级别；命令输出只贴关键行。
- 长产物落文件，回复给路径与摘要；不把 diff、快照、长日志整段回流。
- 声称 PASS 但明细含失败项，判契约违约，退回重报。
- 越界改动交回主会话裁定；无法继续时给排查方向，`BLOCKED` 写清缺什么。

## description 的正反例

正例：

```yaml
description: 代码审查执行者。当用户要「审查这段代码、过一遍变更、合并前把关」或提到 code review、变更审查时使用。Use AFTER 实现完成、测试通过。
```

反例：

```yaml
description: 先读 diff，再按清单逐项检查，末尾输出报告。不要用于写代码，写代码归 developer。
```

反例总结了流程，主会话会直接照做而不派发；否定句与归属路由都不参与调度。篇幅压到一两句，超长描述挤占调度列表预算。

## 机检与试派

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" <agent.md 或目录>
```

变量不可用时用 Glob 定位 `**/component-authoring/scripts/check.py`。退出码 0 表示无 ERROR，1 表示有 ERROR，WARN 只报不计败。机检覆盖 frontmatter 必填与命名、description 否定边界与流程总结、正文结构关键词、质量标准节、脚本路径、工具重叠、只读声明与工具面、只读未禁 Agent、插件忽略字段、未知字段、正文长度、跨插件引用可解析。

试派四步：

1. 用两三种典型说法派发，全部命中才算过。
2. 用一种不相干的说法派发，命中说明描述过泛。
3. 给一个真实任务，核对流程、输出契约与边界情形。
4. 发版前跑 `claude plugin validate <插件目录>`。
