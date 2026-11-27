---
description: AINMM 项目/上下文初始化脚手架（手动触发；用户要新项目一步到位时先按 project:new 搭项目骨架再建上下文，已有代码项目只建上下文）。Context Day 工程化落地——扫项目现状生成 ML1 起点上下文骨架（AGENTS.md ~100-200 行地图 + docs/ + MEMORY.md 本地记忆 + `project.local.yaml` 机器私有信息收口 + `PREREQUISITES.md` 环境预装清单），探索代码库提取填实协作机制 rules（verification-gates/collaboration-contract/known-bad-patterns）；可选模块按用户确认装配非全家桶（版本规范+Gate0 门禁 / 知识库按规范结构装配（既有布局迁移） / CRG 代码图谱接入确认后 agent 自理）；知识库落位跟多模块形态走（multi 工作区/monorepo 集中根 docs/，模块按需薄建，monorepo 另按需产模块级 AGENTS.md）；生成物涉绝对路径一律引用 `project.local.yaml` 的 KEY 不写实际值；署名校验 + 溯源注入默认装；观测随插件全局采集。让 AI 认识项目、构建仓库即真相源。当用户要「初始化 AI Native 上下文/建 AGENTS.md/Context Day/项目上下文脚手架/让 AI 认识项目/建机制 rules/接入 CRG 图谱/ML1 起点/新项目一步建骨架加上下文」时使用。
argument-hint: "<初始化项目上下文；新项目可加一句「连骨架一起搭」>"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, Skill, TodoWrite, AskUserQuestion
---

# /ainmm:initialize —— AINMM 上下文初始化脚手架

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

Context Day 的工程化落地。扫项目现状，生成 AINMM ML1 起点所需的上下文骨架 + 协作机制 rules，让 AI 从"一无所知"到"认识项目"。借鉴 AINMM 框架。

**进度跟踪**：开工先用 TodoWrite 按下方各阶段建任务清单——进入某阶段置 in_progress、完成即置 completed，让用户全程看得到进度。

**交互约定**：开跑先预告人工决策点——是否先搭项目骨架、2.6 三个可选模块（版本规范 / 知识库结构 / CRG 接入）AskUserQuestion 逐一确认、已有 AGENTS.md/rules 重生成需用户确认；收尾必给「下一步精确命令」（默认 `/ainmm:update`，接入 CRG 加 `/code-review-graph:setup`，可直接粘贴 + 一行理由）。

## 输入解析（不设参数语法）

把 `$ARGUMENTS` 当自由文本理解，不解析开关：

- **是否先搭骨架**：用户明确说「新项目、从零搭、骨架加上下文一起」才先跑 project:new；没说只建上下文。是不是新项目按构建文件/源码目录判定，判成已有项目还要重建就 AskUserQuestion 问一次。
- **重生成**：已有文件默认只补缺失；用户明确要求覆盖/重来 → AskUserQuestion 确认后重生成。
- **版本模块**：默认在 2.6 问；用户已明确说不要版本模块 → 不再问，直接标「不启用」。
- 单次提问最多 4 题，超了分多次连续问。

## 0. 项目骨架前置（仅用户明确要搭骨架时；已有代码项目不适用）

用户要「骨架 + 上下文」一步到位时：**先**按 `project:new` 落骨架，**再**继续本命令上下文流程——顺序内置，不靠人记（步骤 2 扫技术栈/构建命令依赖骨架已存在，先跑上下文只能产出占位符，回头还得 `/ainmm:update` 补一遍）。不要骨架则跳过本步（仅建上下文）；**只要骨架**直接用 `/project:new`，不必跑本命令。

- **已有代码判定**：项目根已有构建文件（`pom.xml` / `build.gradle` / `package.json` / `pyproject.toml` / `go.mod` 等）或非空源码目录 → 不是新项目。搭骨架只做骨架不做对账——AskUserQuestion 问「检测到已有项目，是否仍按 project:new 重建骨架」（默认否）；否 → 跳过骨架、提示存量对账走 `project:update`，继续步骤 1。
- **加载 skill**：用 Skill 工具加载 `project:new`，按其「初始化流程」**完整执行**——部件与技术栈 AskUserQuestion 确认 → 版本基线逐项确认 → 逐部件落骨架 → 冒烟验证 → 质量度量 CLI 检查 → 全局架构篇条件步。不裁剪其确认步骤（禁瞎猜栈、禁默认暗落版本）。**骨架只含基础设施、必配基础组件（统一响应/异常/日志/测试工具类等）与健康检查，禁任何业务代码**——边界以 `project:new` 的「初始化边界」节为准，本命令不扩范围。
- **插件不可用**：`project:new` 加载失败（project 插件未启用/未安装）→ **停下如实提示**，不静默跳过骨架接着建上下文（否则 AGENTS.md/rules/PREREQUISITES 全是占位符）：本机 `claude plugin install project@nexusops-plugins --scope project` + 项目 `.claude/settings.json` 的 `enabledPlugins` 加 `"project": true`，重启 Claude Code 后重跑 `/ainmm:initialize`（仍要搭骨架就再说一次）；或明确不搭骨架，本次仅建上下文。
- **继续**：骨架落盘后进步骤 1；步骤 2 的扫描直接读到刚生成的构建文件，供 5.5 机制 rules 按真实栈填实；2.7 插件启用提案把 `project` 列为启用项。

## 1. 读模板（先加载，不凭记忆）

读 `ainmm:ainmm-norms` 的 `references/context-template.md` 拿 AGENTS.md / docs/README.md / MEMORY.md 骨架（纯模板，不含生成判定；生成决策在步骤 3-5，docs 结构装配在 2.6）。

## 2. 扫项目现状（收集证据，不臆造）

用 Glob/Grep/Read/Bash 扫：
- **技术栈**：`pom.xml`/`build.gradle`（Java 栈与版本）、`package.json`（前端框架与版本）、`go.mod`/`requirements.txt`/`pyproject.toml` 等（按项目实际）。
- **目录结构**：项目根关键目录 + 一句话用途（只列 AI 不知道会写错的，不面面俱到）。
- **已有文档**：项目根有无 `AGENTS.md`、`docs/`、`MEMORY.md`、`project.local.yaml`/`project.example.yaml`、`.mcp.json`/`.mcp.json.example`、`.gitignore` 的 memory/config 排除行、`.claude/rules/`（逐文件查基础机制文件存不存在；versioning 是选装件，存在性交给 2.6 确认判定）。
- **本地开发/部署**：先收已有可执行入口（`scripts/`、`deploy/*.sh`），再看 README 里的起服务命令；记录端口、健康路径、网关入口。
- **构建/测试命令**：从 pom.xml 的 `<module>`/`<modules>`、package.json `scripts`、Makefile/Taskfile、go.mod + Makefile（`go build` / `go test` 目标）、pytest 配置（`pyproject.toml`/`pytest.ini` 的 markers）提取真实命令。

## 2.5 项目装配信号收集（可选模块，非全家桶）

三个可选模块按本步收集的证据在 2.6 **AskUserQuestion 强问用户确认**——**版本模块**、**docs 结构**与 **CRG 代码图谱接入**都不自动判定。确认结果形成「装配方案」（装什么/跳过什么 + 依据）随输出列出，后续步骤按方案走：

