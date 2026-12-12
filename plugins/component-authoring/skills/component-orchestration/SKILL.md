---
name: component-orchestration
description: "用户要「设计多 agent 协作、command 编排、agent 派发、嵌套 agent、批量设计、加载层、交接契约」时加载。skill、command、agent、hook 的协同与编排：边界、加载层、组合关系、编排模式与交接契约。"
user-invocable: false
---

# 组件协同与编排

单组件怎么写在各自的设计 skill。本 skill 只回答四者怎么组合：谁加载谁、谁派发谁、交接什么、怎么控失败。

## 一、四者边界

| 形态 | 职责 | 不做什么 |
| --- | --- | --- |
| skill | 方法论、判据、流程 | 不当手动入口，不反向引用消费它的 agent 或 command |
| command | 手动触发的一次性入口与编排 | 不装方法论，不复制 skill 判据 |
| agent | 隔离上下文执行、独立验收 | 不复述 skill 方法论，不干主会话能干的活 |
| hook | 事件驱动的确定性反应 | 不做 LLM 判断，不解析 YAML，不阻塞事件链 |

## 二、加载层

加载层与判重按载体规范执行。本 skill 只看组合关系：谁加载谁、谁派发谁、交接什么。

## 三、组合关系

| 关系 | 契约 |
| --- | --- |
| command → skill | command 在决策点加载方法论，出简报或分诊，不自带判据副本 |
| command → agent | command 给目标、输入路径、输出契约、完成标准、`BLOCKED` 条件 |
| agent → skill | 必载方法论用 `skills:` 预载；预载不可用时只做跨工具兜底 |
| agent → agent | 编排型 agent 才持有 Agent 工具，worker 不派 worker |
| hook → script | hook 只做事件路由与解释器解析，确定性逻辑进脚本 |
| skill → skill | 不允许。跨角色组合只在 agent 预载与 command 委派层完成 |

## 四、编排模式

| 模式 | 结构 | 适用 |
| --- | --- | --- |
| 单命令单 agent | command 澄清与门控，派一个执行者 | 单个组件、单次评审 |
| 命令加并行 agent | command 按模块或范围拆批，并行派多个 worker，主会话合并去重 | 中等批量 |
| 命令加编排 agent | command 派 orchestrator 与 worker | 大批量、跨模块 |
| 命令加流水线 | 设计 → 实现 → 评审 → 返工，阶段门控 | 交付链 |
| 命令加循环 | 评审 → 返工 → 复评，设轮次上限 | 质量收敛 |

## 五、交接契约

统一字段：目标、输入、输出 schema、状态码、门控、停止条件、返工上限。

- 状态码固定 `PASS`、`FAIL(原因)`、`BLOCKED(原因)`、`SKIP(原因)`。
- 子代理返回首行人话结论，第二行下一步；明细带证据。
- 大块产物落文件，回复只带路径与摘要。
- 单 worker 失败把该域标未验，其余继续；全部失败才停。
- 返工写上限，超限停下问人。

编排清单与粒度判据读 [orchestration.md](references/orchestration.md)；只做单个组件不读。

## 六、自检

- [ ] 每个角色有唯一职责、输入、输出、写权限与存在依据。
- [ ] 方法论在 skill，入口在 command，隔离执行在 agent，事件反应在 hook。
- [ ] 没有 skill 点名其他 skill，没有 skill 写 command 矩阵。
- [ ] 每个 agent 的预载清单与职责一致，worker 没有派发能力。
- [ ] 交接契约可判定，状态码、门控、返工上限写死。
- [ ] 大块产物落盘，回复只带路径与摘要。
- [ ] 角色数量与固定成本盘过，不为结构而拆。
