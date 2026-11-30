---
name: ainmm-knowledge
description: "项目知识库建设与整理：结构与落点（规范目录/选组/迁移/需求流落点/AGENTS.md 目录段）、内容写法（沉淀判断/载体分流/正文结构/知识地图/SOP/ADR/回源）、保鲜审计（漂移/深度契约/审计六维/验收）、技术债台账、检索协议。当用户要「设计 docs 目录/知识库结构/docs 迁移/知识库落位/写知识文档/什么该写 docs/知识放哪/SOP 怎么写/知识库审计/文档过期/保鲜/漂移/技术债台账/债务编号与偿还/知识怎么查/按索引查文档」时使用。"
user-invocable: false
---

# ainmm-knowledge —— 项目知识库建设与整理

一份知识库方法论，覆盖五类工作流。按当前任务读对应 reference 全文（本页只做路由与共享约定，不复述细节）。

## 工作流路由

| 工作流 | 何时读 | reference |
| --- | --- | --- |
| 结构与落点 | 设计/迁移 `docs/` 目录、按需选组、需求流目录落点、AGENTS.md 目录段、docs/README 骨架 | [structure.md](references/structure.md) |
| 内容写法 | 什么该沉淀、载体分流、正文结构与可读性、知识地图、SOP/ADR/契约写法、回源 | [content.md](references/content.md) |
| 保鲜与审计 | 过期与漂移、深度契约、审计六维、验收记分卡 | [audit.md](references/audit.md) |
| 技术债台账 | 准入判据、编号与代码标记、详情 + 索引、偿还闭环、复审 | [debt.md](references/debt.md) |
| 检索协议 | 按意图定位目录、沿索引收敛、一跳读源 | [retrieval.md](references/retrieval.md) |

## 模板

- 技术债详情：[debt-template.md](references/debt-template.md)（cp 到 `docs/debt/` 改名后填空；骨架唯一真相源，不凭记忆重打）。
- ADR：[adr-template.md](references/adr-template.md)（cp 到 `docs/decisions/` 改名后填空）。

## 共享约定

- **落点真相源**：目录结构以项目 `AGENTS.md`「目录结构」段为唯一落点约定（详见 structure.md）；内容规约见各 reference；不另造 `.claude/rules/docs-convention.md` 影子约定。
- **保鲜协议**：知识文档挂 frontmatter `source_files` / `anchor_commit`（`confirmed: YYYY-MM-DD` 兼任人工确认态），供确定性审计（详见 audit.md）。
- **命令编排**：`/ainmm:organize`（整理到规范态）、`/ainmm:audit`（只诊断体检）、`/ainmm:curate`（生命周期治理）编排本 skill 的判定；语义复核由子代理读正文 + 一跳引用。
- **确定性工具**（插件 `scripts/`，`${CLAUDE_PLUGIN_ROOT}` 定位）：`knowledge-audit.py`（审计指标）、`doc-freshness.py`（对象轴新鲜度）、`clean-scan.py`（生命周期扫描）、`job-ledger.py`（整理/curate 续跑账本）。
- **配置**：`nexusops.knowledge` 段（索引 / 保鲜 / 审计）schema 见项目根 `project.example.yaml`，读取语义见 `/ainmm:organize` 命令配置节。