- **版本模块**（`.claude/rules/versioning.md` + Gate0 版本门禁 `nexusops-rules version check`：freeze / bump / pom-sync + pre-commit 版本行接入）：本步只**收集适用信号作 2.6 候选推荐**，**不强装**——
  - **适用信号**（版本化交付项目）：发版产物给下游（库/基础组件）、多模块 Maven（模块间版本依赖）、容器/CI 交付（`deploy/`、Dockerfile、`CHANGELOG.md` 已存在、已有发版提交 `chore(release): vX.Y.Z`）。
  - **不适用**（无信号，2.6 推荐「不启用」）：纯文档仓库、无发版产物的脚本/配置集合、无下游消费版本的个人工具。**`check-ai-signature.sh`（署名校验 + 溯源）与版本无关，仍默认装**。
  - 用户明说不要版本模块 → 2.6 不问，直接标「不启用」。

## 2.5 装配信号：知识库

- **知识库（用户确认后创建/治理，不自动判定）**：本步先**盘点既有知识载体与规范结构的偏差**——README/AGENTS.md 指向的 wiki 或文档站、根目录散落文档、代码目录内嵌文档、独立文档子仓、已有 `docs/` 结构、产物本体即知识的仓（仓库即知识库）。
  - **既有布局不是遵循对象**：自造目录/散落文件列**迁移清单**（2.6 确认后交 `/ainmm:reorg` 归拢进规范目录、命名对齐规范）；外部 wiki/文档站只留入口指针不复制；「仓库即知识库」按产物形态例外。
  - 无既有载体 → 按证据选组，2.6 用户确认后步骤 4 创建——**需求管理目录（requirements/spec/backlog）只在用户确认需要需求流目录时出现**，不因扫描到 DDD/需求信号自动建。
  - **证据收集**：
    - ① **既有知识载体**——wiki/文档站指针、根目录散落 `*.md`、代码内嵌文档、独立文档子仓、已有 `docs/` 结构、仓库即知识库形态。
    - ② 产物形态——`package.json` 有 `exports`/`files`（库）、`pom.xml`/`build.gradle` 是应用还是库模块、有无 `bin/` CLI 入口、`scripts/` 集合、`deploy/` 脚本、纯 `*.md` 仓库。
    - ③ **工作区布局三分支**——单仓 / multi 工作区（根 + sibling 独立 git 子仓，检测逻辑同 CRG multi，两处共用）/ monorepo（单 git 仓多模块；信号：`pnpm-workspace.yaml`、根 package.json `workspaces`、lerna·turbo.json、根 pom.xml 多 `<modules>`、`go.work`、apps·packages·services 目录各含构建文件；与 multi 的判定口径 = 模块是否独立 git 仓）。
    - ④ **业务域信号**——DDD 分层包（domain/application/infra）、多模块业务平台、业务名词密集。
    - ⑤ 需求流信号——已存在 `docs/requirements/`/`docs/spec/`/`docs/backlog/`、用户明说要跑 `/agile-dev:design` / `/agile-dev:director`。
    - ⑥ **存量债务信号**——`TODO`/`FIXME` 或 `debt-` 标记密集、质量度量存量高分清单、遗留系统、增长快且缺测试的模块（命中则知识目录提案含 `debt/` 技术债台账）。

## 2.5 装配信号：CRG 接入

- **CRG 代码图谱接入**（`.claude/code-review-graph.yaml` + `.mcp.json`/`.mcp.json.example` 条目 + 各仓 register/build + git post-commit hook + AGENTS.md「代码探索」段）：本步只**收集适用信号**——
  - **CLI 可用性**：`which code-review-graph`（不在 PATH 不等于不能用，可能 uvx 直跑，`uvx code-review-graph --version` 再验一次）。
  - **既有配置**：`.claude/code-review-graph.yaml` 是否已存在（已有则以已有配置为准）、`.mcp.json` 有无 CRG 条目。
  - **工作区布局**：项目根本身是单 git 仓（含 monorepo，单仓多模块不拆库）→ single 候选；同级多个 sibling git 仓 → multi 候选。
  - **图谱是否已建**：`<repo>/.code-review-graph/graph.db` 存在且 >0 字节。
  - **workspace 之外的协作仓**：基座/公共库——代码 import 基座包名、文档提及，路径收 `project.local.yaml` 的 KEY。
  - 信号全绿（已接入且完整）→ 2.6 推荐「已就绪」；纯文档/无源码仓 → 推荐「不接入」。
  - **规范结构装配 + 偏差迁移 + 按需选组**（先盘既有载体与规范偏差，迁移交 reorg；组可裁剪，目录命名必须规范）：见 `ainmm:ainmm-knowledge` 的 `references/general-docs-layout.md`（含单仓/工作区落位）。

> 结构不是一次定死：已 initialize 项目 docs 结构变化（开始跑需求/从纯文档变应用）由 `/ainmm:update` 做 docs 结构漂移对账提示重选（用户确认后才落盘）。

## 2.6 可选模块用户确认（AskUserQuestion，用户确认后才调用相应 skill 落地）

`ainmm:ainmm-knowledge`（知识库结构与方法论）与 `ainmm:ainmm-versioning`（版本模块）是**非全员正交模块——只有本步用户确认需要后，才读相应 skill 的 references 落地**；`ainmm-knowledge` 已放开模型调用（description 两段式收窄触发面），`ainmm-versioning` 仍设 `disable-model-invocation: true` 禁自动加载（Claude 不能经 Skill 工具调它，一律直接 Read 其 references）；用户未确认的分支不加载、不引用：

- **Q1 知识库（规范结构 + 偏差迁移 + 按需选组）**：读 `ainmm:ainmm-knowledge` 的 `references/general-docs-layout.md`——2.5 盘点既有载体（wiki 指针/散文档/独立文档仓/已有 docs/ 结构/仓库即知识库）与规范结构的偏差 → **既有布局迁移清单**（自造目录/错位文件/命名不合规，交 `/ainmm:reorg` 执行；外部 wiki 只留指针；仓库即知识库例外）。
  - 按证据**选组提案**（先例词表四组，组可裁剪），**AskUserQuestion 列提案让用户确认**（可增删组；组内规范目录名不改；multiSelect 勾组或直接列清单均可；空提案 = 仅 README 兜底）。
  - 多模块形态（multi 工作区/monorepo）→ 加一问「知识库落根 docs/（multi=workspace 根、monorepo=仓根），模块是否按需薄建」（默认不建；monorepo 的薄建对象是模块级 AGENTS.md 而非模块 docs/）。
  - 确认结果含需求流目录 → 建需求管理目录 + AGENTS.md 目录段落点补丁（步骤 4 按 `ainmm:ainmm-knowledge` 的 `references/agile-docs-layout.md` 落地）；含业务知识目录 + 存量系统 → 不从代码反向生成现状文档，只从既有方案/复盘提炼决策与规则线索（人工确认后落 `decisions/` / `domain/`）；确认的目录集按 `references/general-docs-layout.md` 片段与创建动作落地（步骤 4）。
