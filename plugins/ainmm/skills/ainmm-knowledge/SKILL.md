---
name: ainmm-knowledge
description: "项目知识库建设与整理：结构落点、内容写法、保鲜审计、检索协议、todo 与 memory 载体。当用户要「设计 docs 目录/知识库结构/建知识库/docs 迁移/知识库落位/写知识文档/什么该写 docs/知识放哪/SOP 怎么写/知识库审计/文档过期/保鲜/漂移/知识怎么查/按目录路由查文档/todo 怎么写/memory 怎么写/待办记哪/记忆存哪」时使用。"
user-invocable: false
---

# ainmm-knowledge —— 项目知识库建设与整理

项目落点的真相源是项目 `AGENTS.md`「目录结构」段与 `docs/README.md`；本 skill 只保留不能 CLI 化的语义判定。

## 开工顺序

1. 定位：读 `AGENTS.md` 目录段 / `docs/README.md` 知识地图，再用 `rg` 搜文件名或 frontmatter `description`。
2. 新建：`nexusops-knowledge docs new <type>`（不带 type 列出类型与落点）。文件名、文头、必备小节由 CLI 生成，不手写。
3. 校验：`nexusops-knowledge docs check [--type <type>]`；ERROR 清零再交付。
4. 保鲜：`nexusops-knowledge docs drift`（协议挂载文档）、`nexusops-knowledge freshness`（对象轴）、`nexusops-knowledge audit`（深度与指标）。

## 会话载体

- `.claude/todo/`：
  - `nexusops-knowledge todo new --slug <kebab>` 生成六段骨架。
  - `todo check` 校验命名与完成项残留。
- `.claude/memory/` + `MEMORY.md` 索引：
  - `memory init` 建空索引。
  - `memory new` 生成文头并补索引：
    ```bash
    memory new --slug <kebab> --description <摘要> --type <user|feedback|project|reference>
    ```
  - `memory check` 校验文头与索引一致性。

## 语义判定

| 场景 | reference |
| --- | --- |
| 审计 / 整理 / 补全：审计六维、深度契约、整理动作 | [audit.md](references/audit.md) |
| 写正文：什么该写、怎么写、回源 | [content.md](references/content.md) |
| 项目结构：多模块落位、需求流目录、AGENTS 目录段 | [structure.md](references/structure.md) |

## 硬约束

- 只写代码 / DDL / OpenAPI / CRG 推导不出的内容。要清单直接读源，不写、不生成替代文档。
- 断言带证据：结构性断言标 `file:line`，链路配 mermaid，推断显式标 `assumed` / `inferred` / `unknown`。
- `confirmed` 文档只给 diff，不直接覆盖。过期即删（git 兜底），不写墓碑句。
- 需求流文档（story / AC / 字段约束 / spec）的内容规约归 `product-design:product-design-method`。
- 需求流规约细节见其 `requirements-lifecycle` 节。本 skill 只管落点与格式校验。
