---
name: ainmm-init
description: "AI 上下文初始化方法论：项目冷启动扫描真实信息，生成 AGENTS.md 地图、docs/ 骨架、MEMORY.md、环境预装清单与机器私有信息收口，装配协作机制 rules 与提交门禁，可选装版本模块 / 知识库结构 / CRG 接入。当用户要「初始化 AI 上下文、新项目冷启动、生成 AGENTS.md、建项目上下文与知识库、老项目上车」时使用。"
user-invocable: false
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
---

# ainmm-init —— AI 上下文初始化

`/project:new` 主会话加载本 skill。骨架由入口先执行 `project:project-scaffold` 的「一、新建」落成；已有构建文件或源码目录的项目跳过骨架，本 skill 不搭骨架。Windows 上 `python3` 按 `python3 → python → py` 择一执行。

## 模式与交互

| 模式 | 进入条件 | 行为 |
| --- | --- | --- |
| 执行（默认） | 其余 | 步骤 1-12 顺跑：扫描 → 决策 → 按决策写盘 → 报告 |
| 扫描模式 | 用户明确「只扫描 / 先看方案」 | 只做步骤 1-3，输出装配方案与待决策项，不写任何文件 |
| 重生成 | 已有产物 + 用户确认「覆盖」 | 按步覆盖；未确认只补缺失，不覆盖既有产物 |

- AskUserQuestion 单次 ≤4 题、超了分批。
- 用户已明确的项不重复问。
- headless / 交互不可用 → 取推荐默认并记 open items。
- 用户说「你看着办」→ 给具体推荐方案，要一次显式确认。
- 决策缺项记「待确认」并在报告列出，不中断其他步骤。
- 开工用 TodoWrite 建步骤清单，进入置 in_progress、完成置 completed。

## 1. 读模板

- Read `ainmm:ainmm-norms` 的 `references/context-template.md`（结构与装配判定说明）。
- Read 同目录 `references/memory-template.md`（MEMORY.md 空索引骨架）。
- 生成类产物用本插件模板，不凭记忆重打骨架：
  - AGENTS.md ← [模板](references/templates/AGENTS.md.tmpl)
  - PREREQUISITES.md ← [模板](references/templates/PREREQUISITES.md.tmpl)
  - project.example.yaml ← [模板](references/templates/project.example.yaml.tmpl)
- 列可用模板：`python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" list`
- 流程：`templates.py copy <模板> <目标>` → 填占位符 → `templates.py check <目标>`

完成判据：骨架从模板 copy，不凭记忆重打；生成后 `templates.py check` 退出 0。

## 2. 扫项目现状

用 Glob / Grep / Read / Bash 按下表收集：

| 扫什么 | 从哪扫 | 记什么 |
| --- | --- | --- |
| 技术栈与版本 | Java `pom.xml` / `build.gradle`；前端 `package.json`；Go `go.mod`；Python `requirements.txt` / `pyproject.toml`；Makefile / Taskfile | 栈名 + 版本 |
| 目录结构 | 项目根关键目录 | 目录 + 一句话用途（只列 AI 不知道会写错的） |
| 已有上下文产物 | `AGENTS.md`、`docs/`、`MEMORY.md`、`.claude/rules/` 基础机制文件、`project.local.yaml` / `project.example.yaml`、`.mcp.json(.example)`、`.gitignore` 排除行 | 存在性清单（versioning 存在性留给步骤 3 判定） |
| 本地开发与部署 | `scripts/`、`deploy/*.sh`、README 起服务命令 | 端口、健康路径、网关入口 |
| 构建与测试命令 | Maven `<modules>`；前端 `package.json` `scripts`；Go `go build` / `go test`；pytest markers（`pyproject.toml` / `pytest.ini`） | 真实命令 |

完成判据：
- 五行各有证据。
- 扫不到的如实记录，不编技术栈、命令、约定、依赖版本。

## 3. 装配决策（AskUserQuestion 收齐 → 装配方案）

按步骤 2 证据形成候选，AskUserQuestion 强问确认（Q1-Q3 + 覆盖策略 + 插件子集，≤4 题一批）。

- 确认结果写入「装配方案」（装什么、跳过什么 + 依据）。
- 后续步骤按方案走，用户未确认的分支不加载、不引用。

### 通用布局信号

