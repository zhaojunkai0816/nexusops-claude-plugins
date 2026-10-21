# 敏捷需求流文档落点约定

> 本文件是 `ainmm:ainmm-knowledge` skill 的 reference（需求流组 docs 装配）。命令确认用户需要需求流目录后按本文件落地。聚合需求流组专属内容（落点约定 + docs-convention.md 模板 + AGENTS.md 目录段补丁）；既有知识库发现、证据驱动推导与其余先例组见同目录 [general-docs-layout.md](general-docs-layout.md)，知识内容方法论见 [knowledge-methodology.md](knowledge-methodology.md)。
> 与 agile-dev 命令的交接点：agile-dev 各角色不读本文件，读项目侧 `.claude/rules/docs-convention.md`（initialize 产、≤10 行薄索引、随 rules 自动加载）拿落点。

## 文档库分层（确认需要需求流目录才建）

```
docs/
├── README.md          # 文档库索引（骨架模板见 `ainmm:ainmm-norms` 的 references/context-template.md）
├── requirements/      # 需规（产品视角，跑需求流才建）
│   └── epic-<kebab>/
│       ├── _index.md           # epic 概览（可选，多个 feature 时建）
│       └── feature-<kebab>/
│           └── story-<简短标识>.md   # 用户故事 + AC + 业务规则 + 非目标
├── spec/              # 技术 spec（架构师产出，每 story 一份，必须）+ 呈现详设（按需附录节）
│   └── story-<简短标识>.md
├── architecture/      # 全局架构篇（首篇，料齐即产）+ 子系统蓝图——属应用设计组，同勾才建
│   └── <子系统>/<主题>.md
└── backlog/           # 需求池（未确认要做）
```

