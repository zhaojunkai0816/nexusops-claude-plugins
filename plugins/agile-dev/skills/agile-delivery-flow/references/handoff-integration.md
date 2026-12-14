# handoff 集成（条件性细节）

> 只在准备交接或判断要不要无人值守续做时读。主流程在 SKILL「上下文预算」节。

## 边界

- guardian 管 handoff 生命周期；agile-dev 管 `delivery.json`。agile-dev 只消费现有 `delivery` 字段，不改 guardian 的模板、脚本、提示词与默认值。
- 方向单向：handoff `delivery` 指向交付目录；`delivery.json` 不存 handoff 指针，也不存 handoff 状态。

## 默认：手动交接

1. `delivery_state.py handoff <directory>` 拿 `delivery` 字段与 `Next move`。
2. `/guardian:handoff` 写交接，frontmatter 填 `delivery: <directory>`。
3. 正文只写 `What is ruled out` / `Next move` / `Do not`；不复制状态、门控、提交。
4. 停下，给用户 `/agile-dev:director 继续 <directory>`。
5. 不调用 `handoff.sh spawn`。

## 无人值守（显式 opt-in）

- 开启：用户设项目 `project.yaml` 的 `nexusops.env.HANDOFF_AUTOSPAWN: "1"`，或手动 `handoff.sh spawn <file>`。模型不得自行决定。
- 前置：交付边界清楚、预算/代数上限已设、子会话有工作区权限、敏感确认与用户拍板点不会被跳过。
- 子会话顺序：先读 handoff 的排除项与下一步，再跑 `/agile-dev:status <directory>` 读 `delivery.json`，从第一个未完成工作项继续。
- 命中即停：敏感改动二次确认、需要用户拍板、3 轮返工、代数/预算上限、状态冲突无法用 git 判定。

## 权威顺序

- 交付内容以 `INTENT / PLAN / DESIGN / DECISIONS / SUMMARY` 为准；执行状态以 `delivery.json` 为准；会话叙事以 handoff 为准。
- 冲突时先按 `delivery.json` 恢复执行状态，再删 handoff 里过时的状态句，不反向覆盖核心文档或账本。
- 交付状态 `in_progress/blocked/done` 与会话状态 `active/blocked/done/superseded` 不自动互改。

## 记录落点

| 事实 | 载体 | 入库 |
| --- | --- | --- |
| 交付/工作项状态、门控、提交、凭证 | `delivery.json` | 是 |
| 会话排除项、下一步、禁止动作 | handoff 正文 | 否 |
| handoff 属于哪张卡 | handoff `delivery` 字段 | 否 |
| 交接/拉起/认领事件 | `.claude/logs/handoff/<delivery>/events.jsonl` | 否 |
| 无人值守开关 | `project.yaml` 的 `nexusops.env.HANDOFF_AUTOSPAWN` | 是 |
| 「经过 N 次交接」叙事 | `SUMMARY.md` / `DECISIONS.md` 一行 | 是，可选 |

查看某张卡的交接：`delivery_state.py show <directory>` 只读扫描，不落盘。

## 不做

- 不把 handoff 写进 `delivery.json`（本地 gitignore 文件，写进 tracked JSON 就是死指针）。
- 不把状态抄进 handoff 正文。
- 不让模型自行 spawn。