- 产物形态：`package.json` 的 `exports` / `files` 与 `bin/`，`pom.xml` / `build.gradle` 应用还是库。
- 脚本集合：`scripts/` 与 `deploy/`，纯 `*.md` 仓库。
- 工作区三分支（口径 = 模块是否独立 git 仓）：单仓、multi（sibling 独立 git 子仓）、monorepo（单仓多模块）。
- monorepo 信号：`pnpm-workspace.yaml`、根 package.json `workspaces`、lerna / turbo.json。
- monorepo 目录与构建信号：`go.work`、apps / packages / services 各含构建文件、根 pom.xml 多 `<modules>`。

### Q1 知识库

- 先盘点既有知识载体与规范结构的偏差（形态与处置见 `ainmm:ainmm-knowledge` 结构 reference 第一步）。
- 既有布局不是遵循对象：自造目录 / 散落文件列迁移清单（确认后交 `/ainmm:update` 结构重组模式归拢）。
- 外部 wiki / 文档站只留入口指针不复制。
- 「仓库即知识库」按产物形态例外。
- 无既有载体 → 初始化只建根：步骤 7 跑 `init` 建 `docs/` + README，不预建子目录。
- 目录按需创建：有真实知识要落时再 `add <类型>`。本次扫描到已有可归位的知识（散落文档、既有 ADR / 债务），按归属 `add` 对应目录并迁入，不建空目录。
- 需求流目录只在用户确认要跑需求流时建。
  - 信号：已有 `docs/requirements/` 等需求目录。
  - 或用户明说要跑 `/agile-dev:design` / `/agile-dev:director`。
  - 不因扫到 DDD 自动建。
- 多模块形态加一问「知识库落根 docs/，模块是否按需薄建」。
  - multi = workspace 根、monorepo = 仓根。
  - 默认不建。
  - monorepo 薄建对象是模块级 AGENTS.md，而非模块 docs/。
- 确认结果含需求流目录 → 步骤 7 建目录 + 步骤 6 AGENTS.md 目录段补丁。
- 存量系统：不从代码反向生成现状文档，只从既有方案 / 复盘提炼（人工确认后落 `decisions/` / `domain/`）。

### Q2 版本模块

| 信号 | 推荐与动作 |
| --- | --- |
| 发版产物给下游（库 / 基础组件）、多模块 Maven、容器 / CI 交付（`deploy/`、Dockerfile、`CHANGELOG.md`、`chore(release): vX.Y.Z` 提交） | 置首推荐「启用」→ 步骤 8 生成 versioning.md + 步骤 9 装版本门禁 |
| 纯文档仓库、无发版产物的脚本 / 配置集合、无下游消费版本的个人工具 | 推荐「不启用」，两步都跳过，不引用 `project:version-management` |
| 用户明说不要 | 不问，直接标「不启用」 |

- 门禁形态 `nexusops-plugins version check`（freeze / bump / pom-sync）。
  - 判定细节 `nexusops-plugins explain version-*`。
- `check-ai-signature.sh`（署名校验 + 溯源）与版本无关，默认装（步骤 9）。
- `project:version-management` 设 `disable-model-invocation: true`。
  - Claude 不能经 Skill 工具调它，直接 Read 其 references。

### Q3 CRG 接入

| 信号 | 推荐 |
| --- | --- |
| 信号全绿（`.claude/code-review-graph.yaml` + `.mcp.json` 条目 + `graph.db` >0 字节） | 「已就绪」：只补 AGENTS.md 代码探索段 + 步骤 11 对账 |
| 有源码仓 | 置首推荐「接入」，附一句收益（结构化查调用链 / 影响面，token 中位省 ~65x）→ 步骤 6 写段 + 步骤 11 落地 |
| 纯文档 / 无源码仓 | 「不接入」，两处都跳过 |

- CLI 可用性：`which code-review-graph` 不在 PATH 不等于不能用。
  - `uvx code-review-graph --version` 再验。
  - CLI 未装不是「不接入」理由，确认后 agent 自装。
- workspace 之外的协作仓：代码 import 基座包名、文档提及 → 路径收 `project.local.yaml` 的 KEY。
- 后续 agent 遇图谱需求时按 `code-review-graph:code-review-graph` skill 的「接入自理」再问用户。

