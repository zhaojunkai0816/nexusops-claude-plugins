# AGENTS.md / docs/ / MEMORY.md 上下文模板

> initialize skill 生成 ML1 起点骨架时参照。占位符 `<...>` 标注"按项目实际填"，不臆造；扫到真实信息则替换占位符。
> 借鉴 AINMM 框架（ML1 已感知级）

## AGENTS.md 骨架（~100-200 行，地图而非手册）

```markdown
# <项目名>

<一句话项目定位。例：售后挽回系统，承载……业务。>

## 技术栈

- 后端：<语言/框架/版本，按项目实际。例 Java 17 + Spring Boot 3.x + MyBatis-Plus>
- 前端：<框架/版本。例 React 19 + antd v6 + Tailwind v4>
- 数据层：<DB/缓存/MQ。例 PostgreSQL + Redis + RocketMQ>
- 部署：<容器/compose/k8s。例 deploy-compose-dev.sh 全栈>

## 业务领域

<一句话核心业务概念/术语，让 AI 理解业务语境而非只懂技术栈。例：挽回=流失用户召回；触达=外发消息；权益=用户在作用域内的可操作范围。>

## 目录结构

<项目根关键目录 + 一句话用途。只列 AI 不知道会写错的，不面面俱到。>

- `src/main/java/...` —— 后端，DDD 四层 web/biz/domain/infra
- `frontend/` —— 前端
- `deploy/` —— 部署脚本
- `docs/` —— 项目文档库（详见 docs/README.md）。

## 关键编码约定（AI 不知道就会写错的，放这；写不够好的放 docs/）

- <例：业务枚举必须 code+label，禁裸 name()>
- <例：Snowflake ID 序列化为 String>
- <例：注释禁单行 javadoc>

> 完整陷阱清单按栈分文件在 `.claude/pitfalls/`（按需读），红线精选 + 索引在 `.claude/rules/known-bad-patterns.md`（自动加载）。两者若无则删本行。

## 代码探索（CRG 知识图谱）

- 本<项目/工作区，multi 写工作区名 + 子仓清单；monorepo 写仓根>已接入 code-review-graph 知识图谱：结构性代码问题（找定义/调用链/影响面/执行路径/测试覆盖/跨仓找码）**先查 CRG MCP 工具**（`mcp__code-review-graph__*`）再 Grep，token 中位省 ~65x。
- **硬约束**：① 任何 CRG 工具显式传 `repo_root=<仓库绝对路径>`（多仓工作区不传必 0 节点；取值速查：`.claude/code-review-graph.yaml` 的 `repo_root`/`repos` 字段 + workspace.local 的 `<前缀>_*_PATH` KEY——机器私有路径不入库）；② `get_minimal_context` 先行、`detail_level="minimal"` 默认；③ 图谱只含**已提交**改动，查图前想反映未提交改动先手动 update。
- CRG 工具通常是 deferred——先 ToolSearch 载入（`select:mcp__code-review-graph__<工具名>`）再调；调用报错才回退 Grep/Read 并显式告知用户（不静默降级）。图谱随 git commit 自动增量更新（post-commit hook），无需手动维护；完整用法（30 工具/工作流/FAQ）见 `code-review-graph:code-review-graph` skill。

> 本段为条件段：未接入 CRG 则整段删除，不留空标题。**不另产 `.claude/rules/code-exploration.md`**——方法论在 `code-review-graph:code-review-graph` skill（落 rules 属复述），repo_root 实际值是机器私有信息（yaml 与 workspace.local 都不进 git）。

## 本地开发

- 起：<按项目实际。例 ./deploy/deploy-compose-dev.sh>
- 测：<按项目实际>
- 部署预发：<按项目实际>

## 禁止事项（🚫 红线）

- <例：禁 hutool，字符串走 commons-lang3>
- <例：禁手写防御性校验，用 base-validation 注解>
- <例：commit 禁 AI 署名 trailer>
- <例：提交最小化——只含本任务必需改动，禁夹带无关变更（顺手格式化/重命名/重构/无关文件）>

## AI 能力边界（让 AI 知道它能干什么）

- 可部署：通过 <CLI 工具名> 提交发布
- 可端到端验证：<协议桥/网关入口，若有>
```

> **目录段形态说明**：上面 `docs/` 一行是最小兜底成品（通用形态默认自省写法）。initialize 2.6 用户确认知识目录后，按**确认目录的片段拼接**替换该行（遵循既有知识库的项目按既有结构如实写）——片段见 `ainmm:ainmm-knowledge` 的 [references/general-docs-layout.md](../../ainmm-knowledge/references/general-docs-layout.md)（先例词表四组），需求流见 `ainmm:ainmm-knowledge` 的 [references/agile-docs-layout.md](../../ainmm-knowledge/references/agile-docs-layout.md)「AGENTS.md 目录段补丁」。

