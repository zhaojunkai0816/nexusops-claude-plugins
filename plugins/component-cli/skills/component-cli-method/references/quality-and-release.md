# 质量门与发布

本文件是 Phase 5 的实现细节：让坏数据在流水线里变红，而不是带病发布；让测试不产生真实副作用；让版本与数据同步可追溯。

## 一、三道门

```
抽取门（extract 后） → 数据门（同步后/发布前） → 命令门（测试） → 发布门（发布前）
```

任何一道失败都阻断后续步骤；不允许「先发布，后修数据」。

### 抽取门

- 有 API 文档但 props 为空（且没有子组件 props）→ 失败。
- `type`/`default` 尾部反斜杠、HTML 实体、markdown 转义残留 → 失败。
- token 必需但缺失 → 失败。
- 组件发现数量为 0 → 失败。

### 数据门

- `versions.json` 可解析；每条索引指向存在的快照。
- 每个快照 `version`/`majorVersion`/`components` 齐全。
- 主快照与索引中的 latest 一致。
- 快照 JSON 可解析，无重复组件名。

### 命令门

- 每个知识命令的 JSON 输出能被解析。
- 错误路径有 code + suggestion，退出码正确。
- 分析命令的 `skippedFiles`/`partial` 行为有测试。
- setup 幂等 / `--check` 漂移检测有测试。

### 发布门

- CHANGELOG 已更新。
- 测试全绿、typecheck 通过。
- 无明文凭据/内部地址。
- npm 包内容符合预期（数据、skill、LICENSE）。
- tag 与 release notes 与 CHANGELOG 一致。

## 二、测试分层

| 层 | 测什么 | 特点 |
| --- | --- | --- |
| 抽取器单测 | 每类数据正常样本 + 边界样本 | 用小型 fixture，不依赖真实组件库 |
| 数据层单测 | 版本解析、快照解析、缓存、回填 | 用临时数据目录 |
| 命令单测 | 业务函数返回 data/CLIError、格式化 | 不启动进程 |
| e2e | 跑构建后的 CLI 二进制 | 覆盖参数解析、stdout/stderr、退出码 |
| 快照测试 | help 文本、表格输出、JSON 结构 | 防无意破坏输出契约 |

**e2e 必须跑构建产物**：先 `build`，再执行 `dist/index.js`；不要直接跑源码入口，否则测不到打包/路径解析问题。

## 三、测试无副作用（硬约束）

任何会碰外部世界的函数都必须 mock：

- 网络请求（`fetch`/`https`）→ mock，测试里不得发真实请求。
- GitHub API / `gh` CLI → mock，默认返回 false/安全值。
- 文件系统 → 只写临时目录，`finally`/`afterEach` 清理。
- npm registry / 包管理器升级 → mock，不得真的升级。

**mock 默认值的坑**：

- ❌ `vi.fn(realFunction)`：默认实现就是真实函数，`restoreAllMocks()` 后仍会执行。
- ✅ `vi.fn(() => false)`：默认安全。
- 注意 `vi.restoreAllMocks()` 会回落到 mock 的默认实现，不是「什么都不做」。

测试里不得创建真实 GitHub issue、不得发布、不得改全局配置。

## 四、CI 同步流水线

推荐步骤：

1. 触发：定时（如每小时）或 release webhook。
2. 找标签：每个 major 的最新稳定 tag；排除 prerelease。
3. 比对：已打包的主快照版本 vs registry 最新版本；相同则跳过。
4. checkout → 抽取主快照。
5. 遍历 minor 系列 → 抽取缺失快照（已存在跳过）。
6. 更新 `versions.json`（只在新快照存在时）。
7. 清理未引用快照。
8. 跑数据门。
9. 有变更 → 提交；版本变化 → 发版。

### fail-closed 规则

- 拉不到任何标签 → 失败，不发布。
- `versions.json` 解析失败 → 失败，不覆盖。
- 某个快照抽取失败 → 失败，不更新索引。
- registry 查询失败 → 失败；只有明确的「包/版本不存在」才视为未发布。
- token 必需但缺失 → 失败。

