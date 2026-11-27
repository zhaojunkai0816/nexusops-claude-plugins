---
name: knowledge-audit
description: 知识库保鲜与深度审计：漂移检测、深度契约、审计六维、整理动作与验收记分卡。当用户要「知识库审计、文档过期、保鲜、漂移、深度不够、docs 体检」时使用。不用于目录结构装配（knowledge:knowledge-layout）、内容写法（knowledge:knowledge-writing）、技术债台账（knowledge:knowledge-debt）。
user-invocable: false
---

# knowledge-audit —— 知识库保鲜与深度审计

知识库审计分两层：**确定性信号**管「有没有、规不规范」，**语义复核**管「够不够深、说法对不对」。两层各管一段，不互相替代。

## 适用

- 全库或局部知识库体检：结构、覆盖、深度、格式、保鲜、过程泄漏六维。
- 判断文档是否过期（自身年龄轴 + 引用对象轴）、是否达到深度契约。
- 为整理动作分级排序（P0/P1/P2），给出可执行的验收记分卡。
- 直接入口：`/knowledge:audit`（只诊断，不改文档）。

## 核心原则

- **确定性优先**：能机器判的用确定性检查（`nexusops-rules docs check` / `docs drift`、`knowledge-audit.py`、`doc-freshness.py`），模型只解释与判断语义。
- **深度按文档类型**：architecture / flows / services / domain / sop / ui / decisions / debt 各有必含小节，不用一套标准套所有文档。
- **确认态保护**：带 `confirmed` 的文档只给 diff，禁止直接覆盖。
- **不自动删**：过期 / 重复 / 无主文档标 `delete-candidate`，由人工核对存活副本与证据后处置。


## 1. 保鲜与废弃

- **过期即删，取代才标废**：知识文档过时默认直接删（git 兜底）；被取代且仍有存活引用时，文头状态改 `deprecated` 并注明被哪篇取代，到期复核后删除。删除动作不自动执行，由人工核对存活副本与证据后决定（活文档唯一策略见 `knowledge:knowledge-writing`）。
- **漂移检测（保鲜协议工具端）**：
  - **工具**：`nexusops-rules docs drift`（独立 CLI ≥ 0.14.0）读 `source_files` + `anchor_commit` 做两级比对：直接命中 + 图谱波及弱信号。
  - **口径**：比对机制、出参与退出码以 `nexusops-rules explain` 与 CLI 仓协议文档为准。
  - **消费**：项目上下文对账与架构健康检查的时效性检查消费其输出；命中提示人工复核，确认态保护照旧、不自动改写。
  - **调用**（项目根执行）：`nexusops-rules docs drift [--docs-root docs] [--base <ref>] [--exclude <glob> ...] [--report-unmanaged] [--format json]`。
  - **排除**：vendor 快照 / 第三方资料目录用 `--exclude` 跳过；项目级默认排除配 `project.yaml` 的 `nexusops.knowledge.freshness.exclude`（`enabled: true` 时生效）。
- **对象轴新鲜度（无协议文档与 memory）**：
  - **工具**：[doc-freshness.py](../../scripts/doc-freshness.py)（确定性）——引用源文件最后 git 提交晚于条目日期（默认 +1 天缓冲吸收当天噪声）→ `possibly_stale`；判据不可得（未跟踪 / 无日期锚点 / 未检出关联源）如实 `unknown`，不猜。
  - **分工**：协议挂载文档走 `docs drift` 两级比对；本脚本补**无协议文档与 `.claude/memory/`** 的对象轴——两条轴互补（一个管协议漂移、一个管对象变没变）。源文件新鲜度只认 git 提交时间，mtime 禁用（clone 场景全量假阳性）；gitignore 忽略项自动剔除（memory 显式纳入例外）。
  - **调用**（项目根执行）：`python3 scripts/doc-freshness.py [--no-memory] [--buffer-days 1] [--format text|json] [--budget 30]`（脚本随插件分发，`${CLAUDE_PLUGIN_ROOT}/scripts/` 定位）；分组列举行数 `--budget` 控制（0 = 全量）。
  - **消费**：项目上下文对账引用其输出（保鲜）；`possibly_stale` 命中提示人工复核，确认态保护照旧、不自动改写。
