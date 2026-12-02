---
name: component-cli-method
description: "组件库知识 CLI 构建方法论：把自研组件库封装成 agent 可查询的离线 CLI。当用户要「给组件库做个 CLI、把自定义组件封装成命令行工具、让 agent 查自己组件库的 API、组件库知识库/MCP、组件 props 查询、组件库 lint/usage/迁移工具」，或提到 component CLI、组件知识 CLI、component knowledge、组件库 MCP 时使用。"
user-invocable: false
---

# component-cli-method：组件库知识 CLI 构建方法论

## 一、五个决策点

| 决策 | 默认答案 | 判据 |
| --- | --- | --- |
| 知识面优先级 | 先 `list/info/doc/demo`，再 `token/semantic/changelog`，最后 `usage/lint/doctor/migrate` | 前四个直接提升写码准确率，后几个依赖前四个的数据质量 |
| 数据源 | props 用 TS 类型（权威），文档用 Markdown（可读），示例用 Storybook/示例目录；只有文档没有类型时退化为 Markdown 表 | 类型不会和实现漂移；文档表好读但易过期。能合并就合并 |
| 版本策略 | 每个 minor/发布标签存一份快照 + `versions.json` 索引；单版本库也保留版本字段 | 组件库有多 major 或频繁 breaking 时快照；单版本库至少按 release 存，支持「两个月前那版」 |
| 交付形态 | CLI + skill 是底线；IDE 原生体验加 MCP；新手引导加 `setup` 命令 | agent 通过 shell 就能用 CLI；MCP 消除 shell 解析成本；setup 降低接入摩擦 |
| 命令命名 | 包名 `@scope/<lib>-cli`，命令 `lib`；CLI 自身版本用 `-V/--cli-version`，库版本用 `--version` | 两个 version 语义必须分开，否则用户和 agent 都会误用 |

禁：

- 先写一批命令再补数据。
- 为看起来完整硬造 token/semantic。
- 把业务组件名写进通用工具逻辑。

## 二、六阶段路线

### Phase 0：数据契约

先定 `types.ts`，它是抽取器与 CLI 之间唯一契约。完整字段见 [data-contract.md](references/data-contract.md)。

- 双语用成对字段（`description` / `descriptionZh`），只写一个 `localize(en, zh, lang)` helper。
- schema 跨版本稳定，才能做跨版本 diff。
- props 按 name 去重，首条优先。

从零搭骨架时读 [scaffold-templates.md](references/scaffold-templates.md)（types/loader/command/extractor/MCP/setup 最小骨架）。只补某一环细节时不读。

验收门：契约能表达计划提供的每个知识面。抽 3 个真实组件手工样本，字段填满、双语齐全、子组件可区分。

### Phase 1：抽取管线

一个数据类型一个抽取器，纯函数：`extractXxx(sourceDir, component) => data`。主流程只做编排、校验、写文件。

抽取顺序：发现组件 → props → demos → tokens → semantic → FAQ → changelog → 全局校验。

#### 抽取顺序

- 组件发现：目录 + 文档 frontmatter，跳过 `_` 开头、非组件目录、overview 页。
- props：从 API 表或 TS 类型抽取。
  - 处理转义竖线、HTML 实体、markdown 转义残留。
  - 剥离 `<Badge>` 版本标记与 `{#anchor}`。
  - `~~deprecated~~` 记为 deprecated，`Component.Sub` 归子组件。
  - 主组件 section 识别用命名启发式（精确/后缀/斜杠/单复数），识别不了回退首列并警告。
- 示例：从示例目录/Storybook 抽取，只收被文档引用、非 debug 的。
  - 代码原样保存，不格式化改写。
- token：从 token 元数据/主题文件抽。
  - 构建产物缺失时从已发布包获取。
  - 目标版本明确要求 token 时，缺失必须报错退出，不静默产空。
- semantic：从语义槽定义/类型抽。抽不到就不产出，不猜。
- changelog：按版本标题、日期、组件分组、变更类型解析。
  - 缩进决定归属，顶层条目才重新判定组件。
