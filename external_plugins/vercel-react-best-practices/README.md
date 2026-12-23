# vercel-react-best-practices

React/Next.js 性能优化 skill——vendor 收录自 **Vercel 官方** [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)（MIT），原样收录零适配，`scripts/sync-external-plugins.py` 管上游同步。

## 是什么

Vercel Engineering 维护的性能优化指南，70 条规则 8 类、按影响从 CRITICAL 到 incremental 分级，每条 `rules/` 一规则一文件、incorrect vs correct 对照 + 影响量化，专为 agent 自动重构与代码生成设计：

| 优先级 | 前缀 | 主题 |
| --- | --- | --- |
| 1 | `async-` | 消瀑布（CRITICAL）：并行取数 / defer await / cheap condition before await |
| 2 | `bundle-` | 包体（CRITICAL）：动态导入 / barrel 文件 / 条件加载 / 预加载 |
| 3 | `server-` | 服务端（HIGH）：并行嵌套取数 / cache React / LRU / hoist static IO / auth actions |
| 4 | `client-` | 客户端取数：SWR 去重 / 事件监听 / localStorage schema |
| 5-8 | `rerender-` / `rendering-` / `js-` / `advanced-` | 重渲染治理 / 渲染与 hydration / JS 微优化（Set-Map 查找 / early exit / 缓存函数结果）/ 进阶模式 |

入口 [skills/react-best-practices/SKILL.md](skills/react-best-practices/SKILL.md) 是路由中心（按优先级索引规则文件）；[AGENTS.md](skills/react-best-practices/AGENTS.md) 是聚合全文版；[metadata.json](skills/react-best-practices/metadata.json) 记版本与参考链接。

## 触发场景

写/审/重构 React 组件与 Next.js 页面、数据取数、包体优化、性能问题排查。SKILL.md description 带触发短语，Claude 相关任务自动加载。

## 官方信息

| 项 | 值 |
| --- | --- |
| 仓库 | <https://github.com/vercel-labs/agent-skills>（skills/react-best-practices） |
| 协议 | MIT（SKILL.md frontmatter 声明；上游仓库无 LICENSE 文件） |
| 收录时版本 | 1.0.0（上游 path 级 dc8367e6，2026-04-14） |

## 分工

- **本插件**：怎么跑得快（性能优化层）。
- **vercel-composition-patterns**：组件怎么组合、怎么设计可复用 API（架构模式层）。
- **react 插件**：框架级编码方法论 + lint hook 红线（怎么组织代码、机械规则强拦）。

## 上游同步

```bash
python3 scripts/sync-external-plugins.py check vercel-react-best-practices
python3 scripts/sync-external-plugins.py diff vercel-react-best-practices
python3 scripts/sync-external-plugins.py update vercel-react-best-practices
```

收录边界见 `.claude/rules/plugin-authoring.md` 的第三方开源 skill 收录：skill 目录内容禁改；上游同仓库还有 composition-patterns / web-design-guidelines / vercel-optimize 等 skill，如需引入各自新建独立插件，不混装。
