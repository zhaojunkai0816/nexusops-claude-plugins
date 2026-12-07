---
name: ui-states
description: 每个 feature 的 UI 状态契约标准：文件位置与命名、schema 版本、13 项 coverage 清单、校验规则、CLI 用法，以及设计 / 测试设计 / 开发 / 评审 / QA 的产消分工。
---

# UI 状态契约（per-feature）

> 契约是 feature 契约的机器可读伴生文件：按 screen 列出状态、触发条件、期望界面、节点锚点与流转，并用固定清单强制逐项表态。
> 它解决的是「agent 只写 happy path」：状态不是想起来才写，而是按清单填空、编码前校验。

> 字段 schema 见 [ui-states.schema.json](../schemas/ui-states.schema.json)，示例见 [ui-states.example.json](../examples/ui-states.example.json)。

## 一、组织与拆分

- 一个 feature 一份，同一 feature 下多个 story 共享。
- screen 太多（>8 个）或文件 >300 行，再按 screen 组拆子文件，不要一上来就拆。

## 二、schema 与版本

- 顶层字段：`schemaVersion` / `feature` / `stories`（可选）/ `source` / `screens`。
- `schemaVersion` 当前为 `1`。
- 字段、枚举、必填项以 schema 为唯一来源。
- 破坏性变更（删字段、改枚举、增加必填 coverage 项）必须升 `schemaVersion` 并保留旧 schema。
- 可选字段新增不升版本。
- `state` / `transition` 可选 `ac`：AC 编号数组（`<story>-ac<n>`，大小写不限），承载验收标准溯源；格式与归属校验见第四节。
- `$schema` 可选，填写 `urn:nexusops:ui-states:v1` 供编辑器识别。
- CLI 以本地 schema 为准。

## 三、coverage 清单（每个 screen 13 项）

每个 screen 必须写满 13 项。覆盖写 `covered` + 指向的状态 ID，不适用写 `n-a` + 理由，缺项即校验失败。

| 项                    | 覆盖什么                    | covered 状态的 kind |
| --------------------- | --------------------------- | ------------------- |
| `loading`             | 数据请求中                  | `loading`           |
| `empty`               | 数据为空                    | `empty`             |
| `no-match`            | 有筛选/搜索但无匹配         | `no-match`          |
| `error`               | 请求失败或业务错误          | `error`             |
| `permission`          | 无权限 / 只读               | `permission`        |
| `extreme`             | 超长、超多、0、最大值等边界 | `extreme`           |
| `disabled`            | 控件或操作禁用              | `disabled`          |
| `submitting`          | 提交中、防重复提交          | `submitting`        |
| `success`             | 提交或操作成功              | `success`           |
| `failure`             | 提交或操作失败              | `failure`           |
| `overlay-close`       | 弹窗取消 / Esc / 遮罩关闭   | `open` / `closed`   |
| `unsaved-leave`       | 未保存离开拦截              | `open` / `closed`   |
| `responsive-overflow` | 窄屏溢出、折行、降级        | 不限                |

- `n-a` 理由要写具体原因，不写「不涉及」三个字。
- 校验只保证非空，评审会看质量。
- `responsive-overflow` 不限定 kind，但要求状态里写清断点与降级方式。
- 单次会话的临时交互不直接写成通用状态，按 feature 确认后写入。

## 四、跨字段校验

- 每个 screen 有且仅有一个 `entry: true`。
- 入口状态的 kind 只能是 `default` / `success` / `open`。
- `empty` / `loading` / `error` / `permission` / `extreme` / `no-match` 状态可由数据条件直接进入，作为可达性检查的额外起点。
- 其余状态必须从入口或这些状态经流转到达。
- `to` 与 `toScreen` 二选一。
- `toState` 只能与 `toScreen` 一起用，流转目标必须存在。
- `source` 必须是项目根内的相对路径且文件存在，禁止绝对路径与逃出项目根。
- screen `route` 不得重复。
- `changeScope.locked` 不得重复。
- `annotations` 只校验非空，DOM 存在性由评审确认。
- `ac` 编号须匹配 `<story>-ac<n>`（AC 标记大小写不限，如 `iam-002-ac6` / `iam-002-AC6`），数组内不重复（忽略大小写），story 前缀属于顶层 `stories`（缺 `stories` 时跳过归属校验）。
- AC 编号只写进 `ac`：`expected` / `condition` / `effect` / `guard` / coverage `reason` / annotation `text` 里出现编号即校验失败，描述只写行为与理由。
- 顶部 `stories` 可选，用于追溯哪些 story 消费/更新本契约。
- 重复 story ID 报错。

## 五、CLI

脚本随 ui 插件分发，不需要拷进项目：

```bash
node "${CLAUDE_PLUGIN_ROOT}/skills/ui-states/scripts/ui-states.mjs" validate --states docs/spec/epic-<kebab>/feature-<kebab>/ui-states.json
node "${CLAUDE_PLUGIN_ROOT}/skills/ui-states/scripts/ui-states.mjs" report   --states docs/spec/epic-<kebab>/feature-<kebab>/ui-states.json
```

- `validate`：结构 / schemaVersion / source / 引用 / AC 编号与归属 / 可达性 / coverage 完整性 / coverage-kind 一致性。
- `report`：feature、screen、状态、流转、story 数、AC 引用数、coverage 数量与状态类型分布。
- `--json`：机器可读输出。
- 退出码：0 通过、1 校验失败、2 用法错误、3 读取 / 解析失败。

## 六、产消分工

- uiux-designer：按 feature 维护契约（新增/修改 screen 状态与流转、13 项 coverage）。
  - story 只声明涉及哪些 screen。
  - 契约内容交主会话落盘。
- qa-designer：测试设计门读取 feature 契约，校验当前 story 涉及的 screen/state 是否存在、coverage 是否完整。
  - 按状态与流转转用例。
  - 契约缺失或 `validate` 不过不进编码。
- director：测试设计门要求 feature 契约通过校验，并核对当前 story 的 screen 覆盖。
  - UI 视觉门按契约状态做覆盖审计。
- react / vue developer：按契约逐条实现当前 story 涉及的 screen 的状态与流转，交付前跑 `validate`。
- uiux-reviewer：视觉模式按契约逐状态审计覆盖，缺关键状态最高只到 CONDITIONAL_PASS。
- story 文档：AC / spec 引用契约的 screen/state ID，不复制状态表。
  - 只新增/修改自己涉及的 screen 条目。

## 七、变更流程

1. 设计变更先改 feature 契约，跑 `validate` 通过。
2. 开发按契约实现，评审与 QA 对照同一份契约。
3. 实现偏差退开发，规范歧义退设计澄清，澄清后同步契约与代码。
4. 增量设计用 `changeScope.locked` 声明本次不动的锚点，新增 story 只扩自己涉及的 screen，不重写整份契约。

## 八、v1 未建模范围

当前 v1 只覆盖单页面静态边界态。未建模：

- 多入口 / 深链
- roles / themes / breakpoints
- partial / offline / conflict / session-expired
- 异步超时与竞态
- 取消后恢复原状态