> 结构不是一次定死：已初始化项目 docs 结构变化（开始跑需求、从纯文档变应用）由 `/ainmm:update` 做 docs 结构漂移对账提示重选（用户确认后才落盘）。

完成判据：装配方案五项（Q1 / Q2 / Q3 / 覆盖策略 / 插件子集）各有确认结果或「待确认」标记。

## 4. 机器私有信息收口（`project.local.yaml`）

「每台机器不一样」的私有信息（仓外参考仓 / 基座仓绝对路径、账号 / 密码 / 连接信息）收口到 `project.local.yaml`，生成物一律引用 KEY，禁写实际值。

| 载体 | 放什么 | 入库 |
| --- | --- | --- |
| `project.local.yaml`（`nexusops.env` 分节） | 机器私有值 | 否（gitignore） |
| `project.yaml`（顶层 `nexusops` 分节） | 团队共享配置 | 是 |
| `project.example.yaml` | 模板（只放占位符） | 是 |

- KEY 命名规则：
  - 语义化大写、不加组织 / 品牌前缀。
  - 仓外参考仓 → `REPO_<仓库名大写>`。
  - 连接信息用应用实际变量名（`DATABASE_URL`、`APP_TIMEZONE`）或服务限定名（`MYSQL_*`）。
  - 按归属加限定词，避开通用名（`HOST` / `PORT` / `USER` / `PATH` / `HOME` / `SHELL` / `TZ`）。
  - bash 需要时 `nexusops-plugins env` 输出 `KEY=value` 供 eval。
  - 载体规范见插件库 `.claude/rules/plugin-config.md`。
- 收集信号：步骤 2/3 发现 workspace 之外的协作仓 → `REPO_*`。
- 连接信息优先用应用实际读取的变量名。
- 落盘六步：
  1. 产 `project.example.yaml`，KEY 集随项目变、不整文件 cp。
  2. 骨架按 `ainmm:ainmm-norms` 的 `references/context-template.md`「project.local.yaml 骨架」节。
  3. `nexusops.env` 只放 KEY + 空值 / 占位符，禁真实值。
  4. 产 `project.local.yaml`，按实情填实，扫不到的 KEY 留空待用户填。
  5. 项目 `.gitignore` 补 `project.local.yaml` 行（缺则补）。
  6. 已有 `project.local.yaml` → 只补缺失 KEY 不覆盖。
- 旧 KEY `DOC_AUTHOR` → 删除该 KEY 与生成物引用。
- KEY 清单写入装配方案回显（用户可改，改模板同步）。
- **规则预设声明（使用技术栈规则时）**：
  - 项目内 vendored：预设解包到项目目录（如 `.nexusops/preset`），`project.yaml` 顶层写 `nexusops.preset: .nexusops/preset`，该目录按项目实际决定入库或 gitignore。
  - 机器级：预设解包到 `~/.nexusops/preset/<version>`，`project.local.yaml` 写 `nexusops.preset: <绝对路径>`。
  - 校验：`nexusops-plugins list -f json` 能加载预设才算完成；失败如实告知安装步骤，不静默当未配置。
- 旧载体（`workspace.local`、`workspace.example`、`settings.local.json`）由 `/ainmm:update` 迁移。

### 插件启用（项目级，按栈裁剪，默认不全家桶）

| 扫到的栈 | 启用插件 |
| --- | --- |
| Java | `java`、`jacoco`、`autotest`、`db` |
| Go | `go`、`autotest`、`db` |
| React / Vue / FastAPI | `react` / `vue` / `python` |
| 交付链常用 | `code-review`、`agile-dev`、`code-review-graph` |
| 纯方法论按需 | `tdd`、`debug`、`performance` |
| 恒选 | `ainmm`（观测采集，唯一可用户级常开的跨项目观测基础设施） |

- 带 hook 的插件一律项目级启用：用户级全局开会让 hook 在所有项目的每次编辑、Bash、Stop 触发。
- 写项目 `.claude/settings.json`：python3 最小 merge。
  - 补 `extraKnownMarketplaces.nexusops-plugins`（git 源 `ref: dev`）。
  - 补 `enabledPlugins` 子集。
  - round-trip 校验失败还原不落盘。
  - 已有条目只补不改。
  - `permissions.allow` 不动（CRG 白名单由步骤 11 补）。
