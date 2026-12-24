---
name: better-hook
description: 当用户要创建、修改、审查或排查 Claude Code Hook 配置、matcher、处理器类型或脚本协议时使用；提到「加个 hook」「hook 没生效」「拦截命令」、hooks.json、PreToolUse、PostToolUse 时触发。
allowed-tools: Read, Grep, Glob, Skill, AskUserQuestion
user-invocable: false
---

# Better Hook（生命周期钩子）

创建、修改、审查或排查 Claude Code Hook 时，先判断是否必须使用 Hook，再按目标版本官方规范装配事件、matcher、处理器与失败语义。平台机制查 `plugin-dev:hook-development`。

## 适用场景

用户要创建、修改、审查或排查 Claude Code Hook 时进入下面的流程。

- 新增 Hook：先过「是否必须使用 Hook」的判断，再定事件、matcher、处理器与失败策略。
- 修改现有 Hook：读清现有配置与脚本，确认要改的是触发条件、执行行为还是失败语义。
- 审查 Hook：只读还原实际行为，给出处置结论。
- 排查问题：Hook 不生效、误触发或输出异常时，从注册起逐段定位。

## 平台机制与参考文件

平台机制、事件契约、matcher 语义、配置字段和输出格式查 `plugin-dev:hook-development`。本 Skill 的 references 补官方基线未覆盖或需要校正的团队装配口径，以及设计、审查和验证的判断方法。

按当前任务加载对应那份 reference，读完再动手。每次只加载当前任务需要的那一份，避免把无关口径带进上下文。

| 任务 | 读取 | 产出 |
| --- | --- | --- |
| 设计必要性、事件、matcher、处理器与副作用边界 | `references/design.md` | 设计决策与最小架构 |
| 实现装配、失败语义与脚本工程 | `references/events-and-matchers.md`、`references/protocol-and-fail-open.md` | 配置与脚本 |
| 审查行为、必要性、生命周期、契约、安全与证据 | `references/review.md` | 审查结论与处置 |
| 验证静态、单元、集成和真实宿主行为 | `references/verification.md` | 分级测试证据 |

## 工作流程

按下面四步推进。前一步的判断是后一步的前提，设计契约没写清时不要进入实现。

### 1. 判断是否必须使用 Hook

先比较候选机制：持久指令、可复用方法、显式操作、独立角色、确定性脚本、生命周期自动化和外部服务。只有**生命周期自动化有明确优势**时才用 Hook，比如行为必须自动发生、必须覆盖每个相关事件，或者确定性门禁不能依赖模型主动发起。不确定时选更简单的机制，并在结论里说明更简单的替代方案。

### 2. 核实事件语义并确定触发边界

按目标版本官方文档核实事件语义：能否阻止操作、返回决策、修改行为，会不会重复或并发执行，以及 stdout、stderr 和退出码各自的含义。**不得根据事件名称推断**。

在能满足不变量的前提下选最窄的受支持事件与 matcher。然后定失败策略：明确失败时是静默退出、照常放行还是阻断，这条策略决定处理器怎么写和怎么测。

### 3. 选择处理器并写清契约

把**确定性检查**放进 command 或 script 处理器。只有确实需要模型判断，并且延迟和成本可接受时，才用 prompt 或 Agent 处理器。

写代码前定契约：宿主与版本、注册位置、输入 schema、输出与退出语义、超时、权限、副作用、幂等性和并发行为。契约里还说不清的事实，回到第 2 步补核实，不要写进配置。

### 4. 写入配置

按已加载的官方规范核对事件、matcher 与配置结构，再写入配置。实现前读现有配置，只增改自己这条 Hook，保留其他无关配置。不要为了新增一个 Hook 覆盖整个设置文件。

插件内的脚本用 `${CLAUDE_PLUGIN_ROOT}` 定位，**不写绝对路径**。最小配置和失败静默脚本骨架见下一节。

## 配置格式与示例

工具事件用 command 处理器的最小 `hooks.json` 结构如下，示例选了 `PreToolUse` 和覆盖 Bash、PowerShell 的 matcher：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|PowerShell",
        "hooks": [
          {
            "type": "command",
            "command": "bash \"${CLAUDE_PLUGIN_ROOT}/hooks/check.sh\"",
            "timeout": 10,
            "shell": "bash",
            "onFailure": "continue"
          }
        ]
      }
    ]
  }
}
```

`timeout`、`shell` 与 `onFailure` 按目标平台和团队装配口径填写。注册位置、完整字段和各事件的输出协议查 `plugin-dev:hook-development`。

失败静默脚本的骨架是完整读取 stdin，异常分支直接 `exit 0`，不向 stderr 输出内容，确需拦截时按所属事件的退出码或 JSON 协议返回决策。

```bash
set -uo pipefail

input="$(cat)" || exit 0

# 解析与判定，异常分支直接结束，不写 stderr
exit 0
```

## 审查与验证

### 审查

审查从注册开始追踪，依次看事件投递、matcher、处理器、宿主解释和最终效果，并记录真实配置来源、脚本路径、环境和版本。检查范围包括必要性、生命周期兼容性、输入与输出契约、权限与副作用，以及运行时证据。只读审计时不要修改生产 Hook。

处置结论用 KEEP、SIMPLIFY、MERGE、RESTRUCTURE、REMOVE 或 UNKNOWN。**JSON 有效不等于 Hook 有效**，配置能被解析只证明它通过了解析这一层。

### 验证

验证分四级，逐级记录证据：静态配置与脚本检查、处理器单元测试、隔离集成测试、真实宿主事件测试。测试覆盖成功、失败、格式错误的输出、超时、依赖不可用、重复事件、并发和恢复。不要在生产工作区触发破坏性行为。

静态检查由调用方运行下面的命令并回传结果，没有提供结果时标为未验：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/validate_hooks_config.py" <hooks.json>
```

验证结论用 VERIFIED、FAILED、PARTIAL、UNKNOWN 或 NOT_APPLICABLE。**不得把 UNKNOWN 升级为 VERIFIED**。

## 约束

下面这些约束在设计和实现时都不能让步。

- 事件能否阻止、返回决策、修改行为、重复或并发执行，以及各输出通道的含义，都按目标版本文档核实。不得根据事件名称推断事件语义。
- Matcher 只筛选适用事件，**不是授权边界**。
- 完整读取 stdin。验证 schema、类型、长度和路径。把载荷和仓库内容视为**不可信数据**。
- 绝不用不可信输入拼接 Shell 代码。优先用参数数组，避免 `eval`。
- stdout、stderr 和退出状态都是协议通道，语义取决于具体事件。
- 进程退出码为零不代表业务成功。JSON 有效也不代表 Hook 确实运行过。
- **失败静默**：配置或凭据缺失、失败、超时一律静默 `exit 0`，不向 stderr 输出。用 `set -uo pipefail` 与 `|| true` 兜底。外部请求加 `--max-time`。

## 自检清单

- [ ] 相比更简单的机制，生命周期自动化有明确优势。
- [ ] 事件语义和版本支持有来源并已核实。
- [ ] 没有把 matcher 当成授权机制。
- [ ] 输入经过验证，不可信数据没有插入 Shell。
- [ ] stdout、stderr 和退出行为符合事件契约。
- [ ] 测试覆盖成功与失败路径。
- [ ] 未验证的运行时行为明确标记为 UNKNOWN。
