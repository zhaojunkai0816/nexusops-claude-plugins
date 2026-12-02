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

- AskUserQuestion 单次 ≤4 题、超了分批。用户已明确的项不重复问。
- headless / 交互不可用 → 取推荐默认并记 open items。
- 用户说「你看着办」→ 给具体推荐方案，要一次显式确认。
- 决策缺项记「待确认」并在报告列出，不中断其他步骤。
- 开工用 TodoWrite 建步骤清单，进入置 in_progress、完成置 completed。

## 1. 读模板与校验脚本

- Read `ainmm:ainmm-norms` 的 `references/context-template.md`（结构与装配判定说明）。
- MEMORY.md 空索引由 `nexusops-knowledge memory init` 生成，不读模板。
- 生成类产物一律 copy 模板再填，不凭记忆重打骨架：

| 产物 | 模板 |
| --- | --- |
| `AGENTS.md` | [AGENTS.md.tmpl](references/templates/AGENTS.md.tmpl) |
| `PREREQUISITES.md` | [PREREQUISITES.md.tmpl](references/templates/PREREQUISITES.md.tmpl) |
| `project.example.yaml` | [project.example.yaml.tmpl](references/templates/project.example.yaml.tmpl) |
| `.claude/rules/known-bad-patterns.md` | [known-bad-patterns.md.tmpl](references/templates/known-bad-patterns.md.tmpl) |

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" list
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" copy <模板> <目标> [--force]
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" check <目标>
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/validate.py" agents AGENTS.md
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/validate.py" prerequisites PREREQUISITES.md
```

完成判据：骨架从模板 copy；生成后 `templates.py check` 与 `validate.py` 均退出 0。`validate.py` 行数超上限退 1，低于目标只提示。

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

按步骤 2 证据形成候选。Q1/Q2/Q3 的信号判定与推荐见 [references/assembly-decisions.md](references/assembly-decisions.md)，本步只做确认与落方案。

| 决策 | 默认 | 何时读 reference |
| --- | --- | --- |
| Q1 知识库 | 只建根 `docs/` + README，不预建子目录 | 有既有知识载体、需求流、多模块时 |
| Q2 版本模块 | 纯文档 / 无下游消费不启用 | 有发版产物、多模块 Maven、容器 CI 时 |
| Q3 CRG | 有源码仓推荐接入 | 判布局、已就绪对账时 |
| 覆盖策略 | 未确认只补缺失不覆盖 | 已有产物时 |
| 插件子集 | 按栈裁剪，恒选 `ainmm` | 写 settings 时 |

- AskUserQuestion 一次收齐五项，确认结果写入「装配方案」（装什么、跳过什么 + 依据）。
- 用户未确认的分支不加载、不引用。

完成判据：装配方案五项各有确认结果或「待确认」标记。

## 4. 机器私有信息与插件启用

「每台机器不一样」的私有信息收口到 `project.local.yaml`，生成物一律引用 KEY，禁写实际值。

| 载体 | 放什么 | 入库 |
| --- | --- | --- |
| `project.local.yaml`（`nexusops.env` 分节） | 机器私有值 | 否（gitignore） |
| `project.yaml`（顶层 `nexusops` 分节） | 团队共享配置 | 是 |
| `project.example.yaml` | 模板（只放占位符） | 是 |

- 机器私有与插件配置机制详见 [references/plugin-enablement.md](references/plugin-enablement.md)。

插件按栈裁剪，默认不全家桶：

| 扫到的栈 | 启用插件 |
| --- | --- |
| Java | `java`、`jacoco`、`autotest`、`db` |
| Go | `go`、`autotest`、`db` |
| React / Vue / FastAPI | `react` / `vue` / `python` |
| 交付链常用 | `code-review`、`agile-dev`、`code-review-graph` |
| 纯方法论按需 | `tdd`、`debug`、`performance` |
| 恒选 | `ainmm`（唯一可用户级常开的跨项目观测基础设施） |

- 带 hook 的插件一律项目级启用：用户级全局开会让 hook 在所有项目的每次编辑、Bash、Stop 触发。
- 完成判据：四项落盘或注明跳过原因。
  - `project.example.yaml` / `project.local.yaml` / `.gitignore` 行 / `settings.json`。

## 5. 生成 `PREREQUISITES.md`

copy 模板（步骤 1）→ 按填充来源逐节填实 → `templates.py check` + `validate.py prerequisites`。

- 填充来源 = 步骤 2 栈与版本 + 步骤 3 装配方案 + 步骤 4 KEY 清单。
- 只写项目实际用到的，不套全家桶。未用到的节写「无」，不删节（模板已带 §0-§11 节号与逐节注释）。
- 纯文档仓保留 §0 / §10 / §11，其余写「无」。
- KEY 索引只列 KEY 与用途，不列值。
- 幂等：已存在只补缺失节 / 行，用户明确要求覆盖并确认后才重生成。
- 与插件库根 `PREREQUISITES.md` 分工：那份是插件库自身外部依赖清单，不引用、不复用全文、不写插件库路径。

完成判据：`templates.py check` 与 `validate.py prerequisites` 退出 0。

## 6. 生成 `AGENTS.md`（~100-200 行，地图而非手册）

copy 模板（已存在用 `--force`）→ 按段填实 → `templates.py check` + `validate.py agents`。模板已带段骨架与写法注释，只处理条件补丁：

- 需求流目录已确认 → 「目录结构」段追加需求流目录补丁（`ainmm:ainmm-knowledge` 结构 reference「需求流目录」节）。
- 多模块 → 增设「仓库布局」模块清单表（multi 行对象 = 子仓、monorepo = 模块目录）。
- 工作树隔离：git 项目按模板写入，`<发起时所在分支>` 取 `git branch --show-current`。
  - 非 git 项目整段删除。
- 代码探索：Q3 接入 / 已就绪才保留模板段，否则整段删除不留空标题。
  - repo_root 指 KEY，禁写实际值。
- 禁止事项：只写项目特有红线，通用红线一行指针不复述 rules 条目。
- 本地开发：只写脚本入口，不写裸命令。
  - 缺脚本先落 `scripts/<动词>.sh` 薄脚本。
- 机器私有信息：任何段涉本机绝对路径 → 引用 KEY。
- monorepo 模块级 `<module>/AGENTS.md` 薄版（30-60 行）：默认不建，用户确认后逐模块扫描填实（已存在跳过）。
- 占位符原则：扫到的填实，扫不到保留 `<按项目实际填>`，不臆造。
- 已有 AGENTS.md → 用户确认「覆盖」才重生成，否则跳过、只补缺失项（docs 骨架、MEMORY.md、机制 rules 照建）。

完成判据：`templates.py check` 与 `validate.py agents` 退出 0；读生成文件自答「项目做什么？特定领域知识是什么？哪些事不能做？」三问全答上。

## 7. 生成 `docs/` 骨架

初始化只建根，目录按需创建（创建动作见 `ainmm:ainmm-knowledge` 结构 reference「创建动作」节）：

- 建 `docs/README.md`：`nexusops-knowledge docs new readme`（已存在跳过，不凭记忆重打）。
- 有可归位的真实知识时：`nexusops-knowledge docs new <type> --slug <kebab>` 建目录 + 首篇文档。
- 不建空目录、不建目录 README。`docs/README.md` 是知识库唯一入口。
- 建议 `project.yaml` 配 `nexusops.knowledge.enabled: true`。
- 多模块形态建在根 `docs/`（multi = workspace 根、monorepo = 仓根），模块不建（用户确认薄建个别模块除外）。
- 需求流目录：落点约定 = 步骤 6 AGENTS.md「目录结构」段补丁（真相源唯一），未确认不落补丁。
- 业务规则 / 决策只从人工确认的来源沉淀，不从代码反向生成现状文档。
- 既有布局偏差项列迁移清单交 `/ainmm:update` 结构重组模式，本 skill 只建规范结构。
  - 不另产 `.claude/rules/docs-convention.md` 薄索引（存量由 update 提议迁移合并后删除）。

完成判据：`docs/README.md` 存在，本次要建的目录已创建，无目录 README。

## 8. 生成 MEMORY.md 与机制 rules

### MEMORY.md

- 无 → `nexusops-knowledge memory init`，补 `.gitignore` 两行 `.claude/memory/` / `MEMORY.md`。
- 已有 → 不覆盖。
- 新建记忆：
  `nexusops-knowledge memory new --slug <kebab> --description <摘要> --type <类型>`（自动补索引）。
- 校验 `nexusops-knowledge memory check`。`.gitignore` 缺两行仍补。

### 机制 rules（缺才生成）

| 文件 | 来源 / 动作 |
| --- | --- |
| `context-layering.md` | `ainmm:ainmm-norms` 的 `references/context-layering.md` |
| `verification-gates.md` | 底稿 `references/verification-gates.md`，按栈填 Gate1-4 |
| `versioning.md` | 仅 Q2 启用；骨架 `project:version-management` 的 `references/versioning.md`（开发期冻结 + 功能点记录 + 发布点写版本） |
| `known-bad-patterns.md` | `known-bad-patterns.md.tmpl` copy → 每栈 3-5 条 → check |
| `.claude/pitfalls/<stack>-pitfalls.md` | cp `references/pitfalls/` 底稿 + Grep 项目特化 |
| `collaboration-contract.md` | 整文件 cp `ainmm:ainmm-norms` 的 `references/collaboration-contract.md` |
| 代码探索 | 落 AGENTS.md「代码探索」段（步骤 6），不落 rules |

填实细节（命令提取、P0/P1/P2、项目专属确认）见 [references/rules-generation.md](references/rules-generation.md)。

完成判据：装配方案要求的文件逐一存在，已有机制文件与陷阱清单未被覆盖。

## 9. 落地 Gate0 提交门禁（git hooks）

分工：模型侧提交纪律（凭据、过程产物、私有配置）已由已装插件 hook 兜住；本步装项目 git hook 管「人的提交」，两边同规则同判定、不重复装配。

用安装脚本一次装好，不手抄接线：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/install-git-hooks.py" --project <项目根> [--husky web/.husky] [--with-crg] [--force] [--dry-run]
```