- worktree 基线（机械项，git 项目）：同一最小 merge 补 `"worktree": { "baseRef": "head" }`。
  - 缺则补，已有不覆盖。
  - 原生 worktree 从当前本地分支最新提交派生，不落到远端默认分支。
- 安装：读本机 `~/.claude/plugins/installed_plugins.json`。
  - 缺失由主会话自动 `claude plugin install <id>@nexusops-plugins --scope project` 补装记录。
  - scope=user 或本项目已装跳过。
  - 失败如实提示、不静默，重启 Claude Code 生效。
- committed 声明不触发新机器拉取（安全设计）。
  - 队友全新机器先手动装一次 `ainmm` 才能跑本 skill。
  - 命令进步骤 5 的 §0。
- ZCode 在「设置 → 插件」里启用。
- MCP 仍按需 `.mcp.json` 不强制全队。

完成判据：四项落盘或如实注明跳过原因（`project.example.yaml` / `project.local.yaml` / `.gitignore` 行 / `settings.json`）。

## 5. 生成 `PREREQUISITES.md`

项目的外部依赖真相源（团队共享、入 git，机器私有值只列 KEY 索引不写值）。

先 `python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" copy PREREQUISITES.md.tmpl PREREQUISITES.md` 落骨架，再按下表逐节填实，最后 `templates.py check PREREQUISITES.md` 清占位符：

| 节 | 填什么 | 空时 |
| --- | --- | --- |
| §0 通用基线 | Claude Code / ZCode 版本基线 + git、curl、bash + 队友新机器手装 ainmm 命令 | 常留 |
| §1 CLI 前置检查 | 按栈与装配方案列（CRG → `uv` / `uvx` + `code-review-graph` + pyyaml；MySQL 配置 → `mysql` 客户端；前端 E2E → `playwright-cli`）；安装命令与插件库根 `PREREQUISITES.md` §1 对齐 | 「无」 |
| §2 语言与工程栈 | 步骤 2 扫到的栈逐行含版本（从构建 / 锁文件取，扫不到留 `<按项目实际填>`） | — |
| §3-§9 | 质量度量 / CRG / 测试覆盖率 / 部署与数据库 / 浏览器工具 / 前端辅助 / 可选增强，按项目实际启用填；依赖服务注明「远端」不要求本机安装 | 「无」（不删节，节号稳定） |
| §10 一键体检 | 按已列项生成可复制执行的 `command -v` 检查块（缺失打印安装提示） | 常留 |
| §11 装不上怎么办 | 固定三条：缺什么报什么、网络受限镜像、装完重启会话 | 常留 |

- 来源 = 步骤 2 扫到的栈与版本 + 步骤 3 装配方案 + 步骤 4 的 KEY 清单。
- 只写项目实际用到的，不套全家桶。
- 幂等：已存在只补缺失节 / 行，用户明确要求覆盖并确认后才重生成。
- 纯文档仓保留 §0 / §10 / §11，其余写「无」。
- 与插件库根 `PREREQUISITES.md` 分工：那份是插件库自身的外部依赖清单，不引用、不复用全文、不写插件库路径。

完成判据：文件按上表生成；KEY 索引只列 KEY 与用途，不列值。

## 6. 生成 `AGENTS.md`（~100-200 行，地图而非手册）

先 `python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" copy AGENTS.md.tmpl AGENTS.md` 落骨架（已存在用 `--force`），再按段填实，最后 `templates.py check AGENTS.md` 清占位符。

- 文件头保留模板「本文件只放地图与入口……不复述」句。
- 「上下文分层」段写清本文件与 rules、pitfalls、docs 的边界。
- 段落写法表：

| 段 | 写法 |
| --- | --- |
| 概览 / 技术栈 / 业务领域 | 步骤 2 证据填实 |
| 目录结构 | 写 `docs/` 一行指针 + 已建目录，不预列未建目录。
  - 需求流目录已确认 → 追加「需求流目录」补丁（`ainmm:ainmm-knowledge` 结构 reference「需求流目录」节）。
  - 其余只写 `docs/` 指针（详见 docs/README.md），子目录按需创建。
  - 外部 wiki 只写入口指针。
  - 多模块 → 增设「仓库布局」模块清单表（multi 行对象 = 子仓、monorepo = 模块目录） |