- **Q2 版本模块**：**AskUserQuestion 强问「是否启用版本模块」**——2.5 命中版本化交付信号时该项置首标「启用」推荐；无信号推荐「不启用」。
  - 用户确认「启用」→ 后续 5.5 生成 `.claude/rules/versioning.md`、5.6 装版本门禁（分别按 `ainmm:ainmm-versioning` 的 `references/versioning.md` 与 `references/scripts/*.sh` 落地）；确认「不启用」/ 用户明说不要 → 两步都跳过，不引用 `ainmm:ainmm-versioning`。
- **Q3 CRG 代码图谱**：**AskUserQuestion 问「是否接入/补全 CRG 代码图谱」**——有源码仓 → 置首推荐「接入」（附一句收益：结构化查调用链/影响面，token 中位省 ~65x）；2.5 信号全绿 → 推荐「已就绪（只补 AGENTS.md 段与对账，其余跳过）」；纯文档/无源码仓 → 推荐「不接入」。CLI 未装不是「不接入」理由——确认后 agent 自装。
  - 用户确认「接入」→ 步骤 3 写 AGENTS.md「代码探索」段 + 5.8 落地接入；确认「已就绪」→ 步骤 3 补 AGENTS.md 段（可能缺）+ 5.8 对账；确认「不接入」→ 两步都跳过（后续 agent 遇图谱需求时按 `code-review-graph:code-review-graph` skill 的「接入自理」再问用户）。
- 三题确认结果写入「装配方案」，后续步骤 3（AGENTS.md 含代码探索段）、4（docs 落地）、5.5（versioning rule）、5.6（版本门禁）、5.8（CRG 接入）按方案执行。

## 2.7 机器私有信息收口（`project.local.yaml`，幂等，非可选模块）

「每台机器不一样」的私有信息（仓外参考仓/基座仓绝对路径、账号/密码/连接信息）收口到项目根 **`project.local.yaml`**（YAML，`nexusops.env` 分节 `KEY: value`；gitignore，读取时深合并覆盖 `project.yaml`），**生成物（AGENTS.md / docs / rules / pitfalls）涉这些信息一律引用 KEY，禁写实际值**：

- **载体三分**：机器私有值 = `project.local.yaml` 的 `nexusops.env`；团队共享配置 = `project.yaml`（顶层 `nexusops` 分节：`rules` / `exemptions` / `ainmm` / `env`）；模板 = `project.example.yaml`（入库，只放占位符）。bash hook 不解析 YAML——需 shell 变量时用 `nexusops-rules env` 输出 `KEY=value` 供 `eval`（载体规范见插件库 `.claude/rules/plugin-config.md`）。
- **KEY 命名**：语义化大写名，**不加组织/品牌前缀**——仓外参考仓 `REPO_<仓库名大写>`、应用/服务连接信息 `DATABASE_URL` / `MYSQL_*`；按服务/组件归属加限定词，避免与通用环境变量（`HOST` / `PORT` / `USER` / `PATH` / `HOME` / `SHELL` / `TZ`）同名。KEY 清单写入装配方案回显（用户可改；改模板同步）。
- **收集信号**：① 仓外参考仓——2.5 CRG/工作区信号发现 workspace 之外的协作仓 → `REPO_<仓库名大写>`；② 数据库/服务/应用连接信息 → 优先用应用实际读取的变量名（`DATABASE_URL` / `APP_TIMEZONE`）或服务限定名（`MYSQL_*`）；③ 项目已有 `project.local.yaml`（或旧 `project.local.yaml`）→ 只补缺失 KEY，不覆盖已有值；`DOC_AUTHOR` 已废弃 → 删除该 KEY 与生成物引用。
- **落盘**：产 `project.example.yaml`（入库模板，`nexusops.env` 只放 KEY + 空值/占位符，禁真实值）+ `project.local.yaml`（`nexusops.env` 按实情填实；扫不到实际值的 KEY 留空待用户填）。项目 `.gitignore` 补 `project.local.yaml` 行（缺则补，机械项）。已有则只补缺失 KEY，不覆盖。
- **单配置文件**：机器私有值统一落 `project.local.yaml`，模板落 `project.example.yaml`；旧项目的 `workspace.local` / `workspace.example` / `.claude/settings.local.json` env 由 `/ainmm:update` 迁移。
- **插件启用（项目级，按 hook 影响裁剪）**：步骤 2 扫到的栈决定子集，**AskUserQuestion 提案**（默认不全家桶）。
  - 栈映射：Java → `java`/`jacoco`/`autotest`/`db`；React → `react`；Vue → `vue`；FastAPI → `python`；Go → `go`/`autotest`/`db`；交付链常用 `code-review`/`agile-dev`/`code-review-graph`；`ainmm` 恒选（观测采集）；纯方法论按需 `tdd`/`debug`/`performance`。
  - **带 hook 的插件一律项目级启用**——用户级全局开会让 hook 在所有项目的每次编辑/Bash/Stop 触发；`ainmm` 是唯一可用户级常开的跨项目观测基础设施。
  - 写配置：用 python3 最小 merge 写项目 `.claude/settings.json`：`extraKnownMarketplaces.nexusops-plugins`（git 源 `ref: dev`）+ `enabledPlugins` 子集（round-trip 校验失败还原不落盘，已有条目只补不改），`permissions.allow` 已有内容不动（CRG 白名单由 5.8 补）。
  - **worktree 基线（机械项，git 项目）**：同一最小 merge 补 `"worktree": { "baseRef": "head" }`（缺则补，已有不覆盖；round-trip 校验失败还原不落盘）——原生 worktree 从当前本地分支最新提交派生，不落到远端默认分支。
  - 安装：随后读本机 `~/.claude/plugins/installed_plugins.json`，**已在本项目可用（`scope=user`，或 `scope=project/local` 且 `projectPath` 为本项目根）的插件跳过，其余由 initialize 自动** `claude plugin install <id>@nexusops-plugins --scope project` 补安装记录——**不需要用户手动装**，失败如实提示、不静默，重启 Claude Code 后生效。
  - **committed 声明不触发新机器拉取**（Claude Code 安全设计）——队友全新机器先手动装一次 `ainmm` 才能跑本命令，其余插件由 initialize 自动补；安装命令写进 `PREREQUISITES.md` §0。
  - ZCode 在 设置→插件 里启用，不依赖该文件。MCP 仍按需 `.mcp.json`，不强制全队。
- **CLI 前置检查**：2.8 生成项目自己的 `PREREQUISITES.md` 后，按其中「CLI 型插件前置检查」节（§1）逐项 `command -v` 检查；缺失只提示安装并写进清单，不阻塞初始化。（插件库自身的根 `PREREQUISITES.md` 是插件侧依赖清单，**不是消费者项目文件**，不能直接引用。）
- 后续步骤 3（AGENTS.md 本地开发/代码探索段）、5.5（机制 rules）涉仓外路径一律引用 KEY。

## 2.8 生成环境预装清单（`PREREQUISITES.md`，幂等，非可选模块）

项目自己的**外部依赖真相源**——让团队和 AI 在动手前知道这台机器/这个项目要预装什么，缺了按文安装。**团队共享、入 git**；机器私有值只列 KEY 索引，不写实际值。

