---
name: better-hook
description: 当用户要创建、修改、审查或排查 Claude Code Hook（PreToolUse/PostToolUse/Stop 等），处理 hooks.json、matcher、脚本协议和失败静默，或说「加个 hook」「hook 没生效」「拦截 rm 命令」时使用。
allowed-tools: Read, Grep, Glob, Skill
user-invocable: false
---

# Better Hook（生命周期钩子）

负责 Claude Code 生命周期 Hook 的工程方法：设计、实现、审查、优化和验证。Hook 是**由生命周期驱动的确定性自动化**。只有当某项行为必须在宿主生命周期的特定时点发生，且不能依赖模型主动记住时，才应使用 Hook。

本 Skill 可直接处理单组件问题；目标覆盖整套 Harness 或多组件协作时，建议用户改用 `/better-harness` 下的 create / audit / optimize 命令。

不要将 Claude Code 的 `hooks/hooks.json` 生命周期机制与其他宿主的事件系统或进程内插件模块混为一谈。必须确认目标产品和版本。平台机制（事件清单与语义、matcher 语法、`hooks.json` 结构、stdin/stdout 字段与退出码）加载 `plugin-dev:hook-development` 并以当前官方文档核对；本 Skill 维护设计、优化、评审、验证方法与官方基线的实测增量。

## 不可妥协的原则

- 先选择机制，再决定是否使用 Hook。持久指令、可复用方法、显式用户操作、独立角色、确定性脚本、生命周期自动化和外部服务各有不同归属。
- 不得根据事件名称推断事件语义。核实事件能否阻止操作、返回决策、改变行为、重复或并发执行，以及输出通道的含义。
- Matcher 只筛选适用事件，不是授权边界。
- 确定性检查放在 command/script 处理器中。只有确实需要模型判断且延迟/成本可接受时才使用 prompt 或 Agent 处理器。
- 完整读取 stdin；验证 schema、类型、长度和路径；将载荷与仓库内容视为不可信数据。
- 绝不使用不可信输入拼接 Shell 代码。优先使用参数数组，避免 `eval`。
- stdout、stderr 和退出状态都是协议通道，其语义取决于具体事件。
- 进程退出码为零不代表业务成功；JSON 有效也不代表 Hook 确实运行过。

## 五种工作模式

| 模式 | 目的 | 阅读资料 |
| --- | --- | --- |
| 设计 | 必要性、事件、matcher、处理器与副作用边界 | `references/design.md` |
| 实现 | 装配口径、失败语义与脚本工程 | `references/events-and-matchers.md`、`references/protocol-and-fail-open.md` |
| 审查 | 还原行为；评估必要性、生命周期、契约、安全和证据 | `references/review.md` |
| 优化 | 测量成本、减少无效工作、管理状态与并发 | `references/optimization.md` |
| 验证 | 静态、单元、集成和真实宿主测试 | `references/verification.md` |

只加载当前工作模式需要的参考资料。

## 设计

从必须成立的不变量、成立时点、Hook 是观察/补充/阻止行为，以及失败时的处理方式开始。选择范围最窄且受支持的事件与 matcher。实现前明确权限、网络访问、文件范围、幂等性、重复调用、并发和验证证据。

## 实现

按 `plugin-dev:hook-development` 核对事件、matcher 与配置结构，再定义宿主/版本、注册位置、处理器类型、输入 schema、输出/退出语义、超时、权限、副作用和失败行为。支持时使用 `${CLAUDE_PLUGIN_ROOT}` 定位插件自带脚本；不要假设进程从仓库根目录启动。修改共享设置时，先读取并保留其他无关配置；绝不要为了添加一个 Hook 就覆盖整个设置文件。

最小配置示意（结构与字段以目标版本官方文档为准）：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "bash \"${CLAUDE_PLUGIN_ROOT}/hooks/check.sh\"",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

失败静默脚本骨架：完整读取 stdin，异常分支写 `exit 0` 且不输出 stderr；确需拦截时按该事件的退出码或 JSON 协议返回决策。

## 审查

从注册开始，追踪事件投递、matcher、处理器、宿主解释和最终效果。审查必要性、生命周期兼容性、输入/输出契约、权限与副作用，以及运行时证据。只读审计不得修改生产 Hook。

处理结论使用 KEEP、SIMPLIFY、MERGE、RESTRUCTURE、REMOVE 或 UNKNOWN。JSON 有效不足以证明 Hook 有效。

## 优化

从已测量的问题和基线开始。优先顺序：移除不必要工作、收窄触发范围、复用宿主能力、减少进程与 I/O 开销，最后才考虑缓存或并发。优化后重新检查覆盖范围、退出语义、权限、副作用和失败行为。

默认采用无状态处理器。任何锁、缓存、去重存储或跨调用状态都必须有明确负责人、生命周期、原子性、并发模型、清理和恢复路径。没有恢复机制的锁可能把性能问题变成可用性问题。

## 验证

分四级进行：
1. 静态配置与脚本检查。
2. 使用有代表性的 fixture 测试处理器单元逻辑（合成 fixture 不能证明真实宿主载荷格式）。
3. 隔离集成测试，验证注册、进程、环境、路径和依赖。
4. 真实宿主事件测试，通过日志证明事件投递、matcher 选择、处理器执行、宿主解释和预期效果。

测试失败、格式错误的输出、超时、依赖不可用、重复事件、并发和恢复。不要为了测试而在生产工作区触发破坏性行为。

结论使用 VERIFIED、FAILED、PARTIAL、UNKNOWN 或 NOT_APPLICABLE。不得将 UNKNOWN 升级为 VERIFIED。

## 自检

- [ ] 相比更简单的机制，生命周期自动化有明确优势。
- [ ] 事件语义和版本支持有来源并已核实。
- [ ] 没有把 matcher 当成授权机制。
- [ ] 输入经过验证，不可信数据没有被插入 Shell。
- [ ] stdout/stderr/退出行为符合事件契约。
- [ ] 测试覆盖成功与失败路径。
- [ ] 性能优化有前后对比证据。
- [ ] 未验证的运行时行为明确标记为 UNKNOWN。
