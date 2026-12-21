# Better Harness

用于设计、审查和改进 Claude Code 插件级与项目级 Harness 的专业工具集。

## 安装

~~~text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-harness@nexusops
~~~

## 能力体系

Better Harness 采用编排式架构：Command 面向用户提供复杂任务入口并组织执行流程；Skill 维护专业知识和方法；Agent 只承担确有隔离、权限或并行价值的专业执行；Script 负责确定性检查；Hook 处理必须绑定生命周期的自动行为。

| 组件 / Skill | 主要职责 |
| --- | --- |
| Command | 用户主动发起复杂任务的入口，组织阶段、专业能力装配、必要委派和结果验收；按真实需求创建，不按组件数量扩张 |
| better-harness | 插件产品边界、组件架构、Command 编排、组合关系、审计、打包与运行时效果 |
| better-project-harness | 项目上下文、规则、Skills、Agents、Hooks、脚本、自动化与项目级治理 |
| better-writing | 跨组件写作风格审查；不判断专业内容正确性 |
| better-skill | Skill 的必要性、触发、方法、参考资料、加载与平台兼容性 |
| better-agent | Agent 的必要性、角色契约、工具权限、上下文、Skill 装配与委派 |
| better-hook | Hook 的必要性、生命周期设计、处理器契约、实现、优化与验证 |

## Agent

writing-reviewer 是用于大范围风格审查的只读专家。它预加载 better-writing，但不拥有也不复制写作方法论。当前不为每个 Skill 配置 Agent；只有真实任务证明独立上下文、权限边界或并行执行有收益时才新增。

## 架构决策

- Command 是正式架构组件和用户任务入口；它负责工作流编排，不替代 Skill 的专业知识。
- 不为每个 Skill 或流程阶段创建 Command / Agent。新增组件必须有独立用户价值、唯一职责、真实消费者和验收方式。
- 首期不提供 Hook：目前没有证明任何行为必须由生命周期自动触发。
- 脚本只提供确定性证据；语义设计与风格判断由 Skills 负责。
- 原 better-agent-md 与 better-rule 的知识归属到 better-project-harness。
- 原 better-plugin 的知识归属到 better-harness。
- 旧版 better-command 专项材料已退役；这不构成对当前 Command 机制的否定。当前 Command 的架构职责和准入规则见编排式 Harness 架构设计方案。

原始导出包的处理方式见迁移映射（docs/migration-map.md）。
