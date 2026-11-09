# react 插件

React 前端编码方法论 skill + PostToolUse 红线 lint hook。跨项目通用（规则真相源在本插件 reference，不读项目本地 rules）。

## 组成

- **skills/**：react-coding-method（+ react-pitfalls / react-gates reference）；注释门由项目 `eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 机械强制。语义类规范（组件拆分、状态选型、性能、目录组织（pages/ + 共享层）……）靠 skill。
- **每批性能影响评估（硬约束）**：react-coding-method 的「性能影响评估」节——重渲染放大 / 列表与数据规模 / 请求瀑布 / 包体积四问必做并留结论；判定为「有」加载 `vercel-react-best-practices:react-best-practices` 逐条对照。量化验证（Lighthouse CI / bundle / React Profiler）查 `performance:web-performance-testing`。
- **hooks/**：PostToolUse lint——Edit/Write 落盘 `.tsx` / `.ts` / `.css` 后自动跑机械可查的死规则，按档分流：B 红线违规把清单反馈给 Claude 即时修复（exit 2，非阻塞，编辑已落盘），W 提醒违规经 `additionalContext` 注入（Claude 知悉，不强制修）。依赖 python3/python/py 任一在 PATH（解释器解析链，跨平台；Windows 需 Git for Windows 供 Git Bash），全缺静默跳过。

## lint 规则（rules/ 一规则一文件）

| 码 | 规则 |
| --- | --- |
| R01 | Tailwind 原生色阶类（`bg-blue-500` 等）与任意值色类（`text-[#fff]`），ts/tsx，若项目有语义 token 层则走 token（`bg-primary` / `text-fg` / `border-line`）（**W 提醒档**——未建 token 层的项目原生色阶合法，B 强拦会逼出乱造 token） |
| R02 | css 硬编码色值（hex / `rgb(` / `rgba(`），剥 `/* */` 注释与 `var(--xxx, 兜底)` 后查；token 定义行（`--foo: #…`）与 `styles/` 目录豁免（**W 提醒档**，同 R08 口径——项目未建 token 层时不强拦） |
| R03 | tsx 内联 `style=` 硬编码色值（固定分类色板常量文件不在范围，非主题色不查） |
| R04 | antd 静态方法：行首锚定 import 从 antd 直导 `message`/`notification`（实例用法经 `App.useApp()`，不会这样导入；锚定排除注释里的示例 import）+ `Modal.confirm` 等大写静态调用（小写 `modal.confirm` 是 useApp 实例不报） |
| R05 | Snowflake ID 禁 `Number()`/`parseInt()`（19 位超 2^53 丢精度），id 直接当字符串用；`Number(width)` 等非 id 变量不误报 |
| R06 | `@reference "@/..."` 别名（PostCSS 层不解析 tsconfig 别名，dev server 起不来），须相对路径 |
| R07 | scoped css 类选择器须项目命名空间前缀全拼（`.ant-` 覆盖选择器豁免；`styles/` 全局层豁免）。**前缀从项目根 `.claude/react.yaml` 的 `css_prefix` 读（Python pyyaml，容错静默）；未配置则本规则整条跳过**——通用插件不硬编码项目前缀，团队仓配 `css_prefix: nexusops` 后行为同旧版 |
| R08 | css 布局尺寸硬编码 px（**W 提醒档**）：白名单属性法只查 padding/margin/inset/gap/width/height/top/right/bottom/left/font-size/border-radius，剥注释、豁免 `--` token 定义行与 `1px`/`0px`、`styles/` 豁免、`@media` 条件不误报（box-shadow 偏移不在白名单，shadow token 体系各项目不一） |

规则分两档：**B 红线**（exit 2 → stderr，Claude 当场修）/ **W 提醒**（additionalContext 注入，Claude 知悉可酌情处理）。判据——误报面大、依赖项目现状（token 层是否建立）或修复路径不确定的规则用 W，别用 B 逼出乱造 token；确定性高（antd 静态方法/`@reference` 别名）的才用 B。

## 项目配置（`.claude/react.yaml`，项目根，不进 git）

```yaml
css_prefix: nexusops   # scoped css 类前缀约定（R07）；缺省/解析失败 → R07 整条跳过
```

解析用 Python pyyaml（遵循 plugin-config 规范），文件不存在/语法错/字段缺失一律静默跳过，不报错。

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
- R07 的前缀走 `.claude/react.yaml` 的 `css_prefix`（未配置不查）；css 自定义变量前缀（`--<前缀>-*`）噪声大不进 lint，靠 skill + agent Grep。
- 色值规则精度取舍：ts 裸 hex 不查（固定分类色板常量文件是合法场景），只查 className 类名、css、内联 style 三处。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。

## 搭配推荐：代码智能 LSP（消费侧自装）

装官方 **typescript-lsp** 插件获得 TS/JSX 代码智能——跳转定义/引用查找/类型信息走 LSP，与 CRG 图谱互补（图谱管调用链/影响面结构查询，LSP 管精确符号定位）：

```
/plugin install typescript-lsp@claude-plugins-official
```

比插件自带 `.lsp.json` 稳（版本随官方插件维护、不自带 server 产物），本插件不捆绑、消费方按需安装。
