# react 插件

React 前端编码方法论 skill + PostToolUse 红线 lint hook。跨项目通用（规则真相源在本插件 reference，不读项目本地 rules）。

## 组成

- **skills/**：react-coding-method（+ react-pitfalls / react-gates reference）；注释门由项目 `eslint-plugin-jsdoc` 在 Gate1 `pnpm lint` 机械强制。语义类规范（组件拆分、状态选型、性能、目录组织（pages/ + 共享层）……）靠 skill。
- **每批性能影响评估（硬约束）**：react-coding-method 的「性能影响评估」节——重渲染放大 / 列表与数据规模 / 请求瀑布 / 包体积四问必做并留结论；判定为「有」加载 `vercel-react-best-practices:react-best-practices` 逐条对照。量化验证（Lighthouse CI / bundle / React Profiler）查 `performance:web-performance-testing`。
- **hooks/**：PostToolUse lint——Edit/Write 落盘 `.tsx` / `.ts` / `.css` 后自动跑机械可查的死规则：B 红线把清单反馈给 Claude 即时修复（exit 2，非阻塞，编辑已落盘），W 提醒经 `additionalContext` 注入。规则在 `hooks/scripts/lint.py`（Python 引擎 + `RULES` 注册表），依赖 python3/python/py 解析链；**Claude Code 与 ZCode 共用 PostToolUse**（ZCode 侧红线降级 additionalContext，检查结果不丢）。**格式化/通用 lint 归 L2 项目门禁（eslint + prettier + eslint-plugin-jsdoc）；本 hook 只做项目约定与快速投影；Uncle Bob 三件套等度量归 `autotest:quality-metrics`（L3 周期跑）**，分层见 [docs/references/lint-rules.md](../../docs/references/lint-rules.md)。
- **Stop 收尾复查 + 状态与失败模式**：Stop hook（`hooks/scripts/react-stop-review.py`）轮次结束时对 git 工作区未提交改动（含未跟踪文件）跑同一套引擎——有 B 红线 → `decision: block` 续跑一轮修复（`stop_hook_active` 护栏 + ZCode 连续 3 次续跑上限双防循环，复查器自身失败静默不锁会话）；仅 W → additionalContext。每次 hook 运行原子写状态 `.claude/hook-status/react-post-lint.json` / `react-stop-review.json`（文件名含插件与 hook，本机文件建议项目 gitignore，直接查看）。`REACT_LINT_FAILURE_MODE=open|strict`（project.local，默认 open=引擎基础设施异常静默放行；strict 给明确原因后按工具语义拦截；**命中规则的拦截不受此开关影响**）。生成物 `.min.js/.min.css/.map` 不审。

## lint 规则（lint.py 注册表）

| 规则 ID | 码 | 规则 |
| --- | --- | --- |
| react-tailwind-native-color | R01 | Tailwind 原生色阶类（`bg-blue-500` 等）与任意值色类（`text-[#fff]`），ts/tsx，须走语义 token（`bg-primary` / `text-fg` / `border-line`）（**B 红线**——语义 token 层是项目标准，未建先建） |
| react-hardcoded-color-css | R02 | css 硬编码色值（hex / `rgb(` / `rgba(`），剥 `/* */` 注释与 `var(--xxx, 兜底)` 后查；token 定义行（`--foo: #…`）与 `styles/` 目录豁免（**B 红线**，同 R01——语义 token 层是项目标准） |
| react-inline-style-color | R03 | tsx 内联 `style=` 硬编码色值（固定分类色板常量文件不在范围，非主题色不查） |
| react-antd-static-method | R04 | antd 静态方法：行首锚定 import 从 antd 直导 `message`/`notification`（实例用法经 `App.useApp()`，不会这样导入；锚定排除注释里的示例 import）+ `Modal.confirm` 等大写静态调用（小写 `modal.confirm` 是 useApp 实例不报） |
| react-number-parse-id | R05 | Snowflake ID 禁 `Number()`/`parseInt()`（19 位超 2^53 丢精度），id 直接当字符串用；`Number(width)` 等非 id 变量不误报 |
| react-reference-alias | R06 | `@reference "@/..."` 别名（PostCSS 层不解析 tsconfig 别名，dev server 起不来），须相对路径 |
| react-scoped-css-prefix | R07 | scoped css 类选择器须项目命名空间前缀全拼（`.ant-` 覆盖选择器豁免；`styles/` 全局层豁免）。**前缀从项目根 `.claude/react.yaml` 的 `css_prefix` 读；未配置 → B 档提示先补配置（fail-closed，标准不可被「不写配置」绕过）** |
| react-hardcoded-px-css | R08 | css 布局尺寸硬编码 px（**W 提醒档**）：白名单属性法只查 padding/margin/inset/gap/width/height/top/right/bottom/left/font-size/border-radius，剥注释、豁免 `--` token 定义行与 `1px`/`0px`、`styles/` 豁免、`@media` 条件不误报（box-shadow 偏移不在白名单，shadow token 体系各项目不一） |

规则 ID 全局唯一（`react-<规则名>`），输出与代码注释都用它；实现见 `hooks/scripts/lint.py` 的 `rule_r*` 函数与 `RULES` 注册表；全量登记见 [docs/references/lint-rules.md](../../docs/references/lint-rules.md)。短码 Rxx 只作插件内索引。

规则分两档：**B 红线**（exit 2 → stderr，Claude 当场修）/ **W 提醒**（additionalContext 注入，Claude 知悉可酌情处理）。判据——**B 用于确定性标准**（token/命名/别名等，缺 token 层就建、存量改到即迁）；**W 只用于检测本身是启发式、B 会必然误报**的规则（R08 的 px 合法形态无法机械区分），不因「项目现状/存量面大」降档。

## 项目配置（`.claude/react.yaml`，项目根，随项目提交共享）

```yaml
css_prefix: nexusops   # scoped css 类前缀约定（R07）；缺失/解析失败 → R07 报 B 提示补配置
```

解析用 Python pyyaml（遵循 plugin-config 规范）。**fail-closed**：文件不存在/语法错/字段缺失时 R07 报 B 提示先补配置，不静默跳过——标准不可被「不写配置」绕过。该文件是代码规范配置（无凭据/环境路径），应随项目提交，团队共享同一前缀。

## 新增规则

在 `hooks/scripts/lint.py` 写 `rule_<name>(path, lines, text)` 函数（docstring 写清：检什么/为什么/怎么修），再到 `RULES` 加一行：

```python
Rule("react-<规则名>", "R<NN>", "B", (".tsx",), rule_<name>)
```

同步三处：规则函数、`RULES` 注册表、[docs/references/lint-rules.md](../../docs/references/lint-rules.md) 登记表；加一条 pytest 用例锁误报边界。不需要新增文件，引擎自动发现。

## 手动全量扫描

```bash
bash <插件目录>/hooks/scripts/react-lint.sh <file.tsx|.ts|.css | dir>
```

退出码 0=干净或仅提醒（W）、1=有红线（B）违规；输出 `file:line: [规则 ID] 提示`。目录递归自动跳过 `node_modules/` / `.umi/` / `.umi-production/` / `dist/` 等。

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