> **仓库布局段（多模块形态——multi 工作区 / monorepo）**：根 git + sibling 独立 git 子仓（multi）或单 git 仓多模块（monorepo）的项目，AGENTS.md 在「目录结构」段后增设「仓库布局」表（模块 ↔ 技术栈 ↔ 职责 + 分流说明；multi 行对象=子仓、monorepo 行对象=模块目录），模板见 `ainmm:ainmm-knowledge` 的 references/general-docs-layout.md「落位」节。**monorepo 另有模块级 `<module>/AGENTS.md` 薄版**（~30-60 行，经用户确认为确有独有复杂度的模块生成——Claude 在该子树工作才按需加载，模板同「落位」节）。单仓项目不增设。

## docs/README.md 骨架（索引，非手册）

```markdown
# docs/ —— 设计与架构文档

> AGENTS.md 做地图指路，本目录做手册存细节。

## 目录索引

- <列实际所建子目录 + 一句话用途，按 2.6 勾选的目录组拼；目录总览见 `ainmm:ainmm-knowledge` 的 references/general-docs-layout.md、需求流组细节见 references/agile-docs-layout.md>

<!-- 勾业务知识组时，目录索引后增设「知识地图（按需查阅路径）」段：懂名词→domain/ · 动链路→flows/ · 动接口→services/ · 问为什么→decisions/ · 查依赖→infrastructure/ · 找原始资料→references/（写法见 `ainmm:ainmm-knowledge` 的 references/knowledge-methodology.md「知识地图」节） -->

## 约定

- "AI 不知道就会写错"的进 AGENTS.md，"只是写不够好"的进本目录。
- 文档跟 repo 走、git 跟踪、团队共享。
```

## MEMORY.md 骨架（根，空索引，本地记忆）

```markdown
# Memory Index

<!-- 本地个人工作记忆：本文件与 .claude/memory/ 均已 gitignore（不进 git、不团队共享、跨机器不同步） -->
<!-- 团队级知识按 memory-convention 分流判据落归属载体（known-bad-patterns/pitfalls/docs），memory 只收个人工作态 -->
<!-- 一条记忆一行，格式：- [标题](.claude/memory/<name>.md) — 钩子 -->
<!-- 记忆正文存 .claude/memory/<name>.md（frontmatter: name/description/metadata.type） -->
<!-- 存放与分流约定详见 .claude/rules/memory-convention.md（/ainmm:initialize 产） -->
```

## workspace.example / workspace.local 骨架（项目根，机器私有信息收口）

`workspace.local` 是**每台机器不一样的私有信息**（作者署名、仓外参考仓/基座仓绝对路径等）的唯一载体：KEY=value 格式，bash 可 source、python 可逐行解析；**gitignore 不进仓**，入库模板 `workspace.example` 跟 repo 走。生成物（AGENTS.md / docs / rules / pitfalls）涉及本机绝对路径或个人信息时**一律引用 KEY，禁写实际值**——KEY 统一带项目前缀（项目名第一段，kebab → SCREAMING_SNAKE），避免同机多项目键名冲突。

`workspace.example`（入库模板）：

```markdown
# workspace.example —— workspace.local 的入库模板（复制为 workspace.local 后按本机实情填写）
# 用途：机器私有信息不进仓；文档/脚本/agent 一律引用 KEY，禁止在任何入库文档里写绝对路径。
#       KEY 统一带项目前缀 <PREFIX>_，避免同机多项目键名冲突。

# 代码注释/文档署名（注释补全作者、文档「作者」字段取这里；未配置回退 git config user.name）
#<PREFIX>_DOC_AUTHOR=你的名字

# 仓外参考仓/基座仓在本机的位置（存在仓外协作仓的项目才有；建议绝对路径）
#<PREFIX>_<REPO>_PATH=../<repo>
```

> `workspace.local` 本体按实情填实（同 KEY 去注释取实际值），不进 git（项目 `.gitignore` 补 `/workspace.local`）。已存在则只补缺失 KEY，不覆盖。

> 本文件是纯模板（骨架），不含生成判定——AGENTS.md/docs/MEMORY 的骨架生成与装配由命令按本文件执行，判定与方法（docs 结构选型/陷阱分层/装配流程）在本 skill 其余 reference 与命令正文，不在本文件重复（避免双处维护漂移）。
