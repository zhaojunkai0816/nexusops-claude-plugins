# AGENTS.md / docs/ / MEMORY.md 上下文模板

> initialize skill 生成 ML1 起点骨架时参照。占位符 `<...>` 标注"按项目实际填"，不臆造；扫到真实信息则替换占位符。
> 借鉴 AINMM 框架（ML1 已感知级）
> **载体分层**：AGENTS.md 只写地图与「AI 不知道就会写错」的事实；机制约束在 `.claude/rules/`，完整陷阱在 `.claude/pitfalls/`，why 与长尾在 `docs/`——同一事实只留一处，其他载体写指针、不复述值。完整判据（加载域、投影声明、条件加载、验收四测）见 `ainmm:ainmm-norms` 的 `references/context-layering.md`。

## AGENTS.md 骨架（~100-200 行，地图而非手册）

```markdown
# <项目名>

> 本文件只放地图与入口：项目是什么、东西在哪、怎么跑、去哪查细则。操作步骤、机制口径、红线反例在各自单一出处维护，本文件不复述。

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
- **硬约束**：① 任何 CRG 工具显式传 `repo_root=<仓库绝对路径>`（多仓工作区不传必 0 节点；取值速查：`.claude/code-review-graph.yaml` 的 `repo_root`/`repos` 字段 + `project.local.yaml` 里 `REPO_<仓库名大写>` KEY——机器私有路径不入库）；② `get_minimal_context` 先行、`detail_level="minimal"` 默认；③ 图谱只含**已提交**改动，查图前想反映未提交改动先手动 update。
- CRG 工具通常是 deferred——先 ToolSearch 载入（`select:mcp__code-review-graph__<工具名>`）再调；调用报错才回退 Grep/Read 并显式告知用户（不静默降级）。图谱随 git commit 自动增量更新（post-commit hook），无需手动维护；完整用法（30 工具/工作流/FAQ）见 `code-review-graph:code-review-graph` skill。

> 本段为条件段：未接入 CRG 则整段删除，不留空标题。**不另产 `.claude/rules/code-exploration.md`**——方法论在 `code-review-graph:code-review-graph` skill（落 rules 属复述），repo_root 实际值是机器私有信息（yaml 与 `project.local.yaml` 都不进 git）。

## 本地开发

> 常用操作一律走项目脚本入口（`scripts/`、`deploy/` 或项目既有脚本），本段只写入口，不写裸命令。缺脚本的常用操作先补薄脚本，再写入口。

- 起服务：<脚本入口。例 `bash scripts/dev.sh` / `bash deploy/deploy.sh`>
- 构建：<脚本入口。例 `bash scripts/build.sh`>
- 检查：<脚本入口。例 `bash scripts/check.sh`>
- 测试：<脚本入口。例 `bash scripts/test.sh`>
- 部署预发：<脚本入口。例 `bash deploy/deploy.sh`>
- 环境预装与一键体检：见 `PREREQUISITES.md`（缺工具按文安装，不静默跳过）

## 工作树隔离（未提交改动与本任务文件重叠时）

- 开工前用 `git diff --cached --name-only`（暂存）+ `git diff --name-only`（未暂存已跟踪）取未提交文件，与本次计划改动的文件比对；未跟踪文件不算。无重叠照常在主工作区做。
- 有重叠：从当前分支最新提交新建 git worktree，分支名 `wt/<slug>`（Claude Code 用 EnterWorktree，项目 `.claude/settings.json` 设 `"worktree": { "baseRef": "head" }`；其他工具 `git worktree add <路径> -b wt/<slug> <当前分支>`），改动/验证/提交都在工作树分支；主工作区的未提交改动不 `git add`、不提交、不覆盖。
- 收尾：工作树分支提交后确认干净（有未提交/未跟踪残留停下清点，不硬删）→ 本会话用 EnterWorktree 建的调 `ExitWorktree`（未合并先 `keep`，已合并且干净才 `remove`——`remove` 会连分支一起删）；手工 worktree 用 `git worktree remove <路径>` 保留分支。能立即合回 <发起时所在分支> 就 `git merge --no-ff wt/<slug>`；被挡或稍后合 → 在 `.claude/todo/<当天日期>-merge-pending.md` 记一行（已存在则续写同一份，不另建；分支 / 目标分支 / 合并命令 / 日期），合并后 `git branch -d wt/<slug>` 并删行、全部合完删除文件。
- 开工先扫 `.claude/todo/*-merge-pending.md` 与 `git branch --list 'wt/*'`，有未合项先提醒用户处置；合并冲突停下报告，不擅自 stash、不覆盖未提交改动。

## 禁止事项（🚫 红线）

> 只写本项目特有的红线；通用红线（commit / 协作 / workflow）不在此重复。

- <例：禁 hutool，字符串走 commons-lang3>
- <例：禁手写防御性校验，用 base-validation 注解>

## 上下文分层（本文件与 rules / docs 的边界）

- 本文件是地图：布局、入口、不可推导的事实；机制约束在 `.claude/rules/`，完整判例在 `.claude/pitfalls/`，why 与长尾在 `docs/`。
- 同一事实在同一加载域只留一份；本文件与 rules 之间只写指针，不复述条文。
- 执行 skill 需要项目规范时只写 canonical 条件句，不抄 rules 条目、不描述加载过程。
- 场景规则可用 `paths` 条件加载；提交 / 凭据 / 发版 / 安全保持常驻。

## 上下文保鲜（本文件与 docs/ 的维护纪律）

- **过时即删**：内容与现状不符直接删/改，不保留「已知过时」的段落挂置。
- **禁墓碑句**：删/迁对象时引用句一并删光，不写「已退役 / 已删除 / 已迁移 /（原 X）」式变更史注记——记得旧状态的人有 git，不记得的人只被墓碑困惑。判据：删掉该句后本文档仍完整描述现状 → 它是墓碑，直接删。
- 演进史只进三个 append-only 的家：git 提交、`docs/decisions/` ADR、docs 文末状态段。
- 外部世界的弃用知识（框架/语言/标准的弃用事实，如「Jackson 2.x 已废弃某 API」）是专家内容，照常保留——墓碑句禁令只管本仓自身的演进史。

## 记忆（本地）

- 索引 `MEMORY.md` + 正文 `.claude/memory/<name>.md`（一条一事实，frontmatter: `name` / `description` / `metadata.type`），两者 gitignore，不跟 repo 走、不团队共享、跨机器不同步。
- 团队级知识不进 memory：按知识库准入三判据落 `docs/` 或项目规则（rules/pitfalls）；memory 只记个人工作态、时序细节与待续事项。
- 过时即删，不保留「已知错误」的旧记忆；引用 `file:line` 前先核对当前代码。

## AI 能力边界（让 AI 知道它能干什么）

- 可部署：通过 <CLI 工具名> 提交发布
- 可端到端验证：<协议桥/网关入口，若有>
```

> **工作树隔离段**：git 项目保留；非 git 项目整段删除。`<发起时所在分支>` 按 `git branch --show-current` 填实（如 dev/main），不臆造。

> **目录段形态说明**：上面 `docs/` 一行是最小兜底成品（通用形态默认自省写法）。

> initialize 2.6 用户确认知识目录后，按**确认目录的片段拼接**替换该行（既有布局先迁移到规范结构；外部 wiki 写入口指针）——片段见 `ainmm:ainmm-knowledge` 的 [references/general-docs-layout.md](../../ainmm-knowledge/references/general-docs-layout.md)（先例词表四组）。

> 需求流见 `ainmm:ainmm-knowledge` 的 [references/agile-docs-layout.md](../../ainmm-knowledge/references/agile-docs-layout.md)「AGENTS.md 目录段补丁」。

> **仓库布局段（多模块形态——multi 工作区 / monorepo）**：根 git + sibling 独立 git 子仓（multi）或单 git 仓多模块（monorepo）的项目，AGENTS.md 在「目录结构」段后增设「仓库布局」表（模块 ↔ 技术栈 ↔ 职责 + 分流说明；multi 行对象=子仓、monorepo 行对象=模块目录），模板见 `ainmm:ainmm-knowledge` 的 references/general-docs-layout.md「落位」节。

> **monorepo 另有模块级 `<module>/AGENTS.md` 薄版**（~30-60 行，经用户确认为确有独有复杂度的模块生成——Claude 在该子树工作才按需加载，模板同「落位」节）。单仓项目不增设。

## docs/README.md 骨架（根入口：定位 + 目录索引 + 全局约定）

根 README 只回答三件事：

- **① 知识库怎么用**（根 → 目录 README → 文件）。
- **② 有哪些目录**（生成索引，只列目录）。
- **③ 所有目录都适用的全局约定**。

**不写**：逐文件清单、单个目录的写作规范（归目录 README §1）、状态跟踪、内容正文。生成器接管 `## 索引` 标题到下一个二级标题之间的内容（README 里不需要 HTML 注释）；根索引的目录级模式需 `project.yaml` 的 `nexusops.ainmm.enabled: true` + `index.root_mode: directories`（CLI ≥ 5.3.0）。

```markdown
# docs/ —— 设计与架构文档

> AGENTS.md 做地图指路；本目录按主题存知识。根 README 只做路由与全局约定，每个子目录自己维护「§1 介绍/规范 + §2 索引」。

## 索引

## 知识地图（按需查阅路径）

- 懂名词 → domain/ · 动链路 → flows/ · 动接口 → 代码/OpenAPI 看明细、services/ 看语义 · 问为什么 → decisions/ · 查机制 → architecture/（中间件/部署） · 排错 → troubleshooting/ · 找原始资料 → references/

## 全局约定（跨目录）

- **准入三判据**：长期有效 / 代码表达不了 / 唯一真相源。
- **载体分流**：决策→decisions/、业务规则→domain/、契约语义→services/、字段级 schema/端点清单→直接读代码/OpenAPI（不写、不生成）、过程态→工作空间或 TODO。
- **命名与文头**：文件名=内容语义（日期前缀例外见各目录规范）；文头按文档类型补元数据。
- **保鲜与索引**：过时即删；文档增删后跑 `nexusops-rules docs index` 同步 `## 索引` 段，`--check` 拦漂移。
- "AI 不知道就会写错"的进 AGENTS.md，"只是写不够好"的进本目录；living 文档禁墓碑句。
```

## 目录 README 骨架（每个有文件的目录一份；固定两段式）

§1 是人写的手册（稳定、可读）：写清目录定位与文件规范，**不要只写一句话**；§2 交给生成器。§1 建议覆盖：

- **定位**：这个目录放什么、什么时候该读它——首行 blockquote 会被根索引取作路由描述，一句话说清。
- **放什么 / 不放什么**：边界与归属，不放的内容指向哪个载体。
- **文件规范**：命名（内容语义，禁日期/里程碑；ADR/debt 日期前缀例外）、文头元数据、一篇一主题、禁过程态。
- **新增与清理**：落盘补文头；过期/无用直接删；删除后跑索引生成。
- **索引**：§2 `## 索引` 段（到下一个二级标题之间）由生成器维护，禁手改。

```markdown
# <目录>/ —— <一句话职责>

> 定位：这个目录放什么、何时读（根索引取本行作路由描述）。

## 约定

- 放什么：...
- 不放什么：...（→ 归属载体）
- 命名：...（内容语义；日期前缀仅 ADR/debt）
- 文头：...（frontmatter 必填字段）
- 新增/清理：落盘补文头；过期即删；删后跑 `nexusops-rules docs index`

## 索引


```

- 两段之外不写逐文件清单；`## 索引` 段由 `nexusops-rules docs index` 从文头/标题生成，`--check` 拦漂移。
- 父级 README 只路由到子目录 README，不复述子级清单；目录不写索引也能被根索引链到目录本身。

**`index.root_mode` 是什么**（`project.yaml` 的 `nexusops.ainmm.index.root_mode`，CLI ≥ 5.3.0）：

| 取值 | 根索引内容 | 适用 |
| --- | --- | --- |
| `files`（缺省） | 逐文件列举（组头 + 组内每个 md） | 小知识库 / 单层目录，不需要目录 README |
| `directories` | 只列目录，链到各目录 README，描述取该 README §1 首行 | 两段式目录 README 实践；文件清单归各目录 README，根索引不膨胀、不重复子级 |

目录 README 的 §2 索引（标记段）两种模式都生效：`docs index` 会接管所有带标记对的 `docs/<目录>/README.md`。

## MEMORY.md 骨架（根，空索引，本地记忆）

```markdown
# Memory Index

<!-- 本地个人工作记忆（本文件与 .claude/memory/ 均 gitignore）：一条一行，格式 - [标题](.claude/memory/<name>.md) — 钩子；约定见 AGENTS.md「记忆」段 -->
```

## `project.local.yaml` 骨架（项目根，机器私有信息收口）

`project.local.yaml` 是**每台机器不一样的私有信息**（仓外参考仓/基座仓绝对路径、连接信息/凭据）的**唯一配置文件**：纯 YAML，顶层 `nexusops.env` 分节（`KEY: value`），由 `nexusops-rules` CLI 读取并深合并覆盖 `project.yaml`；shell 取值用 `nexusops-rules env` 输出 `KEY=value` 供 `eval`（bash hook 不解析 YAML）。**本体 gitignore 不进仓**，入库模板 `project.example.yaml` 跟 repo 走。

生成物（AGENTS.md / docs / rules / pitfalls）涉及本机绝对路径或个人信息时**一律引用 KEY，禁写实际值**——KEY 用语义化大写名，**不加组织/品牌前缀**（`project.local.yaml` 是项目级单文件，不存在跨项目键名冲突）；按服务/组件归属加限定词（`MYSQL_HOST`），避免与通用环境变量（`HOST` / `PORT` / `USER` / `PATH` / `HOME` / `SHELL` / `TZ`）同名。

`project.example.yaml`（入库模板）：

```yaml
# project.example.yaml —— project.local.yaml 的入库模板（复制为 project.local.yaml 后按本机实情填写）
# 机器私有信息不进仓；文档/脚本/agent 一律引用 KEY，禁止在入库文档里写绝对路径或真实凭据。
nexusops:
  env:
    REPO_<仓库名大写>: ""
    MYSQL_HOST: ""
    MYSQL_PORT: "3306"
    MYSQL_USER: ""
    MYSQL_PASSWORD: ""
```

> `project.local.yaml` 本体按实情填实，不进 git（项目 `.gitignore` 补 `project.local.yaml`）。已存在则只补缺失 KEY，不覆盖；不依赖 Claude Code/ZCode 的 settings 注入。

## PREREQUISITES.md 骨架（项目根，环境预装清单）

项目自己的**外部依赖真相源**：CLI 型 skill / 脚本运行前先 `command -v <tool>`，缺失按本文件安装，不静默跳过、不伪造结果。团队共享、入库；**不写机器私有值**（路径/账号/凭据 → `project.local.yaml`）。

````markdown
# 预装能力清单（PREREQUISITES）

> 本文件是本项目的外部依赖真相源。CLI 型 skill / 脚本运行前先 `command -v <tool>`，缺失按本文件安装，不静默跳过、不伪造结果。
> 机器私有值（路径/账号/凭据）不在这里：统一放项目根 `project.local.yaml`（gitignore，模板 `project.example.yaml`）。
> 节号与插件库根 `PREREQUISITES.md` 同构；未用到的节写「无」，不删节（保持结构稳定，`/ainmm:update` 好对账）。

## 0. 通用基线

| 项 | 要求 | 用途 | 检查 |
| --- | --- | --- | --- |
| Claude Code | CLI **v2.1.287+**（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+） | mod 形态：ainmm 观测/资源仪表、CRG 图谱守护；旧版忽略 `modules` 静默降级 | `claude --version` |
| ZCode | 支持插件市场 / hooks / `.mcp.json` | 跨工具使用插件（mod 形态仅 Claude Code） | —— |
| git | 任意现代版本 | 版本管理、提交门禁、代码图谱增量 | `git --version` |
| curl | 任意现代版本 | HTTP 接口、健康检查 | `curl --version` |
| bash | Git Bash（Windows） | hook 与项目脚本 | `bash --version` |

**`project.local.yaml` KEY 索引**（机器私有值，只列 KEY 与用途，不写实际值；缺失时按 `project.example.yaml` 填写）：

| KEY | 用途 |
| --- | --- |
| `REPO_<仓库名大写>` | 仓外参考仓/基座仓路径 |

## 1. CLI 型插件前置检查（核心）

> 只列本项目启用的 CLI 型能力；未启用写「无」。安装命令以插件库根 `PREREQUISITES.md` §1 为准。

| 插件 / 能力 | 检查 | 安装（macOS / 通用） | 配置 |
| --- | --- | --- | --- |
| <mysql / docker / antd / chrome-devtools / playwright-cli / code-review-graph> | `command -v <tool>` | <安装命令> | <`project.local.yaml` 的 KEY 或项目 yaml> |

## 2. 语言与工程栈（项目基线）

> 版本从构建文件/锁文件提取（pom.xml / build.gradle / package.json / pyproject.toml / lock）；扫不到留 `<按项目实际填>`，不臆造。

| 栈 | 预装 | 依据 | 检查 |
| --- | --- | --- | --- |
| <Java 后端> | <JDK 版本 + Maven 版本> | `pom.xml` | `java -version` / `mvn -v` |
| <Python 后端> | <Python 版本 + uv> | `pyproject.toml` | `python3 --version` / `uv --version` |
| <Go 后端> | <Go 版本 + 构建工具> | `go.mod` / `go.work` | `go version` |
| <前端> | <Node 版本 + 包管理器> | `package.json` / `pnpm-lock.yaml` | `node --version` / `pnpm --version` |
| <容器> | Docker + Docker Compose | `compose.yml` / `deploy/` | `docker version` |

## 3. 质量度量工具族（crapper / mutator / dryer，质量硬门必需）

> 按插件库根 `PREREQUISITES.md` §3 安装，或跑 `nexusops-rules metrics install`（缺任一即停，不降级）。

- 工具目录：默认 `~/.nexusops/tools`（`QUALITY_TOOLS_DIR` / `NEXUSOPS_HOME` 覆盖）
- 探测：`TOOLS_DIR="${QUALITY_TOOLS_DIR:-$HOME/.nexusops/tools}"; for t in crapper mutator dryer; do [ -x "$TOOLS_DIR/$t/$t" ] && echo "$t ok" || echo "$t missing"; done`

## 4. 代码图谱 code-review-graph（仅接入时）

> 未接入写「无」。

- CLI：`command -v code-review-graph || uvx code-review-graph --version`；安装 `uv tool install code-review-graph`。
- 配置解析：`python3` / `python` / `py` 择一 + `pyyaml`。
- 项目侧：`.claude/code-review-graph.yaml`（机器私有，gitignore）+ 各仓 register/build + git post-commit hook。
- 可选 MCP：项目 `.mcp.json` 的 `code-review-graph serve`（command 用 `uvx`）。

## 5. 测试与覆盖率

| 项 | 预装 | 检查 | 说明 |
| --- | --- | --- | --- |
| <Python 测试> | uv + pytest | `uv run pytest --version` | 项目 dev 依赖，`uv sync` 安装 |
| <Playwright> | `npm install -g @playwright/cli@latest` | `command -v playwright-cli` | 首次 `npx playwright install chromium` |
| <JaCoCo> | Maven 插件 | `mvn -v` | 项目内 `jacoco-maven-plugin`，无全局 CLI |
| <Allure>（可选） | `brew install allure` | `command -v allure` | 只影响本地看报告 |

## 6. 部署与数据库（CLI）

| 能力 | 检查 | 安装 | 配置 |
| --- | --- | --- | --- |
| Docker | `command -v docker` | Docker Desktop / Engine | `docker version` 验证 daemon |
| MySQL | `command -v mysql \|\| command -v mariadb` | `brew install mysql-client` / `apt install default-mysql-client` | `project.local.yaml` 的 `MYSQL_HOST/PORT/USER/PASSWORD/DATABASE` |
| <Redis / PostgreSQL / RocketMQ 等> | 按项目 compose 起，不要求全局客户端 | —— | <连接信息 KEY> |

## 7. 浏览器工具（CLI）

> 未用到的写「无」。

| 工具 | 检查 | 安装 | 适用 |
| --- | --- | --- | --- |
| playwright-cli | `command -v playwright-cli` | `npm install -g @playwright/cli@latest` | 日常自动化 / E2E（Chromium/Firefox/WebKit） |
| chrome-devtools | `command -v chrome-devtools` | `npm install -g chrome-devtools-mcp` | 性能 trace / 内存 / Lighthouse / 网络深度取证（需本机 Chrome） |

## 8. 前端辅助

> 未用到的写「无」。

| 项 | 检查 | 安装 |
| --- | --- | --- |
| @ant-design/cli | `command -v antd` | `npm install -g @ant-design/cli`（Node ≥ 20） |
| lucide-icons | 插件目录内依赖 | 按该插件 README 在插件目录 `scripts/` 内 `npm install` |

## 9. 可选增强

> 未用到的写「无」。

| 项 | 检查 | 安装 | 说明 |
| --- | --- | --- | --- |
| graphviz | `command -v dot` | `brew install graphviz` | 架构图 DOT → SVG/PNG |
| structurizr-cli | `command -v structurizr-cli` | 按官方文档 | Structurizr DSL 校验/导出 |
| tree-sitter（java lint 精查） | `python3 -c "import tree_sitter"` | `pip install tree-sitter tree-sitter-java` | 未装自动回退正则路径，不阻塞 |

## 10. 一键体检

```bash
# 按上面已列项逐项检查；缺失会打印安装提示
for c in git curl bash <...>; do
  command -v "$c" >/dev/null 2>&1 && echo "✓ $c" || echo "✗ $c 缺失"
done
```

## 11. 装不上怎么办

- 缺什么报什么：把缺失工具名 + 安装命令反馈给用户，不静默跳过、不伪造结果、不阻塞其余流程。
- 网络受限：GitHub 用镜像前缀（如 `https://ghfast.top/<原地址>`），pip / npm 配团队镜像源。
- 装完重启会话：插件与 MCP 配置变更需重启 Claude Code / ZCode 生效。
````

> 生成判定（哪些节留、每行填什么）在命令正文，不在本骨架重复。**纯文档仓**：第 0/10/11 节保留，第 1-9 节写「无」；无某类依赖的节写「无」不删节（保持节号稳定，update 好对账，插件 skill 引用的 `§1/§6/§9` 也才指得准）。

> 本文件是纯模板（骨架），不含生成判定——AGENTS.md/docs/MEMORY 的骨架生成与装配由命令按本文件执行，判定与方法（docs 结构选型/陷阱分层/装配流程）在本 skill 其余 reference 与命令正文，不在本文件重复（避免双处维护漂移）。