- 校验门：
  - 有 API 文档但 props 为空，抽取失败退出。
  - props 尾部反斜杠、HTML 实体、转义残留，数据校验失败。
  - `versions.json` 指向不存在的快照，失败。

#### 抽取边界

抽取边界见 [extraction-pipeline.md](references/extraction-pipeline.md)。不同数据源适配见 [source-adapters.md](references/source-adapters.md)。同步自动化流水线见 [quality-and-release.md](references/quality-and-release.md) 的 CI 同步流水线。

#### 验收门

验收门：全量抽取零校验错误。抽 5 个组件与源码/文档人工比对一致。数据文件通过 `validate-data` 类脚本。

### Phase 2：运行时数据层

三个模块：

1. 版本解析：`detectVersion(flag?)` 返回 `{ version, majorVersion, source }`。
   - 顺序：`--version` > `node_modules/<lib>/package.json` > 项目 `package.json` 依赖 > 打包的最新快照。
   - semver 先 `parse` 再 `coerce`（保留 prerelease），非法值告警后继续探测。
2. 快照加载：`loadMetadata(major)` 加载主快照。`loadMetadataForVersion(semver)` 按 `versions.json` 解析：精确 minor → 最近的更早 minor → 该 major 最新。
   - 加载即去重 props。
   - 缓存设上限（如 32 条），防长会话爆内存。
3. 组件解析：`findComponent` 大小写不敏感。找不到用 Levenshtein 给建议（距离 ≤3，首字母相同优先）。

回填只允许描述从主快照回落。props 和子组件 props 绝不跨版本回填，历史快照 API 只来自它自己的文档/类型。

数据文件损坏时告警并返回空 store，不让 CLI 崩溃。

验收门：给定依赖版本命中正确快照。拼错组件名有建议。损坏 JSON 不崩溃。缓存不无限增长。

### Phase 3：命令面

按四族组织，不平铺：

| 族 | 命令 | 作用 |
| --- | --- | --- |
| 知识查询 | `list` / `info` / `doc` / `demo` / `token` / `semantic` / `changelog` | 回答「这个组件有什么 API、怎么写、怎么定制」 |
| 项目分析 | `usage` / `lint` / `doctor` / `env` | 回答「项目里用得对不对、环境有没有坑」 |
| agent 接入 | `mcp` / `setup` | 把知识面暴露给 IDE/agent |
| 生命周期 | `migrate` / `upgrade` / `bug` | 跨版本迁移、CLI 自升级、问题反馈 |

全局约定（所有命令一致）：

- `--format json|text|markdown`（默认 text，agent 一律用 json）。
- `--version <v>` 指目标组件库版本。
- `-V/--cli-version` 打印 CLI 自身版本。
- `--lang en|zh`。
- `--detail` 展开额外字段（description/since/deprecated/faq）。
- 退出码 `0` 成功 / `1` 用户错误 / `2` 系统错误。
- 错误形状 `{ error: true, code, message, suggestion? }`，走 stderr。
- 正常数据只走 stdout。
- 错误码集中管理，错误信息给可行动建议，不给堆栈。

命令实现：读全局 opts → `detectVersion()` → 加载元数据 → 查数据 → `output()` 或 `printError()`。分析类命令用 AST，不用正则解析 JSX/TSX。解析失败的文件进 `skippedFiles` 并标 `partial: true`，不静默丢弃。

完整命令语义、lint 规则分类、doctor 检查项、migrate 安全边界见 [command-surface.md](references/command-surface.md)。

验收门：每个知识命令有 json/text 两种输出，JSON 可 `jq` 解析。错误路径有 code+suggestion。分析命令报告跳过文件。`--diff`/`--staged` 只查改动范围。

### Phase 4：Agent 接入

三层接入：

1. Skill 文件：教 agent 何时用哪条命令、不要凭记忆写 API。只写触发条件与工作流，不复制 CLI 文档。`allowed-tools` 只放本 CLI 命令。首次使用检查安装。
2. MCP server：`<cli> mcp` 启动 stdio server，工具与知识命令 1:1 映射。
   - 每个工具标 `readOnlyHint: true`、`destructiveHint: false`。
   - 同时标 `idempotentHint: true`、`openWorldHint: false`。
   - `--version`/`--lang` 启动时解析一次。
   - 错误结果标 `isError`。
