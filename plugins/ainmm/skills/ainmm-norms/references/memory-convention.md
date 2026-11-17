# Memory 存放规范

> 本项目 memory 的唯一约定：**memory 是本地个人工作记忆——正文存 `.claude/memory/`，索引在根 `MEMORY.md`，两者都进 `.gitignore`**（不跟 repo 走、不团队共享、跨机器不同步）。**团队级知识不进 memory**，按下方分流判据落归属载体。
> **不写全局** `~/.claude/projects/.../memory/`——那是 harness 默认路径，本项目把记忆收在项目目录内（同样只在本机），随项目目录找得到。

## 为什么本地（不进 git）

记忆是 point-in-time 的个人会话经验：任务状态、未 push 批次、取证线索、个人偏好、工作方式反馈——每台机器各自演进。git 跟踪只会带来三样坏东西：队友拿到过时的个人状态、`MEMORY.md` 索引合并冲突、个人视角被固化成「团队真相」。团队级知识有各自的归属载体（下表），不需要 memory 当容器。

## 分流判据（写 memory 前先过——防两头污染）

**团队知识判据 = 知识库准入三判据**（长期有效 / 代码表达不了 / 唯一真相源）：**三条全过 → 落归属载体，不进 memory**：

| 内容形态 | 归属载体（团队共享，进 git） |
| --- | --- |
| 陷阱/反例判例 | `.claude/rules/known-bad-patterns.md`（红线精选）+ `.claude/pitfalls/<stack>-pitfalls.md`（完整清单） |
| 架构/横切裁定 | `docs/decisions/` ADR |
| 业务规则/不变式 | `docs/domain/` |
| 机制/算法详设 | `docs/architecture/<子系统>/<主题>.md` |
| 契约语义 | `docs/services/`（或项目知识地图声明的等价载体） |
| 项目约定/协作机制 | `AGENTS.md` + `.claude/rules/` 机制 rules |

- **用户纠正（correction）含团队级约定时**（「本项目以后都禁 X」这类）——落 rules / AGENTS.md / pitfalls 团队载体；memory 至多留一条 type: feedback 的个人提醒 + 指针（本地记忆不跨机器，只靠它团队会丢这条纠正）。
- memory 里命中团队知识的内容，**迁移到归属载体后只留 type: reference 指针**（指向 docs/rules 文件），不重抄内容。

**不过三判据的（或过了但纯过程态）→ memory**：任务状态、未 push 批次台账、待确认点、取证线索（「下次先查什么」）、个人偏好/工作方式反馈、重复操作步骤与计数（待升维，见 `ainmm:ainmm-self-improving` skill §5）。

## 存放位置

| 产物 | 位置 |
| --- | --- |
| 记忆正文（一条一文件） | `.claude/memory/<name>.md` |
| 索引（一行一条） | `MEMORY.md`（仓库根，**本地**） |
| `.gitignore` 两行（缺即漂移，机械补） | `.claude/memory/` + `MEMORY.md` |
| 结构化陷阱提炼 | `.claude/rules/known-bad-patterns.md`（团队载体，进 git） |

## 文件格式

```markdown
---
name: <kebab-case-slug>
description: <一行摘要——recall 时判断相关性>
metadata:
  type: user | feedback | project | reference
---

<事实本身；feedback/project 类型后跟 **Why:** 与 **How to apply:** 行。用 [[other-name]] 关联相关 memory。>
```

- **type**：`user`（用户画像/偏好）/ `feedback`（工作方式反馈）/ `project`（进行中工作、目标、约束）/ `reference`（指向团队载体或外部资源的指针）。
- 相对日期转绝对（"昨天" → "2026-07-15"）。
- 项目内文件引用用**相对项目根**路径（如 `src/main/java/...:42`），禁绝对路径——memory 虽本地，也守同一线（换机器/移动目录不死链、不泄露本机结构）；**本机绝对路径等私有信息不写进任何记忆正文**（归 `project.local.yaml` 的 KEY）；真实人名只在知识载体按职责字段记录（SOP `metadata.owner`；作者与决策人交给 git），不散落在记忆里。
- `[[name]]` 可 liberal 链接（未匹配也不报错，标记待写）。

## 写入时机

- **新踩坑**：**分流落位**——结构化判例进 `known-bad-patterns.md` / `.claude/pitfalls/`（团队真相源，`❌ 错误 → ✅ 正确 → 为什么`）；时序细节/取证线索按需进 memory。
- **任务收尾学习事件提取（Self-Improving，SOP ⑧）**：按五类学习事件（verified / refuted / insufficient / correction / outdated）过一遍会话，**先过上方分流判据再落位**——团队级判例/约定进归属载体，个人工作态进 memory；判据与升维见 `ainmm:ainmm-self-improving` skill。**含操作型沉淀**：重复多步流程（固定 ≥3 步、跨会话）记步骤清单与出现计数（type: project），≥3 次升维固化项目 skill/hook。
- **重大架构/约定变更**：更新 `AGENTS.md` 约定索引表 + `docs/decisions/` ADR（团队载体）；memory 至多留指针。
- **memory 过时**：以**现状为准**——核对代码后修正或删除，并同步根 `MEMORY.md` 索引。不保留"已知错误"的历史 memory（它会误导）。

## 维护

- 一条 memory 一个事实，发现重复即合并。
- 删除/重命名 memory 时**同步改根 `MEMORY.md` 索引**。
- memory 是 point-in-time 观察；引用 `file:line` / 运行时行为前先核对当前代码。
- 索引可按主题分组（架构/后端约定/前端/测试/部署/Harness），便于扫读。
- **memory 也不留墓碑**：完成的待办删条目（不留「XX 已完成」挂置）；迁移的知识迁到归属载体后删源条目只留 `type: reference` 指针——memory 只写现状事实，不写变更史。
- `/ainmm:update` 的 memory 类对账含两项本地化专属检查：`.gitignore` 两行在位；团队知识误入 memory 的迁移清单。

## 自检（写 memory 时）

- [ ] 写到 `.claude/memory/`（**不是全局** `~/.claude/...`）。
- [ ] 内容是**个人工作态**——团队级知识已按分流判据落归属载体（memory 至多留指针）。
- [ ] frontmatter 三字段齐全（`name` / `description` / `metadata.type`）。
- [ ] 根 `MEMORY.md` 索引已加/更新对应行。
- [ ] `.gitignore` 含 `.claude/memory/` 与 `MEMORY.md` 两行。
- [ ] 团队级踩坑已进 `known-bad-patterns.md`（不只进 memory）。
- [ ] 项目内文件引用是相对项目根路径（无 `/Users/...` 类绝对路径、无真实人名）。
