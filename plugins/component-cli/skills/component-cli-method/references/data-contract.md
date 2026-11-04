# 数据契约与运行时数据层

本文件是 Phase 0（契约）与 Phase 2（运行时）的实现细节。目标：抽取器、CLI、MCP 三方共用一份稳定 schema；版本解析与回填规则不漂移。

## 一、核心类型

```ts
export interface PropData {
  name: string;
  type: string;
  default: string;
  description?: string;
  descriptionZh?: string;
  since?: string;              // 引入版本，如 "5.12.0"
  deprecated?: boolean | string; // true 或废弃版本号
  required?: boolean;
}

export interface DemoData {
  name: string;                // 示例标识（文件名/导出名）
  title: string;
  titleZh?: string;
  description: string;
  descriptionZh?: string;
  code: string;                // 原样源码，不做格式化改写
}

export interface TokenData {
  name: string;
  type: string;
  default?: string;
  description?: string;
  descriptionZh?: string;
}

export interface SemanticKey {
  key: string;                 // 语义槽名，如 "root" / "popup.root"
  description: string;
  descriptionZh?: string;
}

export interface ComponentData {
  name: string;                // 对外组件名，大小写不敏感查找
  nameZh?: string;
  since?: string;
  category: string;
  categoryZh?: string;
  description: string;
  descriptionZh?: string;
  whenToUse?: string;
  whenToUseZh?: string;
  props: PropData[];
  demos?: DemoData[];
  tokens?: TokenData[];
  semanticStructure?: SemanticKey[];
  faq?: { question: string; answer: string }[];
  subComponents?: string[];    // ["Form.Item", "Form.List"]
  subComponentProps?: Record<string, PropData[]>; // "Form.Item" -> PropData[]
  doc?: string;                // 完整 markdown（已去 frontmatter）
  docZh?: string;
}

export interface ChangelogEntry {
  version: string;
  date: string;                // YYYY-MM-DD，缺失可为空串
  changes: {
    component: string;         // 组件名或 "General"
    type: 'feature' | 'fix' | 'style' | 'deprecation' | 'breaking' | 'other';
    description: string;
  }[];
}

export interface MetadataStore {
  version: string;             // 完整版本，如 "5.29.3"
  majorVersion: string;        // "v5"
  components: ComponentData[];
  globalTokens?: TokenData[];
  changelog?: ChangelogEntry[];
}
```

**为什么这些字段**：

- `props` 的 `type/default` 必填而非可选：agent 最常问的就是「类型是什么、默认值是什么」，缺了就等于没查到。
- `deprecated` 用 `boolean | string`：既表达「是否废弃」，也表达「从哪个版本废弃」，lint 才能给出可行动建议。
- `subComponentProps` 单独放：`Form.Item` 的 props 不能混进 `Form`，否则 agent 会把子组件属性写到父组件上。
- `doc` 保存全文：`doc` 命令一次返回完整参考，避免 agent 多次往返。
- `since` 存在 prop 级：支持按版本判断「这个属性当时有没有」。

## 二、双语规则

- 所有面向人的文本都用**成对字段**：`description` / `descriptionZh`、`title` / `titleZh`、`whenToUse` / `whenToUseZh`。
- 只写一个 helper：

```ts
export function localize(en: string | undefined, zh: string | undefined, lang: string): string {
  if (lang === 'zh' && zh) return zh;
  return en || '';
}
```

- 英文缺失时中文不能替代英文（除非明确允许）；**中文缺失时回落英文**。
- 抽取时按语言分别解析，再按 name 合并；不要把中英文表行按行号硬对齐。

## 三、版本与快照模型

### 快照粒度

- 每个 major 至少一份主快照：`v4.json` / `v5.json` / `v6.json`。
- 每个需要精确回答的 minor 一份快照：`v5.12.0.json`（取该 minor 系列最后一个稳定补丁）。
- 索引文件 `versions.json`：

```json
{
  "v5": { "5.0": "5.0.7", "5.12": "5.12.8", "5.29": "5.29.3" }
}
```

- 预发布版本（`-beta.1`）不进入索引；semver 比较要支持 prerelease 排序。
- 索引是唯一真相源：同步结束后清理未被索引引用的快照文件；索引解析失败时**拒绝覆盖**，避免用半套索引清理数据。

### 解析顺序

给定用户版本 `4.3.5`：

1. 精确 minor：`versions.json["v4"]["4.3"]` → 加载 `v4.3.4.json`。
2. 最近的更早 minor：没有 `4.3` 时找 ≤ 4.3 的最大 minor（如 `4.1`）。
3. 该 major 最新：`v4.json`。

