---
description: 项目初始化（手动触发）——新项目落工程骨架 + 建 AI 上下文与协作规范；已有项目只建上下文。骨架按 project:project-scaffold，上下文派 @ainmm:init 执行；入口负责用户确认与门控。只初始化，不写业务代码。
argument-hint: '<项目名或一段说明，如：新建一个 Java + React 电商项目；已有项目可加一句「只建上下文」>'
allowed-tools: Agent, Skill, Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion
---

# /project:new —— 项目初始化（骨架 + 上下文）

## 1. 判定新 / 旧项目

- 项目根已有构建文件（`pom.xml` / `build.gradle` / `package.json` / `pyproject.toml` / `go.mod` 等）或非空源码目录 → 已有项目。
- 空目录 / 无构建文件 → 新项目。

## 2. 骨架（仅新项目 / 用户确认重建）

- **新项目**：用 Skill 工具加载 `project:project-scaffold`（MANDATORY），执行「一、新建」全流程——其 AskUserQuestion 确认步骤照常，不裁剪（禁瞎猜栈、禁默认暗落版本）。
- **已有项目**：AskUserQuestion 问「是否仍按新建重建骨架」（默认否）；否 → 跳过，只建上下文。
- 只要骨架、不建上下文 → 明确告知可只用 `project:project-scaffold`「一、新建」；本命令默认两者都做。

## 3. 上下文：两阶段派 `ainmm:init`

- **阶段一（扫描 / 提案）**：用 Agent 工具派 `ainmm:init`，传项目根 + 新/旧项目 + 骨架是否已落 + 任务「只扫描，返回装配方案与待决策项，不写盘」。
- **阶段二（确认 / 执行）**：主会话用 AskUserQuestion 收齐决策——版本模块 / 知识库结构 / CRG 接入 / 覆盖策略 / 插件子集（单次 ≤4 题，超了分批）。再派 `ainmm:init`，传项目根 + 阶段一装配方案 / 现状摘要 + 决策清单 + 任务「按决策执行并返回报告」。
- 阶段二返回「待确认」项 → 主会话问清后补派一次；仍缺的列为遗留，不阻塞其余产物。

## 4. 汇总

- 给报告：骨架结果 + 上下文文件清单（生成 / 跳过）+ 装配方案 + 待确认 / 遗留 + 下一步（`/ainmm:update`、`/agile-dev:director`）。
- 边界：骨架只含基础设施 / 必配基础组件 / 健康检查，禁业务代码；上下文不覆盖既有 AGENTS.md / docs / rules（决策授权覆盖除外）；不碰业务源码。