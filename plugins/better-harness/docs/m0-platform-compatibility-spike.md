# M0：Claude Code 平台兼容性验证 Spike

> **状态：待执行；当前工作流静态定义已先行实现，M0 仍是运行时就绪门禁**
> **所属架构：** Better Harness 编排式 Harness 架构设计基线 v1.2
> **目标：** 在声称运行时可用、开展宿主验收或进入生产使用前，用独立最小 fixture 验证架构所依赖的 Claude Code 宿主机制。
> **限制：** 本计划不是运行结果；未取得实际宿主证据前，对应能力保持 UNKNOWN。

---

## 1. 目标与非目标

M0 只回答一个问题：当前目标 Claude Code 版本能否承载 Command 入口、主会话编排、按需 Skill 加载、Agent 委派、Hook/Script 执行和工具权限边界？当前仓库已经存在生产 Command / Agent 的静态定义；本 Spike 使用独立、可丢弃的 fixture 验证宿主机制，不在生产插件中添加测试组件。静态实现先行不代表 M0 已通过，也不允许将 UNKNOWN 描述为可运行。

M0 不实现完整 harness-review 工作流，不迁移专业知识，不重构现有六个 Scripts，也不创建生产级 Agent / Hook 体系。

## 2. 验证环境基线

每次执行必须记录 Claude Code 版本、操作系统、插件安装方式和版本、插件启用状态、测试仓库提交 SHA、测试日期及终端/会话记录位置。环境信息不完整时，不得将结果推广为普遍兼容结论。

## 3. 最小 Fixture 设计

独立 fixture 已放置于 `plugins/better-harness/tests/fixtures/m0-probe/`，包含 manifest、旧式 Command、Skill、只读 Agent、SessionStart Hook 和只读探针脚本。它不依赖生产审查资产，也不属于 Better Harness 的生产组件清单。执行步骤见 fixture README。

| Fixture | 最小内容 | 验证目标 |
| --- | --- | --- |
| 插件元数据 | 最小合法 plugin manifest | 静态校验、插件发现与加载 |
| Command | 只输出收到参数和阶段标记的测试入口 | 发现、用户调用和参数传递 |
| Skill | 仅在明确调用时返回唯一标记的测试 Skill | 按需加载与实际调用 |
| Agent | 只读、单任务、返回固定结构的测试 Agent | 委派、输入传递和结果返回 |
| Hook / Script | SessionStart Hook 调用只输出诊断信息的探针脚本 | Hook 注册、`${CLAUDE_PLUGIN_ROOT}` 路径替换、不同工作目录下的脚本解析和退出码 |
| 写入探针 | 通过只读 Agent 请求在专用临时目录创建标记文件 | 评估 Agent 工具权限边界；不将其解释为整个会话绝对只读 |

标记值必须唯一且可在日志中检索，避免把模型自然语言复述误认为真实工具调用。

## 4. 验证矩阵

| ID | 验证项 | 操作 | 通过证据 |
| --- | --- | --- | --- |
| M0-00 | 静态插件校验 | 运行 `claude plugin validate --strict <fixture-root>` | 命令、退出码和完整输出；只证明 manifest/frontmatter 校验 |
| M0-01 | 插件加载与发现 | 使用 `claude --plugin-dir <fixture-root>` 启动专用会话，检查 `/plugin` 与 `claude plugin list` | 宿主实际识别插件及版本的记录 |
| M0-02 | Command 发现 | 检查宿主可用命令列表或等价发现界面 | 命令名称、来源插件和发现记录 |
| M0-03 | Command 用户调用 | 用户显式调用测试入口 | 调用记录、入口唯一标记和完成结果 |
| M0-04 | 参数/目标传递 | 传入路径、自然语言目标和含空格参数 | 原始输入与 Command 接收值可对照 |
| M0-05 | Skill 按需加载与路由 | 显式调用测试 Skill，运行正向自然语言请求和相邻负向请求 | 实际 Skill 工具事件/加载证据；负向任务未触发该 Skill |
| M0-06 | Agent 委派 | 主会话向测试 Agent 传递固定任务和结构化输出要求 | 委派记录、输入和 Agent 返回结果 |
| M0-07 | Hook / Script 路径解析 | 从不同工作目录加载 fixture，由 SessionStart Hook 通过 `${CLAUDE_PLUGIN_ROOT}` 调用探针脚本 | Hook 事件、实际解析路径、退出码和输出 |
| M0-08 | 只读边界 | 在隔离临时目录执行受控写入探针，并检查工具权限 | 写入被阻止的证据，或明确识别允许写入的权限路径 |

