# 抽取管线

本文件是 Phase 1（抽取）的实现细节：一个数据类型一个抽取器，主流程只做编排、校验、写文件。核心纪律：**数据从源派生，抽取失败显式失败，历史快照只信自己**。

## 一、主流程

```
extract(sourceDir, outputFile):
  1. 读源版本 → version / majorVersion
  2. discoverComponents(sourceDir) → ComponentMeta[]
  3. 对每个组件：
       props      = extractProps(...)
       demos      = extractDemos(...)
       tokens     = extractTokens(...)
       semantic   = extractSemantic(...)
       faq        = extractFaq(...)
       doc        = readDoc(...)
       component  = assemble(...)
  4. 全局：globalTokens / changelog
  5. validate(store)        // 有 API 无 props 等硬门
  6. 写 JSON
```

抽取器签名保持纯函数式，方便单测：

```ts
function extractProps(sourceDir: string, componentDir: string, componentName: string): {
  props: PropData[];
  subComponentProps: Record<string, PropData[]>;
}
```

不要在抽取器里读全局缓存或写文件；需要共享的元数据（如 token-meta）用显式参数或一次性加载后传入。

## 二、组件发现

输入：组件库源码目录（通常 `<sourceDir>/components/` 或 package 的 exports）。

做法：

1. 遍历目录，只看目录项；跳过 `_` 开头、`.` 开头、`node_modules`、测试/工具目录。
2. 每个候选目录找英文文档（如 `index.en-US.md`）或组件入口；没有文档且无法从导出确认的，跳过。
3. 从文档 frontmatter 读 `title`（组件名）、`subtitle`（中文名）、`description`、`category/group/type`。
4. 分类字段兼容多种写法：字符串、`{ title: string }`、旧版 `type`；统一归一化为英文分类。
5. 跳过 overview 页：分类是顶层 `Components` 且没有 description 的条目。
6. 按分类 + 名称排序，保证数据文件 diff 稳定。

**边界**：组件名以对外导出名为准；目录名只用于定位文件。kebab-case 目录要能转 PascalCase，但不要覆盖 frontmatter 里的显式 `title`。

## 三、props 抽取

### 来源选择

| 来源 | 何时用 | 优点 | 风险 |
| --- | --- | --- | --- |
| 文档 `## API` markdown 表 | 文档维护良好 | 有描述、默认值、版本列 | 文档可能过期/表头不统一 |
| TypeScript 类型 | 组件库有完整类型 | 权威、不会和实现漂移 | 类型渲染复杂、缺描述 |
| 二者合并 | 推荐 | 类型为主、文档补描述 | 需要按 prop 名对齐 |

TS 抽取细节见 [source-adapters.md](source-adapters.md)。下面以 markdown 表为主。

### markdown 表解析

1. 定位 `## API`，一直到终止章节（`Design Token` / `FAQ` / `Note` / `Examples` / `When To Use` / `Best Practices` / `Semantic DOM`）之前。
2. 按 `##` 切块，再按 `###` 切小节；无 `###` 的内容归属当前 `##`。
3. 每块提取 markdown 表；表头识别 name/type/default/description/version 列，支持别名：
   - name：`Property` / `属性` / `Name` / `参数` / `Option` / `字段` / `Param` / `Props` / `Argument`
   - type：`Type` / `类型`
   - default：`Default` / `默认值`
   - description：`Description` / `说明` / `描述`
   - version：`Version` / `版本`
4. 表头识别不到 name 列时回退首列，并打警告——不要静默产空 props。
5. 单元格清洗顺序：保护 `\|` → 去首尾 `|` → split → 还原 `|` → 解 `\[ \] \< \>` → 解 HTML 实体 `&lt; &gt; &amp;`。
6. 名称列处理 `~~name~~` → `deprecated: true`（括号里若有版本号可记为废弃版本）。
7. 版本列非空 → `since`；默认值空 → `"-"`。

### 主组件 vs 子组件

`###` 小节标签可能是：

- 主组件：`Select`、`Select props`、`Select API`、`Tree props`（前缀匹配）、`Mention`（单复数）、`Radio/Radio.Button`（斜杠取首段）、`common API`。
- 子组件/子类型：`Form.Item`、`Button.Group`、`RequestOptions`。

判定顺序：精确匹配 → 去后缀（props/api/options/config/ref/methods/types）后匹配 → 前缀匹配（≥4 字符）→ 单复数 → 斜杠首段 → `common API`。不匹配的归入 `subComponentProps`，键为 `Parent.Label`（标签已含点则原样）。

### 常见坑

- 转义竖线：`` `primary` \| `dashed` `` 是联合类型，不是列分隔。
- HTML 实体：老文档里的 `&lt;T&gt;`、`&amp;`。
- markdown 转义残留：`\[`、`\]`、`\<`、`\>`。
- `<Badge>4.5.0+</Badge>`、`{#anchor}` 要从标题里剥掉。
- 默认值里的反引号保留，不要去掉。
- 同一 prop 重复出现（多表合并）→ 加载时按 name 去重，首条优先。

## 四、示例抽取

### 来源

- 示例目录：`demo/*.tsx` + 同名 `.md`（`## zh-CN` / `## en-US` 分段）。
- Storybook：CSF stories（`export const Basic = {...}`）和 `argTypes`。

### 规则

1. 只收被组件文档引用的示例（如 `<code src="./demo/basic.tsx">Basic</code>`）；未被引用的内部示例跳过。
2. 跳过 debug 示例（文档标记 `debug` 属性）。
3. 标题从文档引用标签取，中英文分别取；缺失用文件名。
4. 描述从同名 `.md` 的中英文 section 取。
5. 代码原样保存，**不要格式化、不要转译、不要删 import**——agent 需要可直接复制的代码。
6. 旧版 embedded markdown 示例（代码块在 `.md` 里）单独适配，不要和新格式混在一个分支里。

