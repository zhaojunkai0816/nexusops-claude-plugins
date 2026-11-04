# 数据源适配

本文件回答一个前置问题：**你的组件库该从哪里抽数据？** 不同组件库的真相源不同，抽取器要跟着源走，而不是硬套一种格式。

## 一、先画数据源矩阵

逐项确认「这个知识面，最权威的源是什么」：

| 知识面 | 首选源 | 次选源 | 不建议 |
| --- | --- | --- | --- |
| 组件清单/分组 | 包入口导出 / 目录 + frontmatter | Storybook 索引 | 手写清单 |
| props 类型/默认值 | TS 类型 + JSDoc | 文档 API 表 | 从运行时代码反推 |
| props 描述 | 文档 / JSDoc | Storybook `argTypes.description` | 从变量名猜 |
| 完整文档 | Markdown / MDX | Storybook docs | 拼接 props 生成假文档 |
| 示例 | 示例目录 / Storybook stories | 文档内代码块 | 手写示例 |
| token | 主题文件 / Style Dictionary | CSS 变量 | 从样式文件正则猜 |
| 语义槽 | 组件类型 / 文档 Semantic DOM | classNames 映射 | 按组件名推断 |
| 变更日志 | CHANGELOG / Changesets | Conventional Commits | 手动维护摘要 |
| FAQ / 何时使用 | 文档章节 | Storybook docs | 编造 |

**原则**：一个知识面只认一个主源；主源缺失时才降级，并在数据里标注来源（至少内部可追踪）。

## 二、Markdown 文档源

适合：文档维护良好、有 API 表、双语齐全的组件库。

抽取点：

- frontmatter：`title` / `subtitle` / `description` / `category` / `group`。
- `## When To Use` / `## 何时使用`。
- `## API` 下的 markdown 表：prop 名/类型/默认值/说明/版本。
- `### Component.Sub`：子组件分节。
- `## FAQ`。
- 示例引用：`<code src="./demo/basic.tsx">Basic</code>`（或 MDX 等价写法）。

注意事项：

- 表头不统一 → 建别名表；识别不到 name 列时回退首列 + 警告。
- 转义竖线、HTML 实体、markdown 转义残留 → 统一清洗函数，别在每个抽取器里各写一份。
- 中英文分文件时按 prop name 合并，不要按行号对齐。
- 文档里的代码块不等于可运行示例；示例以示例目录/Storybook 为准。

## 三、TypeScript 类型源（推荐作为 props 主源）

适合：组件库类型完整、文档更新不及时、props 经常变。

### 工具选择

- **TypeScript Compiler API**：零额外依赖，适合已在 TS 项目里的构建脚本；需要自己处理类型打印。
- **ts-morph**：封装更好，适合复杂类型解析、跨文件引用；多一个依赖。

### 抽取步骤

1. 定位组件 props 类型：从组件入口导出找 `XxxProps`，或从 `ComponentProps<typeof Xxx>` / `React.ComponentProps` 解析。
2. 展开 `extends`、交叉类型、`Omit`/`Pick`/`Partial`；保留最终可见属性。
3. 每个属性提取：
   - `name`
   - `type`：用 type checker 打印成可读字符串；联合类型保留 `|`。
   - `default`：从 JSDoc `@default` 或默认参数/`defaultProps` 取；没有写 `"-"`。
   - `description`：JSDoc 注释；`@deprecated` → `deprecated: true` 或版本；`@since` → `since`。
   - `required`：非可选属性为 true。
4. 子组件：`Parent.Child` 的 props 类型单独抽，放进 `subComponentProps`。
5. 公共 props：`className`/`style`/`children` 等单独成组，避免每个组件重复列。

### 常见坑

- 类型别名/条件类型：type checker 能展开就展开，不能展开就保留类型名并在描述里注明。
- 泛型组件：用默认类型参数实例化后再打印。
- `Omit<Base, 'x'>`：最终属性列表要去掉被 omit 的项。
- JSDoc 里的 markdown：保留原文，不要剥格式。
- 类型里的内部字段（`_private`）：过滤掉。

## 四、Storybook 源

适合：组件库以 Storybook 为文档/演示主入口。

可抽取：

- **示例**：CSF stories（`export const Basic: Story = {...}`）。story 名 → `DemoData.name`，`parameters.docs.description` → 描述。
- **props**：`argTypes`（type/default/description/control）可作为文档补充；但 `argTypes` 常是手写的，权威性低于 TS 类型。
- **文档**：`parameters.docs.description.component` / MDX docs。
- **主题/token**：decorators / preview 配置里的 theme（谨慎，可能只是演示主题）。

