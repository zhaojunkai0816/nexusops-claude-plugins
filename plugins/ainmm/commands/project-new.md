---
description: 项目初始化（手动触发）——新项目落工程骨架 + 建 AI 上下文与协作规范；已有项目只建上下文。骨架按 ainmm:project-scaffold，上下文直接加载 ainmm:project-harness 执行；入口负责用户确认与门控。只初始化，不写业务代码。
argument-hint: '<项目名或一段说明，如：新建一个 Java + React 电商项目；已有项目可加一句「只建上下文」>'
allowed-tools: Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
---

# /ainmm:project-new —— 项目初始化（骨架 + 上下文）

进度跟踪：开工先用 TodoWrite 按阶段建任务清单：判定 → 骨架 → 上下文 → 汇总，进入置 in_progress、完成置 completed。

## 1. 判定新 / 旧项目

- 项目根已有构建文件（`pom.xml` / `build.gradle` / `package.json` / `pyproject.toml` / `go.mod` 等）或非空源码目录 → 已有项目。
- 空目录 / 无构建文件 → 新项目。

## 2. 骨架（仅新项目 / 用户确认重建）

- 新项目：用 Skill 工具加载 `ainmm:project-scaffold`（MANDATORY），执行「一、新建」全流程：其 AskUserQuestion 确认步骤照常，不裁剪（禁瞎猜栈、禁默认暗落版本）。
- 已有项目：AskUserQuestion 问「是否仍按新建重建骨架」（默认否）；否 → 跳过，只建上下文。
- 只要骨架、不建上下文 → 明确告知可只用 `ainmm:project-scaffold`「一、新建」；本命令默认两者都做。

## 3. 上下文：加载 `ainmm:project-harness`

- 已有项目也可直接跑 `/ainmm:harness-init`（与本命令上下文阶段同款流程，免骨架判定）。

- 用 Skill 工具加载 `ainmm:project-harness`（MANDATORY），传项目根 + 新/旧项目 + 骨架是否已落 + 用户原始描述。
  - 扫描、AskUserQuestion 收决策、按决策落盘都由该 skill 在主会话完成（入口不代替它提问）。
- 用户明确「只扫描 / 先看方案」→ 让 skill 按「扫描模式」只出装配方案，不写盘。
- 返回「待确认」项 → 主会话问清后让 skill 按「执行模式」补跑；仍缺的列为遗留，不阻塞其余产物。

## 4. 汇总

- 给报告：骨架结果 + 上下文文件清单（生成 / 跳过）+ 装配方案 + 待确认 / 遗留 + 下一步（`/ainmm:harness-update`、`/agile-dev:director`）。
- 边界：骨架只含基础设施 / 必配基础组件 / 健康检查，禁业务代码；上下文不覆盖既有 AGENTS.md / docs / rules（决策授权覆盖除外）；不碰业务源码。