**工程产物（tasks/review/test）落工作空间 `.claude/specs/<specId>/`，不进 docs/**——docs/ 保持纯文档容器，过程产物与文档资产分离；**技术 spec（plan）是文档资产落 `docs/spec/`**（spec 合规门的对照基准，跟 repo 走不随工作空间清理）。

## 各层职责一句话

| 目录 | 视角 | 产谁 | 何时产 |
| --- | --- | --- | --- |
| `docs/requirements/` | 产品 | `/agile-dev:design` 的 product-manager | 定稿需规落盘 |
| `docs/spec/` | 技术 + 呈现 | `/agile-dev:dev` 的 architect（经主会话落盘） | **技术 spec 每个 story 必产**（分层落位/契约与模型引用/技术决策/分工）；呈现详设（字段/交互/状态机/文案）按需作附录节 |
| `docs/architecture/` | 架构 | architect（经主会话落盘） | 全局架构篇料齐即产（见下节）；子系统蓝图随时 |
| `docs/backlog/` | 待办 | 产品 | 未确认要做的需求暂存 |

> 命名规则：epic/feature 用 kebab-case；story 文件名 `story-` 前缀 + 简短标识（英文 kebab 或中文短语均可，同 feature 文件夹内不重复）；spec 文件名与 story 同标识（`story-<同一标识>.md`），文头反向链接 story 路径。

## 全局架构篇产出规约（`docs/architecture/` 的首篇）

全局架构要求与每 story 的 spec 是两层：**全局篇跨需规长期演进（改一处全局生效），spec 跟 story 走（一 story 一份）**——不混写，spec 只引用全局篇不复制。

**内容清单**（技术标准引用不重写，业务上下文撑起的决策才是正文）：

- 领域划分与模块边界（业务域 → 模块/聚合落位）
- 通用契约指针（错误响应/分页/鉴权约定——指向 services/ 或公共依赖，不重抄）
- 横切决策（鉴权体系/多租户/审计/幂等基线）
- 非功能基线（性能/安全/可观测要求）
- 技术栈与分层：**引用项目初始化标准**（`project:new` 的 references / 项目 AGENTS.md），只记项目特有偏离

**出生时机（料齐即产，不赌固定时点）**：判定规则一条——**技术骨架已定 + 业务全景可得（PRD/backlog/原型/需求文档在项目里）→ 产；缺一样 → 跳过留给下一个有时机的入口**：

| 入口 | 行为 |
| --- | --- |
| `/project:new` 初始化收尾 | 扫项目业务文档：有 → 顺产全局篇（目录未建则首篇落盘即建）；没有 → 跳过，交接语标注「全局篇待首个需规 architect 补产」 |
| architect（每需规） | 有 → 读并对齐出 spec（偏离叫停/提修订）；缺失 → 按**业务全景（PRD/backlog/原型 + 本需规）+ 技术标准**补产，再出本需规 spec |

**演进**：后续架构变更走 `docs/decisions/` ADR + 更新全局篇，不另起炉灶。

## `.claude/rules/docs-convention.md` 落点薄索引（≤10 行）

initialize 在敏捷需求流形态下产此文件（通用形态不产）。它是**机制文件不是文档内容**——放 `.claude/rules/` 不放 `docs/`（rules/ 会话自动加载，agile-dev 各角色无需特意找文件；docs/ 保持纯文档容器）。**不放 docs-convention.md 是设计如此不是缺东西**——通用形态项目无此文件，agile-dev 落盘走 fallback（见各 command）。

模板（已有则不覆盖，initialize 不动项目既有内容）：

```markdown
# docs-convention —— 文档库落点薄索引

> 详细地图在 [AGENTS.md](../../AGENTS.md) 的「目录结构」段，本文件只做指针防漂移。

## 落点

- `docs/requirements/epic-<kebab>/feature-<kebab>/story-<标识>.md` —— 需规（用户故事+AC+业务规则）
- `docs/spec/story-<标识>.md` —— 技术 spec（架构师产，每 story 必产：分层落位/契约与模型引用/技术决策/分工）+ 呈现详设（按需附录节），文头反向链接 story
- `docs/architecture/<子系统>/<主题>.md` —— 全局架构篇（首篇）+ 子系统蓝图
- `docs/backlog/` —— 需求池（未确认要做）
- 工程产物（tasks/review/test）→ `.claude/specs/<specId>/`（不进 docs/）

> 本项目文档库实际落点如有调整，改本文件。
```

**关键约束**：不把 AGENTS.md 的目录段复制进 docs-convention.md——AGENTS.md 是真相源，本文件是指针（防两处漂移）。

## AGENTS.md 「目录结构」段敏捷形态补丁

其余目录的段片段见同目录 [general-docs-layout.md](general-docs-layout.md)（先例词表四组）。**需求流**目录在该段**追加**以下内容（替换默认 docs/ 一行）：

```markdown
- `docs/` —— 项目文档库（详见 docs/README.md）。
  - **敏捷需求流形态**（跑 `/agile-dev:design` 与 `/agile-dev:dev` 的项目）——落点约定（写文档的 agent 按此落盘）：
    - `docs/requirements/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— 需规（产品视角：用户故事+AC+业务规则+非目标）
    - `docs/spec/story-<简短标识>.md` —— 技术 spec（架构师产，每 story 必产：分层落位/契约与模型引用/技术决策/分工）+ 呈现详设（按需附录节），文头反向链接 story
    - `docs/architecture/<子系统>/<主题>.md` —— 全局架构篇（首篇，料齐即产）+ 子系统蓝图
    - `docs/backlog/` —— 需求池（未确认要做）
    - 工程产物（tasks/review/test）落工作空间 `.claude/specs/<specId>/`，不进 docs/（技术 spec 是文档资产，落 docs/spec/）
    - <扫项目 docs/ 现状填实际 epic/feature 清单与命名前缀；空项目写"暂无，按规约新建">
```

> 扫不到项目既有 epic/feature 清单时，保留占位符 `<扫项目 docs/ 现状填实际 epic/feature 清单与命名前缀；空项目写"暂无，按规约新建">`，不臆造。

## 装配判定

需求流目录在装配推导结果**经用户确认**后才装配（不自动判定，不因 DDD/需求信号自动建；信号只参与推导推荐）。

- **确认结果含需求流组** → 命令建 requirements/spec/backlog 空骨架（各一个 `.gitkeep`；architecture/ 属应用设计组，同确认才建骨架）+ AGENTS.md 目录段追加本补丁 + 产 docs-convention.md（≤10 行薄索引）。architecture 落点行（补丁与 docs-convention.md 模板中）恒保留——它定义蓝图出现时的去处，未建目录时首篇蓝图落盘即按落点建，与「骨架同确认才建」不冲突。
- **确认结果不含需求流组** → 不建需求骨架、不写落点约定、不产 docs-convention.md；AGENTS.md 目录段用 [general-docs-layout.md](general-docs-layout.md) 对应确认目录的片段拼接。
- **目录漂移**（update 时对账）：项目新出现 `docs/requirements/` 等需求流目录 → 开始跑需求工作流，update 提议补装落点约定 + docs-convention.md（用户确认后落盘）；逆向（清空需求目录）→ 提示退场（用户确认）。
