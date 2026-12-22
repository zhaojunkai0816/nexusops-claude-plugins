# Agent 契约与团队口径

本参考补充 `better-agent` 主文件与 `agent-configuration.md` 的团队契约细节：输入六项、停止条件、输出契约、description 正反例与试派。配置字段与逐字段审查见 `agent-configuration.md`。

## 输入契约与停止条件

调用方必须给六项：目标、输入路径、范围与禁区、输出契约、完成判据、停止条件。缺关键项返回 `BLOCKED(缺什么)`，不猜路径、不臆造输入。

流程每步写决策点与停止条件，命中即停并报告：

- 缺料：关键输入、路径或上游产物不存在。
- 越界：请求超出职责范围或允许改动范围。
- 不可逆：删除、发布、发版、改凭据等动作，先交回主会话拍板。
- 返工超限：达到约定轮次仍不通过。
- 连续无进展：同一失败原因重复出现。

- 返工上限写死，达到上限返回 `FAIL` 并说明卡点，不无限重试。
- 只做请求范围内的事。顺带发现写进报告，不直接改。
- 项目专属信息不写死，运行时用 Grep 或 Read 取现状。

## 输出契约与返回纪律

- 首行给人话结论，第二行给下一步。内部枚举只留技术字段。
- 状态码用 `PASS`、`FAIL(原因)`、`BLOCKED(原因)`、`SKIP(原因)`，主会话按码决定下一步。
- 明细带证据：文件与行号、命令输出、复现步骤。
- 大块产物落文件，回复只带路径与摘要。
- 声称通过但明细含失败项，按契约违约处理，退回重报。
- 只做请求范围内的事，顺带改动视为越界，交回主会话裁定。

## 工具面与预载

- 必载方法论用 `skills:` 预载，不让 agent 运行时自己找。
- 预载之外不再运行时自行找方法论。跨工具不认 `skills` 字段时，用 Skill 工具加载 frontmatter 声明的 skill，不加载其他方法论。
- 共享预载 skill 只放所有预载角色都适用的契约；某类角色专属的方法、阈值、自查项放角色正文，不下沉 skill 或 skill reference。
- 审查型走拒绝列表时连 Agent 一起禁。只禁 Edit 与 Write 挡不住写入，Bash 能改文件，Agent 还能派一个有全部工具的子代理。
- 权限边界落工具层，不靠提示词。「不要改生产代码」写在提示词里，高负荷下会漂移。
- 子代理从空上下文开始，看不到主会话历史与已读文件。委派信息必须自包含，正文里用到的每个外部资源都要写出它能定位的路径。
- 简单角色控制在 500 至 3000 字符。超出先看能否拆角色，或把跨角色条件性知识移进 skill；只属于该角色的内容留正文。

## frontmatter 团队口径

字段以官方文档为准，下列只写团队口径与高频坑。

| 字段 | 口径 |
| --- | --- |
| `name` | kebab-case，3 至 50 字符，与文件名一致 |
| `description` | 只写触发，不写流程总结与否定边界 |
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
- `skills` 注入的是全文，不是描述。只有每轮都要用的方法论才预载，预载之外不再运行时自行找方法论。预载拿不到 `disable-model-invocation: true` 的 skill。
- 预载内容自带 `Base directory for this skill`，skill 引用的 references 用该目录拼相对路径直接读，不必再调 Skill 工具或搜全仓。改 agent 的 `skills` 列表后，新派生的子代理即按新定义预载，不必等整会话重启。
- 预载与引用单向：agent 指向 skill 或 reference；skill 不反向点名 agent，reference 不回指 agent。共享契约抽到公共 reference，两侧都单向指向它。
- ZCode 子智能体 frontmatter 白名单不含 `skills`，未知字段静默忽略。跨工具的 agent 不能只靠这个字段：工具面保留 Skill，正文写一句「不认该字段的运行时用 Skill 工具加载」。
- `memory` 依赖自动记忆。自动记忆关闭时该字段不生效，子代理也拿不到记忆工具。启用后 Read、Write、Edit 自动开启，只读审查角色要么不设 memory，要么接受这个写面。
- `omitClaudeMd: true` 会丢项目规则与 AGENTS.md，托管策略文件仍加载。独立审查想避开锚定时使用，但要在委派提示里补齐需要的规则。
- 未识别字段被静默忽略。怀疑拼错时跑 `claude --debug`，搜 `does not recognize or apply`。

## description 正反例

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
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/component-check/check.py" <agent.md 或目录>
```

变量不可用时用 Glob 定位 `**/better-harness/scripts/component-check/check.py`。退出码 0 表示无 ERROR，1 表示有 ERROR，WARN 只报不计败。机检覆盖 frontmatter 必填与命名、字段面与取值、工具面、硬编码绝对路径、跨插件引用可解析。

试派四步：

1. 用两三种典型说法派发，全部命中才算过。
2. 用一种不相干的说法派发，命中说明描述过泛。
3. 给一个真实任务，核对流程、输出契约与边界情形。
4. 发版前跑 `claude plugin validate <插件目录>`。

## 验证

- 触发验证：两三种典型说法都能派发，一种不相干说法不派发。
- 真实任务：给一个完整任务，核对流程、输出契约、停止条件与边界情形。
- 隔离验证：确认正文里出现的路径、脚本、reference 在子代理空上下文里都能定位。
- 发版前跑 `claude plugin validate <插件目录>`。

## 自检

- [ ] 这个角色确实需要独立上下文或工具隔离，不是为结构而建。
- [ ] description 只写触发与派发时机，没有流程总结与否定边界。
- [ ] frontmatter 工具面最小，审查型连 Agent 一起禁。
- [ ] 必载方法论已 `skills:` 预载，正文没有方法论副本。
- [ ] 预载 skill 的每节对所有预载角色都成立；角色专属内容只在角色正文。
- [ ] 输入六项齐全，缺项返回 `BLOCKED`，没有臆造。
- [ ] 停止条件与返工上限写死，不可逆动作先停。
- [ ] 输出契约可判定，状态码与首行人话结论写死。
- [ ] 隔离子代理要用的脚本与 reference 路径都写在了正文里。
- [ ] 触发、真实任务、隔离三项验证都做过。
