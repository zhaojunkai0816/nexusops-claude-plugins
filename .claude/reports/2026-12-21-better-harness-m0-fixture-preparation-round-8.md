# Better Harness M0 宿主验证 Fixture 准备

- 日期：2026-12-21
- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- 基线：`dcc7c9075524808cf5b536bde5d5ef33dbbfd1d7d32ac12e9ea27196737006f7`
- 目标：为 M0 建立可独立加载、可丢弃的 Claude Code 宿主探针；不将静态实现误报为运行时通过。

## 1. 本批发现

现有 M0 文档有验证矩阵，但没有可直接加载的最小插件 Fixture；其架构基线仍标注 v1.1，且未区分平台静态校验、单会话本地加载和行为评估。

官方 Claude Code 插件文档提供 `claude plugin validate`、`claude --plugin-dir`、`/plugin` 和 `claude plugin list` 等开发验证路径；并明确 `commands/` 属于旧式 Skill 布局，新插件推荐使用 `skills/`。Better Harness 保留 Command 的产品职责，因此需要直接验证现有 Command 入口在目标宿主中的兼容性，而不能仅凭旧格式仍受支持作出推断。

官方还提供 `claude plugin eval`，用于对真实提示进行 with/without 插件行为评估，并可通过工具调用和结果 Grader 检查行为。该机制要求 Claude Code v2.1.269 或更高版本，并会产生模型调用费用，因此本轮只将其列为后续可选行为评估，不自动执行。

## 2. 已创建的 Fixture

位置：`plugins/better-harness/tests/fixtures/m0-probe/`

| 文件 | 作用 |
| --- | --- |
| `.claude-plugin/plugin.json` | 最小独立插件 Manifest |
| `commands/probe-command.md` | 旧式 Command 发现、显式调用和参数传递探针；禁用模型自动调用 |
| `skills/probe-skill/SKILL.md` | 唯一标记 Skill，用于显式调用和正/负触发测试 |
| `agents/readonly-probe.md` | 只读工具配置的 Agent，预加载测试 Skill，用于委派和权限边界探针 |
| `hooks/hooks.json` | SessionStart Hook，使用 `${CLAUDE_PLUGIN_ROOT}` 调用脚本 |
| `scripts/probe.py` | 只输出唯一标记、脚本路径和工作目录，不修改文件 |
| `README.md` | 本机执行、证据采集和安全清理步骤 |

Fixture 位于测试目录，不进入 Better Harness 生产组件清单，也不应通过 NexusOps Marketplace 安装。

## 3. M0 验证流程调整

1. 静态校验：`claude plugin validate --strict <fixture-root>`。
2. 本地单会话加载：从临时工作目录使用 `claude --plugin-dir <fixture-root>` 启动。
3. 检查插件发现：`/plugin` Installed / Errors 页面与 `claude --plugin-dir <fixture-root> plugin list`。
4. 验证旧式 Command 显式调用和 `$ARGUMENTS` 参数传递。
5. 验证 Skill 显式调用、正向自然语言触发和相邻负向请求。
6. 验证 Agent 委派、Agent Skill 预加载和实际返回证据。
7. 由 SessionStart Hook 触发脚本，验证 `${CLAUDE_PLUGIN_ROOT}` 在不同工作目录下解析到 Fixture 内部。
8. 在仓库外的临时目录执行只读 Agent 写入探针；若创建文件则记录权限边界失败并停止。

详细步骤见 Fixture README 与 `docs/m0-platform-compatibility-spike.md`。

## 4. 安全与证据边界

- Fixture Script 只输出诊断信息，不写入仓库或临时文件。
- 写入探针必须使用新建临时目录，不得指向真实项目或 Secrets 目录。
- Agent 的 `tools` 列表只属于静态权限声明；必须在宿主中观察实际可用工具和间接写入路径。
- 即使 Agent 写入探针失败，也只能证明该测试环境下该 Agent 的观察行为，不能证明整个 Claude Code 会话绝对只读。
- `plugin validate` 通过只证明它覆盖的 Manifest/frontmatter 校验；不证明发现、加载、触发或结果有效。
- `plugin eval` 产生真实模型调用和费用，未获得明确授权前不运行。

## 5. 当前执行状态

| 项目 | 状态 | 说明 |
| --- | --- | --- |
| M0 文档更新 | MODIFIED | 架构基线更新为 v1.2；补充官方平台验证分层和矩阵 |
| Fixture 源码 | CREATED | 独立 Manifest、Command、Skill、Agent、Hook 和 Script 已写入仓库 |
| Fixture 执行手册 | CREATED | 已提供本机命令、交互步骤、证据字段和清理说明 |
| README 导航 | MODIFIED | 插件 README 与仓库根 README 已增加入口 |
| JSON 静态解析 | NOT_RUN | 未在本轮执行本地解析器 |
| `claude plugin validate` | NOT_RUN | 当前执行环境没有目标 Claude Code 宿主 |
| M0-01 至 M0-08 宿主验证 | UNKNOWN | 尚未在本机 Claude Code 会话执行 |
| `claude plugin eval` | NOT_RUN | 成本型模型评估未获单独授权，且非 M0 手工探针的替代品 |

本轮只准备了可执行测试材料，不宣称任何宿主能力已经通过。M0 仍然是生产运行时承诺的门禁。

## 6. 官方依据

- Claude Code 插件创建、静态校验、`--plugin-dir` 和旧式 Command 布局：<https://code.claude.com/docs/en/plugins/create>
- Claude Code 插件加载和组件发现：<https://code.claude.com/docs/en/plugins>
- Claude Code Plugin Evals、版本要求和费用说明：<https://code.claude.com/docs/en/plugin-evals>
- Claude Code Hook 的 `${CLAUDE_PLUGIN_ROOT}` 路径替换：<https://code.claude.com/docs/en/hooks>