实现方式：

- 用 `@storybook/csf-tools` 静态解析，或读取构建后的 `index.json` / `stories.json`。
- 不要执行 story 文件（避免副作用/依赖浏览器环境）。
- story 文件里的代码原样保存为示例；不要转译。

## 五、Design token 源

常见形态：

1. **Style Dictionary**：`tokens.json` / `tokens/*.json`，按 category/type 组织。
2. **主题 TS 对象**：`theme.ts` 导出 token 常量。
3. **CSS 自定义属性**：`:root { --color-primary: ... }`。

抽取规则：

- 区分全局 token 与组件级 token；组件级按组件名归组。
- 每条 token 至少 `name` + `type`；有默认值/描述就带上。
- 别名/引用（token 指向另一个 token）要解析成最终值或保留引用并在描述说明。
- 只抽稳定 token；不要把内部实现变量（带 `_` 前缀/临时变量）暴露出去。

## 六、Changelog 源

### Changesets

- 每个包一个 `CHANGELOG.md`，版本段 + 条目。
- 条目通常是 `- fix: ...` / `- feat: ...`，可带 scope。
- 多包仓库：按包归属组件；跨包变更归 `General`。

### Conventional Commits

- `feat(select): ...` / `fix(button): ...` / `feat!: ...`。
- scope → 组件名；`!` 或 `BREAKING CHANGE` → `breaking`。
- 需要从 git 历史生成时，按 tag 区间聚合；只取面向用户的类型（feat/fix/perf/refactor/deprecation），过滤 chore/test/docs。

### 手写 CHANGELOG

- 按版本标题、日期、组件分组、条目解析。
- 组件名只在该名称能对应真实组件时采用，否则 `General`。
- 基础设施目录（style/locale/theme/version/overview）不算组件。

## 七、语义槽源

语义槽是 `classNames` / `styles` 的可定制 key（如 `root`、`popup.root`、`content`）。

来源优先级：

1. 组件库显式类型：`XxxClassNames` / `SemanticName` 联合类型。
2. 文档 Semantic DOM 表。
3. 组件源码里的 slot 映射常量。

规则：

- 只抽公开、稳定的 slot；内部实现 class 不暴露。
- 描述有就带，没有留空，不要猜语义。
- 没有语义槽体系的组件库直接省略该知识面——不要为了对齐别家 CLI 硬造。

## 八、版本快照适配

| 组件库形态 | 快照策略 |
| --- | --- |
| 单包、语义化版本、少量 breaking | 每个 minor 一个快照 + latest 主快照 |
| 多 major 并存 | 每个 major 一份主快照 + 每 minor 快照 |
| 内部库、发布不频繁 | 每个 release tag 一份快照即可 |
| 单版本、无历史查询需求 | 只保留 latest；但数据结构仍保留 `version/majorVersion` 字段 |

索引文件统一 `versions.json`；索引是唯一真相源，清理/校验都围绕它。

## 九、包装包与 monorepo

- **包装包/别名**：业务项目可能从 `@company/ui` 或 `@company/ui/es/button` 导入。`lint`/`usage` 要支持 `--alias`，默认始终包含原库名。
- **monorepo**：先决定「一个 CLI 覆盖全部包」还是「每包一个 CLI」。推荐一个 CLI、数据按包分组，避免 agent 记多个命令。
- **子路径导出**：`exports` map 要能解析到组件名；否则用目录扫描兜底。
- **私有 registry**：`setup` 生成的 `npx` 命令要能走私有 registry；文档写清 `.npmrc` 要求。

## 十、不要抽的东西

- 内部/未导出组件、私有 props、实验性 API（除非显式标记）。
- 实现细节（内部状态、私有方法、DOM 结构）。
- 无法验证的推断（「这个组件大概支持…」）——宁可缺失。
- 业务项目专属的组件使用约定——那是项目 rules 的事，不是组件库知识。

## 十一、适配器验收

- [ ] 每个知识面都标了主源/次源，且主源可自动抽取。
- [ ] props 主源与文档描述能按 name 合并，冲突时以主源为准并记录。
- [ ] 示例代码原样保存，未被引用/debug 示例被过滤。
- [ ] token 区分全局/组件级，缺失时行为明确（失败或省略）。
- [ ] changelog 类型映射与组件归属有测试样本。
- [ ] 包装包/子路径导入能被 usage/lint 识别。
- [ ] 组件库没有的知识面不硬造。
