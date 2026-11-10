---
name: dependency-impact
description: 依赖与变更影响分析。当用户要「谁依赖谁、依赖图、耦合/环/分层越界、改动影响面、变更波及哪些模块/服务/测试/数据/部署、这次 diff 会影响什么」时使用。结构化证据优先用 CRG 图谱，再补人工证据。不要用于：流程/事件/数据流动（查 architecture:flow-mapping）、部署拓扑（查 architecture:deployment-topology）、架构评审与技术债（查 architecture:risk-review）、代码级 diff 审查（查 code-review:code-review-method）。
user-invocable: false
---

# dependency-impact —— 依赖与变更影响

回答：**什么依赖什么？一个提议或实际的改动会影响什么？** 依赖图是输入和输出，核心是依赖推理。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- [../../references/diagram-formats.md](../../references/diagram-formats.md)

图用 `architecture:graphviz-diagrams`；C4 容器关系用 `architecture:c4-modeling`。

## 场景边界

用于：

- 模块/服务/包/仓库之间的依赖映射。
- 环、分层越界、跨域直连、所有权错位。
- 改动影响面：受影响模块、服务、测试、数据存储、部署单元。
- 依赖风险：单点、扇出过高、跨信任边界依赖。
- 重构/拆分前的依赖摸底。

不用于：运行时流程（`flow-mapping`）、部署拓扑（`deployment-topology`）、整体架构评审（`risk-review`）、代码正确性审查（`code-review`）。

## 证据优先级（P0）

1. **CRG 图谱**：项目已建图谱时，`code-review-graph:code-review-graph` 是首选确定性证据源：
   - `get_minimal_context_tool` 起步（显式 `repo_root`、`detail_level="minimal"`、deferred 先 ToolSearch）。
   - 依赖/调用：`query_graph_tool` 的 `callers_of` / `callees_of` / `importers_of` / `imports_of` / `references_to`。
   - 影响面：`get_impact_radius_tool`（波及半径）、`detect_changes_tool`（风险分+受影响函数/流+测试缺口）、`get_affected_flows_tool`（受影响执行流）。
   - 架构热点：`get_hub_nodes_tool`（扇出中心）、`get_bridge_nodes_tool`（桥）、`get_surprising_connections_tool`（意外耦合）。
   - 图谱不可用（未建/权限拒绝）才回退 Grep/Read，并在产物注明原因与降级范围。
2. **构建与配置**：包清单、模块边界、服务注册、路由、IaC、CI 配置。
3. **代码与测试**：import、调用、共享库、集成测试。
4. **文档**：ADR、设计文档、所有权说明。

## 工作流

1. **定义分析对象**：一个改动、一个模块、一个服务、一次重构，还是一次架构评审？范围决定深度。
2. **建依赖图**：节点 = 模块/服务/包/数据存储；边 = depends-on / calls / imports / reads / writes / deploys-to；标方向、同步异步、协议。
3. **查结构问题**：环、分层越界、跨域直连、双向依赖、所有权错位、扇出异常。
4. **算影响面**：从改动点出发做正向/反向遍历；区分直接受影响、间接受影响、测试缺口、数据/部署影响。
5. **排优先级**：按「正确性风险 / 数据风险 / 部署风险 / 测试缺口」排序，不按文件数量排序。
6. **给动作**：每个高影响项给验证/回归/协调建议；不确定的影响标 unknown + 验证任务。
7. **交付**：依赖图/影响图落盘 + 影响清单 + 证据强度。

## 影响面分层

| 层 | 看什么 | 典型动作 |
| --- | --- | --- |
| 直接调用方 | callers / importers | 回归测试、契约核对 |
| 间接依赖方 | 2–3 跳 | 抽样验证、公告 |
| 数据层 | schema/迁移/读写路径 | 向后兼容、迁移评审 |
| 部署层 | 服务/配置/发布顺序 | 发布编排、回滚方案 |
| 测试层 | 覆盖缺口 | 补测清单（交 `tdd` / `autotest`） |
| 组织层 | 跨团队所有权 | 协调与评审人 |

## 规则

- **图与清单一致**：影响清单里的每个高影响项都要能在图上找到路径，或说明是图外证据。
- **不把文件数当影响面**：一个公共契约改动可能比 50 个孤立文件更危险。
- **区分确认与推断**：CRG 图谱是已提交代码的结构证据；未提交改动先刷新图谱（`build_or_update_graph_tool`）或明确说明未覆盖。
- **测试缺口单列**：不把「没测试」混成「没影响」。
- **不越界**：本 skill 给影响与建议；修代码归开发角色，审查归 `code-review`。

## 产物

- `dependency-map.dot|mmd`：依赖图源（落盘）。
- `impact-map.dot|mmd`：影响路径图（落盘，按需）。
- `impact-report.md`：分析对象、依赖发现、结构问题、影响分层、测试缺口、优先级、验证动作、证据强度与未知项。
- 引用项目内文件用相对项目根路径。

## 自查

- [ ] 分析对象与范围明确。
- [ ] 优先用了 CRG 图谱，降级已注明原因。
- [ ] 环/越界/所有权问题有证据。
- [ ] 影响面分层，测试缺口单列。
- [ ] 图与清单一致。
- [ ] 没有把建议写成代码修改或审查结论。
