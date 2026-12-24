# better-project

项目级 AI 工程体系（Harness）的建设、治理与评估：项目上下文与项目级 Harness 的设计、审计、重构与运行时验证，加上 AI Native 成熟度定级与演进路径。

## 安装

```bash
/plugin install better-project@nexusops-plugins --scope project
```

## 组件清单

### skill

| skill | 作用 |
| --- | --- |
| `better-project:project-harness` | 项目级 Harness 的设计、治理与审计：项目上下文、Rules、载体分工、项目组件审查、架构诊断、重构与运行时验证 |
| `better-project:ainmm-guide` | AINMM（AI Native 成熟度模型）评估与演进：五维评分、ML1–ML5 定级、短板诊断与逐级提升路径 |

### agent

| agent | 作用 |
| --- | --- |
| `better-project:scanner` | 项目 Harness 资产盘点：资产清单、成本榜与确定性检查 JSON |
| `better-project:context-auditor` | 常驻上下文与配置面审查：重复、陈旧、路径噪音、墓碑句与断链 |
| `better-project:gate-reviewer` | 高风险知识载体独立盲审：知识该留项目还是进插件库 |

### scripts

- `scripts/inventory.py`：项目级 Harness 资产盘点（上下文文件、Rules、Skills、Agents、Hooks、Scripts），输出结构化清单。

## 边界

- `project-harness` 维护项目级 Harness 的方法论与审计判据；不执行项目初始化、同步与迁移流程。
- `ainmm-guide` 负责成熟度评估判据与演进路线。
- 三个审查 agent 服务项目级 Harness 审计与知识载体治理；由项目 Harness 审查、项目同步与自改进流程按需委派。
