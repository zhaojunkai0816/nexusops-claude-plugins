---
name: component-cli-method
description: 组件库知识 CLI 构建方法论：把自研组件库封装成 agent 可查询的离线 CLI（知识面决策 → 数据契约 → 抽取管线 → 运行时数据层 → 查询/诊断命令 → skill/MCP/setup 接入 → 校验与发布），覆盖多版本快照、props/示例/token/语义槽/变更日志抽取、JSON 输出契约、错误码与退出码、抽取校验门、同步 fail-closed、测试无副作用。当用户要「给组件库做个 CLI、把自定义组件封装成命令行工具、让 agent 查自己组件库的 API、组件库知识库/MCP、组件 props 查询、组件库文档自动化、组件库 lint/usage/迁移工具、component library CLI」，或提到 component CLI、组件知识 CLI、component knowledge、组件库 MCP 时使用。不要用于：antd 等第三方库的现成查询（装 antd:antd 直接用）、普通应用代码生成、组件视觉设计（查前端设计类 skill）。
user-invocable: false
---

# component-cli-method —— 组件库知识 CLI 构建方法论

本 skill 给「把自研组件库封装成 agent 可查询的离线 CLI」的完整方法。产出不是脚手架生成器，而是一条**知识管线**：

```
组件库源码/文档 → 抽取器 → 校验门 → 版本化 JSON 快照 → CLI 查询/诊断 → skill / MCP 接入
```

目标：agent 写组件代码前，能毫秒级查到**准确的 props、可运行示例、token、语义槽、版本差异**，不再凭记忆猜 API。

## 〇、先校准四个判断

1. **知识 CLI 优先于脚手架 CLI**。让 agent「查得准」比「生成得快」收益高一个量级；脚手架生成器会过时、会覆盖用户意图，而知识查询是只读、可组合、可审计的。先做查询，生成类命令后置。
2. **数据必须派生，不能手写**。CLI 只负责读打包好的 JSON；JSON 必须由源码/文档抽取器生成。手写数据 = 双份真相源，下一次组件变更就漂移。数据源里没有的东西，停下来讨论，不要内联硬编码。
3. **JSON 是 agent 契约，text/markdown 是人的视图**。所有命令都要有 `--format json`，结构稳定、可解析、stdout 不被通知/日志污染；错误走 stderr。
4. **版本是一等公民**。组件库会升级，API 会废弃。查询必须能定位到「用户项目实际用的版本」，而不是永远返回 latest。多版本快照是默认设计，不是后期补丁。

## 一、五个决策点（动手前定死）

| 决策 | 默认答案 | 判据 |
| --- | --- | --- |
| 知识面优先级 | 先 `list/info/doc/demo`，再 `token/semantic/changelog`，最后 `usage/lint/doctor/migrate` | 前四个直接提升写码准确率；后几个依赖前四个的数据质量 |
| 数据源 | **props 用 TS 类型（权威）+ 文档用 Markdown（可读）+ 示例用 Storybook/示例目录**；只有文档没有类型时退化为 Markdown 表 | 类型不会和实现漂移；文档表好读但易过期。二者能合并就合并 |
| 版本策略 | 每个 minor/发布标签存一份快照 + `versions.json` 索引；只维护 latest major 时也要保留版本字段 | 组件库有多 major 或频繁 breaking 时快照；单版本库至少按 release 存，支持「两个月前那版」 |
| 交付形态 | CLI + skill 是底线；IDE 原生体验加 MCP；新手引导加 `setup` 命令 | agent 通过 shell 就能用 CLI；MCP 消除 shell 解析成本；setup 降低接入摩擦 |
| 命令命名 | 包名 `@scope/<lib>-cli`，命令 `lib`；CLI 自身版本用 `-V/--cli-version`，库版本用 `--version` | 两个 version 语义必须分开，否则用户和 agent 都会误用 |

**不要做的事**：不要先写 18 个命令再补数据；不要为「看起来完整」硬造 token/semantic；不要把组件库的业务组件名写进通用工具逻辑。

## 二、六阶段路线（每阶段有验收门）

### Phase 0：数据契约

先定 `types.ts`，它是抽取器和 CLI 之间唯一的契约。最小契约：

- `MetadataStore { version, majorVersion, components[], globalTokens?, changelog? }`
- `ComponentData { name, nameZh?, category, description, descriptionZh?, whenToUse?, props[], demos?, tokens?, semanticStructure?, faq?, subComponents?, subComponentProps?, doc?, docZh? }`
- `PropData { name, type, default, description?, descriptionZh?, since?, deprecated?, required? }`
- `DemoData { name, title, titleZh?, description, descriptionZh?, code }`
- `TokenData { name, type, default?, description?, descriptionZh? }`

