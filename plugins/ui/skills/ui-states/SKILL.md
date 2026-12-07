---
name: ui-states
description: "UI 状态契约方法论与校验：每个 feature 一份 ui-states.json，列页面状态、触发条件、期望界面、节点锚点与状态流转，并用 13 项 coverage 强制逐项表态。当用户要「UI 状态契约、ui-states.json、页面状态清单、状态流转、空态/加载/错误/权限态、弹窗状态、防重复提交、UI 交付门」时使用。"
user-invocable: false
---

# ui-states —— UI 状态契约

> 契约是 feature 契约的机器可读伴生文件，一个 feature 一份 `ui-states.json`。
> 定稿与 feature 基线同目录：`docs/spec/epic-<kebab>/feature-<kebab>/ui-states.json`。
> spec 未定稿时先落调用方指定位置草稿，定稿移入 `docs/spec`，不留第二份。
> 契约是状态清单的唯一结构化载体，spec 状态表与 TEST-DESIGN 状态矩阵只引用 screen/state ID，不复制。
> 状态与流转用可选 `ac` 数组挂 AC 溯源，`expected` 只写界面行为，不写 AC 编号。

## 一、文件与校验

- 字段与方法论全文：[references/ui-states.md](references/ui-states.md)。
- Schema（枚举 / 字段名 / ID 规则唯一来源）：[ui-states.schema.json](schemas/ui-states.schema.json)。
- 示例：[examples/ui-states.example.json](examples/ui-states.example.json)。
- 校验命令（`${CLAUDE_PLUGIN_ROOT}` 指 ui 插件根）：
  ```bash
  node "${CLAUDE_PLUGIN_ROOT}/skills/ui-states/scripts/ui-states.mjs" validate --states <契约路径>
  node "${CLAUDE_PLUGIN_ROOT}/skills/ui-states/scripts/ui-states.mjs" report   --states <契约路径>
  ```

## 二、13 项 coverage（每项必须表态）

`loading` / `empty` / `no-match` / `error` / `permission` / `extreme` / `disabled` / `submitting` / `success` / `failure` / `overlay-close` / `unsaved-leave` / `responsive-overflow`。

- `covered` 指向状态 ID。
- `n-a` 写具体理由，不适用不能空着。
- 缺项、悬空引用、不可达状态、coverage 类型不符均校验失败。
