---
name: risk-review
description: 架构风险与质量评审。当用户要「架构评审、架构健康度、质量属性评估、技术债地图、风险登记、耦合/单点/扩展性/可用性风险、整改优先级」时使用。输出证据驱动的评审结论、风险登记与整改顺序。不要用于：代码级 diff 审查（查 code-review:code-review-method）、安全渗透测试（查 security:pentest-method）、性能量化验证（查 performance 插件）、演进路线规划（查 architecture:evolution-planner）。
user-invocable: false
---

# risk-review —— 架构风险与质量评审

回答：**这套架构对它要达成的目标来说健康吗？风险在哪？** 把架构评审、风险/技术债、质量属性放在同一个证据与整改工作流里。

## 共享门

若尚未加载，先读：

- [../../references/architecture-contract.md](../../references/architecture-contract.md)
- [../../references/evidence-model.md](../../references/evidence-model.md)
- 图格式与交付：`diagramming:diagram-format-selection`

场景 references 按工作流步骤条件触发加载，不必全读。

结构化信号按 `code-review-graph:code-review-graph` 的探索协议执行。图用 `diagramming:graphviz-diagrams`。

## 场景边界

用于：

- 整体/子系统架构评审（不是单次 diff 审查）。
- 质量属性评估：性能、可用性、可扩展性、安全、可维护性、可观测性、成本。
- 技术债地图与风险登记。
- 整改优先级与建议。
- 架构健康度检查（非产物一致性——那归 `architecture-health`）。

不用于：代码级正确性/安全 diff 审查（`code-review`）、渗透测试（`security`）、性能压测执行（`performance`）、迁移路线（`evolution-planner`）。

## 评审维度

| 维度 | 看什么 | 证据 |
| --- | --- | --- |
| 结构 | 耦合、环、分层越界、边界模糊、上帝模块 | 依赖图、CRG 热点/桥 |
| 可用性 | 单点、故障域、重试/熔断、降级、备份 | 部署拓扑、配置、runbook |
| 性能/扩展 | 热点路径、同步阻塞、N+1、共享瓶颈、扩缩容 | 代码、trace、压测结果（引用） |
| 数据 | 一致性、所有权、迁移风险、备份恢复 | schema、迁移、一致性机制 |
| 安全 | 信任边界、权限模型、敏感数据流、密钥管理 | 代码、配置、威胁模型 |
| 可维护性 | 模块化、重复、测试覆盖、知识集中 | CRG 知识缺口、重复检测 |
| 可观测性 | 日志/指标/trace/告警覆盖 | 配置、代码 |
| 演进性 | 能否独立发布/替换/扩展 | 依赖、部署、契约 |
| 成本/运维 | 资源浪费、环境漂移、发布复杂度 | IaC、CI/CD |

## 工作流

1. **定范围与目标**：评审哪个系统/子系统？它要满足什么业务与质量目标？
2. **收集证据**：现状模型、CRG 信号、部署配置、测试、事故记录、ADR。**没有证据的风险标为待验证假设，不写成事实。**
3. **按维度扫**：每维度至少给一条结论（通过 / 有风险 / 证据不足），不凑数也不漏维；质量属性维度必读 [references/quality-attribute-recipes.md](references/quality-attribute-recipes.md)（六要素场景法、属性检查表、常见错误）。
4. **登记风险**：ID、描述、证据、影响、可能性、严重度、受影响范围、建议动作；报告结构与 Finding 写法必读 [references/architecture-review-recipes.md](references/architecture-review-recipes.md)。
5. **排序整改**：按「影响 × 可能性 / 成本」排；区分立即、短期、长期；技术债条目必读 [references/risk-tech-debt-recipes.md](references/risk-tech-debt-recipes.md)（债分类、优先级矩阵、偿还策略）。
6. **给验证方式**：每个整改建议给可验证的成功判据。
7. **交付**：评审报告 + 风险登记 + 风险地图（按需）+ 未知项。

## 风险登记格式

| 字段 | 说明 |
| --- | --- |
| ID | `RISK-<域>-<序号>` 稳定标识 |
| 陈述 | 一句话事实，不写猜测 |
| 证据 | 文件:行 / 配置 / trace / 指标 / 文档 |
| 影响 | 业务/技术后果 |
| 可能性 | 高/中/低 |
| 严重度 | critical / important / suggestion |
| 范围 | 受影响模块/服务/数据 |
| 建议 | 动作 + 成功判据 |
| 状态 | open / accepted / mitigated |

## 规则

- **证据不足就标证据不足**，不把「感觉有风险」写成 finding。
- **区分架构风险与代码缺陷**：本 skill 看系统级结构与质量属性；单次 diff 的正确性/安全缺陷归 `code-review`。
- **债与风险分账**：未发生的事件进风险登记；已存在实现的可描述维护成本进技术债台账，同一事实不两处重复。
- **不重复报同一风险**：按类合并，给全量实例。
- **不夸大**：严重度按影响与可能性定，不按个人偏好。
- **整改建议不越界**：给方向与判据，落码归开发角色，演进路线归 `evolution-planner`。

## 产物

- `architecture-review.md`：范围、目标、各维度结论、风险登记、整改优先级、证据强度、未知项。
- `risk-map.dot|mmd`：风险/债务地图（落盘，按需）。
- 技术债条目 → 项目 `docs/debt/` 台账（一条一行：`debt-<域>-<3位序号>`、证据、维护成本、偿还策略与判据）；代码级债务给建议 `debt-<域>-<3位序号>` 标记与落点，由开发角色落到代码现场，台账与标记一对一。项目无 `docs/debt/` 时随评审报告落工作空间，不擅自建目录；已有台账则合并登记，不另起散文件。
- 引用项目内文件用相对项目根路径。

## 自查

- [ ] 范围、目标、质量属性明确。
- [ ] 每条风险有证据或标为待验证假设。
- [ ] 维度覆盖完整，没有为凑数编风险。
- [ ] 严重度与排序可解释。
- [ ] 整改建议有成功判据。
- [ ] 没有越界写代码修改或演进路线。
