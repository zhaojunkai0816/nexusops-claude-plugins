# 知识库结构与文档落点

读项目 `AGENTS.md` 的目录段与 `docs/README.md` 的知识地图，再按项目形态判定落点。目录清单与模板由 CLI 维护。

## 创建动作

初始化只建根，目录按需创建。知识库唯一入口已存在则跳过：

```bash
nexusops-knowledge docs new readme
```

有真实知识要落时按类型建目录与首篇文档，不预建空目录、不建目录 README：

```bash
nexusops-knowledge docs new <type> --slug <kebab>
```

可用类型、落点目录与一句话定位执行 `nexusops-knowledge docs new` 查看，插件不维护第二份表。目录名与 `docs check` 的标准知识组一致，不自造顶层目录。证据指向标准目录没覆盖的形态（CLI 与 SDK 双产物、数据平台、monorepo 前端包等），用标准目录承载，必要时在目录内加子目录。需求流目录（`requirements/`、`spec/`、`backlog/`）只在用户确认要跑需求流时建，不因扫到 DDD 自动建。

## 需求流目录（用户确认后装配）

落点约定真相源是装配时写进 AGENTS.md「目录结构」段的补丁，agile-dev 各角色读它拿落点，不另产 rules 薄索引。

目录形态：spec 目录镜像 requirements，逐字一致，不在 `docs/spec/` 根下平铺。story 文件名 `story-<简短标识>.md`，与需规 story 同名；feature 共享基线固定 `_baseline.md`。命名细则与内容规约归 `product-design:requirements-design` 的 `requirements-lifecycle` 的「requirements/ 三层结构与命名」与「spec/ 目录、命名与内容」节。

本组装配时追加的 AGENTS.md 目录段补丁：

```markdown
- `docs/` —— 项目文档库（详见 docs/README.md）。
  - **敏捷需求流形态**（跑敏捷需求流技术链的项目）：
    - `docs/requirements/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— 需规
    - `docs/spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` —— story 契约（范围边界 / 结果锚点 / D 决策 / 债索引）
    - `docs/spec/epic-<kebab>/feature-<kebab>/_baseline.md` —— feature 共享基线（按需）
    - 调用方指定的工作空间 `DESIGN.md` —— 交付设计（过程产物，实现后以代码/DDL/OpenAPI 为准）
    - `docs/flows/<链路名>.md` —— 域级关键链路
    - `docs/backlog/` —— 需求池（未确认要做）
    - 工程流程产物与任务清单落调用方指定的工作空间（交付卡 `TODO.md`）；无卡会话任务 → `.claude/todo/`
    - 内容规约见 `product-design:requirements-design` 的 `requirements-lifecycle`
    - <扫项目现状填实际 epic/feature 清单；空项目写「暂无，按规约新建」>
```

## 落位

单仓把 `docs/` 放仓根。

多模块形态分两变体，判定口径是模块是否独立 git 仓。multi 工作区（根 git 加 sibling 独立 git 子仓）把知识库集中到 workspace 根 `docs/`：跨模块知识（产品域、端到端链路、模块契约、跨模块决策、共享基建）放工作区根，模块仓默认不建，确有独有复杂度经用户确认后按需薄建。monorepo（单 git 仓多模块）把知识库集中到仓根 `docs/`，模块目录默认不建 docs/，模块特有上下文走模块级 `<module>/AGENTS.md` 薄版（约 30-60 行），该子树工作时按需加载。

monorepo 信号：JS 生态看 `pnpm-workspace.yaml`、根 package.json 的 `workspaces`、lerna 或 turbo.json；多模块构建看根 pom.xml 多 `<modules>`、`go.work`、apps 或 packages 或 services 目录各含构建文件。

两级分流：模块知识留模块，跨模块知识留工作区或仓根，接口处互相链接不复制。

### 多模块 AGENTS.md 增补

multi 与 monorepo 在 AGENTS.md「目录结构」段后增设「仓库布局」表，multi 行对象是子仓、monorepo 行对象是模块目录：

```markdown
## 仓库布局

| 目录 | 技术栈 | 职责 |
| --- | --- | --- |
| `<module-a>/` | <栈> | <一句话职责；对外契约见 docs/services/> |

> multi：各模块是独立 git；跨模块知识在本工作区 docs/；模块内部知识留模块。
> monorepo：单 git 仓多模块；跨模块知识在仓根 docs/；模块特有上下文在 `<module>/AGENTS.md`。
```

monorepo 模块级 AGENTS.md 薄版只给经确认、确有独有复杂度的模块生成：

```markdown
# <模块名>

<一句话模块定位。>

## 技术栈（只写与根不同的）

## 起停/构建（模块内命令，根级已有的不重复）

## 目录结构（AI 不知道会写错的）

## 禁止事项（模块特有红线；通用红线在根 AGENTS.md / .claude/rules/）
```

## 不进知识库的归置

执行用任务清单（「写个 todo、任务清单、开发顺序、排期」）有交付卡写卡内 `TODO.md`，无卡写 `.claude/todo/<YYYYMMDD>-<slug>.md`（勾选制，干完删）。不建根 `TODO.md`，批次产生的全部剩余动作（含跨批、跨仓）都落卡内 `TODO.md`。

环境预装与工作空间初始化落项目 `.claude/commands/project-workspace.md`，范围是外部依赖体检、依赖安装、git hooks 与插件补齐，机器私有值仍在 `project.local.yaml`。

标准根载体 `README.md`、`AGENTS.md`、`project.*.yaml` 按职责就地保留，不迁进 `docs/`。根 `README.md` 是项目门面，讲「是什么、怎么开始、仓库组成、关键命令」，不是知识库索引；派生清单（skill 表、状态表）用一行源命令指针，不整篇改成目录表。

## 存量迁移

规范结构是目标态，项目既有布局只作迁移来源：散落 `*.md`、自造目录、错位文件、非规范命名对账出偏差清单，经用户确认后归拢进标准目录并统一命名。

存量系统不反向生成现状文档，模块清单、依赖树、端点、字段、列字典直接读代码、DDL、OpenAPI 或 CRG。外部 wiki 与文档站的正文不复制，仓内只留入口指针。仓库即知识库（产物本体是文档的仓）时治理对象是根结构，不套「应用加 docs/」。