| 关键编码约定 | 「AI 不知道就会写错」的写这里；「只是写不够好」的放 docs/ 链接 |
| 本地开发 | 只写脚本入口，不写裸命令。
  - 缺脚本先落 `scripts/<动词>.sh` 薄脚本。
  - 已有 `deploy/` 入口直接引用。
  - 补一行「环境预装与一键体检：见 `PREREQUISITES.md`」 |
| 工作树隔离 | git 项目按模板原样写入，`<发起时所在分支>` 取 `git branch --show-current` 填实。
  - 非 git 项目整段删除 |
| 代码探索（Q3 接入 / 已就绪才有） | 按模板四件写入：CRG 优先、硬约束、deferred 降级链、手册 skill 指针。
  - repo_root 取值指 KEY，禁写实际值。
  - 不接入则整段删除不留空标题 |
| 机器私有信息 | 任何段涉本机绝对路径 → 引用 KEY，禁写实际值 |
| 禁止事项 | 只写项目特有红线（如禁某库、某写法）。
  - 通用红线一行指针，不复述 rules 条目 |

- monorepo 模块级 `<module>/AGENTS.md` 薄版（30-60 行）。
  - 默认不建，用户确认后逐模块扫描填实生成（已存在跳过）。
  - Claude 在该子树工作才按需加载。

- 占位符原则：扫到的填实，扫不到保留 `<按项目实际填>`，不臆造。
- 已有 AGENTS.md → 用户确认「覆盖」才重生成，否则跳过、只补缺失项（docs 骨架、MEMORY.md、机制 rules 照建）。

完成判据：读生成文件自答「项目做什么？特定领域知识是什么？哪些事不能做？」三问全答上。

## 7. 生成 `docs/` 骨架

初始化只建根，目录按需创建（创建动作见 `ainmm:ainmm-knowledge` 结构 reference「创建动作」节）：

```bash
# 建 docs/ 与 docs/README.md（幂等；已存在跳过）
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/knowledge-scaffold.py" init

# 本次有可归位的真实知识时，按归属建对应目录（不建空目录）
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/knowledge-scaffold.py" add decisions
```

- `docs/README.md` 由脚本产出（目录表 + 索引 + 知识地图 + 跨目录约定），是知识库唯一入口，不凭记忆重打。
- 建议 `project.yaml` 配 `nexusops.knowledge.enabled: true`。
- 索引用缺省 `files` 模式（逐文件列举），不依赖目录 README。
- 目录按需创建，不建目录 README。目录定位统一在根 README。
- 目录已存在跳过，不覆盖。
- 多模块形态建在根 `docs/`（multi = workspace 根、monorepo = 仓根），模块不建（用户确认薄建个别模块除外）。
- 需求流目录：落点约定 = 步骤 6 AGENTS.md「目录结构」段补丁（真相源唯一），未确认不落补丁。
- 业务规则 / 决策只从人工确认的来源沉淀，不从代码反向生成现状文档（规约见 `ainmm:ainmm-knowledge`「存量系统：不反向生成文档」节）。
- 既有布局偏差项列迁移清单交 `/ainmm:update` 结构重组模式，本 skill 只建规范结构。
  - 不另产 `.claude/rules/docs-convention.md` 薄索引（存量由 update 提议迁移合并后删除）。

完成判据：`docs/README.md` 存在，本次要建的目录已创建，无目录 README。

## 8. 生成 MEMORY.md 与机制 rules / 红线文件

### MEMORY.md

- 项目根无 → cp `ainmm:ainmm-norms` 的 `references/memory-template.md` 落盘（空索引骨架，不重打）。
  - 同步补项目 `.gitignore` 两行：`.claude/memory/` 与 `MEMORY.md`。
- 已有 → 不覆盖。
  - `.gitignore` 缺两行仍补（机械项）。

### 机制 rules（项目 `.claude/rules/` 缺才生成；扫真实信息填实）

- **context-layering.md**：按 `ainmm:ainmm-norms` 的 `references/context-layering.md` 落。
  - 判定句进 rules，完整判例进 pitfalls，AGENTS 只留指针。
  - 场景规则可加 `paths`（如模块专属红线），提交、凭据、发版、安全保持常驻。