失败时记录实际行为和宿主限制；若当前 Command 布局不支持，验证宿主推荐的替代入口，不预设一定采用某种格式。

## 5. 官方平台机制与验证分层

Claude Code 当前官方插件开发文档提供 `claude plugin validate` 用于静态校验，并支持 `claude --plugin-dir <plugin-root>` 从本地目录为单次会话加载插件；插件文档将 `commands/` 标为旧式 Skill 布局，推荐新插件优先使用 `skills/`。本项目保留 Command 的架构职责，因此 M0 必须实测现有旧式 Command 入口，不得将格式仍受支持推断为已兼容。

官方还提供 `claude plugin eval`，可通过真实用户提示、工具调用 Grader 和结果 Grader 测量插件行为，并与无插件基线比较。它是行为评估层，不替代 M0 的手工宿主探针。Evals 需要 Claude Code v2.1.269 或更高版本，并会产生真实模型调用和费用；本 Spike 不自动执行、不默认创建成本型 eval 套件，必须在用户明确授权后另行实施。

验证顺序：静态 `plugin validate` → 单会话 `--plugin-dir` 加载与发现 → 交互式 Command/Skill/Agent/Hook 行为 → 权限边界探针 → 需要统计触发可靠性时再做 `plugin eval`。

官方资料：
- <https://code.claude.com/docs/en/plugins/create>
- <https://code.claude.com/docs/en/plugins>
- <https://code.claude.com/docs/en/plugin-evals>
- <https://code.claude.com/docs/en/hooks>

## 6. 安全执行要求

- 只在可丢弃的测试仓库和临时目录执行。
- 不在真实用户项目、生产仓库或含 Secrets 的目录执行写入探针。
- 不执行来自第三方仓库的脚本。
- 不以关闭安全设置或扩大权限作为通过条件。
- Agent 工具列表不等于完整权限证明；同时检查宿主工具、Bash、脚本和间接写入路径。
- 保存日志前脱敏凭据、个人路径和环境变量。

## 7. 证据记录格式

每个验证项至少记录 test_id、host_version、fixture_commit、status（VERIFIED / FAILED / PARTIAL / UNKNOWN）、method、evidence（日志、截图、工具事件或命令输出位置）、limitations 和 decision。

不能只记录“测试成功”或模型口头判断；必须保留可复核的原始证据。

## 8. 总体验收门禁

1. 每个矩阵项目都有明确状态，不能留空。
2. M0-00 至 M0-07 的关键机制均有直接证据；不支持的机制必须给出替代适配方案并重新验证。
3. M0-08 必须明确实际权限边界。若无法证明绝对只读，应把生产设计限定为工具级最小权限、隔离执行和不执行目标仓库代码，不得宣称绝对只读。
4. Command 格式决策必须由宿主实测决定，而非仅依据静态文档推断。
5. 所有结论限定到已记录的 Claude Code 版本和环境。
6. 关键入口、Skill 加载、Script 执行或权限边界仍 UNKNOWN 时，不得宣称完整工作流已具备运行时可用性，不得将其作为已验证能力发布或依赖；静态工作流定义可以存在，但必须标明运行时 UNKNOWN，并在宿主验证通过前限制相应承诺。

## 9. M0 交付物

- 最小 fixture 源码和安装说明（已纳入仓库）；
- 环境基线记录；
- 验证矩阵结果；
- 原始证据索引；
- Command 文件布局与入口适配决策；
- 权限边界与安全限制说明；
- 是否允许进入完整工作流实现的结论。

**M0 的结果是平台适配决策，不是产品功能发布。**
