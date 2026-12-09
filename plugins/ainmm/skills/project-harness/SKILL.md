---
name: project-harness
description: "用户要「设计/审计项目 harness、定验证门禁、生成机制 rules、陷阱清单布局、上下文载体分层、插件启用、初始化/增量同步/质量优化 harness」时加载。我们自研的项目 harness 方法论（门禁 / 规则填实 / 陷阱 / 模板 / 同步 / 优化）。"
user-invocable: false
---

# project-harness —— 我们自研的项目 harness 方法论

本 skill 承载项目 harness 的方法论与可复制口径：上下文载体分层、验证门禁、机制 rules 生成、陷阱清单、插件启用、提交溯源、CRG 接入，以及增量同步与质量优化。执行步骤交给三个 command（`/ainmm:harness-init`、`/ainmm:harness-update`、`/ainmm:harness-optimize`）。

> 原 AINMM 方法论不在本篇：成熟度 `ainmm:ainmm-guide`、协作契约与上下文分层 `ainmm:ainmm-norms`、知识库 `ainmm:ainmm-knowledge`、学习闭环 `ainmm:ainmm-self-improving`、观测 `ainmm:ainmm-observation`。本篇是我们自研的工程 harness 层。

## 一、harness 的组成

消费项目的 harness 分五层，各层载体与落点：

- 常驻上下文：`AGENTS.md`（地图）、`.claude/rules/`（约束）、`MEMORY.md`（本地记忆）。
- 按需知识：`docs/` 知识库、`.claude/pitfalls/` 完整陷阱清单。
- 门禁：Gate0-3 验证门 + 提交溯源 + 版本门。
- 接入：插件启用、CRG 图谱、观测台账。
- 项目组件：项目自己的 skill / command / agent。

## 二、初始化（执行者 `/ainmm:harness-init`）

- 装配决策：Q1 知识库 / Q2 版本模块 / Q3 CRG / Q4 提交溯源 / Q5 分支保护 / Q6 规则预设，信号与默认见 [assembly-decisions](references/assembly-decisions.md)。
- 插件启用矩阵与钩子只读配置：见 [plugin-enablement](references/plugin-enablement.md)。
- 机制 rules 生成（verification-gates / versioning / known-bad-patterns / pitfalls / collaboration-contract 的填实）：见 [rules-generation](references/rules-generation.md)。
- 验证门禁底稿（Gate0-3 门序与各栈命令形态）：见 [verification-gates](references/verification-gates.md)。
- 陷阱清单底稿：`references/pitfalls/`，按栈取用。
- 模板：`references/templates/`（AGENTS.md / project.example.yaml / project-workspace）。
- Gate0 转发 hook 模板：[commit-msg](references/templates/githooks/commit-msg.tmpl)、[post-commit](references/templates/githooks/post-commit.tmpl)、[pre-commit](references/templates/githooks/pre-commit.tmpl)。
- 机器私有与配置载体：`project.yaml` / `project.local.yaml` / `project.example.yaml`（字段真相源见项目配置规范）。
- CRG 接入：见 [crg-integration](references/crg-integration.md)。

## 三、增量同步（执行者 `/ainmm:harness-update`）

按类别分文件，各只承载一类工作流：

- memory / 学习沉淀：[update-memory](references/update-memory.md)
- rules 与退役契约：[update-rules](references/update-rules.md)
- docs 结构与保鲜：[update-docs](references/update-docs.md)
- CRG / 观测 / workspace / 配置：[update-integrations](references/update-integrations.md)
- AGENTS / 路径 / 脚本 / 骨架 / 项目组件：[update-project-map](references/update-project-map.md)

## 四、质量优化（执行者 `/ainmm:harness-optimize`）

盘点全部 harness 资产（常驻上下文 / skills / commands / agents / docs / hooks / 集成），静态质量审查 + 成本与使用证据，出分级方案。审查器 agent：`ainmm:harness-scanner`、`ainmm:harness-context-auditor`、`ainmm:harness-knowledge-auditor`、`ainmm:harness-component-auditor`。

## 五、脚本

- `scripts/templates.py`：模板列出 / 复制 / 占位符校验。
- `scripts/validate.py`：产物结构校验（AGENTS / workspace / config）。
- `scripts/install-git-hooks.py`：Gate0 提交门脚本安装。

## 红线

- 方法论与执行分离：本 skill 只放设计与口径，执行步骤归 `/ainmm:harness-init`、`/ainmm:harness-update`、`/ainmm:harness-optimize`。
- 不复制原 AINMM 方法论（norms / guide / knowledge），需要时用完整 `ainmm:xxx` 引用。
- 消费项目侧机制规则命令一律走 `scripts/` 薄入口，不写裸命令。
