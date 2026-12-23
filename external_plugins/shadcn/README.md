# shadcn

shadcn/ui 官方 AI skill——vendor 收录自**官方** [shadcn-ui/ui](https://github.com/shadcn-ui/ui)（MIT），原样收录零适配，`scripts/sync-external-plugins.py` 管上游同步。

## 是什么

给 agent 项目感知的 shadcn/ui 组件操作能力：SKILL.md 加载即跑 `shadcn info --json` 读项目 `components.json`（框架、Tailwind 版本、别名、底座 base/radix/aria、图标库、已装组件），拿真实配置一次写对代码。

- **组件操作**：`init` / `add` / `search` / `view` / `docs` 查装查文，`migrate`（cn / icons / base-color / radix / rtl 五类迁移），`apply` / `preset` 主题预设，`build` 注册表构建，`eject` 内联依赖。
- **组件判据**：`skills/shadcn/rules/` 官方组合纪律——底座 API 区分（base-vs-radix）、表单（FieldGroup）、选项组（ToggleGroup）、图标、语义色样式、UI SDK。
- **主题与注册表**：CSS 变量 / OKLCH / 暗色模式（Tailwind v3 v4 双轨）、`registry.json` 自建注册表与发布。
- **MCP 接入知识**：`skills/shadcn/mcp.md` 讲注册表 MCP 怎么接——本插件不注册 MCP，需要时项目 `.mcp.json` 自配。

完整指令见 [skills/shadcn/SKILL.md](skills/shadcn/SKILL.md)（官方原文）。

## 运行形态：CLI 型，不注册 MCP

skill 经项目包管理器直调 shadcn CLI（`npx shadcn@latest` / `pnpm dlx shadcn@latest` / `bunx --bun shadcn@latest`，按项目 `packageManager` 选，`allowed-tools` 已含）；CLI 本体免装、随 npx 运行，零常驻进程。

| 项 | 值 |
| --- | --- |
| Skills 文档 | <https://ui.shadcn.com/docs/skills> |
| CLI 文档 | <https://ui.shadcn.com/docs/cli> |
| 仓库 | <https://github.com/shadcn-ui/ui>（skills/shadcn） |
| 收录时 CLI | 4.24.1（2026-12-06） |
| 环境要求 | Node ≥ 20.18.1（CLI 4.x engines）；Tailwind v3 / v4 双轨 |

## 分工边界

本插件管 shadcn 组件查/装/组/迁/预设（「这个 shadcn 项目该用哪套 API、组件怎么用 CLI 管起来」）；样式方法论与设计知识库归 ui-ux-pro-max，React 编码方法论归 react。shadcn 项目建议与本插件、react 同装。

## 上游同步

```bash
python3 scripts/sync-external-plugins.py check shadcn      # 查上游是否有新版本
python3 scripts/sync-external-plugins.py diff shadcn       # 核对内容 = 上游（查未登记手改）
python3 scripts/sync-external-plugins.py update shadcn     # 整目录替换 skills/shadcn/ + 重放 replacements
```

skill 目录内容禁改（LICENSE 随 `copy_extra` 落在 `skills/shadcn/`，update 时同步刷新）；插件层文件（README / plugin.json / upstream.json）不参与上游替换。收录插件版本跟上游走，不手工发版。