- **来源**：步骤 2 扫到的栈与版本（pom.xml/package.json/pyproject.toml/go.mod/lock 文件）+ 2.5 的依赖服务信号（compose/deploy）+ 2.6 装配方案（CRG 是否接入）+ 2.7 的 `project.local.yaml` KEY 清单。**只写项目实际用到的**，不套模板全家桶。
- **按 `ainmm:ainmm-norms` 的 `references/context-template.md`「PREREQUISITES.md 骨架」节落地**（节号与插件库根 `PREREQUISITES.md` 同构，插件 skill 引用的 `§1/§6/§9` 才指得准），各节判定：
  - **第 0 节通用基线**：始终保留（Claude Code / ZCode 版本基线 + git/curl/bash）+ `project.local.yaml` KEY 索引（只列 KEY 与用途，值不落此文件）。
  - **第 1 节 CLI 型插件前置检查**：按项目栈与 2.6 确认结果列相关 CLI（如 Maven → 无需额外 CLI；CRG 接入 → `uv`/`uvx` + `code-review-graph` + pyyaml；有 MySQL 配置 → `mysql` 客户端；有前端 E2E → `playwright-cli`）；未启用写「无」。安装命令与插件库根 `PREREQUISITES.md` §1 对齐。
  - **第 2 节语言与工程栈**：按扫到的栈逐行填（含版本），版本从构建/锁文件取；扫不到版本留 `<按项目实际填>`，不臆造。
  - **第 3-9 节**：质量度量 / CRG / 测试覆盖率 / 部署与数据库 / 浏览器工具 / 前端辅助 / 可选增强——按项目实际启用情况填，未用到的节写「无」。依赖服务（DB/缓存/MQ）归第 6 节，远端服务注明「远端」，不要求本机安装。
  - **第 10 节一键体检**：按本文件已列项生成可复制执行的 `command -v` 检查块（缺失打印安装提示）。
  - **第 11 节装不上怎么办**：固定三条（缺什么报什么 / 网络受限镜像 / 装完重启会话）。
- **幂等**：文件已存在则只补缺失节/行，不覆盖已有内容；用户明确要求覆盖并确认后才重生成。纯文档仓第 0/10/11 节保留、第 1-9 节写「无」；无某类依赖的节写「无」不删节（保持节号稳定，`/ainmm:update` 好对账）。
- **与 AGENTS.md 分工**：AGENTS.md「本地开发」段只留一行指针「环境预装与一键体检见 `PREREQUISITES.md`」，不复制明细（地图非手册）。
- **与插件库根 `PREREQUISITES.md` 分工**：那份是**插件库自身**的外部依赖清单（给插件开发/文档用）；本步生成的是**消费项目**的清单，内容按项目裁剪，不复用全文、不写插件库路径。

## 3. 生成 AGENTS.md（~100-200 行，地图而非手册）

按 `ainmm:ainmm-norms` 的 `references/context-template.md` 骨架，用扫到的真实信息替换占位符：
- 项目概览/技术栈/目录结构/关键编码约定/本地开发/工作树隔离/禁止事项/上下文分层/AI 能力边界。
- **地图契约**：文件头保留模板的「本文件只放地图与入口……本文件不复述」句；「上下文分层」段写清本文件与 rules / pitfalls / docs 的边界。
- **本地开发段**：只写脚本入口（起服务/构建/检查/测试/部署），不写裸命令；常用操作缺脚本时先落薄脚本（`scripts/<动词>.sh`）再写入口，已有 `deploy/` 等入口直接引用、不重复造；加一行「环境预装与一键体检：见 `PREREQUISITES.md`」（2.8 已生成，明细不复制）。
- **工作树隔离段**：git 项目按模板原样写入，`<发起时所在分支>` 取 `git branch --show-current` 填实（不臆造）；非 git 项目整段删除。项目 `.claude/settings.json` 的写配置步骤同步补 `"worktree": { "baseRef": "head" }`（见 2.7）。
- **目录结构段按 2.6 确认的知识目录拼接**：含需求流 → 用 `ainmm:ainmm-knowledge` 的 `references/agile-docs-layout.md` 的 AGENTS.md 目录段补丁（需求落点约定）；其余目录 → 用 `ainmm:ainmm-knowledge` 的 `references/general-docs-layout.md` 对应目录段片段拼（目录名按规范）；空确认 → 写"子目录按主题出现时再建"。
  - **外部 wiki/文档仓**只写入口指针（不复制正文）；`docs/` 内一律按规范结构描述。
  - **多模块形态（multi 工作区/monorepo）** → 增设「仓库布局」模块清单表（multi 行对象=子仓、monorepo 行对象=模块目录，模板见同文件「落位」节）。
  - **monorepo 追加一问**——哪些模块确有独有复杂度需要模块级 `<module>/AGENTS.md` 薄版（~30-60 行，Claude 在该子树工作才按需加载；模板见同文件「落位」节），默认不建、用户确认后逐模块扫描填实生成（已存在跳过）。
- **代码探索段（条件，2.6 Q3 确认接入/已就绪时）**：按模板 `ainmm:ainmm-norms` 的 references/context-template.md「代码探索（CRG 知识图谱）」段写入——CRG 优先一句 + 硬约束三句（repo_root 取值指 `.claude/code-review-graph.yaml` 与 `project.local.yaml` 的 KEY，**不写实际绝对路径**）+ deferred/降级链一句 + 手册 skill 指针。
  - 确认「不接入」则整段删除不留空标题。**不产 `.claude/rules/code-exploration.md`**（方法论在手册 skill，repo_root 实际值是机器私有信息）。
- **机器私有信息**：AGENTS.md 任何段（本地开发命令、仓外参考仓引用等）涉本机绝对路径 → 引用 `project.local.yaml` 的 KEY（2.7 已生成），禁写实际值。
- **占位符原则**：扫到的填实，扫不到的保留 `<按项目实际填>` 占位符，**不臆造**。
- **信息分级**：「AI 不知道就会写错」的放 AGENTS.md；「只是写不够好」的放 docs/ 链接。
- **禁止事项（只写项目特有红线）**：通用红线（commit / workflow 与协作偏航）分属各自规则文件，AGENTS.md 只写一行指针 + 项目特有红线（如禁某库/某写法），**不把 rules 里的红线条目复述进 AGENTS.md**（两处都自动加载 = 同一条过两次上下文）。已有这些 rules 文件时只确认指针在位，不抄条目。

**重生成判定**：用户明确要求覆盖/重来并经 AskUserQuestion 确认 → 覆盖已有 AGENTS.md；否则已有 AGENTS.md 则跳过、只补缺失项（docs/ 骨架/MEMORY.md/机制 rules）。

## 4. 生成 docs/ 骨架（按 2.6 确认结果；既有布局迁移交 reorg）

- 建 `docs/` 目录（若已有则跳过）+ `docs/README.md` 索引骨架（按模板；建议 `project.yaml` 配 `nexusops.ainmm.index.root_mode: directories`，根索引只列目录、链到各目录 README）。
  - **每个确认的目录建一份 `<目录>/README.md`（固定两段式）**：§1 介绍/规范（定位、放什么/不放什么、命名、文头、新增/清理——从扫描证据填实，**不许只写一句话**，骨架见 `ainmm:ainmm-norms` 的 references/context-template.md「目录 README 骨架」）+ §2 `## 索引` 段（到下一个二级标题之间，`nexusops-rules docs index` 维护）。
  - 不强行往 docs/ 塞内容——它是给项目自己往里放设计文档的容器。
