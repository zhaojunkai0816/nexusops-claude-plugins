# antd

Ant Design 组件知识 CLI skill——vendor 收录自**官方** [ant-design/ant-design-cli](https://github.com/ant-design/ant-design-cli)（MIT），原样收录零适配，`scripts/sync-external-plugins.py` 管上游同步。

## 是什么

`@ant-design/cli`（`antd` 命令）内置 antd v3–v6 组件知识离线快照（55+ 小版本），给 agent 用：

- **写码前查 API**：`antd info <Component>`（props）→ `antd demo`（可运行示例）→ `antd semantic`（语义样式钩子）→ `antd token`（设计变量）→ `antd design.md`（设计语言），别凭记忆写 antd API。
- **全量文档**：`antd doc <Component>`；组件清单 `antd list`。
- **跨版本迁移**：`antd migrate <from> <to>`（`--apply` 产 agent 迁移提示）+ `antd changelog <v1> <v2>` 区间对比。
- **项目诊断**：`antd doctor`（React 兼容/重复安装/peer 依赖/SSR/babel 插件等 10 项）、`antd env`（环境快照）、`antd usage`（用量统计）、`antd lint`（废弃 API / a11y / 性能）。
- **bug 反馈**：`antd bug` / `antd bug-cli`，先预览、经用户确认后再 `--submit`。
- 纪律：知识查询一律 `--format json`；`--version` 对齐项目实际 antd 版本；改动后 `antd lint` 兜底。

完整指令见 [skills/antd/SKILL.md](skills/antd/SKILL.md)（官方原文）。

## 运行形态：纯 CLI，不注册 MCP

本插件不注册常驻 MCP server——agent 直接经 Bash 调 `antd` CLI（skill 的 `allowed-tools` 已含）。好处是零常驻进程、零每会话工具定义；知识查询与 MCP 同源（同一包内置离线数据），能力不丢。

需要 MCP 形态时按官方文档自行配置（本插件不内置）：<https://ant-design.antgroup.com/docs/react/mcp-cn>。CLI 安装由 skill 的 Setup 步骤自理（`which antd || npm install -g @ant-design/cli`）。

## 官方信息

| 项 | 值 |
| --- | --- |
| CLI 文档 | <https://ant-design.antgroup.com/docs/react/cli-cn> |
| 仓库 | <https://github.com/ant-design/ant-design-cli> |
| npm 包 | [@ant-design/cli](https://www.npmjs.com/package/@ant-design/cli) |
| 收录时版本 | 6.6.6（2026-10-15） |
| 环境要求 | Node ≥ 20；antd v3–v6 知识快照 |

## 与 react 插件分工

- **本插件**：antd 组件知识查询、项目诊断、版本迁移——「antd 的 API 是什么、项目用得对不对、怎么升级」。
- **react 插件**：React 编码方法论 + lint hook（含 R04 antd 静态方法红线）——「React 代码怎么组织、写法红线」。两者互补，antd 项目建议同装。

## 上游同步

```bash
python3 scripts/sync-external-plugins.py check antd      # 查上游是否有新版本
python3 scripts/sync-external-plugins.py diff antd       # 核对内容 = 上游（查未登记手改）
python3 scripts/sync-external-plugins.py update antd     # 整目录替换 skills/antd/ + 重放 replacements
```

收录边界见 `.claude/rules/plugin-authoring.md` 的第三方开源 skill 收录：skill 目录内容禁改（LICENSE 随 `copy_extra` 落在 `skills/antd/`，update 时同步刷新）；插件层文件（README / plugin.json）不参与上游替换。