硬规则：双语用**成对字段**（`description` / `descriptionZh`），只写一个 `localize(en, zh, lang)` helper；schema 跨版本保持稳定，才能做跨版本 diff；props 按 name 去重（首条优先）。完整字段语义与快照模型见 [data-contract.md](references/data-contract.md)。

**验收门**：契约能表达你计划提供的每个知识面；抽出 3 个真实组件的手工样本，字段填满、双语不缺、子组件能区分。

### Phase 1：抽取管线

一个数据类型一个抽取器，纯函数式：`extractXxx(sourceDir, component) => data`。主流程只做编排、校验、写文件。

抽取顺序：发现组件 → props → demos → tokens → semantic → FAQ → changelog → 全局校验。关键点：

- **组件发现**用目录 + 文档 frontmatter，跳过 `_` 开头、非组件目录、overview 页。
- **props** 从 API 表或 TS 类型抽取；必须处理转义竖线、HTML 实体、markdown 转义残留、`<Badge>` 版本标记、`{#anchor}`、`~~deprecated~~`、`Component.Sub` 子组件分节。主组件 section 的识别要有明确的命名启发式（精确/后缀/斜杠/单复数），识别不了时回退首列并打警告。
- **示例**从示例目录/Storybook 抽取，只收被文档引用的、非 debug 的；代码原样保存，不要格式化改写。
- **token** 从 token 元数据/主题文件抽；构建产物缺失时从已发布包获取，目标版本明确要求 token 时缺失必须**报错退出**，不能静默产出空 token。
- **semantic** 从语义槽定义/类型抽；抽不到就不产出，不要猜。
- **changelog** 按版本标题、日期、组件分组、变更类型解析；缩进决定归属，顶层条目才重新判定组件。
- **校验门**：有 API 文档但 props 为空 → 抽取失败退出；props 尾部反斜杠、HTML 实体、转义残留 → 数据校验失败；`versions.json` 指向不存在的快照 → 失败。

抽取细节、每类边界与同步自动化见 [extraction-pipeline.md](references/extraction-pipeline.md)；不同数据源（Markdown/TS/Storybook/token/changeset）的适配见 [source-adapters.md](references/source-adapters.md)。

**验收门**：全量抽取零校验错误；抽 5 个组件与源码/文档人工比对一致；数据文件能通过 `validate-data` 类脚本。

### Phase 2：运行时数据层

三个模块，职责分明：

1. **版本解析**：`detectVersion(flag?)` 返回 `{ version, majorVersion, source }`。顺序：`--version` > `node_modules/<lib>/package.json` > 项目 `package.json` 依赖 > 打包的最新快照。semver 先 `parse` 再 `coerce`（保留 prerelease），非法值告警后继续自动探测。
2. **快照加载**：`loadMetadata(major)` 加载主快照；`loadMetadataForVersion(semver)` 按 `versions.json` 解析：精确 minor → 最近的更早 minor → 该 major 最新。加载即去重 props；缓存要有上限（如 32 条），防止 agent 长会话爆内存。
3. **组件解析**：`findComponent` 大小写不敏感；找不到时用 Levenshtein 给建议（距离 ≤3，首字母相同优先打破平局）。

运行时回填只允许**描述**从主快照回落；**props 和子组件 props 绝不跨版本回填**——历史快照的 API 只能来自它自己的文档/类型。数据文件损坏时告警并返回空 store，不要让 CLI 崩溃。

**验收门**：给定项目依赖版本能命中正确快照；拼错组件名有建议；损坏 JSON 不崩溃；缓存不会无限增长。

### Phase 3：命令面

按四族组织，不要平铺：

| 族 | 命令 | 作用 |
| --- | --- | --- |
| 知识查询 | `list` / `info` / `doc` / `demo` / `token` / `semantic` / `changelog` | 回答「这个组件有什么 API、怎么写、怎么定制」 |
| 项目分析 | `usage` / `lint` / `doctor` / `env` | 回答「项目里用得对不对、环境有没有坑」 |
| agent 接入 | `mcp` / `setup` | 把知识面暴露给 IDE/agent |
| 生命周期 | `migrate` / `upgrade` / `bug` | 跨版本迁移、CLI 自升级、问题反馈 |

全局约定（所有命令一致）：

