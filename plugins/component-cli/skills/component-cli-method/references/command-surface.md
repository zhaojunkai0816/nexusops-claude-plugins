# 命令面与输出契约

本文件是 Phase 3（命令面）的实现细节。目标：命令对 agent 可预测、可解析；对人可读；错误可行动；新增命令不破坏既有契约。

## 一、命令分族

| 族 | 命令 | 回答的问题 | 数据依赖 |
| --- | --- | --- | --- |
| 知识查询 | `list` / `info` / `doc` / `demo` / `token` / `semantic` / `changelog` | 「这个组件有什么 API、怎么写、怎么定制、这版变了什么」 | 版本快照 |
| 项目分析 | `usage` / `lint` / `doctor` / `env` | 「项目里用得对不对、环境有没有坑」 | 快照 + 项目文件 |
| agent 接入 | `mcp` / `setup` | 「怎么让 IDE/agent 直接查到」 | 命令能力 |
| 生命周期 | `migrate` / `upgrade` / `bug` | 「怎么升级、CLI 怎么更新、问题怎么反馈」 | changelog / 网络 |

可选：组件库如果有设计语言文档（如 `DESIGN.md`：颜色/字体/间距/圆角 + 设计原则），增加 `design` 命令原样返回；没有就省略，不要拼凑。

命令文件一命令一模块，导出 `registerXxxCommand(program)`；入口只负责注册，不写业务。

## 二、全局参数

| 参数 | 取值 | 默认 | 说明 |
| --- | --- | --- | --- |
| `--format <format>` | `json` / `text` / `markdown` | `text` | agent 一律用 `json` |
| `--version <v>` | semver | 自动探测 | **目标组件库版本**，不是 CLI 版本 |
| `--lang <lang>` | `en` / `zh` | `en` | 输出语言 |
| `--detail` | 开关 | `false` | 展开 description/since/deprecated/faq |
| `-V, --cli-version` | 开关 | — | 打印 CLI 自身版本并退出 |

两个 version 必须分开：`--version` 给库，`-V/--cli-version` 给 CLI。这是最容易踩的命名坑，入口处就要定死。

全局参数在命令执行前校验；非法值直接报错退出（退出码 1），不要进入命令逻辑。

## 三、输出与错误契约

### 成功输出