- **按 2.6 确认结果落盘**（创建动作见 `ainmm:ainmm-knowledge` 的 `references/general-docs-layout.md`「创建动作」段，已有规范目录跳过不覆盖；**既有布局偏差项列迁移清单交 `/ainmm:reorg`，initialize 只建规范结构**）：
  - **按确认的目录集建目录**（各一个 `.gitkeep` 作空目录占位；目录内落首篇文档后即删——ainmm 插件 hook 在 SessionStart/Stop 自动清理）；**多模块形态**建在根 `docs/`（multi = workspace 根、monorepo = 仓根），模块（子仓/模块目录）不建（用户确认薄建个别模块除外）。
  - **需求流目录**：落点约定即 AGENTS.md「目录结构」段敏捷形态补丁（步骤 3 已落，真相源唯一）——**不另产 `.claude/rules/docs-convention.md` 薄索引**（存量该文件由 `/ainmm:update` 提议迁移合并后删除）；未确认需求流不落补丁。
  - **业务知识目录**：根 README 增设「知识地图（按需查阅路径）」段；每个目录 README 的 §1 写实目录规范（见上）；业务规则/决策只从人工确认的来源沉淀，不从代码反向生成现状文档（规约见 `knowledge-methodology` 第 6 节）。
  - **空确认**：不建任何子目录，仅 `docs/README.md` 索引占位；AGENTS.md 目录段写"子目录按主题出现时再建"。

## 5. 生成 MEMORY.md（根，空索引，本地记忆）

- 项目根无 `MEMORY.md` 则建空索引骨架（按模板，全是注释占位）**并同步补项目 `.gitignore` 两行：`.claude/memory/` 与 `MEMORY.md`**——memory 是**本地个人工作记忆**（gitignore 不进 git、不团队共享、跨机器不同步）；团队级知识按分流判据落 rules/pitfalls/docs 归属载体，约定见 AGENTS.md「记忆」段（步骤 3 已落）。
- 已有 MEMORY.md 则不覆盖，但 `.gitignore` 缺两行仍补（机械项）。
- 记忆正文存 `.claude/memory/<name>.md`，索引在根 `MEMORY.md`。

## 5.5 探索代码库生成机制 rules（填实，不复制占位符）

若项目 `.claude/rules/` 缺以下文件，**扫项目代码库提取真实信息生成填实版**（同 AGENTS.md 逻辑：扫真实技术栈/命令/约定填实，不臆造、不留空占位；扫不到的项才留 `<按项目实际填>`）。以 `ainmm:ainmm-norms` skill 的 references 对应文件为方法论骨架底，往里填项目实情：

- **分层与条件加载**：按 `ainmm:ainmm-norms` 的 `references/context-layering.md` 落——判定句进 rules，完整判例进 pitfalls，AGENTS 只留指针；场景规则可加 `paths`（如模块专属红线 `paths: ["<module>/**"]`），提交 / 凭据 / 发版 / 安全保持常驻。

- **`verification-gates.md`**：以 `ainmm:ainmm-norms` 的 references/verification-gates.md 为方法论骨架 + **对应栈插件的 Gate reference 为命令形态**：
  - **命令一律落脚本入口**：Gate1/3/4 写 `bash scripts/check.sh` / `bash scripts/build.sh` / `bash scripts/test.sh <受影响参数>` / `bash scripts/dev.sh`；缺脚本先补薄脚本（Java 构建脚本内置坏桩防护），真实命令留在脚本里，不写进 rules。
  - 检测到 Java → `java:java-coding-style` 的 `references/java-gates.md`。
  - 检测到 Python/FastAPI（`pyproject.toml` deps 含 `fastapi`）→ `python:python-quality-gates` 的第九节 Gate 命令 + `references/pyproject-template.md`。
  - 检测到 Go（`go.mod`）→ `go:go-quality-gates` 的 Gate 命令（`gofmt -l .` / `go vet ./...` / `go build ./...` / `go test -race`）+ `references/makefile-template.md`；陷阱清单取 `go:go-coding-method` 的 `references/go-pitfalls.md`。
  - 前端按 package.json deps 判栈：有 `react` → `react:react-coding-method` 的 `references/react-gates.md`、有 `vue` → `vue:vue-coding-method` 的 `references/vue-gates.md`，两者都有各自生成。
  - 再扫 pom.xml/pyproject.toml/go.mod/package.json/Taskfile/Makefile/pytest 配置提取**项目真实命令**填进默认最小集 Gate1–4（如 Maven → `mvn -pl <实际模块> -am compile`；uv → `uv run ruff check . && uv run mypy src`；Go → `go vet ./... && go build ./...`；pnpm → `pnpm type-check`；poetry/uv pytest → `poetry run pytest -m <实际 marker>` / `uv run pytest`）；Gate6 条件门按项目触发面补充。
  - 性能验证由 `performance` 插件按发布/里程碑节奏执行。
  - **monorepo**：命令按模块限定填实（Maven `mvn -pl <模块> -am compile`、pnpm `pnpm --filter <包> type-check`、Python 子包 `cd <子目录> && uv run ...`），Gate 表可按模块行填；扫 deploy 脚本提取端口/网关入口填进 Gate4。
  - Gate 方法论骨架保留，命令栏填项目真实命令，扫不到的留 `<按项目实际填>`。
  - **必须同时填实测试作用域**：Gate3/Gate4 的受影响集命令（Maven `-pl <改动模块> -am -Dtest=<受影响测试类> -Dsurefire.failIfNoSpecifiedTests=false test`、pytest 受影响测试路径 / `--lf`、Go `go test -race ./<改动包>/...` / `-run '<TestX>' -count=1`、pnpm `vitest related --run <改动文件>` 或指定测试文件、Playwright 单 spec / `--last-failed`）+ 全量触发条件（交付基线/发版/CI、跨模块公共契约、影响面不可判、用户明确要求）。
  - **Gate3 默认受影响集**，`mvn verify` / `mvn clean` / `npm run build` / 全量回归归交付基线，不写进每批内环与返工回路。

## 5.5 版本模块 rule

- **`versioning.md`（仅 2.6 用户确认启用版本模块时生成）**：以 `ainmm:ainmm-versioning` 的 references/versioning.md 为方法论骨架（三层一体：提交规范 + AI 时代版本纪律「构建身份≠发布版本、开发期版本字段冻结、CLI 只读推导版本与 CHANGELOG 原料、发版执行归项目脚本/CI，AI 发起、人只确认 major/publish；存量无流水线项目 AI 逐改动决定 bump + CHANGELOG」+ SemVer + CHANGELOG 生成）。
  - 填项目现状：当前版本号、模块结构、**发版形态与对应门禁选择**（产品库 / 持续部署服务 / 前端 monorepo / 存量手工）、发版方式/发版脚本路径、是否 0.y.z-SNAPSHOT 初始开发、多模块版本布局（${revision} 锁步还是字面）。
  - 已有版本规范则跳过；用户确认未启用 → 整个不生成（非版本化交付项目无此约束）。

## 5.5 红线精选与完整陷阱清单

结构约定（三层落点、体量上限、P0/P1/P2 分级、骨架来源）在 `ainmm:ainmm-norms` 的 references/pitfalls-layout.md，**不在此重复**；本步只执行：

