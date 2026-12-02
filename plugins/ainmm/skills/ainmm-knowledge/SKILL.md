---
name: ainmm-knowledge
description: "项目知识库建设与整理：结构与落点（建 docs 根/按需建目录/迁移/需求流落点/AGENTS.md 目录段）、内容写法（沉淀判断/载体分流/正文结构/知识地图/SOP/ADR/回源）、保鲜审计（漂移/深度契约/审计六维/验收）、技术债台账、检索协议。当用户要「设计 docs 目录/知识库结构/建知识库/docs 迁移/知识库落位/写知识文档/什么该写 docs/知识放哪/SOP 怎么写/知识库审计/文档过期/保鲜/漂移/技术债台账/债务编号与偿还/知识怎么查/按索引查文档」时使用。"
user-invocable: false
---

# ainmm-knowledge —— 项目知识库建设与整理

一份知识库方法论，覆盖五类工作流。按当前任务读对应 reference 全文（本页只做路由与共享约定，不复述细节）。

## 工作流路由

| 工作流 | 何时读 | reference |
| --- | --- | --- |
| 结构与落点 | 初始化建 `docs/` 根、按需建目录、需求流目录落点、AGENTS.md 目录段、docs/README 骨架 | [structure.md](references/structure.md) |
| 内容写法 | 什么该沉淀、载体分流、正文结构与可读性、知识地图、SOP/ADR/契约写法、回源 | [content.md](references/content.md) |
| 保鲜与审计 | 过期与漂移、深度契约、审计六维、验收记分卡 | [audit.md](references/audit.md) |
| 技术债台账 | 准入判据、编号与代码标记、详情 + 索引、偿还闭环、复审 | [debt.md](references/debt.md) |
| 检索协议 | 按意图定位目录、沿索引收敛、一跳读源 | [retrieval.md](references/retrieval.md) |

## 模板与脚手架

- 建根：`knowledge-scaffold.py init` 建 `docs/` 与唯一入口 `docs/README.md`。
- 建目录：`knowledge-scaffold.py add <类型>` 按需建目录，不建目录 README。
- 生成文件：`knowledge-scaffold.py template adr <路径>` 与 `template debt <路径>`。
- 骨架真相源：根 README 由脚本产出，不凭记忆重打。目录定位统一在根 README。
- 文件模板 ADR：[adr-template.md](references/adr-template.md)。
- 文件模板债务：[debt-template.md](references/debt-template.md)。

## 共享约定

- 落点真相源：目录结构以项目 `AGENTS.md`「目录结构」段为准，不另造影子约定。
- 保鲜协议：知识文档挂 frontmatter `source_files` / `anchor_commit`，供确定性审计（详见 audit.md）。
- 命令编排：`/ainmm:organize` 整理、`/ainmm:audit` 体检、`/ainmm:curate` 治理，都编排本 skill 的判定。
- 语义复核由子代理读正文 + 一跳引用，不替代确定性检查。
- 确定性工具（插件 `scripts/`，`${CLAUDE_PLUGIN_ROOT}` 定位）：
  - `knowledge-scaffold.py`：建 docs 根、按需目录、ADR 与债务骨架。
  - `nexusops-knowledge docs`：目录索引生成（index）/ 规范检查（check）/ 保鲜漂移（drift）。
  - `nexusops-knowledge audit`：审计指标。
  - `nexusops-knowledge freshness`：对象轴新鲜度。
  - `nexusops-knowledge scan`：生命周期扫描。
  - `job-ledger.py`：整理 / curate 续跑账本。
- 配置：`nexusops.knowledge` 段 schema 见 `project.example.yaml`，读取见 `/ainmm:organize`。