- **verification-gates.md**：底稿 = 本 skill 的 `references/verification-gates.md`。
  1. 底稿含门序、判定口径、受影响集命令表、全量触发条件。
  1. 按检测到的栈取底稿「各栈命令形态速查」对应段。
  1. 按检测到的栈取底稿「各栈命令形态速查」对应段。
  1. 扫构建与测试配置（`pom.xml`、`pyproject.toml`、`go.mod`、`package.json`、Taskfile、Makefile、pytest 配置）提取真实命令填进 Gate1-4。
  1. 命令一律落脚本入口（`bash scripts/check.sh` / `build.sh` / `test.sh <受影响参数>` / `dev.sh`）。
     - 缺脚本先补薄脚本（Java 构建脚本内置坏桩防护）。
     - 真实命令留在脚本里，不写进 rules。
     - 工具链模板按栈配 `project:project-scaffold` 的 references。
- **versioning.md**（仅 Q2 确认启用时生成）。
  - 骨架 = `project:version-management` 的 `references/versioning.md`。
  - 填项目现状：当前版本号、模块结构、发版方式 / 脚本路径、是否 0.y.z-SNAPSHOT、多模块版本布局（`${revision}` 锁步还是字面）。
  - 发版形态四类：产品库、持续部署服务、前端 monorepo、存量手工。
  - 已有版本规范跳过。
  - 未启用不生成。

### 红线与陷阱

- **`.claude/rules/known-bad-patterns.md`**（红线精选 + 索引，100 行内）。
  1. 按检测到的栈每栈挑 3-5 条「不知道就会写错、且最常踩」。
  1. 条目格式「反例 → 正解 → 错因」。
  1. 通用红线只取 commit、workflow（底稿 [general.md](references/pitfalls/general.md)）。
  1. 协作流程偏航归 `collaboration-contract.md`，不在此重复。
  1. 项目专属红线前与用户确认（不臆造）。
  1. 不复述 AGENTS.md 禁止事项（AGENTS.md 只留项目特有红线 + 本文件指针）。
- **`.claude/pitfalls/<stack>-pitfalls.md`**：每栈一个文件。
  - 骨架 cp 本 skill `references/pitfalls/` 底稿。
  - 底稿：java / react / vue / pytest / general。
  - 无底稿的栈（python / go）由项目发现填实不预写，检测不到的栈不生成文件。
  - Grep 项目代码库发现项目专属陷阱填实（「反例 → 正解 → 错因」结构，新增前与用户确认）。
  - 三层落点、P0/P1/P2 分级约定见 `ainmm:ainmm-norms` 的 `references/pitfalls-layout.md`。
- **`collaboration-contract.md`**：整文件 cp 底稿（逐字一致不重打）。
  - 源 `ainmm:ainmm-norms` 的 `references/collaboration-contract.md` → 项目 `.claude/rules/`。
- **代码探索**：落 AGENTS.md「代码探索」段（步骤 6）。
  - repo_root 实际值是机器私有信息，真相源在 `.claude/code-review-graph.yaml` 与 `project.local.yaml`。
  - 方法论在 `code-review-graph:code-review-graph` skill，落 rules 属复述。
  - 存量 `.claude/rules/code-exploration.md` 由 `/ainmm:update` 提议迁移。

完成判据：装配方案要求的文件逐一存在；已有机制文件与陷阱清单未被覆盖。

## 9. 落地 Gate0 提交门禁（git hooks）

分工：模型侧提交纪律（凭据、debt 台账、过程产物、私有配置）已由已装插件 hook 兜住；本步装项目 git hook 管「人的提交」，两边同规则同判定、不重复装配。