- **`.claude/rules/known-bad-patterns.md`（红线精选 + 索引，~100 行内）**：
  - 按检测到的栈，每栈挑 3-5 条「不知道就会写错、且最常踩」的红线（`❌ 错误 → ✅ 正确 → 为什么`），骨架取对应栈插件 pitfalls reference + 项目代码库。
  - 通用红线只取 commit / workflow（来源 `ainmm:ainmm-norms` 的 `references/general.md`）；**协作流程偏航归 `collaboration-contract.md`，不在此重复**。
  - 项目专属红线前与用户确认（不臆造）；**不复述 AGENTS.md 的禁止事项**（AGENTS.md 只留项目特有红线 + 本文件指针）。
- **`.claude/pitfalls/<stack>-pitfalls.md`（完整陷阱清单，按需读）**：
  - 按检测到的技术栈每栈一个文件；骨架 = 对应栈插件 pitfalls reference + `general.md`。
    - 栈骨架来源：Java → `java:java-coding-style` 的 pitfalls reference；Python → `python:python-coding-method` 的 `references/python-pitfalls.md`；Go → `go:go-coding-method` 的 `references/go-pitfalls.md`；前端 → `react:` / `vue:` 对应 reference。
  - 再**探索项目代码库发现项目专属陷阱**（Grep 项目真实的类/包/约定/踩坑）填实，新增前与用户确认；检测不到的栈不生成（不硬凑）。

## 5.5 其余机制文件

- **`collaboration-contract.md`**：以 `ainmm:ainmm-norms` 的 references/collaboration-contract.md 为底原样生成（纯方法论，不绑技术栈）。它是偏航检测与委派收账的**唯一载体**——`known-bad-patterns.md` 的通用红线段不重复这些条目（两个 rules 文件都自动加载）。
- **代码探索规则落 AGENTS.md「代码探索」段**：repo_root 速查表实际值是机器私有绝对路径（真相源在 `.claude/code-review-graph.yaml` 与 `project.local.yaml`，均不入 git），原则/硬约束浓缩进 AGENTS.md（步骤 3）——方法论在 `code-review-graph:code-review-graph` skill，落 rules 属复述。存量 `.claude/rules/code-exploration.md` 由 `/ainmm:update` 提议迁移。

**已有则跳过**（同 initialize 一贯原则，不覆盖项目既有 rules）。用户明确要求覆盖并确认后才重生成。

## 5.6 落地 Gate0 提交前门禁（githook，按 2.6 装配方案）

**分工先知**：模型侧提交纪律（编造身份署名 / 凭据 / debt 台账 / 过程产物 / 私有配置）已由已装插件 hook（PreToolUse 提交门禁）零安装兜住；本步装的项目 git hook 管「人的提交」——模型提交时两边都触发、同规则同判定，不冲突、不重复装配。

把门禁脚本模板复制到项目并启用（**已存在则跳过**）：
- **版本门禁（仅 2.6 用户确认启用版本模块时）**：复制 `ainmm:ainmm-versioning` 的 `references/scripts/version-gate.sh` 到项目 `scripts/`（若无 scripts/ 目录则建；**薄入口**，规则实现在 `nexusops-rules` CLI ≥ 0.12.0）。
  - **按项目发版形态改写入参**：
    - ①可集中发版（有发版流水线，或无脚本但采用 Unreleased 累积 + 发布点统一发版）→ `MODE=freeze`（默认）。
    - ②仅纯手工逐笔交付（每笔改动必须立即独立发版）→ `MODE=bump`。
    - ③持续部署服务（发布=deploy，版本只作记录）→ **可不装 release 门禁**，`version plan` 仅用于 CHANGELOG/发布说明。
  - **检测到 Maven（根有 pom.xml）** → `POM_SYNC=1`（判定与豁免统一 `nexusops-rules explain version-*`）。
  - 发版推导不需要安装——AI 跑 `nexusops-rules version plan` 即得（只读，不写文件不发版）。用户未确认启用版本模块 → 版本门禁不装、pre-commit 版本行不接。
- **提交门禁（默认装）**：复制 `ainmm:ainmm-norms` 的 `references/scripts/commit-gate.sh` 到项目 `scripts/`（**pre-commit 薄入口**：调 `nexusops-rules commit`——暂存区凭据 security-credential-* + 提交纪律 commit-*；CLI 缺失时如实提示并放行）。
- **署名校验 + 溯源（与版本无关，默认装）**：复制 `ainmm:ainmm-norms` 的 `references/scripts/check-ai-signature.sh` 到项目 `scripts/`——**commit-msg 薄入口**，调 `nexusops-rules commit --message-file "$1"`：原生 AI 署名放行、只提醒编造身份（`nexusops-rules explain signature-unknown-identity`）；`rules.provenance.enabled: true` 时注入 Provenance-Session。CLI 缺失时如实提示并放行。
  - **开启溯源配置**：同时在 `project.yaml` 写 `nexusops.rules.provenance.enabled: true`——否则脚本只校验署名，不注入 `Provenance-Session`、不写本地台账。用户明确不要溯源才写 `false` 并在 README 说明。
- 接入 pre-commit hook（版本门禁 + 提交门禁）：
  - 前端项目（husky 管理）→ `.husky/pre-commit` 加两行（`bash scripts/commit-gate.sh` + 启用版本模块时 `bash scripts/version-gate.sh`）。
  - 无 npm 的仓库（Java 等）→ **直装 `.git/hooks/pre-commit`**——不存在则建（`#!/bin/sh` + 转发行），已存在则末尾追加转发行（grep 去重，不覆盖已有内容）+ `chmod +x`。
  - `git config core.hooksPath` 已设（如 husky）→ 加到该目录的对应 hook。`.git/hooks` 不进版本库，重克隆重跑一次接入——门禁逻辑本体在版本化的 `scripts/`，不受影响。
- 接入 commit-msg hook（署名校验 + 溯源注入，只有 commit-msg 拿得到 message 文件路径）：前端项目（husky 管理）→ `.husky/commit-msg` 加 `bash scripts/check-ai-signature.sh "$1"`；无 npm 的仓库 → 同上直装 `.git/hooks/commit-msg`（追加转发行 `bash scripts/check-ai-signature.sh "$1"`；`core.hooksPath` 已设则加到该目录）。
- 接入 post-commit hook（溯源台账，默认接）：`.git/hooks/post-commit` 追加转发行 `bash scripts/check-ai-signature.sh --post-commit`——一行一 commit 追加提交指纹进 `.claude/logs/provenance/commits.jsonl`（observe 级观测，失败静默；`core.hooksPath` 已设则加到该目录）。
- 不覆盖已有 hook 文件，只提示用户接入方式（脚本内部注释有接入说明）。
- 项目已有自己的版本门禁则跳过，不强制。

## 5.7 观测：插件级全局采集 + 旧版脚手架清理（PA5 自进化/ML4 量化的基建）

观测闭环（插件 hook 采集 → 全局台账 → 观测报告 → 反馈调优）是 ainmm 自进化的数据底座。**采集是插件级的**（≥0.11）：ainmm 自带 `hooks/hooks.json` + `scripts/obs-capture.py`，装了 ainmm 的项目自动被采集到全局台账 `~/.claude/observation/events.log`（跨项目聚合，观测对象是插件库的 skill 体系）——**initialize 不往项目里装任何观测产物**（不拷脚本、不改 settings.json、不建目录）。

