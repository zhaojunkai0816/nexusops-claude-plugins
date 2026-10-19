# 知识目录总览与按需装配（init/reorg 共用）

> 本文件是 `ainmm:ainmm-knowledge` skill 的 reference（知识库结构装配·结构层）。装配模型：**不选结构套餐，按需装配**——命令扫项目证据，从全量目录总览（下文四组）推导本项目需要的目录组，AskUserQuestion multiSelect 让用户勾选，确认后只建勾选组。**知识内容方法论**（沉淀判断/写法/知识地图/反向填实/保鲜）见同目录 [knowledge-methodology.md](knowledge-methodology.md)；**需求流组细节**（落点约定/docs-convention.md/AGENTS.md 补丁）见同目录 [agile-docs-layout.md](agile-docs-layout.md)。
> 选型原则：**不自动判定、不预设单一样板**——信号只作组推荐，用户勾选才落地；已有 `docs/` 目录一律跳过不覆盖（勾选只增不改，现状天然保留，无需「保留现状」选项）。

## 为什么按组装配，不选整套结构

- 真实项目是混形态——判例 bosssoft-devops-workspace：docs/ 同时有需求流目录（requirements/spec/backlog）与业务知识目录（decisions/）。套餐模型下要靠「结构叠加」特例补丁；目录总览模型下就是两组都勾，无互斥无特例。
- 一组都不需要 → 仅 `docs/README.md` 兜底（自然涌现，不是候选之一）。
- **按组建不按目录挑**：勾一个组建全组——组内目录互为覆盖约束（空目录即知识缺口清单），拆散挑就失去这个作用；确实不想要的个别目录可在选项备注去掉。

## 目录总览（全量四组）

### 组一 · 业务知识组

业务系统核心知识——业务是什么/如何流转/提供什么/为什么这样设计/依赖什么/有什么参考，让 AI 不只认识技术栈、更认识业务。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `domain/` | 业务是什么：核心概念与元语消歧（同名不同义先查这）、业务规则与领域原则（幂等/一致性/降级/兼容）、状态流转 | 业务名词密集、DDD 分层 |
| `flows/` | 业务如何流转：场景 → 链路（入口 API/同步调用/异步消息/异常与补偿） | 跨系统链路、异常补偿复杂 |
| `services/` | 系统提供什么：单仓=服务职责/接口契约/调用关系；工作区=模块清单+各模块对外契约 | 多服务/多模块、被依赖 |
| `decisions/` | 为什么这样设计：ADR（日期前缀命名 `YYYY-MM-DD-<slug>.md`，背景/备选/结论）+ 历史决策与兼容原因——业务规则勿凭代码臆断，先查这 | 有架构决策要留痕 |
| `infrastructure/` | 系统依赖什么：缓存/MQ/定时任务/deploy 等**中间件使用设计**（表结构定义归组三 `data-model/`，两组同勾不重复放） | 中间件依赖多 |
| `references/` | 权威参考：PRD/API 文档/数据字典——只放链接指针不复制正文 | 外部文档多 |

- **固定结构即知识覆盖约束**：README 增设「知识地图（按需查阅路径）」段，给 AI 确定性阅读路径（懂名词→domain · 动链路→flows · 问为什么→decisions · 查依赖→infrastructure · 找原始资料→references），写法见 [knowledge-methodology.md](knowledge-methodology.md)「知识地图」节。
- **一篇一主题**：一个业务概念/一条链路/一个服务或模块/一个决策，文件名即检索入口。
- **AGENTS.md 目录段片段**（勾本组时写入）：
  ```
  - `docs/` —— 项目知识库（详见 docs/README.md 知识地图）：domain/ 业务领域（概念消歧/规则/状态机） · flows/ 业务流程（场景→链路） · services/ 服务与模块契约 · decisions/ 架构决策（ADR/兼容原因） · infrastructure/ 基础设施（缓存/MQ/中间件） · references/ 参考资料
  ```
- **推荐信号**：业务域信号（DDD 分层包 domain/application/infra、多模块业务平台、业务名词密集）→ 本组标推荐；无需求流信号时置首，有需求流信号时需求流组置首、本组描述提示可同勾（零冲突）。
- **出处**：目录体系借鉴京东海博《AI-Native 落地保障》库存知识库与高德《架构师 Agent 系统化落地》领域知识库实践（描述自写融合，非原文收录）。

### 组二 · 需求流组

跑 `/agile-dev` 的需求文档落点。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `requirements/` | 需规（用户故事+AC+业务规则+非目标），epic/feature/story 三层 | 跑 `/agile-dev:design` |
| `spec/` | 呈现详设（线框/字段/状态机/文案），story 驱动按需产 | 同上 |
| `backlog/` | 需求池（未确认要做） | 同上 |

- **机制产物**：建组时额外产 `.claude/rules/docs-convention.md` 落点薄索引（≤10 行，agile-dev 各角色读它拿落点）——**只有本组建时产**。
- **细节**（完整目录树/命名规则/docs-convention 模板/AGENTS.md 目录段补丁）见 [agile-docs-layout.md](agile-docs-layout.md)。
- **推荐信号**：需求流信号（已有 `docs/requirements/` 等目录 / 用户明说要跑 `/agile-dev`）→ 本组推荐置首（优先级最高）。**DDD 分层不是本组信号**（那是组一的）——不因扫到 DDD 自动建需求目录。

### 组三 · 应用设计组

