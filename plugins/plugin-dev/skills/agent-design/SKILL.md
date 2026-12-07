---
name: agent-design
description: "用户要「写 agent、设计 subagent、新建或改进 agent、排查 agent 不触发/误触发、修 agent 输出不稳、定 agent 工具权限、精简 agent 提示词、评审 agent、优化 agent」或提到 subagent frontmatter、system prompt、disallowedTools、omitClaudeMd、agent memory 时加载。单 agent 设计与优化方法论。"
user-invocable: false
---

# agent-design：单 Agent 设计与优化方法论

本 skill 只管一个子代理的设计、评审与优化。多角色协作链查 `plugin-dev:skill-design` 的 `references/patterns-and-orchestration.md` 下半。插件目录、发现机制与 hook 查 `plugin-dev:plugin-structure`。

## 场景路由

| 场景 | 读哪节 |
| --- | --- |
| 判断该不该开 agent | 一 |
| 写 description 让主会话正确调度 | 二 |
| 写 system prompt 正文 | 三 |
| 配 frontmatter 字段 | 四 |
| 设计输出与返回方式 | 五 |
| 评审一个 agent | 六 |
| 优化存量 agent | 七 |
| 跑机检与试派 | 八 |

## 一、形态判据

先判断任务该由谁做，再决定写 agent。

| 任务特征 | 形态 |
| --- | --- |
| 用户敲 `/` 手动触发 | command |
| 方法论或规范，主会话按需加载 | skill |
| 输出量大且主会话不需要过程 | agent |
| 需要工具隔离或独立验收 | agent |
| 多角色串并行交付 | 多 agent 编排 |

- 子代理从空上下文开始，看不到主会话历史、已读文件和已加载 skill。
- 主会话自己做的信号：频繁往返、多阶段共享上下文、快速小改、延迟敏感。
- 派 agent 的信号：读一批文件只要结论、执行结果很长、必须限制工具面、工作自成一体验收。
- 反馈循环紧的环节合在主会话，松的环节拆出去。拆的本质是让读取发生在子代理的上下文里。
- 一个 agent 只承担一类职责。职责超过一句能说清的范围，先拆角色或拆 skill。
- 不要为了显得有结构而派 agent。角色数量本身是常驻与往返成本。
- 全局常开的插件少加 agent：每个 agent 的 description 进所有项目所有会话的调度预算。

## 二、description：调度的唯一依据

主会话只凭 name 与 description 决定是否派出。写错等于 agent 不存在。

- 触发条件前置，写 2 至 4 个典型场景。
- 只写什么时候用，不总结工作流。description 写了步骤，主会话可能直接照做而不派发。
- 不写否定边界，不写归属路由。
- 顺序前置用 `Use AFTER …`。
- 角色名写对象与动作，不写「助手」「专家」这类泛称。
- 篇幅压到一两句。超长描述挤占调度列表预算。
- 不用 `<example>` 判例块：判例会把流程总结带回 description，按本仓口径保持短。

正例：

```yaml
description: 代码审查执行者。当用户要「审查这段代码、过一遍变更、合并前把关」或提到 code review、变更审查时使用。Use AFTER 实现完成、测试通过。
```

反例：

```yaml
description: 先读 diff，再按清单逐项检查，最后输出报告。不要用于写代码，写代码归 developer。
```

反例的问题：总结流程诱导主会话直接照做而不派发，否定句与归属路由都不参与调度。

试派判据：用 2 至 3 种自然说法各派一次，全部命中才算过。用不相干说法试一次，命中说明描述过泛。

## 三、system prompt 正文

正文是子代理的系统提示词，用第二人称祈使句写给模型。

固定结构：

1. 身份与职责：一句话定位，加 3 至 6 条职责。
2. 输入：主会话必须提供什么。缺了怎么办，返回 `BLOCKED` 或按现状取证，不猜。
3. 流程：有序步骤，标出决策点、停止条件与返工条件。
4. 输出契约：字段、状态码、首行人话结论、产物落点。
5. 边界与失败：不做什么，范围外怎么办，失败怎么报。
6. 记忆：启用 memory 时写清何时读、何时写、写什么。