initialize 在本步只做一件事——**清理旧版（≤0.10）项目级观测脚手架**（若检测到）：

- 读项目 `.claude/settings.json`（无则本步直接过），扫 `hooks` 键里 command 指向 `.claude/observation/scripts/obs-capture.sh` 的条目 → 列出来向用户说明「插件级 hook 已接管采集，项目级条目留着会双采重复计数」，**用户确认后移除这些条目**（用 python3 改 JSON：读现有 → 删观测条目 → 保留其余 → 写回 → `json.loads` round-trip 校验一次，解析失败立即还原、不落盘）。用户不确认则跳过不改。
- 项目存在旧版 `.claude/observation/` 目录（scripts/logs/README，历史采集数据）→ **不删不动**，提示用户：历史日志是本地数据（含会话痕迹），可自行归档或删除，插件不再使用它。
- 全新项目（无旧脚手架）→ 本步零动作，输出里说明「观测已由插件 hook 全局采集」。

> ⚠️ settings.json 的 hooks 条目格式必须是 `{"matcher", "hooks": [{"type": "command", "command"}]}` 嵌套结构。旧版扁平格式（条目带 `"hook"` 单数键）会让 Claude Code 报 `Settings file failed to parse` 且**整个 settings.json 的 permissions 等全部失效**——检测到扁平格式先修复为嵌套再做条目移除（用户确认后改）。

> 观测数据积累后跑 `ainmm:ainmm-observation` 出插件库维护视角的 skill 使用报告（死 skill/绕过率/过度触发/频率）。

## 5.8 CRG 代码图谱接入落地（仅 2.6 Q3 确认接入/已就绪时）

目标「项目补全 CRG」：写入端（图谱 + git hook）+ 读取端（MCP 配置 + 权限白名单）+ AGENTS.md「代码探索」段（步骤 3 已落）四者齐备。**agent 自理，不拿「请自己跑命令」打发用户**：

- **`.claude/code-review-graph.yaml`**：不存在则按 2.5 判定的布局生成（multi：`enabled/mode/workspace_root/repos`；single：`enabled/mode/repo_root`——**monorepo → single**，repo_root=仓根、不按模块拆库；字段语义与模板见 `code-review-graph` 插件 README「配置」节）。
  - **配置文件不进 git（机器私有实情），repo_root/workspace_root 写实际绝对路径**；仓外参考仓路径扫不到实际值 → 提示用户填 `project.local.yaml` 的 KEY 后再补 yaml（不臆造路径）。
  - **已存在则跳过不覆盖**，只对账后提示差异（工作区有配置外 sibling 仓可提议补进 repos，用户确认后改）。
- **`.mcp.json` + `.mcp.json.example`**：python3 最小 merge + round-trip 校验，仅当缺 `mcpServers.code-review-graph` 条目时添加——**command 用 `uvx`**（不写绝对路径；要求 `uvx` 在 PATH，GUI 应用 PATH 不含 `~/.local/bin` 时只改本机 `.mcp.json` 为绝对路径）。
  - 已有条目不覆盖，只校验 command 是 `uvx` 或绝对路径、不是则提示。
  - 同步写/更新 **`.mcp.json.example` 样板进 git**（同样用 `uvx`），确认项目 `.gitignore` 排除 `.mcp.json`（没有就补一行）。
- **项目 `.claude/settings.json` 权限白名单**：python3 最小 merge——`permissions.allow` 追加 `"mcp__code-review-graph"`（server 级一条放行全部图谱工具；文件不存在则新建，已有条目不重复加，round-trip 校验失败还原不落盘；项目若约定 settings.json 不进 git 则同结构写 `.claude/settings.local.json`，那是 Claude 自己的权限文件，不承载机器私有值）。
  - **缺这步 subagent 每次调 CRG 都弹权限，并行/后台 agent 的权限提示无法交互确认会被拒** → agent 回退 Grep/Read，图谱接入形同虚设（历史实测：dev 链 developer 全走 Read 的根因之一）。
- **register + build + git post-commit hook**：用 Skill 工具加载 `code-review-graph:code-review-graph` 手册 skill（模型可加载），按其「接入自理」工作流执行幂等三态（已就绪跳过/部分补缺/全新完整三步，含装 hook 与验证；CLI 未装先 `uv tool install code-review-graph`，register ≠ build 两步独立都跑，hook 脚本从该 skill 同插件目录取）；不便自理时告知用户跑 `/code-review-graph:setup`（该入口仅手动触发，Claude 不能代调）。
- **验证**：每仓 MCP `list_graph_stats_tool(repo_root=<绝对路径>)` 节点 >0、语言正确；`.claude/settings.json` 的 `permissions.allow` 含 `mcp__code-review-graph`；`.mcp.json` 条目是本次新加 → 提醒用户**重开会话/重载 MCP** 才生效。

## 6. 验证（ML1 达标自检）

读生成的 AGENTS.md，自答三问——「项目做什么？特定领域知识是什么？哪些事不能做？」答对即 ML1 起点达标。答不全 → 补 AGENTS.md 对应段落。

## 7. 输出

**对用户怎么说**：先说结论（生成了什么、跳过了什么、哪些需要你确认），再给文件路径与下一步；用户可见文本不出现内部代号（ML 等级、规则 ID、脚本名、环境变量），需要指代时换成结果语言。