- 脚本落三个门禁脚本到 `scripts/`：`commit-gate.sh` / `check-ai-signature.sh` / `provenance.mjs`。
- 脚本把门禁脚本接入三个转发 hook：`pre-commit` / `commit-msg` / `post-commit`。
  - 模板在 [references/templates/githooks/](references/templates/githooks/)。
- Q2 启用：拷 `version-gate.sh` 到 `scripts/`（源 `project:version-management`，固定 `freeze`）。
  - 脚本检测到即自动接进 pre-commit。
- husky 项目传 `--husky <子包>/.husky`。
- 幂等：已有项目脚本默认不覆盖（`--force` 覆盖），转发 hook 可重跑刷新。
- 退出码：0 成功 / 1 部分被跳过 / 2 用法或前置错误。

完成判据：
- `--dry-run` 无待写项。
- 三个转发 hook 在位。
- 未启用版本模块则 pre-commit 无版本行。

## 10. 观测脚手架清理

采集已由插件级 hook 接管，台账落全局 `~/.nexusops/observation/`（不进 git）。本 skill 不往项目装任何观测脚手架。

- 全新项目零动作，输出说明采集现状。
- 旧版（≤0.10）清理见 [references/observation-cleanup.md](references/observation-cleanup.md)。

完成判据：无旧条目或已确认清理；输出说明采集现状。

