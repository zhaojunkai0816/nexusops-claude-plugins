# vercel-composition-patterns

React 组合模式 skill——vendor 收录自 **Vercel 官方** [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)（MIT），原样收录零适配，`scripts/sync-external-plugins.py` 管上游同步。

## 是什么

让组件 API 可扩展不腐烂的组合套路，10 条规则四组前缀，每条 `rules/` 一规则一文件、incorrect vs correct 对照：

- `architecture-`：复合组件（compound components）拆解布尔 prop 泛滥；避免布尔 prop 开关式 API。
- `patterns-`：children 优先于 render props；显式 variants。
- `state-`：状态提升与下放判据；Context 窄接口设计；状态与实现解耦。
- `react19-`：React 19 禁 `forwardRef`（ref 直接作 prop）。

入口 [skills/composition-patterns/SKILL.md](skills/composition-patterns/SKILL.md) 是路由中心；[AGENTS.md](skills/composition-patterns/AGENTS.md) 是上游维护的聚合全文版（适合一次性投喂 LLM）；[metadata.json](skills/composition-patterns/metadata.json) 记版本与参考链接。

## 触发场景

重构布尔 prop 泛滥的组件、搭组件库、设计可复用组件 API、评审组件架构、涉及复合组件/render props/context provider 的任务。SKILL.md description 带触发短语，Claude 相关任务自动加载。

## 官方信息

| 项 | 值 |
| --- | --- |
| 仓库 | <https://github.com/vercel-labs/agent-skills>（skills/composition-patterns） |
| 协议 | MIT（SKILL.md frontmatter 声明；上游仓库无 LICENSE 文件） |
| 收录时版本 | 1.0.0（上游 path 级 a5343bd9，2026-01-28） |

## 分工

- **本插件**：组件怎么组合、怎么设计可复用 API（架构模式层）。
- **vercel-react-best-practices**：React/Next.js 性能优化（怎么跑得快）。
- **react 插件**：框架级编码方法论 + lint hook 红线（怎么组织代码、机械规则强拦）。

## 上游同步

```bash
python3 scripts/sync-external-plugins.py check vercel-composition-patterns
python3 scripts/sync-external-plugins.py diff vercel-composition-patterns
python3 scripts/sync-external-plugins.py update vercel-composition-patterns
```

收录边界见 `.claude/rules/plugin-authoring.md` 的第三方开源 skill 收录：skill 目录内容禁改；上游同仓库还有 react-best-practices / web-design-guidelines / vercel-optimize 等 skill，如需引入各自新建独立插件，不混装。