列生成的文件清单 + **2.6 装配方案回显（装了什么/跳过什么 + 依据）** + 一句话提示下一步：
```
✓ 项目骨架（仅用户明确要搭骨架时：project:new 全流程——栈/版本基线确认 + 冒烟 + 质量度量检查；已有代码项目按确认跳过）
✓ AGENTS.md（生成/已存在跳过）
✓ 模块级 <module>/AGENTS.md 薄版（monorepo 形态，用户确认的模块；默认不建；已存在跳过）
✓ project.example.yaml + project.local.yaml（机器私有信息收口：连接信息/仓外参考仓 KEY；本体 gitignore；已存在只补缺失 KEY）
✓ PREREQUISITES.md（环境预装清单：通用基线 + 栈运行时 + 依赖服务 + 插件 CLI + project.local.yaml KEY 索引 + 一键体检；已存在只补缺失项）
✓ .claude/settings.json（团队共享：enabledPlugins 按项目栈勾选；本机缺的插件由 initialize 自动 `--scope project` 补装，已安装跳过；CRG 权限白名单）
✓ .mcp.json.example（项目级 MCP 模板，`uvx`；.mcp.json 本地生成并 gitignore）
✓ docs/README.md（目录级索引 + 知识地图）+ <2.6 勾选组> 各目录 README（固定两段式：§1 目录规范 + §2 生成索引；业务知识组 domain/flows/services/decisions/references；需求流组 requirements/spec/backlog——落点约定在 AGENTS.md 目录段；应用设计组/库工具组按勾选（troubleshooting 可跨组单勾）；多模块形态落根 docs/——multi=workspace 根、monorepo=仓根；已存在跳过）
✓ MEMORY.md（本地记忆，.gitignore 补 .claude/memory/ + MEMORY.md；生成/已存在跳过）
✓ .claude/rules/verification-gates.md（结合项目技术栈填实/已存在跳过）
✓ scripts/ 常用操作入口（起服务/构建/检查/测试；已有入口复用，缺失生成，已存在跳过）
✓ .claude/rules/versioning.md（版本规范，结合项目现状填实；**用户确认未启用则跳过并注明依据**/已存在跳过）
✓ .claude/rules/collaboration-contract.md（生成/已存在跳过）
✓ .claude/rules/known-bad-patterns.md（红线精选 + 索引，~100 行/已存在跳过）
✓ .claude/pitfalls/<stack>-pitfalls.md（完整陷阱清单，按需读，按检测到的栈生成/已存在跳过）
✓ scripts/version-gate.sh（MODE/POM_SYNC 按项目发版模式改写）+ scripts/commit-gate.sh + pre-commit 接入（版本门禁**仅用户确认启用版本模块**；提交门禁默认装/已存在跳过）
✓ scripts/check-ai-signature.sh + commit-msg 接入（署名校验 + 溯源注入，默认装/已存在跳过）+ post-commit 接入（溯源台账，可选）
✓ CRG 代码图谱：.claude/code-review-graph.yaml + .mcp.json/.mcp.json.example 条目 + .claude/settings.json 权限白名单 + 各仓 register/build + git post-commit hook + AGENTS.md 代码探索段（2.6 Q3 确认接入/已就绪，agent 自理完成；不接入则注明依据跳过）
✓ 观测：插件级 hook 全局采集（~/.claude/observation/，无项目产物）；旧版项目级观测 hooks 已清理（如检测到并确认）

下一步：跑 /ainmm:ainmm-guide 让 AI 评估当前成熟度等级 + 短板，再给提升路径。
演进后物料漂移：/ainmm:update 增量同步（含形态漂移——项目开始发版/开始跑需求时提示补装模块）。
自进化观测：ainmm:ainmm-observation 分析全局台账出 skill 使用报告（数据积累一段时间后跑）。
跑需求时（敏捷需求流形态才提示）：需求开发工作流各 agent 加载项目上下文与 rules 恢复状态，按 AGENTS.md「目录结构」段的文档落点约定把需规与详设落项目文档库。
```

## 红线

- **搭骨架只给新项目、只搭骨架**：已有构建文件/源码的项目不硬跑 project:new（确认后跳过并指路 `project:update`）；project 插件不可用如实停下，不静默跳过骨架继续建上下文（会产出占位符上下文）。骨架只含基础设施、必配基础组件与健康检查，**禁业务代码**（边界见 `project:new`「初始化边界」节）。
- **知识结构用户确认后才落地**：不自动判定、不预设结构——先判既有知识载体（有则遵循治理），没有才按证据推导目录提案，2.6 用户确认后才建；需求管理目录（requirements/spec/backlog）只在用户确认需要需求流目录时才建，不因扫描到 DDD/需求信号自动建；多模块形态（multi 工作区/monorepo）知识库集中根 docs/，模块（含 monorepo 模块级 AGENTS.md）不经确认不建。
- **强问确认才装可选模块**：版本模块、docs 结构与 CRG 代码图谱都经 2.6 AskUserQuestion 用户确认后才落地（适用信号只作候选推荐，不自动装），用户未确认不装，不默认全家桶。
- **CRG 接入只补缺不覆盖**：`.claude/code-review-graph.yaml`/`.mcp.json`/`.mcp.json.example` 已有内容只补缺失条目不覆盖既有；register 纯增量不动其他项目仓库；CLI 未装经用户确认后 agent 自装。
- **不臆造**：扫不到的信息留占位符 `<按项目实际填>`，不编技术栈/命令/约定/陷阱/依赖版本。
- **PREREQUISITES 只写依赖事实**：版本从构建/锁文件提取，插件 CLI 安装命令与插件库根 `PREREQUISITES.md` 对齐；只列项目实际用到的，不套全家桶；不写机器私有值（路径/账号/凭据 → `project.local.yaml` 的 KEY 索引）。
- **生成物禁机器私有信息**：入库产物（AGENTS.md / docs / rules / pitfalls 正文）不写本机绝对路径与真实人名——一律引用 `project.local.yaml` 的 KEY（2.7 收口）；`project.local.yaml`/`.mcp.json`/`.claude/code-review-graph.yaml` 等机器私有文件本体不进 git。
- **不碰既有 rules / pitfalls**：`.claude/rules/` 已有的机制文件不覆盖（用户明确要求覆盖并确认后才重生成）；`.claude/pitfalls/` 已有的陷阱清单不覆盖。两者都是项目自己的产物，initialize 只补缺失的，不改项目既有内容。规则通用知识在 `ainmm:ainmm-norms` skill 里。
- **不覆盖已有上下文**：AGENTS.md/docs/MEMORY.md 已有则默认跳过，避免破坏用户既有文档。
- **不碰代码**：initialize 只建文档骨架 + 机制 rules + 常用操作脚本入口，不改业务源码。
- **禁**常用操作只写裸命令或口头约定——先落 `scripts/` 薄入口（起服务/构建/检查/测试），AGENTS.md 与 rules 只写入口；缺脚本且无法确认命令时如实标待确认，不拿裸命令兜底。
- **失败不阻塞**：扫不到某项就留占位符，不报错中断。

## 何时读 reference

本命令 给流程骨架。以下方法论按需读：

- AGENTS.md/docs/MEMORY/机器私有信息/PREREQUISITES 通用模板（纯骨架，不含生成判定，见步骤 2.8、3-5）在 `ainmm:ainmm-norms` 的 `references/context-template.md`。
- **知识目录总览 / 组装 / 创建动作 / 知识内容方法论**（2.6 用户勾选知识目录时必读）在 `ainmm:ainmm-knowledge`（references/general-docs-layout.md + agile-docs-layout.md + knowledge-methodology.md + knowledge-audit.md + knowledge-debt.md）。
- 陷阱三层结构（rules 红线索引 + .claude/pitfalls/ 全集）约定在 `ainmm:ainmm-norms` 的 references/pitfalls-layout.md。
- **代码探索规范（CRG 优先）方法论与 AGENTS.md 代码探索段浓缩骨架**（2.6 Q3 / 步骤 3 / 5.8 用）在 `ainmm:ainmm-norms` 的 references/code-exploration.md（CRG 工具细节/接入自理五步在 `code-review-graph:code-review-graph` skill）。
- **记忆约定**在 AGENTS.md「记忆」段（模板见 `ainmm:ainmm-norms` 的 references/context-template.md）。
- 机制 rules 的方法论骨架在 `ainmm:ainmm-norms` skill 的 references（verification-gates / collaboration-contract / known-bad-patterns）。
- **版本模块**（versioning.md + Gate0 版本脚本）方法论在 `ainmm:ainmm-versioning`（2.6 用户确认启用版本模块后才引用）。
- 观测为插件级 hook（`plugins/ainmm/hooks/`，全局台账采集，initialize 不装项目产物），方法论与台账格式见 `ainmm:ainmm-observation` skill 的 SKILL.md（单文件自包含）；initialize 只做旧版项目级脚手架清理（5.7）。
