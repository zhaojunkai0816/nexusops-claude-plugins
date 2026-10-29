# Memory 存放规范

> 本项目 memory 的唯一约定：**所有记忆存项目内 `.claude/memory/`，索引在根 `MEMORY.md`**（跟 repo 走、git 跟踪、团队共享、跨机器同步）。
> **不写全局** `~/.claude/projects/.../memory/`——那是 harness 默认路径，**本项目覆盖它**。符合 AINMM「仓库即真相源」。

## 存放位置

| 产物 | 位置 |
| --- | --- |
| 记忆正文（一条一文件） | `.claude/memory/<name>.md` |
| 索引（一行一条） | `MEMORY.md`（仓库根） |
| 结构化陷阱提炼 | 项目 `.claude/rules/known-bad-patterns.md`（initialize 填实，骨架取自本 skill 的 java/react/pytest/general.md） |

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

- **type**：`user`（用户画像/偏好）/ `feedback`（工作方式反馈）/ `project`（进行中工作、目标、约束）/ `reference`（外部资源指针）。
- 相对日期转绝对（"昨天" → "2026-07-15"）。
- 项目内文件引用用**相对项目根**路径（如 `src/main/java/...:42`），禁绝对路径——memory 跟 repo 走、跨机器同步，绝对路径换机器即死链。
- `[[name]]` 可 liberal 链接（未匹配也不报错，标记待写）。

## 写入时机

- **新踩坑**：**双写**——时序进 `.claude/memory/<name>.md`（+ 更新根 `MEMORY.md` 索引）+ 结构化提炼进 `known-bad-patterns.md`。
- **任务收尾学习事件提取（Self-Improving，SOP ⑧）**：按五类学习事件（verified 已验证 / refuted 被排除驳回 / insufficient 证据不足 / correction 用户纠正 / outdated 知识过时）过一遍会话——correction 与 refuted **全量**、verified 按判据；判据与落点见 `ainmm:ainmm-self-improving` skill（refuted 沉淀的是「为什么错」的反例知识，与下条「不保留已知错误的历史 memory」不冲突——过时事实才删除）。**含操作型沉淀**：重复多步流程（固定 ≥3 步、跨会话）记步骤清单与出现计数（type: project），≥3 次升维固化项目 skill/hook（固化判据见同 skill §5）。
- **重大架构/约定变更**：更新 memory + `AGENTS.md` 约定索引表。
- **memory 过时**：以**现状为准**——核对代码后修正或删除，并同步根 `MEMORY.md` 索引。不保留"已知错误"的历史 memory（它会误导）。

## 维护

- 一条 memory 一个事实，发现重复即合并。
- 删除/重命名 memory 时**同步改根 `MEMORY.md` 索引**。
- memory 是 point-in-time 观察；引用 `file:line` / 运行时行为前先核对当前代码。
- 索引可按主题分组（架构/后端约定/前端/测试/部署/Harness），便于扫读。

## 自检（写 memory 时）

- [ ] 写到 `.claude/memory/`（**不是全局** `~/.claude/...`）。
- [ ] frontmatter 三字段齐全（`name` / `description` / `metadata.type`）。
- [ ] 根 `MEMORY.md` 索引已加/更新对应行。
- [ ] 高频踩坑同时进了 `known-bad-patterns.md`。
- [ ] 项目内文件引用是相对项目根路径（无 `/Users/...` 类绝对路径）。