- 正常数据只写 **stdout**。
- `json`：`JSON.stringify(data, null, 2)`，无 banner、无颜色、无提示。
- `text`：人类可读表格/列表；CJK 宽度用 `string-width` 对齐。
- `markdown`：markdown 表格；单元格转义 `\` 和 `|`。

### 错误输出

- 只写 **stderr**。
- JSON 格式：

```json
{ "error": true, "code": "COMPONENT_NOT_FOUND", "message": "Component 'Btn' not found", "suggestion": "Did you mean 'Button'?" }
```

- text 格式：`Error: <message>` + 可选 `Suggestion: <suggestion>`。
- 不打印 Node 堆栈、内部 sentinel、第三方库原始错误（除非 `--debug` 显式开启）。

### 退出码

| 码 | 含义 | 例子 |
| --- | --- | --- |
| `0` | 成功 | 查询命中、lint 无问题 |
| `1` | 用户错误 | 组件不存在、非法参数、版本不支持 |
| `2` | 系统错误 | 数据文件损坏、文件读取失败 |

### 错误码

集中常量管理，至少覆盖：

`COMPONENT_NOT_FOUND`、`VERSION_NOT_FOUND`、`DEMO_NOT_FOUND`、`DOC_NOT_AVAILABLE`、`UNSUPPORTED_VERSION_FEATURE`、`INVALID_ARGUMENT`、`NO_PROJECT_DETECTED`、`METADATA_FETCH_FAILED`、`NETWORK_ERROR`、`PM_NOT_FOUND`、`UPGRADE_FAILED`。

错误信息三要素：**发生了什么、为什么、下一步做什么**。没有建议的错误等于把问题丢回给 agent。

### 模糊匹配

组件名找不到时：

1. 大小写不敏感精确匹配。
2. 前缀匹配。
3. 包含匹配。
4. Levenshtein 距离 ≤3；距离相同优先首字母相同者。

建议只给一个，不要列一堆候选——agent 需要的是可执行答案。

## 四、知识查询命令

### `list`

输出所有组件 + 分类 + 一句话描述 + `since`。支持 `--version`。JSON 数组，按分类/名称稳定排序。

### `info <Component>`

- 默认精简：`name`、`description`、`props[{name,type,default}]`、`subComponentProps`。
- `--detail` 追加：`whenToUse`、`props[].description/since/deprecated/required`、`methods`、`related`、`faq`。
- 输出 `htmlElement`（组件底层 DOM 元素）如果可推导——agent 据此知道能传哪些原生属性。
- 公共 props（`className`/`style` 等）单独成组，不要混进组件专属 props。

### `doc <Component>`

返回完整 markdown；JSON 形态 `{ name, doc }`。`--lang zh` 返回中文文档。文档不存在时 `DOC_NOT_AVAILABLE`，建议先用 `info`。

### `demo <Component> [name]`

- 不带 name：列出示例（name/title/description），不含代码。
- 带 name：返回该示例代码。
- 示例不存在：`DEMO_NOT_FOUND`，建议先不带 name 列出。

### `token [component]`

- 不带 component：全局 token。
- 带 component：组件级 token。
- 版本不支持 token：`UNSUPPORTED_VERSION_FEATURE`，说明从哪个版本开始支持。

### `semantic <Component>`

返回语义槽 key + 描述。组件没有语义槽：返回空数组 + 说明，不报错。

### `changelog [version] [component]`

- 单版本：该版本变更。
- 区间：`5.21.0..5.24.0`，两端包含。
- 组件过滤：只返回该组件条目。
- 跨版本 diff：给两个版本，按组件对比 props 增删/类型变化（用于迁移）。

## 五、项目分析命令

### `usage [dir]`

AST 扫描（不要正则）：

- 直接 import：`import { Button } from 'lib'`。
- 子路径默认导入：`import Button from 'lib/es/button'`。
- 子组件 JSX：`<Form.Item>`、`<Table.Column>`。
- 类型导入排除：`import { type X }` 不算运行时使用。

输出：

```json
{
  "scanned": 42,
  "components": [
    { "name": "Form", "imports": 12, "files": ["src/a.tsx"], "subComponents": { "Form.Item": 35 } }
  ],
  "nonComponents": [
    { "name": "message", "imports": 5, "files": ["src/notify.ts"] }
  ],
  "summary": { "totalComponents": 15, "totalImports": 87 }
}
```

跳过 `node_modules`、`dist`、`build`、`.git`、`.next`、构建临时目录。

### `lint [file/dir]`

规则分类：

| 分类 | 检查内容 | 数据来源 |
| --- | --- | --- |
| `deprecated` | 废弃 props/组件，含替代方案与起始版本 | 快照 `deprecated` 字段 |
| `a11y` | 图片缺 alt、可点击图标缺 aria-label | AST 规则 |
| `usage` | prop 组合冲突（如互斥属性同时出现、受控/非受控混用） | 规则表 + 快照 |
| `performance` | 通配符导入、默认导入、关闭虚拟滚动 | AST 规则 |

选项：

- `--only deprecated|a11y|usage|performance`
- `--alias <pkg>`：把包装包当作组件库别名；可重复；原库始终启用。
- `--diff [base]`：只查 git 变更文件；无 base 用 `origin/main` 的 merge-base，失败回落 `HEAD`。
- `--staged`：只查暂存文件；不能和 `--diff` 同时用。

输出必须包含：

```json
{
  "issues": [{ "file": "src/a.tsx", "line": 12, "rule": "deprecated", "severity": "warning", "message": "..." }],
  "skippedFiles": [{ "file": "src/b.tsx", "reason": "parse-error", "message": "..." }],
  "partial": true,
  "summary": { "total": 1, "deprecated": 1, "a11y": 0, "usage": 0, "performance": 0, "skipped": 1 }
}
```

解析失败的文件不能静默丢；`partial: true` 提醒 agent 结果不完整。

### `doctor`

按固定顺序跑项目级检查，每项 `{ name, status: pass|warn|fail, severity?, message, suggestion? }`，最后给 `{ pass, warn, fail }` 汇总。

典型检查：

1. 组件库是否安装、版本是否命中已知问题库。
2. 与 React/Vue 等 peer 框架的版本兼容。
3. 重复安装（同一库多版本）。
4. 关键依赖重复安装（日期库、样式引擎等）。
5. peer 依赖版本是否满足。
6. 主题/ConfigProvider 配置是否合法。
7. 已废弃的构建插件（如 babel-plugin-import）。
8. 生态包（`@scope/*`）的 peer 依赖兼容性，动态遍历，不写死包名。

检查要 fail-open：无法识别的版本范围不要误报；没有安装的生态包跳过。

### `env`

采集环境快照：OS、Node、包管理器、registry、浏览器、核心依赖、生态包、构建工具。JSON 给 agent；text 给人贴 issue。

### `migrate <from> <to>`

- 从 changelog + 快照 diff 生成迁移清单。
- `--component <Name>` 只迁移一个组件。
- `--apply <dir>` **只生成 agent 迁移提示，不直接改文件**；改文件由 agent 在用户确认后执行。
- 版本不合法/无数据：`INVALID_ARGUMENT` / `VERSION_NOT_FOUND`。

## 六、生命周期命令

### `upgrade`

- 从当前可执行文件路径推断包管理器（npm/pnpm/yarn/bun 等）。
- 执行对应全局升级命令；失败给手动命令，不静默。
- `PM_NOT_FOUND` / `UPGRADE_FAILED` / `VERSION_UNCHANGED` 分别处理。

### `bug` / `bug-cli`

- 先预览（可复制/可读），用户确认后再 `--submit`。
- `gh` 不存在时给出安装链接或预填 URL。
- 支持 opt-out 环境变量（如 `NO_AUTO_REPORT=1`），设置后不再建议提交。
- 测试里必须 mock `gh` 与网络，默认实现返回 false。

## 七、命令实现模式

```ts
program.command('info <component>')
  .description('Query component API')
  .option('--detail', 'Include full detail')
  .action((component, cmdOpts) => {
    const opts = program.opts<GlobalOptions>();
    const version = detectVersion(opts.version);
    const result = getComponentInfo(component, { ...opts, version: version.version });
    if ('error' in result) return printError(result, opts.format);
    output(result, opts.format);
  });
```

要点：

- 全局 opts 从 `program.opts()` 读，不要在子命令重复声明。
- 业务函数（`getComponentInfo`）返回数据或 `CLIError`，命令层只负责输出——方便 MCP 复用和单测。
- 不在命令层做数据解析/文件扫描；放 `data/`、`utils/`。
- 所有命令走同一个 `output()` / `printError()`。

## 八、输出格式化

- JSON：无装饰；`JSON.stringify(data, null, 2)`。
- text 表格：按显示宽度对齐（CJK 字符占 2 列），分隔线长度与列宽一致。
- markdown 表格：先转义反斜杠，再转义竖线；避免破坏单元格。
- 空结果：给人类可读的「没有数据」提示；JSON 给空数组/空对象，不要给 `null`。
- 颜色/logo：只在 TTY 且支持颜色时启用；管道/测试/`NO_COLOR` 下降级为纯文本。

## 九、命令面验收

- [ ] 每个知识命令同时支持 `json` 与 `text`；JSON 能被 `jq` 解析。
- [ ] `--version` 命中目标版本，`-V` 只打印 CLI 版本。
- [ ] 组件不存在时有 code + suggestion，退出码 1。
- [ ] 数据损坏时退出码 2，不打印堆栈。
- [ ] 分析命令解析失败文件进 `skippedFiles`，`partial` 正确。
- [ ] `lint --diff` / `--staged` 只查指定范围，二者互斥。
- [ ] `migrate --apply` 不改文件，只产出提示。
- [ ] `doctor` 检查顺序稳定，汇总计数正确，无法判断时不误报。
- [ ] 新增命令不改变既有全局参数语义。
