# 任务执行协议

本文件是三个任务入口（create / audit / optimize）共用的执行协议：任务意图、内容范围判定、复杂度分级、能力装配、阶段流程、状态与门禁、授权、交接、输出与停止规则。Command 只声明自己的任务意图与增量差异，不重复本协议。

## 任务意图与入口

| 任务意图 | 入口 | 默认副作用 | 核心交付 |
| --- | --- | --- | --- |
| 创建 | `create` | 只设计；获得授权后可实施 | 目标架构、组件契约、实施结果、验证证据 |
| 审查 | `audit` | 只读；仅在 `.claude/reports/` 新建报告 | 审计报告、证据、根因、整改顺序 |
| 优化 | `optimize` | 获得明确授权后写 | 目标架构、迁移方案、分批变更、回归证据 |

任务意图由入口确定；**对象类型与范围不由入口确定**，由内容分析判定。

## 内容范围判定

### 判定流程

1. 解析输入：目标路径/组件名、自然语言目标、已有设计或报告、约束与授权。
2. 确认基线：仓库、分支、提交快照、工作区状态；缺关键输入时用 AskUserQuestion 只问必要问题。
3. 读取最小取证：入口文件、目录结构、Manifest（插件形态）、相关组件与引用关系。
4. 判定范围与复杂度：
   - **L1 局部**：单个组件或单文件问题；目标明确、低耦合、低风险。
   - **L2 多组件**：多个组件或改变组件间关系；需要局部协作设计或跨组件验证。
   - **L3 系统级**：整套 Harness、多个工作流、跨组件边界或高风险变更。
5. 记录判定依据；范围升级（L1 过程中发现体系性问题）时停止局部工作，说明原因并请求用户确认转入更大范围。

### 复杂度判据

| 维度 | L1 | L2 | L3 |
| --- | --- | --- | --- |
| 范围 | 单组件 / 单文件 | 多组件或组件关系 | 整套 Harness / 多工作流 |
| 耦合 | 低 | 改变组件间关系 | 跨系统边界 |
| 不确定性 | 低 | 需要探索 | 需要完整基线与推导 |
| 风险 | 低 | 中 | 高（权限 / 状态 / 运行行为） |
| 并行性 | 无 | 可有局部并行 | 可分片并行分析 / 实施 |
| 验证难度 | 组件检查 | 跨组件验证 | 端到端验证 |

不按用户句子长短或文件数量判定；按上表维度判断，拿不准时先最小取证再定级。

## 能力装配

每个任务依次完成：

1. **识别组件类型**：Skill / Agent / Hook / Command / 插件结构 / 配置集成。
2. **配对装配**：
   - 设计层：`better-harness:better-skill` / `better-harness:better-agent` / `better-harness:better-hook` / `better-harness:better-architecture` / `better-harness:better-writing`；
   - 规范层：对应的 `plugin-dev:skill-development` / `plugin-dev:agent-development` / `plugin-dev:hook-development` / `plugin-dev:command-development` / `plugin-dev:plugin-structure` 等。
3. **可用性检查**：涉及插件结构或平台行为时确认 `plugin-dev:*` 可用；必需能力缺失时停止并说明缺失能力，不得用未核验记忆冒充官方规范。
4. **分层加载**：主会话先加载 `better-harness:better-architecture`；只加载当前任务涉及的组件知识与 Reference，不无差别全量加载。
5. **Agent 加载**：专业实施 Agent 用 Skill 工具加载对应的设计层 + 规范层 Skill。
6. **实施后集成**：主会话负责跨组件接线、消费者检查与最终验收；平台验证使用官方工具或 Agent。

## 阶段流程

```
0 任务识别
  意图、目标、对象、范围、授权、已有输入
        ↓
1 基线与取证
  快照、资产盘点、静态盘点、现状或目标约束
        ↓
2 分析与设计
  工作负载与能力模型、组件与协作设计 / 问题分析 / 解决方案
        ↓
3 设计门禁（L2/L3 或高风险）
  better-harness:harness-architecture-reviewer 独立评审：PASS / CONDITIONAL / BLOCKED
        ↓
4 实施（按授权）
  主会话或专业实施 Agent；明确文件所有权；写前确认范围
        ↓
5 实施后评审与验证
  component-check / component-reviewer / writing-reviewer / 官方验证 / 行为评测
        ↓
6 交付与验收
  对照目标逐项验收；报告证据、UNKNOWN、剩余风险、下一步
```