- `--format json|text|markdown`（默认 text，agent 一律用 json）
- `--version <v>` 目标组件库版本；`-V/--cli-version` 打印 CLI 自身版本
- `--lang en|zh`；`--detail` 展开额外字段（description/since/deprecated/faq）
- 退出码 `0` 成功 / `1` 用户错误 / `2` 系统错误
- 错误形状 `{ error: true, code, message, suggestion? }`，走 stderr；正常数据只走 stdout
- 错误码常量集中管理；错误信息必须可行动（给出建议，不给堆栈）

命令实现模式：读全局 opts → `detectVersion()` → 加载元数据 → 查数据 → `output()` 或 `printError()`。分析类命令用 AST（不要用正则解析 JSX/TSX），解析失败的文件进 `skippedFiles` 并标记 `partial: true`，不能静默丢弃。

完整命令语义、lint 规则分类、doctor 检查项、migrate 安全边界见 [command-surface.md](references/command-surface.md)。

**验收门**：每个知识命令有 JSON/ text 两种输出且 JSON 可 `jq` 解析；错误路径有 code+suggestion；分析命令能报告跳过文件；`--diff`/`--staged` 只查改动范围。

### Phase 4：Agent 接入

三层接入，逐层加值：

1. **Skill 文件**：教 agent *何时*用哪条命令、*不要*凭记忆写 API。只写触发条件与工作流，不复制 CLI 的完整文档；建议 `allowed-tools` 只放本 CLI 命令。首次使用检查安装，缺失则引导安装。
2. **MCP server**：`<cli> mcp` 启动 stdio server，工具与知识命令 1:1 映射（list/info/doc/demo/token/semantic/changelog），每个工具给 `readOnlyHint: true`、`destructiveHint: false`、`idempotentHint: true`、`openWorldHint: false`；`--version`/`--lang` 在启动时解析一次；错误结果标 `isError`。可加 1–2 个 prompt（专家工作流 / 页面生成器）。
3. **`setup` 命令**：幂等写入各客户端配置：Claude（`.mcp.json` + `.claude/skills/` + `CLAUDE.md` 托管块）、Cursor（`.cursor/mcp.json` + `.agents/skills/` + `AGENTS.md`）、VS Code（`.vscode/mcp.json`，server key 是 `servers`）、Codex（skill + `AGENTS.md`）、GitHub Actions（工作流）。合并时保留已有 server；支持 `--dry-run`、`--check`、`--mode mcp|skill|both|ci`；托管块用起止标记，重复执行不重复追加。

skill 写法、MCP 工具定义、setup 客户端矩阵与幂等细节见 [agent-integration.md](references/agent-integration.md)。

**验收门**：新项目 `setup --dry-run` 输出可读、实际写入幂等、`--check` 能指出漂移；MCP 启动后工具可列出且返回 JSON；skill 能在「写组件前」被触发。

### Phase 5：质量门与发布

- **抽取校验**在 CI 每次同步时跑；有 API 无 props、格式污染、索引悬空 → 失败退出。
- **同步自动化**：按发布标签 checkout → 抽取 → 校验 → 更新 `versions.json` → 提交；任何一步失败都 fail-closed，不允许半套数据发布。
- **测试分层**：抽取器单测、命令单测、e2e 跑构建后的 dist、快照测试。e2e 前必须 build。
- **测试无副作用**：网络、GitHub API、`gh` CLI、临时目录外文件系统全部 mock；mock 默认实现必须安全（`vi.fn(() => false)`，不能 `vi.fn(真实函数)`）；注意 `restoreAllMocks()` 会回落到默认实现。
- **发布纪律**：CHANGELOG + 测试 + 发布 + tag + release；release notes 与 CHANGELOG 逐字一致，禁用自动生成。
- **版本对齐**：决定 CLI 版本跟组件库版本走，还是独立版本；跟走时每次同步 bump，不跟走时在 README 写清兼容矩阵。
- **spec 纪律**：任何命令/flag/输出格式变更后同步更新 spec，spec 是合规对照基准。

详细门禁、测试矩阵、发布清单见 [quality-and-release.md](references/quality-and-release.md)。

**验收门**：CI 能从零跑通抽取→校验→测试；发布产物不含明文凭据；坏数据能让流水线红，而不是带病发布。

## 三、数据契约速览

| 字段 | 必备 | 说明 |
| --- | --- | --- |
| `version` / `majorVersion` | ✅ | 快照对应的完整版本与 major 键 |
| `components[].name` | ✅ | 对外组件名，大小写不敏感查找 |
| `components[].category` | ✅ | 分组，用于 `list` 与导航 |
| `components[].description` | ✅ | 一句话用途；双语成对 |
| `components[].props[]` | ✅（有 API 的组件） | name/type/default 必填；description/since/deprecated 按需 |
| `components[].subComponentProps` | 有子组件时 | 键为 `Parent.Child`，不能混进主 props |
| `components[].demos[]` | 建议 | 可运行代码 + 标题/说明；代码原样 |
| `components[].tokens[]` | 有主题系统时 | 组件级 token；全局 token 放 `globalTokens` |
| `components[].semanticStructure[]` | 有语义槽时 | key + 描述；抽不到就省略 |
| `components[].doc/docZh` | 建议 | 完整 markdown 文档，供 `doc` 命令 |
| `changelog[]` | 建议 | version/date/changes[{component,type,description}] |

