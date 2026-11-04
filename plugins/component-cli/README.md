# component-cli

把**自研组件库**封装成 agent 可查询的离线 CLI 的构建方法论。产出的 CLI 不是脚手架生成器，而是一条知识管线：

```
组件库源码/文档 → 抽取器 → 校验门 → 版本化 JSON 快照 → CLI 查询/诊断 → skill / MCP 接入
```

让 agent 在写组件代码前，能毫秒级查到准确的 props、可运行示例、token、语义槽和版本差异，而不是凭记忆猜 API。

## 解决什么问题

- **组件库文档散落**：props 在 TS 类型里、示例在 Storybook 里、用法在 wiki 里，agent 每次都要翻。
- **agent 凭记忆写 API**：版本不对、props 不存在、默认值记错，编译期/运行期才暴露。
- **升级迁移靠人肉**：不知道哪些 props 废弃了、哪些组件换了写法。
- **项目用法不可见**：不知道哪些组件用得多、哪里用了废弃 API。

本插件给出从 0 到 1 的构建路线、数据契约、抽取管线、命令面、agent 接入和质量门，让你能为自己的组件库做一套「antd CLI 式」的知识查询能力。

## 适用与不适用

**适用**：

- 有自研 React/Vue/Web Components 组件库，希望 agent 写业务代码前先查 API。
- 组件库有 Markdown 文档、TS 类型、Storybook、设计 token 或 changelog 中至少一种结构化来源。
- 想在 IDE 里通过 MCP 原生查询，或给团队一条 `setup` 命令完成接入。

**不适用**：

- 只是查 antd/第三方库的现成 API——装本仓库的 `antd` 插件直接用。
- 想生成业务页面/代码——本方法论聚焦「查得准」，生成类能力应建立在知识面之上。
- 组件视觉设计、设计系统审美——查前端设计类 skill。

## 方法论骨架

| 阶段 | 产出 | 验收门 |
| --- | --- | --- |
| 五个决策点 | 知识面优先级 / 数据源 / 版本策略 / 交付形态 / 命令命名 | 动手前定死，避免返工 |
| Phase 0 数据契约 | `MetadataStore` / `ComponentData` / `PropData` 等 | 3 个真实组件样本字段填满 |
| Phase 1 抽取管线 | 一类型一抽取器 + 校验门 + 同步自动化 | 全量抽取零校验错误 |
| Phase 2 运行时数据层 | 版本探测 / 快照解析 / 有界缓存 / 窄回填 | 版本命中正确、损坏不崩溃 |
| Phase 3 命令面 | 知识查询 / 项目分析 / 生命周期四族 | JSON 可解析、错误可行动 |
| Phase 4 agent 接入 | skill / MCP / setup | skill 会触发、MCP 工具可列出、setup 幂等 |
| Phase 5 质量门与发布 | 抽取门 / 数据门 / 命令门 / 发布门 | CI 全绿、坏数据阻断发布 |

完整方法见 [skills/component-cli-method/SKILL.md](skills/component-cli-method/SKILL.md)；实现细节按阶段读 `references/`：

| 文件 | 内容 |
| --- | --- |
| [data-contract.md](skills/component-cli-method/references/data-contract.md) | 数据契约、双语、版本快照、加载/回填/缓存 |
| [extraction-pipeline.md](skills/component-cli-method/references/extraction-pipeline.md) | 组件发现、props/示例/token/语义槽/changelog 抽取、校验、同步 |
| [command-surface.md](skills/component-cli-method/references/command-surface.md) | 命令分族、全局参数、输出/错误/退出码、分析命令 |
| [agent-integration.md](skills/component-cli-method/references/agent-integration.md) | skill 写法、MCP server、setup 客户端矩阵与幂等 |
| [source-adapters.md](skills/component-cli-method/references/source-adapters.md) | Markdown / TS 类型 / Storybook / token / changelog 源适配 |
| [quality-and-release.md](skills/component-cli-method/references/quality-and-release.md) | 测试分层、无副作用、CI 同步、发布清单、版本对齐 |
| [scaffold-templates.md](skills/component-cli-method/references/scaffold-templates.md) | 最小骨架模板（types/loader/command/extractor/MCP/setup） |

## 怎么用

启用插件后，直接对 Claude 说：

- 「给我们内部的 `@company/ui` 做一个像 antd CLI 那样的查询 CLI」
- 「让 agent 写业务代码前能查我们自己组件的 props 和示例」
- 「组件库怎么接 MCP / 怎么写 skill 让 agent 会用」
- 「组件库的 lint/usage/迁移命令怎么设计」

skill 会自动加载（`user-invocable: false`，方法论类），按阶段给出方案；需要落地代码时读 `scaffold-templates.md` 起步。

## 与 `antd` 插件分工

- **本插件**：教「怎么给**自研**组件库做知识 CLI」——数据契约、抽取、命令、接入、质量门。
- **`antd` 插件**：收录官方 `@ant-design/cli` 的现成能力——查 antd 的 props/示例/token/迁移/诊断。

如果你要做的 CLI 面向的是「包装 antd 的公司组件库」，两个插件可以一起用：`antd:antd` 提供底层组件知识，本插件提供自研库的抽取与封装方法。

## 开源参考

方法论对照的开源参考实现：[Ant Design CLI](https://github.com/ant-design/ant-design-cli)（MIT）。本插件不复用其代码，只沉淀构建方法；其现成查询能力由本仓库 `antd` 收录插件提供。

## 设计边界

- 本插件是**纯方法论**，不提供可执行脚手架、不写业务代码、不绑定任何具体组件库。
- 数据契约与命令约定是通用建议，按你的组件库实际版本策略、数据源和团队习惯裁剪。
- 不在插件里写死项目名、内部包名、绝对路径或真实凭据。

## 目录

```
component-cli/
├── .claude-plugin/plugin.json
├── README.md
└── skills/component-cli-method/
    ├── SKILL.md
    └── references/
        ├── data-contract.md
        ├── extraction-pipeline.md
        ├── command-surface.md
        ├── agent-integration.md
        ├── source-adapters.md
        ├── quality-and-release.md
        └── scaffold-templates.md
```