- **派生镜像直接删**：字段表/端点清单/列字典/依赖树这类可推导内容，删掉读源（代码/DDL/OpenAPI/构建文件/CRG）——不生成替代文档，也不靠 `source_files` + `anchor_commit` 长期对账；给镜像挂锚点只是把漂移登记成例行公事。
- **时效对账**（项目上下文对账执行）：
  - 知识地图 ↔ 实际目录一致性。
  - 协议挂载文档 `confirmed` 久远走 `docs drift`；无协议文档与 memory 的对象轴由 `doc-freshness.py` 出确定性清单（`possibly_stale` / `unknown` 分组）→ 命中提示人工复核，不自动改写。
  - 文头元数据行缺失 / 不完整、状态 `deprecated` 仍被当有效引用、flows 缺校准状态、spec 缺反向 story 链接 → 一并提示。
- **下沉与上浮**：某类知识 ≥3 次被引用 / 踩坑 → 提示升维（进 rules 红线或 AGENTS.md 约定，走 self-improving 固化流程）；AGENTS.md 里展开过长的知识 → 下沉 docs、留一行链接。
- **技术债台账**：按 `knowledge:knowledge-debt` 对账——复审到期、偿还证据、代码标记 ↔ 索引行 ↔ 详情文件一对一。

## 2. 知识文档深度契约

「够深」不是行数，是该类型必须回答的问题都回答了，且结构性断言带证据。低于契约 = thin，进入重写 / 补全。

| 文档类型 | 必含内容 | 不合格信号 |
| --- | --- | --- |
| `architecture/` | 上下文与边界、L1/L2 视图、关键决策与取舍、失败模式、部署 / 拓扑、证据模型（`state` / `confidence` / `sourceRefs`） | 只有分层图 + 口号；无证据；无失败路径 |
| `flows/` | 触发 / 前置条件、步骤时序（带 `file:line`）、状态流转、异常 / 补偿、可观测点 | 只画正常路径；无异常分支 |
| `services/` | 职责边界、契约语义（错误语义/幂等/兼容承诺）、依赖与所有权、限流 / SLA | 出现端点/字段/错误码清单（越界，源在代码/OpenAPI）；模块/类落点清单或新旧仓映射（越界，归 architecture/rules 与工作空间）；缺行为语义与对外承诺 |
| `domain/` | 术语消歧表、业务不变式（编号）、状态机、规则与 why、反例 | 只有名词解释；why 凭代码臆断 |
| `sop/` | 前置条件、步骤（命令 + 确认点）、完成判据、异常 / 回退、`owner` / `last_verified` | 只有步骤列表；超期未复核；步骤与脚本双写 |
| `troubleshooting/` | 环境 / 版本、现象、原始错误（脱敏原文）、根因、处理、复验 | 只有结论无原始错误；无复验；同根因第 2 次复现仍未抽 SOP |
| `ui/` | 页面 / 路由、交互流程、状态（loading/empty/error）、组件与视觉令牌、a11y | 只有截图 / 线框 |
| 目录 `README.md` | §1 目录手册 + §2 `## 索引` 生成段 | 一句话占位；无索引段；§1 写文件清单 |
| 根 `docs/README.md` | 知识库怎么用 + 目录索引 + 知识地图 + 跨目录全局约定 | 逐文件枚举；状态跟踪；单目录规范 |
| `decisions/` | 背景、备选与否决理由、结论、后果 / 兼容原因 | 只有结论；记录任务 / 计划 |
| `debt/` | 成因与取舍、影响、偿还（建议 / 判据 / 回退 / 触发 / 承接）、证据 | 一句话 / 编号；无偿还方案 |