3. setup 命令：幂等写入各客户端配置。
   - Claude：`.mcp.json` + `.claude/skills/` + `CLAUDE.md` 托管块。
   - Cursor：`.cursor/mcp.json` + `.agents/skills/` + `AGENTS.md`。
   - VS Code：`.vscode/mcp.json`，server key 是 `servers`。
   - Codex：skill + `AGENTS.md`。
   - GitHub Actions：工作流。
   - 合并时保留已有 server，支持 `--dry-run`、`--check`、`--mode mcp|skill|both|ci`。
   - 托管块用起止标记，重复执行不重复追加。

skill 写法、MCP 工具定义、setup 客户端矩阵见 [agent-integration.md](references/agent-integration.md)。

验收门：`setup --dry-run` 输出可读，实际写入幂等，`--check` 指出漂移。MCP 工具可列出且返回 JSON。skill 在写组件前触发。

### Phase 5：质量门与发布

- 抽取校验：CI 每次同步时跑。有 API 无 props、格式污染、索引悬空都失败退出。
- 同步自动化：按发布标签 checkout → 抽取 → 校验 → 更新 `versions.json` → 提交。任一步失败 fail-closed，不发布半套数据。
- 测试分层：抽取器单测、命令单测、e2e 跑构建后 dist、快照测试。e2e 前必须 build。
- 测试无副作用：网络、GitHub API、`gh` CLI、临时目录外文件系统全部 mock。
- mock 默认实现必须安全（`vi.fn(() => false)`，不能 `vi.fn(真实函数)`）。`restoreAllMocks()` 会回落到默认实现。
- 发布纪律：CHANGELOG + 测试 + 发布 + tag + release。release notes 与 CHANGELOG 逐字一致，禁自动生成。
- 版本对齐：决定 CLI 版本跟组件库版本走还是独立版本。跟走时每次同步 bump，不跟走时 README 写兼容矩阵。
- spec 纪律：命令/flag/输出格式变更后同步更新 spec，spec 是合规对照基准。

详细门禁、测试矩阵、发布清单见 [quality-and-release.md](references/quality-and-release.md)。

验收门：CI 从零跑通抽取→校验→测试。发布产物不含明文凭据。坏数据让流水线红。

## 三、陷阱分级

| 级别 | 陷阱 | 正确做法 |
| --- | --- | --- |
| P0 | 手写/硬编码知识数据 | 只从源抽取，源里没有就停下来讨论 |
| P0 | 假设只有一个版本 | 所有查询先 `detectVersion()`，尊重 `--version` |
| P0 | props 跨版本回填 | 历史 props 只来自该快照，只有描述可回落 |
| P0 | 更新提示/调试输出混进 stdout | 通知走 stderr，JSON 输出零装饰 |
| P0 | 失败仍 exit 0 / 把堆栈抛给用户 | 0/1/2 退出码 + 错误码 + 可行动建议 |
| P0 | 用正则解析 JSX/TSX | AST（oxc-parser/TypeScript API） |
| P0 | 抽取失败静默产空 props | 抽取门显式失败 |
| P1 | `--version` 同时表示 CLI 和库版本 | `-V/--cli-version` 分离 |
| P1 | 缓存无上限 | LRU/上限（如 32 条） |
| P1 | 拼错组件名无建议 | Levenshtein 建议 |
| P1 | 只给 text 输出 | 所有命令 `--format json` |
| P1 | 解析失败文件静默丢弃 | `skippedFiles` + `partial: true` |
| P1 | setup 覆盖已有配置/重复追加 | 合并 + 托管块 + 幂等 |
| P1 | 手改已生成的数据文件 | 改抽取器后重跑，数据文件只读 |
| P2 | 过度装饰终端 banner/logo | 先保证数据与契约，装饰后置 |
| P2 | 双语只覆盖一半 | 先保证英文完整，中文按需补齐 |
| P2 | 默认输出全量详情 | 精简默认 + `--detail` |