| 阶段 | 必需条件 | 执行者 | 产物 |
| --- | --- | --- | --- |
| 0 任务识别 | 所有任务 | 主会话 | 任务基线、范围判定、授权记录 |
| 1 基线与取证 | 所有任务 | 主会话（可委派 `better-harness:harness-analyst`） | 资产清单、快照、约束 |
| 2 分析与设计 | create 必做；optimize 必做目标设计；audit 做现状分析；L1 可直接诊断 | 主会话 / `better-harness:harness-analyst` | 分析结论、目标架构或方案 |
| 3 设计门禁 | L2/L3 或高风险设计 | `better-harness:harness-architecture-reviewer` | PASS / CONDITIONAL / BLOCKED |
| 4 实施 | 获得写入授权 | 主会话 / `better-harness:skill-implementer` / `better-harness:agent-implementer` / `better-harness:hook-implementer` | 实际变更、文件清单 |
| 5 评审与验证 | 所有发生变更的任务 | `check.py`（主会话运行）、`better-harness:component-reviewer`、`better-harness:writing-reviewer`、官方验证 | 评审结论、命令与退出码、未验证项 |
| 6 交付与验收 | 所有任务 | 主会话 | 交付报告、证据、剩余风险、下一步 |

裁剪规则：

- **L1**：主会话直接完成分析；不启动 `better-harness:harness-analyst`；不做架构设计门禁（结构性改动或高风险除外）；可选 `better-harness:component-reviewer`。
- **L2**：按需启动 1 个 `better-harness:harness-analyst`；设计变更前走设计门禁；按组件类型调用实施者与评审者。
- **L3**：可启动多个 `better-harness:harness-analyst` 实例（不同视角或策略）；必须走设计门禁；按文件所有权安排实施者；完整验证与验收。
- `audit` 不进入阶段 4；只读约束优先。
- 用户明确只要求设计时，`create` 在阶段 3 后交付，不进入阶段 4。

## 状态、门禁与授权

工作单元状态：`PENDING → READY → RUNNING → COMPLETED / FAILED / BLOCKED / CANCELLED`。

结论状态：`PASS` / `FAIL` / `BLOCKED` / `SKIP`；设计门禁可用 `PASS` / `CONDITIONAL` / `BLOCKED`。

各 Agent 允许返回的状态集合：

| Agent | 状态集合 |
| --- | --- |
| `better-harness:harness-analyst` | `PASS` / `FAIL` / `BLOCKED` / `SKIP` |
| `better-harness:harness-architecture-reviewer` | `PASS` / `CONDITIONAL` / `FAIL` / `BLOCKED` / `SKIP` |
| `better-harness:component-reviewer` | `PASS` / `FAIL` / `BLOCKED` / `SKIP` |
| `better-harness:writing-reviewer` | `PASS` / `FAIL` / `BLOCKED` / `SKIP` |
| `better-harness:skill-implementer` / `agent-implementer` / `hook-implementer` | `PASS` / `FAIL` / `BLOCKED` |

- 返工上限默认 2 轮；超过后停下问人，不无限重试。
- 设计确认（是否认可方案）与写入授权（可修改哪些文件/目录）是两个独立决定。
- 用户明确要求只设计：不写入；用户明确要求建设或优化：在目标与授权边界明确后推进，不机械逐阶段询问。
- 关键架构决策有不可逆影响或重大歧义：先确认；写入范围不明确：先确认范围。
- 只读命令（audit）不得修改被审资产；报告写入目标 `.claude/reports/`，不覆盖已有报告。
- 涉及删除、发布、凭据、外部写入或不可逆动作：单独取得明确授权。
- 分支、快照或范围变化：刷新基线并重新检查受影响资产，不 force push。

## 委派与交接契约

委派 Agent 时（`subagent_type` 写全限定名，如 `better-harness:component-reviewer`）必须给出六项；递给评审 Agent 时另附机检证据（命令、退出码与 ERROR/WARN 输出）：

1. 目标与任务意图；
2. 输入路径与范围（仓库、快照、路径、禁区）；
3. 输出契约（报告格式、必需字段、status）；
4. 完成判据；
5. 停止条件；
6. 允许改动范围（分析/评审类为空）。

Agent 返回后，主会话按各 Agent 允许的状态集合分流，并核验实际证据；不采信自报完成。实施者不得给自己的工作发 PASS。

## 统一输出契约

- 首行给人话结论，第二行给下一步；随后给 `status`（`PASS` / `FAIL` / `BLOCKED` / `SKIP`）、范围与快照、证据、发现或变更、未验证项、剩余风险。
- 报告区分：已检查、已执行、已通过、未验证、不适用、受阻；未知标记 `UNKNOWN`。
- 每项发现包含位置、严重程度、证据、影响、根因与建议；无法证明的标记为推断或 UNKNOWN。
- 静态检查通过不得升级为运行时通过；组件存在不得升级为已加载或已执行。
- 交付结尾给出可直接使用的下一步命令或确认点。

## 停止条件

- 目标、范围、分支、快照或关键授权不明确：暂停并问关键问题。
- 必需官方能力不可用、关键脚本失败或关键证据不可获得：保留证据，说明缺失能力或标记 `UNKNOWN`，不编造结论。
- 门禁失败且返工达到上限：停止并说明。
- 写入前发现目标文件快照变化：刷新并重新分析。
- 用户撤回授权或要求只读：停止写入，转为只读说明或报告。
