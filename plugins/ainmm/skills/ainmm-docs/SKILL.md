---
name: ainmm-docs
description: 项目文档库 docs/ 结构设计方法论——按项目产物形态提供 docs 结构候选（需求驱动 requirements/spec/architecture/backlog + .claude/rules/docs-convention.md 落点薄索引 · 应用/服务 architecture/design/data-model/ops · 库/组件 guide/api/examples/changelog · CLI/工具 guide/troubleshooting · 纯文档 topics · 最小兜底），不自动判定、给候选让用户确认后落地，AGENTS.md「目录结构」段与 docs/README 索引同步。当用户要「建 docs 结构/项目文档怎么组织/docs 目录怎么设计/文档库怎么分层/设计文档放哪/需求驱动项目装文档骨架」时使用。不要用于：具体文档内容撰写、docs 页面排版、memory 存放与其他非 docs 结构的设计。
user-invocable: false
disable-model-invocation: true
---

# ainmm-docs —— 项目文档库结构设计方法论

跨项目通用，正交能力（**非全员模块，禁自动加载**——不占项目上下文/不因提到 docs 相关词被 Claude 自动加载）。由 `/ainmm:init` 2.6 / `/ainmm:reorg` 在**用户确认需要 docs 结构**后按需调用本 skill 落地；独立场景——用户直接问"这个项目 docs 该怎么组织"——也可按本 skill 出方案。细节在 `references/`。

## 核心原则：不自动判定，候选 + 用户确认

- docs 结构按**项目产物形态**给候选，**AskUserQuestion 让用户确认后才落地**。
- **需求管理目录（requirements/spec/backlog）只在用户确认「需求驱动型」时才建**，不因扫描到 DDD/需求信号自动建。
- 每个候选给结构名 + 一句定位 + 目录树预览，用户看得懂才选得出。

## 候选结构速查

| 结构 | 目录（固定文件夹） | 适用信号 |
| --- | --- | --- |
| A · 应用/服务 | `README` + `architecture/` `design/` `data-model/` `ops/` | 后端应用/独立服务/`deploy/` 脚本 |
| B · 库/组件 | `README` + `guide/` `api/` `examples/` `changelog/` | `package.json` exports / 产物被消费 |
| C · CLI/工具 | `README` + `guide/` `troubleshooting/` | `bin/` 入口 / `scripts/` 集合 |
| D · 纯文档 | `README` + `topics/` | 纯 `*.md` 知识库 |
| 需求驱动 | `README` + `requirements/` `spec/` `architecture/` `backlog/` + `.claude/rules/docs-convention.md` | 跑需求流（`/agile-dev`） |
| 最小兜底 | 仅 `README` | 形态不明，后续演进再装 |

每套的完整目录树 + AGENTS.md 目录段写法 + 定位详见 [references/general-docs-layout.md](references/general-docs-layout.md)；需求驱动型细节（文档库分层 + 落点约定 + docs-convention.md 模板 + AGENTS.md 目录段补丁）见 [references/agile-docs-layout.md](references/agile-docs-layout.md)。

## 选型：扫描证据 → 组装候选 → 用户确认

1. **扫信号**：`package.json` 有无 `exports`/`files`、`pom.xml`/`build.gradle` 是应用还是库模块、有无 `bin/` CLI 入口、`scripts/` 集合、`deploy/` 脚本、纯 `*.md` 仓库；已有 `docs/` 的现状子目录；需求流信号（已存在 `docs/requirements/` 等目录 / 用户明说要跑 `/agile-dev` / DDD 分层业务系统）。
2. **组装候选**：命中信号的结构置首标推荐；凑不足 4 项补通用结构兜底；已有 `docs/` 且结构可辨 → 当前结构也作为一选项（不强制改）。上限 4 项（AskUserQuestion 容量）。
3. **AskUserQuestion 让用户选**：每项给结构名 + 一句定位 + 目录树预览；用户的选择即最终装配方案。

## 落地动作（用户确认后）

- 按所选结构目录树建目录，每空目录 `.gitkeep`——已有目录**跳过不覆盖**。
- `docs/README.md` 索引按所选结构列目录（骨架格式：文档库索引 + 目录索引段 + 约定段，AGENTS.md 做地图本目录做手册）。
- AGENTS.md「目录结构」段用所选结构的 AGENTS.md 目录段写法（见 references 对应该结构）。
- **仅需求驱动型**产 `.claude/rules/docs-convention.md` 落点薄索引（模板见 agile-docs-layout「docs-convention.md」段）；其余结构不产。
- 选最小兜底 → 不建任何子目录，AGENTS.md 目录段写"子目录按主题出现时再建"。

> 命令执行编排（扫描/询问交互/落盘时机）由 `/ainmm:init`、`/ainmm:reorg` 命令正文负责，本 skill 只给 docs 结构方法论与结构全集，不依赖命令侧文件。