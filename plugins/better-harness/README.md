# Better Harness

用于设计、审查和改进 Claude Code 插件级与项目级 Harness 的专业工具集。

## 安装

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins
/plugin install better-harness@nexusops
```

## 入口 Skills

| Skill | 主要职责 |
| --- | --- |
| `better-harness` | 插件产品边界、组件架构、组合关系、审计、打包与运行时效果 |
| `better-project-harness` | 项目上下文、规则、Skills、Agents、Hooks、脚本、自动化与项目级治理 |
| `better-writing` | 跨组件写作风格审查；不判断专业内容正确性 |
| `better-skill` | Skill 的必要性、触发、方法、参考资料、加载与平台兼容性 |
| `better-agent` | Agent 的必要性、角色契约、工具权限、上下文、Skill 装配与委派 |
| `better-hook` | Hook 的必要性、生命周期设计、处理器契约、实现、优化与验证 |

## Agent

`writing-reviewer` 是用于大范围风格审查的只读专家。它预加载 `better-writing`，但不拥有也不复制写作方法论。

## 架构决策

- 首个版本不提供 Hook：目前没有证明任何行为必须由生命周期自动触发。
- 首个版本提供一个 Agent：大范围风格审查可从独立上下文和只读角色边界中受益。普通风格检查仍可直接使用 Skill 完成。
- 脚本只提供确定性证据；语义设计与风格判断由 Skills 负责。
- 原 `better-agent-md` 与 `better-rule` 的知识归属到 `better-project-harness`。
- 原 `better-plugin` 的知识归属到 `better-harness`。
- 原 `better-command` 已退役，不会作为当前组件重新引入。

原始导出包的处理方式见[迁移映射](docs/migration-map.md)。