**JSON 输出原则**：默认精简（name/type/default），`--detail` 才展开 description/since/deprecated/faq；不要让 agent 为一次查询吞下整篇文档。

## 四、抽取管线速览

| 数据 | 常见来源 | 方法 | 失败处理 |
| --- | --- | --- | --- |
| 组件目录/分组/描述 | 目录 + 文档 frontmatter / 包导出 | 目录扫描 + frontmatter 解析 | 跳过 `_`、overview、非组件目录 |
| props | 文档 `## API` 表 / TS 类型 | Markdown 表解析或 TypeScript Compiler API | 有 API 无 props → 抽取失败 |
| 示例 | 示例目录 / Storybook stories | 读源码 + 文档引用过滤 | 未引用/debug 示例跳过 |
| token | token-meta / 主题文件 / Style Dictionary | JSON/TS 读取 | 目标版本要求 token 时缺失 → 失败，不产空数据 |
| semantic | 语义槽定义 / 组件类型 | 解析 key + 描述 | 抽不到就省略，不猜 |
| changelog | CHANGELOG / Changesets / Conventional Commits | 标题+分组+类型映射 | 无法归类进 `other`/`General` |
| FAQ / When To Use | 文档章节 | Markdown section 抽取 | 缺失省略 |

**五条硬规则**：

1. 数据只从源派生，CLI 内不硬编码。
2. 一个抽取器只管一类数据，边界清晰、可单测。
3. 抽取失败要显式失败，不静默产出空字段。
4. 历史快照的 props 只来自该快照，不跨版本回填。
5. `versions.json` 是快照索引的唯一真相源；索引指向的文件必须存在。

## 五、命令面与输出契约

**知识查询**：`list`（清单+分组）、`info`（props，支持 `--detail`）、`doc`（完整文档）、`demo`（示例列表/单例代码）、`token`（全局/组件级）、`semantic`（语义槽）、`changelog`（单版本/区间/组件过滤/跨版本 diff）。

**项目分析**：

- `usage [dir]`：AST 扫描 import 与 JSX 子组件，输出组件/非组件导出、导入次数、文件数；支持 `--filter`。
- `lint [file/dir]`：按 `deprecated/a11y/usage/performance` 分类；支持 `--only`、`--alias`（包装包）、`--diff [base]`、`--staged`；输出 `issues` + `skippedFiles` + `partial` + `summary`。
- `doctor`：按顺序跑项目级检查（安装/版本兼容/重复安装/peer 依赖/主题配置/构建插件等），每项 `pass|warn|fail`，汇总计数。
- `env`：采集 OS/Node/包管理器/依赖/构建工具快照，供排障与 issue。
- `migrate <from> <to>`：从 changelog/diff 生成迁移清单；`--component` 过滤；`--apply` 只产出 agent 迁移提示，**不改文件**。

**生命周期**：`upgrade`（检测包管理器自升级，失败给手动命令）、`bug`/`bug-cli`（先预览、用户确认后再 `--submit`，支持 opt-out 环境变量）。

输出格式：text 表格要 CJK 宽度对齐；markdown 表格要转义竖线；JSON 不装饰、不混入提示。所有命令遵守同一套错误码/退出码。详见 [command-surface.md](references/command-surface.md)。

## 六、Agent 接入要点

- **Skill 只教「何时用、用哪条、别猜」**，不要把 CLI 全量文档抄进 SKILL.md；用户会用自然语言问「这个组件有哪些 props」，skill 要能把它映射到 `info <Component> --format json`。
- **MCP 工具与命令 1:1**，不要另造一套语义；工具描述写清「什么时候用」，参数保持最小。
- **setup 必须幂等**：合并已有配置、托管块可重复写、`--check` 能检测漂移、`--dry-run` 先看后写。
- **通知不污染 stdout**：更新提示、警告一律 stderr；CI 环境跳过网络检查。
- **安装路径要可移植**：skill 里不要写死本机绝对路径；用包管理器/`npx`。

## 七、质量门

