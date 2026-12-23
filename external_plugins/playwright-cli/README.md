# playwright-cli

Playwright CLI 浏览器自动化 skill——vendor 收录自**微软官方** [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli)（Apache-2.0），原样收录零适配，`scripts/sync-external-plugins.py` 管上游同步。

## 是什么

agent 经 `playwright-cli` 命令直接驱动浏览器：导航/点击/填表/截图/数据提取/测试生成/tracing/video/storage state/request mock/PR 附件。核心优势是 **token 效率**——快照落 `.playwright-cli/` 文件而非灌进上下文，agent 按需读文件；[SKILL.md](skills/playwright-cli/SKILL.md) 是入口，[references/](skills/playwright-cli/references/) 10 个场景文件按需加载。

### CLI vs MCP（官方定位）

- **CLI + SKILL（本插件）**：面向 coding agent——命令式调用省 token（不加载大工具 schema 和冗长可访问性树），适合浏览器自动化与写码并行的日常任务。
- **Playwright MCP**：留给需持久浏览器状态、富内省的探索式自动化/自愈测试/长时自治工作流（见 [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)，本仓库不重复收录）。

## 安装

- **CLI 本体**：`npm install -g @playwright/cli@latest`（Node ≥ 18）——skill 的 Setup 段自理：PATH 找不到就装，不写死路径。
- **skill**：装本插件即生效；description 触发词覆盖「操作网页/填表/截图/测试 Web 应用/提取信息」类任务。
- 排查时注意：`snapshot` 默认写 `.playwright-cli/` 目录下的**文件**，不是 stdout。

## 官方信息

| 项 | 值 |
| --- | --- |
| 仓库 | <https://github.com/microsoft/playwright-cli>（skills/playwright-cli） |
| npm 包 | [@playwright/cli](https://www.npmjs.com/package/@playwright/cli) |
| 协议 | Apache-2.0（LICENSE 随 copy_extra 落在 skill 目录） |
| 收录时 | 上游 path 级 83368cb3（2026-09-28，roll Playwright 1.64.0-alpha） |

## 分工

- **本插件**：agent 直接操作浏览器干活（CLI 命令式）。
- **autotest 插件**：写 Playwright 测试**代码**的方法论（playwright-ui-autotest：选器/断言/隔离/稳定性）——两者互补，做 E2E 时可同装。
- **playwright-mcp**（未收录）：MCP 工具形态，需要持久浏览器会话的探索式场景自配。

## 上游同步

```bash
python3 scripts/sync-external-plugins.py check playwright-cli
python3 scripts/sync-external-plugins.py diff playwright-cli
python3 scripts/sync-external-plugins.py update playwright-cli
```

收录边界见 `.claude/rules/plugin-authoring.md` 的第三方开源 skill 收录：skill 目录内容禁改；上游同仓库的 `.claude/skills/dev`（上游自身发布流程 skill）不收。