**反例**：某 major 失败后继续更新其他 major 的索引 → 半套数据 + 索引指向缺失文件。正确做法是整体失败，或明确只更新成功的 major 且不动失败 major 的索引。

## 五、发布清单

每次发布（含 beta）按顺序：

1. 更新 CHANGELOG：写清新增/修复/破坏性变更。
2. 跑测试 + typecheck + 数据门。
3. 发布 npm（私有 registry 用对应 scope）。
4. 打 tag 并 push。
5. 创建 release，notes 与 CHANGELOG **逐字一致**。
6. 验证安装：`npx <package> --cli-version`、`<cli> list --format json`。

**禁止**：

- 自动生成 release notes 后不改。
- 发布后再补数据（先发布后同步）。
- 同一版本重复发布。
- 把内部 token/registry 凭据写进仓库。

### 发布失败恢复

- npm 发布失败：保留版本号，修复后重试；不要为了「绕过」bump 一个新版本。
- tag 已推但包未发布：补发布，不要删 tag 重来（除非团队约定）。
- 数据已提交但包未发布：下次发布带上数据变更。

## 六、版本策略

两种可选，二选一并写进 README：

| 策略 | 做法 | 适合 |
| --- | --- | --- |
| 跟组件库版本 | CLI 版本 = 最新组件库版本；每次同步 bump | 用户希望「CLI 版本即库版本」 |
| 独立版本 | CLI 自己语义化版本；数据版本另记 | CLI 有独立功能迭代 |

无论哪种，都要：

- `--version` 永远指组件库版本，`-V` 指 CLI 版本。
- README 写兼容矩阵（CLI 版本 ↔ 支持的库版本）。
- 数据快照的 `version` 字段真实反映来源版本。

## 七、spec 纪律

- 维护一份 spec（命令、flag、输出格式、错误码、数据契约）。
- 任何功能/命令/flag/输出变更后同步更新 spec。
- spec 是 review 与合规对照基准；代码与 spec 不一致时，先确认哪个是对的，再改另一个。
- spec 不要复制整份实现；写契约与行为，不写逐行代码。

## 八、性能与体积

- 启动时间：数据按需加载，不要启动即解析全部快照。
- 查询延迟：单组件查询应在毫秒级；大 JSON 按 major 拆分。
- 包体积：发布前压缩数据；不把源码/测试/fixture 打进包。
- 内存：快照缓存有上限；长会话不累积。
- 输出体积：默认精简，`--detail` 才展开；避免一次返回整库文档。

## 九、质量门验收矩阵

| 场景 | 期望 |
| --- | --- |
| 新增一个组件但文档 API 表缺失 | 抽取门失败，指出组件名 |
| 文档表头改名 | 有别名或回退首列 + 警告，不静默空 props |
| `versions.json` 被手工改坏 | 数据门失败，不发布 |
| 某个 major 标签拉取失败 | 同步整体失败，不产半套数据 |
| lint 遇到语法错误文件 | 进 `skippedFiles`，`partial: true`，不崩溃 |
| `--format json` 同时有更新提示 | 提示走 stderr，stdout 仍是纯 JSON |
| 组件不存在 | 退出码 1 + suggestion |
| 数据文件损坏 | 退出码 2 + 告警，不打印堆栈 |
| setup 重复执行 | 配置不重复、用户内容保留 |
| 测试跑网络/gh | mock 生效，无真实副作用 |

## 十、发布前检查清单

- [ ] 抽取门/数据门/命令门全绿。
- [ ] e2e 跑的是构建后的 dist。
- [ ] 测试无真实副作用；mock 默认安全。
- [ ] CHANGELOG 已更新，release notes 与之一致。
- [ ] 包内容含数据、skill、LICENSE；不含凭据/测试 fixture。
- [ ] `npx <package> --cli-version` 与 `list --format json` 验证通过。
- [ ] README 的兼容矩阵/安装命令是最新的。
- [ ] spec 与实现一致。