| 门 | 检查 | 失败动作 |
| --- | --- | --- |
| 抽取门 | 有 API 文档但 props 为空；转义/HTML 实体残留；索引悬空 | 退出 1，修抽取器 |
| 数据门 | `versions.json` 每条指向存在的快照；JSON 可解析 | 退出 1，不许发布 |
| 命令门 | 每个命令 JSON 可解析；错误有 code/suggestion；退出码正确 | 补测试 |
| 接入门 | setup 幂等；`--check` 能报漂移；MCP 工具可列出 | 修接入 |
| 发布门 | CHANGELOG/测试/发布/tag/release 齐全；无明文凭据 | 阻断发布 |

## 八、陷阱分级

| 级别 | 陷阱 | 正确做法 |
| --- | --- | --- |
| **P0** | 手写/硬编码知识数据 | 只从源抽取；源里没有就停下来讨论 |
| **P0** | 假设只有一个版本 | 所有查询先 `detectVersion()`，尊重 `--version` |
| **P0** | props 跨版本回填 | 历史 props 只来自该快照；只有描述可回落 |
| **P0** | 更新提示/调试输出混进 stdout | 通知走 stderr；JSON 输出零装饰 |
| **P0** | 失败仍 exit 0 / 把堆栈抛给用户 | 0/1/2 退出码 + 错误码 + 可行动建议 |
| **P0** | 用正则解析 JSX/TSX | AST（oxc-parser/TypeScript API） |
| **P0** | 抽取失败静默产空 props | 抽取门显式失败 |
| **P1** | `--version` 同时表示 CLI 和库版本 | `-V/--cli-version` 分离 |
| **P1** | 缓存无上限 | LRU/上限（如 32 条） |
| **P1** | 拼错组件名无建议 | Levenshtein 建议 |
| **P1** | 只给 text 输出 | 所有命令 `--format json` |
| **P1** | 解析失败文件静默丢弃 | `skippedFiles` + `partial: true` |
| **P1** | setup 覆盖已有配置/重复追加 | 合并 + 托管块 + 幂等 |
| **P1** | 手改已生成的数据文件 | 改抽取器后重跑，数据文件只读 |
| **P2** | 过度装饰终端 banner/logo | 先保证数据与契约；装饰后置 |
| **P2** | 双语只覆盖一半 | 先保证英文完整，中文按需补齐 |
| **P2** | 默认输出全量详情 | 精简默认 + `--detail` |

## 九、验收清单

- [ ] 数据契约已定，双语成对字段 + `localize` helper；跨版本 schema 稳定。
- [ ] 抽取器按数据类型拆分，纯函数、可单测；数据全部从源派生。
- [ ] 抽取门：空 props、格式污染、索引悬空都会让流水线失败。
- [ ] 版本解析覆盖 flag/node_modules/package.json/fallback；快照解析有精确→更早→latest 三级。
- [ ] 知识命令至少 `list/info/doc/demo` 可用，JSON 可 `jq` 解析。
- [ ] 错误形状、错误码、退出码统一；错误有 suggestion。
- [ ] 分析命令用 AST；跳过文件进 `skippedFiles` 并标记 `partial`。
- [ ] skill 教「何时用、别猜 API」；MCP 工具与命令 1:1；setup 幂等且有 `--check`。
- [ ] 测试分层齐全；e2e 跑构建后 dist；测试无真实副作用。
- [ ] CI 能跑通抽取→校验→测试；发布清单齐全；spec 与实现同步。

## 十、Reference 索引（按需读）

| 文件 | 何时读 |
| --- | --- |
| [data-contract.md](references/data-contract.md) | 定 schema、版本快照、运行时加载/回填/缓存时 |
| [extraction-pipeline.md](references/extraction-pipeline.md) | 写抽取器、校验门、同步自动化、打包压缩时 |
| [command-surface.md](references/command-surface.md) | 设计命令、输出格式、错误码、分析类命令时 |
| [agent-integration.md](references/agent-integration.md) | 写 skill 文件、MCP server、setup 命令时 |
| [source-adapters.md](references/source-adapters.md) | 决定从 Markdown/TS/Storybook/token/changeset 哪取数据时 |
| [quality-and-release.md](references/quality-and-release.md) | 测试、CI 同步、发布、版本对齐时 |
| [scaffold-templates.md](references/scaffold-templates.md) | 需要最小骨架（types/loader/command/extractor/MCP/setup）时 |

成熟输出契约可直接参照仓库内已收录的 `antd:antd`（`antd info Button --format json` 的形态、`antd lint` 的 issues/skippedFiles 结构），但**方法论与数据契约以本 skill 为准**，不要照抄它的多版本复杂度——按你的组件库实际版本策略裁剪。