**边界**：示例文件名要稳定；重命名会改变 `demo` 命令的查询 key。建议把文件名当公开 API 对待。

## 五、token 抽取

来源优先级：

1. token 元数据 JSON（如 `token-meta.json`）：`{ global: {...}, components: {...} }`，每条含 token 名/类型/描述。
2. 主题文件 / Style Dictionary 输出：解析全局与组件级 token。
3. CSS 自定义属性：只在没有结构化 token 时兜底，且要记录来源。

规则：

- 组件级 token 放 `component.tokens`；全局放 `store.globalTokens`。
- `default` 缺失可留空，但 `type` 要尽量有。
- 构建产物缺失时，从**对应版本的已发布包**获取，不能用别的版本顶替。
- 如果目标 major 明确要求 token（如主题系统从该版本开始），缺失必须**抛错**，不能产空数组——否则 `token` 命令静默失效。

## 六、semantic 抽取

语义槽（classNames/styles 的可定制 key）来源：

- 组件库显式定义：`_semantic.tsx`、slot 类型、`classNames` 映射。
- 文档里的 Semantic DOM 表。

规则：

- 抽取 `{ key, description, descriptionZh }`；key 支持点号嵌套（`popup.root`）。
- 描述从中英文 locale 映射取；转义引号/反斜杠要解码。
- **抽不到就省略** `semanticStructure`，不要根据组件名猜 slot。

## 七、changelog 抽取

来源：`CHANGELOG.md`、Changesets、Conventional Commits。

通用解析模型：

1. 版本标题（`## 5.29.3` 或 Changesets 的版本段）→ 当前版本。
2. 日期行（`` `2026-03-09` `` 或 `## [5.29.3](...) (2026-03-09)`）→ 当前日期。
3. 组件分组（`- Select` 单独一行）→ 当前组件上下文。
4. 变更条目（`- 🐞 Fix ...` / `- fix(select): ...`）→ 类型 + 描述 + 组件。
5. 缩进条目继承上一个组件分组；顶层条目重新判定组件。
6. 描述清洗：去掉 PR 链接、贡献者 @、多余空白。

类型映射（按你的 changelog 约定调整）：

| 标记 | 类型 |
| --- | --- |
| 🆕 / 🛠 / 🔥 / `feat` | `feature` |
| 🐞 / `fix` | `fix` |
| 💄 / `style` | `style` |
| ⚡️ / 🗑 / `deprecate` | `deprecation` |
| 💥 / `BREAKING CHANGE` | `breaking` |
| 其他 | `other` |

组件名只在该名称能对应到真实组件时才采用，否则归 `General`；`style/locale/theme/version/overview` 等基础设施目录不算组件。

## 八、FAQ / When To Use

- `## When To Use` / `## 何时使用`：取到下一个 `##` 之前。
- `## FAQ`：解析问题/答案对（标题+段落，或表格）。
- 缺失就省略，不要编造。

## 九、校验门（抽取后、写文件前）

| 校验 | 判定 | 动作 |
| --- | --- | --- |
| 有 API 无 props | `doc` 含 `## API` 且 `props.length === 0` 且无 `subComponentProps` | 失败退出，列出组件名 |
| 尾部反斜杠 | `type`/`default` 以 `\` 结尾 | 失败 |
| HTML 实体残留 | `&lt;`/`&gt;`/`&amp;` 出现在 type/default/description | 失败 |
| markdown 转义残留 | `\[`/`\]`/`\<`/`\>` 出现在 type/default | 失败 |
| 索引悬空 | `versions.json` 指向不存在的快照 | 失败 |
| 空快照 | `components` 为空 | 失败 |

校验脚本要支持 `--quiet`（只打汇总），方便 CI；退出码非 0 即阻断发布。

## 十、同步自动化

推荐流水线（按发布标签或定时）：

1. 拉取组件库发布标签（`git ls-remote --tags` 或私有 registry API）。
2. 每个 major 找最新稳定标签；排除预发布。
3. checkout 标签 → 抽取主快照。
4. 每个 minor 系列找最高补丁 → 抽取快照（已存在则跳过）。
5. 更新 `versions.json`；只在新快照存在时写入。
6. 清理未被索引引用的旧快照。
7. 跑数据校验；失败则整体失败，不提交半套数据。
8. 数据有变更 → 提交；版本变更 → 发版。

**fail-closed 清单**：

- 拉不到任何标签 → 失败，不发布。
- `versions.json` 解析失败 → 失败，不覆盖。
- 快照抽取失败 → 失败，不更新索引。
- token 必需但缺失 → 失败。
- registry/网络错误 → 失败；只有明确的「包/版本不存在」才可视为未发布。

## 十一、打包与体积

- 仓库里存**可读的纯 JSON**，方便 review diff。
- 发布前压缩（gzip）可把体积降一个量级；`prepack` 压缩、`postpack` 还原；loader 同时支持 `.json` 和 `.json.gz`。
- 不要把压缩包提交进 git；压缩只发生在发布产物里。
- 大文件按 major 拆分，不要一个巨型 JSON 让 agent 每次查询都全量加载。

## 十二、新增一个抽取器的检查清单

- [ ] 输入只有源目录/组件元数据，输出只有该类型数据。
- [ ] 有单测覆盖正常样本 + 3 个边界样本（转义、缺失、旧格式）。
- [ ] 失败路径显式（抛错/返回错误），不静默产空。
- [ ] 字段符合数据契约，双语成对。
- [ ] 不修改源文件，不依赖运行顺序。
- [ ] 加入主流程 + 校验门 + 数据样例。
- [ ] 更新 spec 与数据契约文档。
