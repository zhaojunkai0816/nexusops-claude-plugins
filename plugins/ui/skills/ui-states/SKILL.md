---
name: ui-states
description: UI 状态契约方法论与校验：每个 feature 一份 ui-states.json，列页面状态、触发条件、期望界面、节点锚点与状态流转，并用 13 项 coverage 强制逐项表态。当用户要「UI 状态契约、ui-states.json、页面状态清单、状态流转、空态/加载/错误/权限态、弹窗状态、防重复提交、UI 交付门」时使用。不要用于：设计规格与视觉评审（不归本 skill）、设计令牌与设计红线（ui:design-system）、测试用例设计（autotest:test-design）。
user-invocable: false
---

# ui-states —— UI 状态契约

> 契约是 feature 交付设计的机器可读伴生文件：一个 feature 一份 `ui-states.json`，与 feature spec 同目录（`docs/spec/epic-<kebab>/feature-<kebab>/ui-states.json`）；spec 未定稿时先落 `.claude/specs/<specId>/ui-states.json` 草稿，定稿移入 `docs/spec`，不留第二份。
> 契约是状态清单的唯一结构化载体；spec 状态表与 TEST-DESIGN 状态矩阵只引用 screen/state ID，不复制。

## 一、文件与校验

- **字段与方法论全文**：[references/ui-states.md](references/ui-states.md)。
- **Schema（枚举 / 字段名 / ID 规则唯一来源）**：[schemas/ui-states.schema.json](../schemas/ui-states.schema.json)。
- **示例**：[examples/ui-states.example.json](../examples/ui-states.example.json)。
- **校验命令**（`${CLAUDE_PLUGIN_ROOT}` 指 ui 插件根）：
  ```bash
  node "${CLAUDE_PLUGIN_ROOT}/skills/ui-states/scripts/ui-states.mjs" validate --states <契约路径>
  node "${CLAUDE_PLUGIN_ROOT}/skills/ui-states/scripts/ui-states.mjs" report   --states <契约路径>
  ```

## 二、13 项 coverage（每项必须表态）

`loading` / `empty` / `no-match` / `error` / `permission` / `extreme` / `disabled` / `submitting` / `success` / `failure` / `overlay-close` / `unsaved-leave` / `responsive-overflow`。

- `covered` → 指向状态 ID；`n-a` → 写具体理由（不适用不能空着）。
- 缺项、悬空引用、不可达状态、coverage 类型不符均校验失败。

## 三、产消分工

- **设计角色**：按 feature 维护契约内容（页面/状态/锚点/条件/期望/kind、流转、批注、coverage）。
- **测试设计角色**：编码前校验契约，覆盖审计与测试设计状态矩阵对账。
- **开发角色**：按契约逐条实现当前 story 涉及的 screen/state 与流转；偏离回报，不静默改语义。
- **评审角色**：按契约逐状态/逐流转审计，缺状态或流转按「未覆盖」降判定。

## 四、依赖

UI 交付的硬门依赖本 skill。使用方启用 `ui` 插件后加载本 skill；缺 `ui` 时停在门禁前，提示补装，不静默跳过校验。