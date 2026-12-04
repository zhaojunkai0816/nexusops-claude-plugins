---
name: ainmm-knowledge
description: "项目知识库建设与整理方法论。当用户要「设计 docs 目录/知识库结构/建知识库/docs 迁移/知识库落位/写知识文档/什么该写 docs/知识放哪/SOP 怎么写/知识库审计/文档过期/保鲜/漂移/知识怎么查/按目录路由查文档/todo 怎么写/memory 怎么写/待办记哪/记忆存哪」时使用。"
user-invocable: false
---

# ainmm-knowledge —— 项目知识库建设与整理

## 开工顺序

前置：`command -v nexusops-knowledge` 缺失时停，安装 `npm i -g @nexusops/plugins-knowledge`（Node 24+），不伪造结果。

```bash
nexusops-knowledge docs new <type>            # 不带 type 列出类型与落点
nexusops-knowledge docs check [--type <type>] # ERROR 清零再交付
nexusops-knowledge docs drift                 # 协议挂载文档
nexusops-knowledge freshness                  # 对象轴
nexusops-knowledge audit                      # 深度与指标
```

1. 定位：读 `AGENTS.md` 目录段或 `docs/README.md` 知识地图。
   - 两处都缺 → 先跑 `docs new readme` 建根。
   - 用 `rg` 搜文件名或 frontmatter `description`，命中即停。
2. 新建：跑 `docs new`。文件名、文头、必备小节由 CLI 生成，不手写。退出 0 即完成。
3. 校验：跑 `docs check`。ERROR 清零再交付。
   - ERROR 分派：
     - 结构 / 命名类查 [structure.md](references/structure.md)。
     - 内容写法类查 [content.md](references/content.md)。
     - 深度 / 保鲜类查 [audit.md](references/audit.md)。
4. 保鲜：按信号选一条，命中项处理完即停。
   - 有 `source_files` / `anchor_commit` → `docs drift`。
   - 无协议文档或 `.claude/memory/` → `freshness`。
   - 查深度与正文指标 → `audit`。

交付物：用户给场景，得到落点、正文骨架或审计记分卡。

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

## 准入与分流速查

写入前过准入三判据（三条全过才写，否则不建文档）：长期有效、代码无法直接表达、唯一真相源。

| 知识形态 | 落点 |
| --- | --- |
| 拍板裁定（背景 + 被否备选） | `docs/decisions/`（ADR） |
| 业务规则 / 领域术语 / 状态机 | `docs/domain/` |
| 对外契约语义与服务边界 | `docs/services/` |
| 端到端链路与交互流程 | `docs/flows/` |
| 运维操作步骤 / 故障排查 | `docs/sop/` 或 `docs/troubleshooting/` |
| 踩坑模式（反例 → 正例 → 错因） | `.claude/pitfalls/` |
| 会话级经验与偏好（本地不入库） | `MEMORY.md` + `.claude/memory/` |
| 过程态 / 待办清单 | 项目工作空间或 `.claude/todo/` |

## 语义判定

| 场景 | reference | 何时跳过 |
| --- | --- | --- |
| 审计 / 整理 / 补全：审计六维、深度契约、整理动作 | [audit.md](references/audit.md) | 只新建 / 落点核验 |
| 写正文：什么该写、怎么写、回源 | [content.md](references/content.md) | 不写正文 |
| 项目结构：多模块落位、需求流目录、AGENTS 目录段 | [structure.md](references/structure.md) | 单模块既有落点 |

## 硬约束

- 只写代码 / DDL / OpenAPI / CRG 推导不出的内容。要清单直接读源，不写、不生成替代文档。
- 断言带证据：结构性断言标 `file:line`，链路配 mermaid，推断显式标 `assumed` / `inferred` / `unknown`。
- `confirmed` 文档只给 diff，不直接覆盖。过期即删（git 兜底），不写墓碑句。
- 需求流文档（story / AC / 字段约束 / spec）的内容规约归 `product-design:product-design-method`。
- 需求流规约细节见其 `requirements-lifecycle` 节。本 skill 只管落点与格式校验。