用安装脚本一次装好，不手抄接线。门禁逻辑模板在 `ainmm:ainmm-norms` 的 `references/scripts/`，薄转发 hook 模板在 [references/templates/githooks/](references/templates/githooks/)：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/install-git-hooks.py" --project <项目根> [--husky web/.husky] [--with-crg] [--force] [--dry-run]
```

- 复制 `commit-gate.sh`（pre-commit）到项目 `scripts/`。
- 复制 `check-ai-signature.sh`（commit-msg / post-commit）到项目 `scripts/`。
- 复制 `provenance.mjs` 到项目 `scripts/`（会话溯源；check-ai-signature.sh 按同目录解析）。
- 接三个转发 hook：`pre-commit` / `commit-msg` / `post-commit`。
- hook 目录：`.git/hooks`、`core.hooksPath` 或 husky。
- commit-msg 注入 AI 署名与会话 id。
- post-commit 写溯源台账。
- Q2 启用版本模块：先把 `version-gate.sh` 拷到项目 `scripts/`（源 `project:version-management`）。
- 拷好再跑安装脚本，检测到 `version-gate.sh` 即自动接进 pre-commit。
- 幂等：已有项目脚本默认不覆盖（`--force` 覆盖）。
- 转发 hook 按模板生成，可重跑刷新。
- husky 项目传 `--husky <子包>/.husky`。
- 转发 hook 用 `git rev-parse --show-toplevel` 定位根脚本，不写子包相对路径。

完成判据：门禁脚本在 `scripts/`、三个转发 hook 已接、`--dry-run` 无待写项。未启用版本模块则 pre-commit 无版本行。

## 10. 观测脚手架清理

采集已由插件级 hook 接管，台账落全局 `~/.nexusops/observation/`（不进 git）；本 skill 不往项目装任何观测脚手架。
唯一动作：清理旧版（≤0.10）项目级脚手架：

1. 读项目 `.claude/settings.json`（无则零动作）。
2. 扫 `hooks` 键里 command 段的 `.claude/observation/scripts/obs-capture.sh` 旧条目。
3. 列出并说明「插件级 hook 已接管采集，项目级条目留着会双采重复计数」，确认后 python3 移除。
   - python3 读现有 → 删观测条目 → 保留其余 → 写回。
   - `json.loads` round-trip 校验，失败还原不落盘。
4. 旧版 `.claude/observation/` 目录不删不动，提示用户可自行归档或删除。
5. 全新项目零动作，输出说明「观测已由插件 hook 采集到全局 `~/.nexusops/observation/`」。

> settings.json 的 hooks 条目必须是 `{"matcher", "hooks": […]}` 嵌套结构。
> 扁平旧格式（`"hook"` 单数键）会让整个 settings.json 解析失败连累 permissions，检测到先修复为嵌套再移除（用户确认后改）。
> 采集架构与台账格式见 `ainmm:ainmm-observation` 与 `nexusops-observability`（CLI 仓 `@nexusops/plugins-observability`）。

完成判据：无旧条目或已确认清理；输出说明采集现状。

## 11. CRG 代码图谱接入（Q3 接入 / 已就绪才做）

目标四件齐备：写入端（图谱 + git hook）+ 读取端（MCP 配置 + 权限白名单）+ AGENTS.md「代码探索」段（步骤 6 已落）+ 验证。
agent 自理，不拿「请自己跑命令」打发用户：

- `.claude/code-review-graph.yaml`：不存在则按步骤 3 判定的布局生成。
  - multi：`enabled` / `mode` / `workspace_root` / `repos`。
  - single：`enabled` / `mode` / `repo_root`。
  - monorepo → single，repo_root = 仓根不拆库。
  - 字段语义与模板见 `code-review-graph` 插件 README「配置」节。
  - 配置不进 git。
  - `repo_root` / `workspace_root` 写实际绝对路径。
  - 仓外路径扫不到 → 提示用户填 `project.local.yaml` KEY 后再补（不臆造路径）。
  - 已存在只对账提示差异（sibling 仓可提议补进 `repos`，确认后改）。
- `.mcp.json` + `.mcp.json.example`：python3 最小 merge + round-trip 校验。
  - 仅缺 `mcpServers.code-review-graph` 条目时添加。
  - command 用 `uvx`，不写绝对路径。
  - GUI PATH 不含 `~/.local/bin` → 只改本机 `.mcp.json` 为绝对路径。
  - 已有条目只校验 command 是 `uvx` 或绝对路径。
  - example 样板同步进 git。
  - `.gitignore` 排除 `.mcp.json`（缺则补）。
- settings.json 权限白名单：`permissions.allow` 追加 `"mcp__code-review-graph"`（server 级一条）。
  - python3 最小 merge。
  - 文件不存在则新建。
  - 项目约定 settings.json 不进 git → 写 `.claude/settings.local.json`。
  - 缺这步 subagent 每次调 CRG 弹权限，后台 agent 被拒后回退 Grep / Read，图谱形同虚设。
- register + build + git post-commit hook。
  - 用 Skill 工具加载 `code-review-graph:code-review-graph`，按其「接入自理」执行幂等三态。
  - CLI 未装先 `uv tool install code-review-graph`。
  - register ≠ build，两步独立都跑。
  - 不便自理时告知用户跑 `/code-review-graph:setup`（仅手动触发，Claude 不能代调）。
- 验证：每仓 MCP `list_graph_stats_tool(repo_root=<绝对路径>)` 节点 >0 且语言正确。
  - settings 白名单在位。
  - `.mcp.json` 条目本次新加 → 提醒用户重开会话 / 重载 MCP 才生效。

完成判据：四件逐一验证通过，或按装配方案注明跳过依据。

## 12. 验证与输出

1. 读生成的 AGENTS.md 自答三问，答不全 → 补对应段落。
2. 输出顺序：先结论（生成 / 跳过 / 待确认），再文件清单，再装配方案回显，最后下一步精确命令。
   - 默认 → `/ainmm:ainmm-guide`（成熟度评估 + 短板 + 提升路径）。
   - 演进后物料漂移 → `/ainmm:update`（含形态漂移提示补装模块）。
   - 数据积累后 → `ainmm:ainmm-observation` 出 skill 使用报告。
   - 跑需求流的项目 → 需求工作流各 agent 按 AGENTS.md「目录结构」段落点约定落需规与详设。
3. 用户可见文本不出现内部代号（ML 等级、规则 ID、脚本名、环境变量），换结果语言。

完成判据：
- 三问答全。
- 清单与装配方案回显完整。
- 下一步命令可直接粘贴执行。

## 红线

- 搭骨架只给新项目、只搭骨架：project 插件不可用如实停下。
  - 不静默跳过骨架继续建上下文（会产出占位符上下文）。
  - 骨架只含基础设施、必配基础组件与健康检查，禁业务代码（边界见 `project:project-scaffold`「初始化约束」节）。
- CRG 接入只补缺不覆盖，register 纯增量不动其他项目仓库。
- 不臆造、失败不阻塞：扫不到的信息留占位符 `<按项目实际填>`。
  - 不编技术栈、命令、约定、陷阱、依赖版本，不报错中断。
  - 生成物禁机器私有信息：入库产物不写本机绝对路径与真实人名，一律引用 KEY。
  - 机器私有文件本体不进 git。
- 不碰既有 rules / pitfalls：已有机制文件与陷阱清单都不覆盖（用户明确要求覆盖并确认后才重生成）。
- 不碰代码：本 skill 只建文档骨架 + 机制 rules + 常用操作脚本入口，不改业务源码。
- 禁常用操作只写裸命令或口头约定：先落 `scripts/` 薄入口（起服务、构建、检查、测试），AGENTS.md 与 rules 只写入口。
  - 缺脚本且无法确认命令时如实标待确认，不拿裸命令兜底。

## 何时读 reference

| 要做什么 | 读哪 |
| --- | --- |
| AGENTS / docs / MEMORY / project.local.yaml / PREREQUISITES 骨架 | 可复制模板 `references/templates/*.tmpl`（本 skill）+ 判定说明 `ainmm:ainmm-norms` 的 `references/context-template.md`（步骤 1 已读） |
| MEMORY 空索引骨架 | 同目录 `references/memory-template.md`（步骤 8 cp） |
| 知识目录清单 / 按需创建 / 创建动作 | `ainmm:ainmm-knowledge` 结构 reference |
| 知识内容方法论 | `ainmm:ainmm-knowledge` |
| 审计与深度契约 / 技术债台账 | `ainmm:ainmm-knowledge` / `ainmm:ainmm-knowledge` |
| 陷阱三层结构约定 | `ainmm:ainmm-norms` 的 `references/pitfalls-layout.md` |
| 代码探索方法论与 AGENTS.md 代码探索段骨架 | `ainmm:ainmm-norms` 的 `references/code-exploration.md` + `code-review-graph:code-review-graph` skill |
| 门禁底稿（门序 / 判定口径 / 受影响集表 / 全量触发条件） | 本 skill 的 `references/verification-gates.md` |
| collaboration-contract / known-bad-patterns 骨架 | `ainmm:ainmm-norms` skill 的 references |
| 版本模块方法论（Q2 启用后才引用） | `project:version-management` |
| 观测台账机制明细 | `ainmm:ainmm-observation` skill 与 `nexusops-observability` |
