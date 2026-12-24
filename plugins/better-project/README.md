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

### scripts

- `scripts/inventory.py`：项目级 Harness 资产盘点（上下文文件、Rules、Skills、Agents、Hooks、Scripts），输出结构化清单。

## 边界

- `project-harness` 维护项目级 Harness 的方法论与审计判据；不执行项目初始化、同步与迁移流程。
- `ainmm-guide` 负责成熟度评估判据与演进路线。