写作约束：

- 只写模型不知道的程序性知识：团队裁定、内部流程、字段契约、真实踩坑。
- 项目专属信息不写死，让 agent 运行时用 Grep 或 Read 取现状。
- 方法论引用完整 `插件名:skill名`，不写裸名。
- 简单角色控制在 500 至 3000 字符。复杂角色超出时，先看能否拆角色，或把条件性知识移进 skill。
- 禁形容词式要求。写「输出字段 X，取值枚举 A/B/C」，不写「认真检查」。
- 正文的层级、句子和判据的写法查 `plugin-dev:plugin-writing-style`（标题分层、列表不嵌套、四要素、完成标准、一句后果、删留判界）。

## 四、frontmatter 字段口径

插件子代理支持的字段以官方为准。下列只写团队口径与高频坑。

| 字段 | 口径 |
| --- | --- |
| `name` | kebab-case，3 至 50 字符，与文件名一致，不含冒号 |
| `description` | 见第二节 |
| `model` | 缺省 `inherit`。只有能力或延迟确有差异才指定 |
| `tools` | 允许列表。省略即继承全部工具，审查类禁省略 |
| `disallowedTools` | 拒绝列表，先于 `tools` 应用。同时列出的工具被移除 |
| `skills` | 启动时预加载完整 skill 内容，最多 32 个 |
| `memory` | `user` / `project` / `local`，默认 project |
| `omitClaudeMd` | `true` 时不加载 CLAUDE.md 与 AGENTS.md |

执行类字段（`maxTurns`、`autoCompactWindow`、`effort`、`background`、`isolation`、`color`、`experimental`）按官方文档按需给，默认不设。

插件子代理会忽略 `permissionMode`、`hooks`、`mcpServers`、`initialPrompt`。写了也不生效，且不报错。权限边界改用 `tools` / `disallowedTools`，hook 放插件级 `hooks/hooks.json`。

字段细节：

- `tools` 允许列表全部无法解析时，子代理启动失败。
- `tools` 写 `Bash(git push *)` 这类说明符仍会移除整个 Bash。要拦单条命令，走项目 `permissions.deny`。
- `disallowedTools` 与 `tools` 重复的条目会被移除。两个字段都写时，先算拒绝再算允许。
- 需要保留 MCP 又要最小权限时，允许列表可以写整台服务器通配 `mcp__<server>__*`。服务器名含双下划线时写全名加 `__*`。
- 审查型走拒绝列表时连 Agent 一起禁，理由两条：
  - 只禁 Edit / Write 挡不住写入，Bash 能改文件。
  - Agent 能派一个有全部工具的子代理。
- Bash 留着时，正文写明审查不改文件。
- `skills` 注入的是全文，不是描述。只有每轮都要用的方法论才预加载，其余让 agent 按需调用。
- `skills` 预加载拿不到 `disable-model-invocation: true` 的 skill。
- 预加载内容自带 `Base directory for this skill: <目录>`，skill 引用的 `references/` 用该目录拼相对路径直接读，不必再调 Skill 工具或搜全仓。
- 改 agent 的 `skills` 列表后，新派生的子代理即按新定义预载，不必等整会话重启；对外发版仍按插件重载口径验证。
- ZCode 子智能体 frontmatter 白名单不含 `skills`（未知字段静默忽略）：跨工具插件不能只靠该字段，正文保留一句「不认该字段的运行时用 Skill 工具加载」兜底。
- `memory` 会自动启用 Read、Write、Edit 管记忆文件。只读审查角色要么不设 memory，要么接受这个写面。
- `memory` 依赖自动记忆。自动记忆关闭时该字段不生效，子代理也拿不到记忆工具。
- `omitClaudeMd: true` 会丢项目规则与 AGENTS.md，托管策略文件仍加载。独立审查想避开锚定时使用，但要在委派提示里补齐需要的规则。
- 未识别字段被静默忽略。怀疑拼错时跑 `claude --debug`，搜 `does not recognize or apply`。