## 11. CRG 代码图谱接入（Q3 接入 / 已就绪才做）

目标四件齐备：写入端（图谱 + git hook）+ 读取端（MCP 配置 + 权限白名单）+ AGENTS.md「代码探索」段（步骤 6 已落）+ 验证。agent 自理，不拿「请自己跑命令」打发用户。

- CRG 落地细节见 [references/crg-integration.md](references/crg-integration.md)。
- 配置不进 git。
- repo_root 实际值是机器私有信息，真相源在 `.claude/code-review-graph.yaml` 与 `project.local.yaml`。

完成判据：四件逐一验证通过，或按装配方案注明跳过依据。

## 12. 验证与输出

1. 跑 `validate.py agents AGENTS.md` 与 `validate.py prerequisites PREREQUISITES.md`，退出 0。
2. 读生成的 AGENTS.md 自答三问，答不全 → 补对应段落。
3. 输出顺序：先结论（生成 / 跳过 / 待确认），再文件清单，再装配方案回显，最后下一步精确命令。
   - 默认 → `/ainmm:ainmm-guide`（成熟度评估 + 短板 + 提升路径）。
   - 演进后物料漂移 → `/ainmm:update`（含形态漂移提示补装模块）。
   - 数据积累后 → `ainmm:ainmm-observation` 出 skill 使用报告。
   - 跑需求流的项目 → 需求工作流各 agent 按 AGENTS.md「目录结构」段落点约定落需规与详设。
4. 用户可见文本不出现内部代号（ML 等级、规则 ID、脚本名、环境变量），换结果语言。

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
| AGENTS / docs / MEMORY / project.local.yaml / PREREQUISITES 骨架 | `references/templates/*.tmpl` + `ainmm:ainmm-norms` 的 `references/context-template.md` |
| 机械校验（占位符 / 必填节 / 行数） | 本 skill `scripts/templates.py` 与 `scripts/validate.py` |
| Q1/Q2/Q3 信号与推荐 | [references/assembly-decisions.md](references/assembly-decisions.md) |
| KEY 命名 / 落盘 / 插件 settings / worktree / 安装 | [references/plugin-enablement.md](references/plugin-enablement.md) |
| 机制 rules 与红线填实 | [references/rules-generation.md](references/rules-generation.md) |
| CRG 四件套细节 | [references/crg-integration.md](references/crg-integration.md) |
| 旧观测脚手架清理 | [references/observation-cleanup.md](references/observation-cleanup.md) |
| MEMORY 空索引骨架 | `nexusops-knowledge memory init` |
| 知识目录清单 / 按需创建 / 创建动作 | `nexusops-knowledge docs new` + `ainmm:ainmm-knowledge` 结构 reference |
| 知识内容方法论 | `ainmm:ainmm-knowledge` |
| 审计与深度契约 | `ainmm:ainmm-knowledge` 的 `audit.md` |
| 陷阱三层结构约定 | `ainmm:ainmm-norms` 的 `references/pitfalls-layout.md` |
| 代码探索方法论与 AGENTS.md 代码探索段骨架 | `ainmm:ainmm-norms` 的 `references/code-exploration.md` + `code-review-graph:code-review-graph` skill |
| 门禁底稿（门序 / 判定口径 / 受影响集表 / 全量触发条件） | 本 skill 的 `references/verification-gates.md` |
| 版本模块方法论（Q2 启用后才引用） | `project:version-management` |
| 观测台账机制明细 | `ainmm:ainmm-observation` skill 与 `nexusops-observability` |
