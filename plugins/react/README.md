# react 插件

React 前端编码方法论 skill + PostToolUse 红线 lint hook。跨项目通用（规则真相源在本插件 reference，不读项目本地 rules）。

## 组成

- **skills/**：react-coding-method（+ react-pitfalls / react-gates reference）。语义类规范（组件拆分、状态选型、性能、feature 组织……）靠 skill。
- **hooks/**：PostToolUse lint——Edit/Write 落盘 `.tsx` / `.ts` / `.css` 后自动跑机械可查的死规则，按档分流：B 红线违规把清单反馈给 Claude 即时修复（exit 2，非阻塞，编辑已落盘），W 提醒违规经 `additionalContext` 注入（Claude 知悉，不强制修）。

## lint 规则（rules/ 一规则一文件）

| 码 | 规则 |
| --- | --- |
| R01 | Tailwind 原生色阶类（`bg-blue-500` 等）与任意值色类（`text-[#fff]`），ts/tsx，走语义 token（`bg-primary` / `text-fg` / `border-line`） |
| R02 | css 硬编码色值（hex / `rgb(` / `rgba(`），剥 `/* */` 注释与 `var(--ant-*, 兜底)` 后查；`styles/` 目录（token 绑定层/全局样式，antd 原生默认兜底合法）豁免 |
| R03 | tsx 内联 `style=` 硬编码色值（固定分类色板常量文件不在范围，非主题色不查） |
| R04 | antd 静态方法：行首锚定 import 从 antd 直导 `message`/`notification`（实例用法经 `App.useApp()`，不会这样导入；锚定排除注释里的示例 import）+ `Modal.confirm` 等大写静态调用（小写 `modal.confirm` 是 useApp 实例不报） |
| R05 | Snowflake ID 禁 `Number()`/`parseInt()`（19 位超 2^53 丢精度），id 直接当字符串用；`Number(width)` 等非 id 变量不误报 |
| R06 | `@reference "@/..."` 别名（PostCSS 层不解析 tsconfig 别名，dev server 起不来），须相对路径 |
| R07 | scoped css 类选择器须 `nexusops-` 前缀全拼（`.ant-` 覆盖选择器豁免；`styles/` 全局层豁免） |
| R08 | css 布局尺寸硬编码 px（**W 提醒档**）：白名单属性法只查 padding/margin/inset/gap/width/height/top/right/bottom/left/font-size/border-radius，剥注释、豁免 `--` token 定义行与 `1px`/`0px`、`styles/` 豁免、`@media` 条件不误报（box-shadow 偏移不在白名单，shadow token 体系各项目不一） |

规则分两档：**B 红线**（exit 2 → stderr，Claude 当场修）/ **W 提醒**（additionalContext 注入，Claude 知悉可酌情处理）。判据——误报面大或修复路径不确定（token 未必有对应值）的规则用 W，别用 B 逼出乱造 token；色值类修复确定，用 B。

## 新增规则

往 `hooks/scripts/rules/` 丢一个脚本，文件名建议 `<规则码>-<slug>.sh`（`_` 前缀不参与发现），遵循契约：

- 入参：待检文件路径
- 输出：命中行 `<行号>\t<规则码>\t<提示>\t<档位>`（第 4 列档位 `B`=红线 / `W`=提醒，缺省 B；无命中无输出）
- 恒 `exit 0`

总入口 `react-lint.sh` 自动发现并聚合，零改动。

## 手动全量扫描

```bash
bash <插件目录>/hooks/scripts/react-lint.sh <file.tsx|.ts|.css | dir>
```

退出码 0=干净或仅提醒（W）、1=有红线（B）违规；输出 `file:line: [Rxx] 提示`。目录递归自动跳过 `node_modules/` / `.umi/` / `.umi-production/` / `dist/` 等。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——红线（B 档）反馈经 PostToolUse exit 2 送 stderr、提醒（W 档）经 `hookSpecificOutput.additionalContext` 注入，均非阻断。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则进 skill，不塞 lint。
- R07 的 `nexusops-` 前缀是团队仓命名空间约定（全队前端仓统一）；css 自定义变量前缀（`--nexusops-*`）噪声大不进 lint，靠 skill + agent Grep。
- 色值规则精度取舍：ts 裸 hex 不查（固定分类色板常量文件是合法场景），只查 className 类名、css、内联 style 三处。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。