## 五、输出契约与返回纪律

主会话要程序化消费返回值，输出必须可判定。

- 首行给人话结论，第二行给下一步。内部枚举只留技术字段。
- 状态码用 `PASS`、`FAIL(原因)`、`BLOCKED(原因)`、`SKIP(原因)`，主会话按码决定下一步。
- 明细带证据：文件与行号、命令输出、复现步骤。
- 大块产物落文件，回复只带路径与摘要。diff、快照、长日志禁整段回流主会话。
- 声称通过但明细含失败项，按契约违约处理，退回重报。
- 只做请求范围内的事。顺带改动视为越界，交回主会话裁定。
- 失败要给排查方向。`BLOCKED` 写清缺什么信息或权限。

## 六、静态评审清单

逐项建 todo 检查，不凭印象。

- [ ] 形态成立：输出量、工具隔离或独立验收至少命中一项
- [ ] 单职责：一句话能说清角色边界
- [ ] description 触发前置、场景具体、无流程总结、无否定边界、无归属路由
- [ ] 试派双向通过：典型说法命中，不相干说法不命中
- [ ] 正文含职责、输入、流程、输出契约、边界与失败
- [ ] 输出字段化，状态码可判定，首行人话
- [ ] 工具最小权限，只读约束落在工具层
- [ ] 未使用插件子代理忽略的字段
- [ ] 委派信息自包含，不依赖主会话历史
- [ ] 大块产物落盘，返回路径与摘要
- [ ] `memory` 与 `omitClaudeMd` 的取舍写明
- [ ] 正文长度有依据，条件性知识在 skill 不在提示词

## 七、优化手术

1. 取基线：跑 agent-check 机检，记录一次真实派发与一次真实任务输出。
2. 归类问题：不触发、误触发、输出漂移、越权、返回过长、提示词膨胀。
3. 排序：不触发最先修，其次输出契约与权限，最后文风。
4. 出分析报告并经用户确认：每项发现写症状（原文行号）、优化方法、风险；未确认不动文件。
5. 逐项改：一次只改一类问题，保留其余行为。禁整篇重写。
6. 复验：重跑机检，重做双向试派与真实任务。
7. 交付：列改动项、前后差异、剩余风险。

常见症状与手术：

| 症状 | 手术 |
| --- | --- |
| 不触发 | description 前置场景词，补对象与动作 |
| 误触发 | 收窄场景，删泛化能力词，不写否定句 |
| 输出格式漂移 | 输出契约字段化，加状态码与示例 |
| 越权写文件 | `tools` 或 `disallowedTools` 收紧 |
| 记忆导致写面变大 | 去掉 memory 或接受记忆写入 |
| 返回一大段 | 大块产物落盘，契约改为路径加摘要 |
| 提示词过长 | 条件性知识移 skill，或拆角色 |
| 独立审查被锚定 | 不读实现，必要时 `omitClaudeMd: true` |

## 八、机检与试派

机检：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/agent-check.py" <agent.md 或目录>
```

不传参数时在本仓扫自研插件全部 agent。退出码 0 表示无 ERROR，1 表示有 ERROR，WARN 只报不计败。

机检覆盖：frontmatter 必填与命名、description 否定边界与流程总结、正文结构关键词、工具重叠、只读声明与工具面、只读未禁 Agent、插件忽略字段、未知字段、正文长度、跨插件引用可解析（`插件:skill`、reference 文件、节号脆引用）。

试派：

1. 用 2 至 3 种典型说法派发，确认命中。
2. 用不相干说法派发，确认不命中。
3. 给一个真实任务，核对流程、输出契约与边界情形。
4. 插件发版前跑 `claude plugin validate <插件目录>`。