**数据架构**：ER / 约束 / 索引推导按 `architecture/` 契约核；字段 / 列结构与 DDL 以模型代码 / 迁移脚本为唯一真相源，不在本契约内。

**需求流文档**（`requirements/` / `spec/` / `backlog/`）：只判结构 / 格式 / 保鲜 / 过程泄漏；内容深度不在本契约内——契约见 `product-design:product-design-method` 的 `requirements-lifecycle`，由产出方评审。

**业务 why 代码里没有** → 标 `unknown` 并列入「待人工补充」，不编造；「代码上是什么」必须有 `file:line` 或链接证据。

**豁免**：`glossary.md`（术语表）是词条清单不是结构化知识文档，不做深度契约（`knowledge-audit.py` 的 `doc_type` 独立判 `glossary`）；载体规约见 `knowledge:knowledge-layout` 组一「术语表」。

## 3. 审计六维

`/knowledge:audit` 与 `/knowledge:organize` 的验收基准。确定性信号管「有没有、规不规范」，语义复核管「够不够深、说法对不对」——两层各管一段，不互相替代。

- **确定性信号**：`nexusops-rules docs check` / `docs drift` / [knowledge-audit.py](../../scripts/knowledge-audit.py)。
- **语义复核**：子代理读正文 + 一跳引用。

| 维度 | 判定 | 确定性证据 |
| --- | --- | --- |
| 结构 | 规范目录 / 命名 / 落位；自造目录、错位文件、spec 镜像、ADR/debt 命名 | `docs check` + `knowledge:knowledge-layout` |
| 覆盖 | 模块 / 服务 / 表 / 域 / 链路 / UI / 操作流程 / 故障案例 是否有对应文档；covered / thin / missing | CRG 模块与链路清单 + 代码扫描 + `documents[]` 目标计划 |
| 深度 | 第 2 节契约逐项核 | `knowledge-audit.py` 的 `required_sections` / `depth_score` + 语义复核 |
| 格式 | frontmatter schema、保鲜字段、状态枚举、相对链接、目录 README 两段式、索引段、正文结构（长块 / 嵌套括号 / 标题跳级 / 超长小节） | `docs check` + `knowledge-audit.py` 的 `prose` 指标 |
| 保鲜 | `source_files` / `anchor_commit` 缺失或过期、`confirmed` 久远且代码大改、未纳管 | `nexusops-rules docs drift` |
| 过程泄漏 | `.claude/specs|todo|plans|reports` 引用、本机绝对路径、墓碑句 | `knowledge-audit.py` + `docs check` |

## 4. 整理动作

| 动作 | 用途 | 执行约束 |
| --- | --- | --- |
| `normalize-header` | frontmatter / 保鲜字段 / 链接 / README 两段式规范化 | 全量执行；`confirmed` 文档只给 diff |
| `replace-process-ref` | 过程产物引用改为长期载体（ADR/docs）或就地蒸馏结论 | 过程产物结论已由长期载体接管时删引用；否则先蒸馏 |
| `move` | 错位文档归位 | `git mv` 保历史；同批修相对链接 |
| `merge` / `split` | 重复合并 / 超大拆分 | 保留信息全的一份；拆分后 README 总览 + 每域一文件 |
| `generate` | 覆盖缺口补不可推导的知识 | 按第 2 节契约；派生清单不生成（直接读源）；业务 why 留白待人工 |
| `rewrite` / `expand` | thin / 占位文档重写或补节 | 子代理按域加载方法论；证据回源 |
| `delete-candidate` | 过期 / 重复 / 无主文档 | 本命令不删——人工核对存活副本 / 证据后处置 |

整理完成后跑第 3 节六维复核；不达标只对剩余缺口再迭代（默认最多 2 轮），仍不达标如实列残留，不硬凑。

## 边界

- 目录装配、选组、迁移 → `knowledge:knowledge-layout`
- 知识内容写法与知识地图 → `knowledge:knowledge-writing`
- 技术债台账 → `knowledge:knowledge-debt`
- 检索路径 → `knowledge:knowledge-retrieval`