应用/服务的技术设计文档（面向团队自身，不面向消费方）。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `architecture/` | 系统架构/模块划分/技术选型 | 后端应用/平台 |
| `design/` | 核心方案详设（状态机/流程/接口契约） | 有核心机制要详设 |
| `data-model/` | 数据模型与表结构定义（DDL/ER/字段字典；与组一 `infrastructure/` 的边界——表结构归这，中间件使用设计归那，两组同勾不重复放） | 有 DB schema |
| `ops/` | 部署/运维/配置说明 | 有 `deploy/`、运维脚本 |

- **AGENTS.md 目录段片段**（按实际建目录列）：`architecture/ 架构 · design/ 详设 · data-model/ 数据模型 · ops/ 部署运维`。
- **推荐信号**：后端应用（pom Spring/独立服务）且无业务域信号 → 本组标推荐；有业务域信号时组一优先，本组按需同勾（业务系统也有技术详设要放）。

### 组四 · 库/工具文档组

面向消费方/使用者的文档。

| 目录 | 定位 | 适用信号 |
| --- | --- | --- |
| `guide/` | 快速开始/核心概念/使用指南 | 产物被消费或工具被使用 |
| `api/` | API 参考（方法/参数/返回） | 库有导出面 |
| `examples/` | 示例工程/用例 | 示例有教学价值 |
| `changelog/` | 面向使用者的分版本变更说明（根 `CHANGELOG.md` 发版流水归版本模块管——两者分工并存不重复） | 发版项目（与版本模块联动） |
| `troubleshooting/` | 常见问题与排错 | CLI/脚本集合 |
| `topics/` | 按主题组织的知识文档 | 纯 `*.md` 知识仓 |

- **AGENTS.md 目录段片段**（按实际建目录列）：`guide/ 使用指南 · api/ API 参考 · examples/ 示例 · changelog/ 版本变更 · troubleshooting/ 常见问题 · topics/ 主题文档`。
- **推荐信号**：`package.json` 有 exports/files → api+guide 推荐勾本组；`bin/` CLI 或 scripts 集合 → guide+troubleshooting；纯 md 仓 → topics。

## 落位（正交维度，对所有组生效）

- **单仓**：`docs/` 在仓根。
- **多模块工作区**（根 git + sibling 独立 git 子仓，检测逻辑同 CRG multi）：**知识库集中 workspace 根 `docs/`**——跨模块知识（产品域/端到端链路/模块契约/跨模块决策/共享基建）都在这；模块仓**默认不建**，某模块确有独有复杂度**经用户确认后按需薄建**（只建需要的目录，不搬全套——5 模块 × 全组全家桶是灾难）。两级分流：模块知识留模块、跨模块知识留工作区、接口处互相链接不复制。
- **工作区形态 AGENTS.md 增补「仓库布局」表**（工作区地图职责）：
  ```
  ## 仓库布局

  | 目录 | 技术栈 | 职责 |
  | --- | --- | --- |
  | `<module-a>/` | <栈> | <一句话职责；对外契约见 docs/services/> |
  | ... | | |

  > 各模块是独立 git（操作 `git -C <repo>`），跨模块知识在本工作区 docs/；模块内部知识留模块（如有模块 docs/），接口处互相链接不复制。
  ```

## 组装：扫描证据 → 组推荐 → 用户勾选

1. **扫信号**：产物形态（`package.json` exports / pom 应用 vs 库 / `bin/` / `deploy/` / 纯 md）；**工作区布局**（根是否 git 仓 + 有无 sibling 独立 git 子仓）；业务域信号（DDD 分层包、业务名词密集）；需求流信号（已有 `docs/requirements/` 等 / 用户明说要跑 `/agile-dev`）；已有 `docs/` 现状子目录。
2. **AskUserQuestion（一题 multiSelect，四个组选项）**：每选项给组名 + 一句定位 + 目录清单 preview；按 2.5 信号在选项描述标推荐依据（需求流信号 → 组二置首标推荐；业务域信号 → 组一标推荐；后端应用无业务域 → 组三标推荐；库/工具信号 → 组四标推荐）。**全不选（Other 注明）= 仅 README 兜底**。
3. **工作区形态加一问**：「模块仓是否按需薄建 docs」（默认不建）。

## 创建动作（用户确认后，init 步骤 4 / reorg 执行）

- **按勾选组建全组目录**（每空目录 `.gitkeep`；已有目录跳过，同 init 一贯原则不覆盖）。**工作区形态**：目录建在 workspace 根 `docs/`，模块仓不建（用户确认薄建个别模块除外）。
- `docs/README.md` 索引按实际建的目录列（骨架模板见 `ainmm:ainmm-norms` 的 references/context-template.md）；**勾组一 → 增设「知识地图（按需查阅路径）」段**（写法见 [knowledge-methodology.md](knowledge-methodology.md)「知识地图」节）。
- AGENTS.md「目录结构」段按勾选组拼片段（组一/组三/组四片段见各组；组二按 agile-docs-layout.md 补丁）；**工作区形态增补「仓库布局」表**（见「落位」节）。
- **勾组二** → 产 `.claude/rules/docs-convention.md` 落点薄索引（模板见 agile-docs-layout.md「docs-convention.md」段）；其余组不产。
- **勾组一 + 存量系统**（已有代码）→ AskUserQuestion 问是否反向填实（用户确认后按 [knowledge-methodology.md](knowledge-methodology.md)「反向填实」节执行，初稿一律标「AI 初稿待人工确认」）；空项目跳过。
- **全不选** → 不建任何子目录，仅 `docs/README.md` 索引占位，AGENTS.md 目录段写"子目录按主题出现时再建"。