major 本身无法识别时直接加载 `v<major>.json`。快照不存在时回落，不要让查询失败。

### 运行时版本探测

`detectVersion(flag?)` 返回 `{ version, majorVersion, source }`，顺序：

1. `--version` 参数（semver `parse` 优先，失败再 `coerce`，保留 prerelease；非法值告警后继续）。
2. 当前目录 `node_modules/<lib>/package.json` 的 `version`。
3. 当前目录 `package.json` 的 `dependencies` / `devDependencies` / `peerDependencies`。
4. 打包数据中最高 major 的版本（动态探测，不要写死常量）。

`source` 字段用于输出/排障（`flag` / `node_modules` / `package.json` / `fallback`），也让 agent 知道结果可信度。

## 四、加载与回填

### 加载

- `loadMetadata(majorVersion)`：加载 `<major>.json`，JSON 解析失败时告警并返回空 store（`components: []`），不崩溃。
- `loadMetadataForVersion(version)`：按上面的三级解析；结果进有界缓存（如 32 条，FIFO 淘汰）。
- 加载后统一 `normalizeStore`：每个组件 props 按 name 去重，首条优先。

### 回填（只允许窄范围）

历史快照可能缺描述或 props。规则：

| 字段 | 能否从主快照回落 | 原因 |
| --- | --- | --- |
| `description` / `descriptionZh` | ✅ | 描述是稳定文案，不随 minor 变 |
| `props` | ❌ | API 随版本变化，跨版本回填会给出错误答案 |
| `subComponentProps` | ❌ | 同上 |
| `doc` / `demos` / `tokens` / `semantic` | ❌ | 都属于版本敏感内容 |

如果历史快照 props 为空但自身带 `doc`，可以从**该快照自己的 doc** 解析回填（运行时解析 markdown API 表），这是允许的，因为它仍来自同一版本。回填时在副本上操作，不要修改缓存中的原对象。

### 缓存

- 缓存键用完整版本字符串，不要只按 major。
- 上限固定（如 32），插入时淘汰最旧条目。
- 缓存的是规范化后的 store；返回给调用方前如需修改，做浅拷贝。

## 五、JSON 输出示例

### `list`

```json
[
  {
    "name": "Button",
    "nameZh": "按钮",
    "description": "To trigger an operation.",
    "descriptionZh": "按钮用于开始一个即时操作。",
    "since": "0.x"
  }
]
```

### `info`（精简）

```json
{
  "name": "Splitter",
  "description": "Split panels to isolate",
  "props": [
    { "name": "layout", "type": "`horizontal` | `vertical`", "default": "`horizontal`" }
  ],
  "subComponentProps": {
    "Splitter.Panel": [
      { "name": "defaultSize", "type": "`number | string`", "default": "-" }
    ]
  }
}
```

### `info --detail`

在精简基础上增加 `whenToUse`、`props[].description`、`props[].since`、`props[].deprecated`、`methods`、`related`、`faq`。

### 错误

```json
{
  "error": true,
  "code": "COMPONENT_NOT_FOUND",
  "message": "Component 'Btn' not found",
  "suggestion": "Did you mean 'Button'?"
}
```

错误只写 stderr；stdout 永远只放成功数据。

## 六、Schema 演进规则

1. **只加不改**：新增字段可选；不改已有字段名/语义。跨版本 diff 依赖字段稳定。
2. **废弃字段先保留一个 major**，文档标注，再删。
3. **子组件用点号限定名**（`Form.Item`），不要拆成独立顶层组件。
4. **`category` 用稳定英文键**，中文另放 `categoryZh`；不要把展示文案当分组键。
5. **`default` 缺失统一写 `"-"`**，不要用空串/null 混用；agent 解析时行为一致。
6. **代码/类型字段保留原始 markdown 形式**（如 `` `primary` | `dashed` ``），不要为了好看去掉反引号——下游按需渲染。

## 七、数据层验收

- [ ] 给定 `--version 5.12.0` 能命中 `5.12.x` 快照，而不是 latest。
- [ ] `versions.json` 缺 minor 时能回落到最近的更早 minor。
- [ ] 损坏 JSON 只告警、不崩溃，返回空 store。
- [ ] 缓存条目不会超过上限。
- [ ] 历史快照的 props 不会来自其他版本。
- [ ] 组件名查找大小写不敏感；拼错有建议。
- [ ] `--detail` 前后 JSON 都能被 `jq` 解析，精简输出不含大段文档。
