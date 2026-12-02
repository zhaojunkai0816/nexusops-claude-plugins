---
name: ainmm-init
description: "AI 上下文初始化方法论：项目冷启动扫描真实信息，生成 AGENTS.md 地图、docs/ 骨架、MEMORY.md、project-workspace 工作空间初始化命令与机器私有信息收口，装配协作机制 rules 与提交门禁，可选装版本模块 / 知识库结构 / CRG 接入。当用户要「初始化 AI 上下文、新项目冷启动、生成 AGENTS.md、建项目上下文与知识库、老项目上车」时使用。"
user-invocable: false
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
---

# ainmm-init

前置：
- 新项目先用 `project:project-scaffold` 的「一、新建」搭骨架。已有构建文件或源码目录跳过。
- Windows 的 `python3` 按 `python3 → python → py` 择一。

模式：
- 执行（默认）：步骤 1-12 顺跑。
- 扫描：只做 1-3，输出方案，不写盘。
- 重生成：已有产物且用户确认覆盖才覆盖。
- 未确认：只补缺失。

交互：
- AskUserQuestion 单次 ≤4 题，超了分批。
- 已明确项不重复问。
- headless 取推荐默认，记 open items。
- 缺项记「待确认」，不中断其他步骤。
- 开工用 TodoWrite 建步骤清单。

每步只读该步引用的一份，不预载。

## 步骤表

| # | 动作 | 产物 | 完成判据 | 按需读 |
| --- | --- | --- | --- | --- |
| 1 | 读模板与校验脚本 | 模板清单 | `templates.py list` 退出 0 | — |
| 2 | 扫项目现状 | 五类证据 | 五类各有证据；扫不到如实记录 | — |
| 3 | 装配决策 | 装配方案 | 五项各有确认或「待确认」 | [详情](references/assembly-decisions.md) |
| 4 | 收口私有信息与插件启用 | 配置文件与 settings | 四项落盘或注明跳过 | [详情](references/plugin-enablement.md) |
| 5 | 生成 project-workspace 命令 | `.claude/commands/project-workspace.md` | 两校验退出 0 | [模板](references/templates/project-workspace.md.tmpl) |
| 6 | 生成 AGENTS.md | 文件 | 两校验退出 0；三问答全 | [模板](references/templates/AGENTS.md.tmpl) |
| 7 | 生成 docs 骨架 | `docs/README.md` | 存在；无目录 README | `nexusops-knowledge docs new` |
| 8 | 生成 MEMORY.md 与机制 rules | 文件 | `memory check` 退出 0；装配要求文件齐 | [详情](references/rules-generation.md) |
| 9 | 装 Gate0 git hooks | hook | `--dry-run` 无待写项；三转发 hook 在位 | `install-git-hooks.py` |
| 10 | 观测脚手架清理 | 说明 | 无旧条目或已确认清理 | [详情](references/observation-cleanup.md) |
| 11 | CRG 接入（Q3） | 四件 | 四件验证通过或注明跳过 | [详情](references/crg-integration.md) |
| 12 | 验证与输出 | 报告 | 三问答全；下一步命令可粘贴 | — |

## 1. 读模板与脚本

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" list
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" copy <模板> <目标> [--force]
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" check <目标>
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/validate.py" agents AGENTS.md
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/validate.py" workspace .claude/commands/project-workspace.md
```

- 模板目录：`references/templates/`。
- 模板：`AGENTS.md`、`project-workspace.md`、`project.example.yaml`、`known-bad-patterns.md`。
- MEMORY.md 空索引用 `nexusops-knowledge memory init`，不读模板。
- 完成判据：`templates.py check` 与 `validate.py` 退出 0。行数超上限退 1，低于目标只提示。

## 2. 扫项目现状

- 技术栈与版本：
  - Java：`pom.xml` / `build.gradle`。
  - 前端：`package.json`。
  - Go：`go.mod`。
  - Python：`requirements.txt` / `pyproject.toml`。
  - 任务入口：`Makefile` / `Taskfile`。
- 目录结构：项目根关键目录 + 一句话用途。
- 已有上下文产物：
  - `AGENTS.md`、`docs/`、`MEMORY.md`。
  - `.claude/commands/project-workspace.md`。
  - `.claude/rules/` 基础机制文件。
  - `project.(local|example).yaml`、`.mcp.json(.example)`、`.gitignore` 排除行。
- 本地开发与部署：`scripts/`、`deploy/*.sh`、README 起服务命令、端口、健康路径、网关。
- 构建与测试命令：
  - Maven：`<modules>`。
  - 前端：`package.json` scripts。
  - Go：`go build` / `go test`。
  - Python：pytest markers。

扫不到的保留 `<按项目实际填>`。不编技术栈、命令、约定、依赖版本。

## 3. 装配决策

| 决策 | 默认 | 何时读 reference |
| --- | --- | --- |
| Q1 知识库 | 只建根 `docs/` + README | 有既有知识载体、需求流、多模块 |
| Q2 版本模块 | 纯文档 / 无下游不启用 | 有发版产物、多模块 Maven、容器 CI |
| Q3 CRG | 有源码仓推荐接入 | 判布局、已就绪对账 |
| 覆盖策略 | 未确认只补缺失 | 已有产物 |
| 插件子集 | 按栈裁剪，恒选 `ainmm` | 写 settings |

- AskUserQuestion 一次收齐五项，结果写「装配方案」：装什么、跳过什么、依据。
- 用户未确认的分支不加载、不引用。
- 完成判据：五项各有确认结果或「待确认」。

## 4. 机器私有与插件启用

| 载体 | 放什么 | 入库 |
| --- | --- | --- |
| `project.local.yaml`（`nexusops.env` 分节） | 机器私有值 | 否（gitignore） |
| `project.yaml`（顶层 `nexusops` 分节） | 团队共享配置 | 是 |
| `project.example.yaml` | 占位符 | 是 |

| 栈 | 启用插件 |
| --- | --- |
| Java | `java`、`jacoco`、`autotest`、`db` |
| Go | `go`、`autotest`、`db` |
| React / Vue / FastAPI | `react` / `vue` / `python` |
| 交付链 | `code-review`、`agile-dev`、`code-review-graph` |
| 纯方法论 | `tdd`、`debug`、`performance` |
| 恒选 | `ainmm` |

- 生成物引用 KEY，禁写实际值。
- 带 hook 的插件一律项目级启用。
- 用户级全局会让 hook 在全项目触发。
- 完成判据：四项落盘或注明跳过。
  - `project.example.yaml`、`project.local.yaml`、`.gitignore` 行、`settings.json`。
- 机制细节见 [plugin-enablement.md](references/plugin-enablement.md)。

## 5. 生成 project-workspace 命令

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/templates.py" copy project-workspace.md.tmpl .claude/commands/project-workspace.md
```

填实 → `templates.py check` + `validate.py workspace`。

- 目标：`.claude/commands/project-workspace.md`，成员 clone 后跑 `/project-workspace` 初始化本机工作空间。
- 填充来源：步骤 2 栈与版本、步骤 3 方案、步骤 4 KEY。
- 只写实际用到：能力清单只列本项目启用的 CLI / 服务，不套全家桶。
- 未用到的步骤写「无」，不删步骤（保持结构稳定，`/ainmm:update` 好对账）。
- 纯文档仓保留读基线 / 体检 / 收尾，能力清单与依赖写「无」。
- 机器私有值只引用 KEY，不写值。
- 幂等：已存在只补缺。
- 用户确认覆盖才重生成。
- 不复用插件库自身的命令，不写插件库路径。
- 完成判据：两命令退出 0。

## 6. 生成 AGENTS.md（100-200 行，地图）

copy 模板 → 按段填 → `templates.py check` + `validate.py agents`。模板已带骨架，只处理条件补丁：

- 目录与布局：
  - 需求流目录已确认 → 「目录结构」段追加补丁。
  - 多模块 → 「仓库布局」模块清单表。
  - multi 行对象是子仓，monorepo 是模块目录。
  - monorepo 模块级 `<module>/AGENTS.md` 默认不建。用户确认后逐模块填。
- 工作树隔离：git 项目按模板写，分支取 `git branch --show-current`。
  - 非 git 项目整段删除。
- 代码探索：Q3 接入 / 已就绪才保留段。
  - repo_root 用 KEY。
- 红线与占位：
  - 禁止事项只写项目特有红线。
  - 通用红线一行指针，不复述 rules。
  - 本地开发只写脚本入口。缺脚本先落 `scripts/<动词>.sh`。
  - 机器私有路径引用 KEY。
  - 扫不到保留 `<按项目实际填>`，不臆造。
  - 已有 AGENTS.md：用户确认覆盖才重生成。否则跳过，docs / MEMORY / rules 照建。
- 完成判据：两校验退出 0。
- 读文件自答三问全答上。

## 7. 生成 docs 骨架

- 建 `docs/README.md`：`nexusops-knowledge docs new readme`。
- 已存在跳过。
- 有真实知识：`nexusops-knowledge docs new <type> --slug <kebab>` 建目录 + 首篇。
- 不建空目录、不建目录 README。
- 建议 `project.yaml` 配 `nexusops.knowledge.enabled: true`。
- 多模块建根 `docs/`。
- 模块不建（用户确认薄建除外）。
- 需求流目录真相源在步骤 6 的 AGENTS.md 补丁。
- 业务规则 / 决策只从人工确认来源沉淀，不反向生成。
- 既有布局偏差列迁移清单交 `/ainmm:update`。
- 不另建 docs-convention.md。
- 完成判据：`docs/README.md` 存在，本次要建的目录已建，无目录 README。

## 8. 生成 MEMORY.md 与机制 rules

MEMORY：

- 无 → `nexusops-knowledge memory init`，补 `.gitignore` 两行 `.claude/memory/` / `MEMORY.md`。
- 已有 → 不覆盖。
- 新记忆：`nexusops-knowledge memory new --slug <kebab> --description <摘要> --type <类型>`。
- 校验 `nexusops-knowledge memory check`。

机制 rules（缺才生成）：

| 文件 | 来源 |
| --- | --- |
| `context-layering.md` | `ainmm:ainmm-norms` 的 `references/context-layering.md` |
| `verification-gates.md` | 本 skill 的 `references/verification-gates.md`，按栈填 Gate1-4 |
| `versioning.md` | 仅 Q2；`project:version-management` 的 `references/versioning.md` |
| `known-bad-patterns.md` | `known-bad-patterns.md.tmpl` copy → 每栈 3-5 条 → check |
| `.claude/pitfalls/<stack>-pitfalls.md` | cp `references/pitfalls/` 底稿 + Grep 项目特化 |
| `collaboration-contract.md` | 整文件 cp `ainmm:ainmm-norms` 的 `references/collaboration-contract.md` |

代码探索落 AGENTS.md 段，不落 rules。填实细节见 [rules-generation.md](references/rules-generation.md)。

完成判据：装配方案要求的文件逐一存在，已有机制文件与陷阱清单未被覆盖。

## 9. 装 Gate0 git hooks

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/ainmm-init/scripts/install-git-hooks.py" --project <项目根> [--husky <子包>/.husky] [--with-crg] [--force] [--dry-run]
```

- 落 `scripts/`：`commit-gate.sh`、`check-ai-signature.sh`、`provenance.mjs`。
- 接 `pre-commit` / `commit-msg` / `post-commit`。
- 模板在 [githooks/](references/templates/githooks/)。
- Q2 启用：拷 `version-gate.sh` 到 `scripts/`。
  - 源 `project:version-management`，固定 `freeze`。
  - 脚本自动接 pre-commit。
- husky 项目传 `--husky <子包>/.husky`。
- 幂等：已有项目脚本不覆盖（`--force` 覆盖），转发 hook 可重跑。
- 退出码：0 成功 / 1 部分跳过 / 2 用法或前置错误。
- 完成判据：`--dry-run` 无待写项。
- 三转发 hook 在位。
- 未启用版本则 pre-commit 无版本行。

## 10. 观测脚手架清理

采集由插件级 hook 接管，台账落全局 `~/.nexusops/observation/`，不进 git。本 skill 不装任何观测脚手架。

- 全新项目零动作，输出说明采集现状。
- 旧版（≤0.10）清理见 [observation-cleanup.md](references/observation-cleanup.md)。
- 完成判据：无旧条目或已确认清理。

## 11. CRG 接入（Q3）

四件：图谱 + git hook、MCP 配置 + 权限白名单、AGENTS.md 代码探索段、验证。

- 细节见 [crg-integration.md](references/crg-integration.md)。
- 配置不进 git。
- repo_root 真相源在 `.claude/code-review-graph.yaml` 与 `project.local.yaml`。
- 完成判据：四件逐一验证通过，或按装配方案注明跳过依据。

## 12. 验证与输出

1. 跑 `validate.py agents` 与 `validate.py workspace`，退出 0。
2. 读 AGENTS.md 自答三问；答不全补对应段。
3. 输出顺序：结论 → 文件清单 → 装配方案 → 下一步精确命令。
   - 默认 `/ainmm:ainmm-guide`。
   - 物料漂移 `/ainmm:update`。
   - 数据积累 `ainmm:ainmm-observation`。
   - 跑需求流的项目按 AGENTS.md「目录结构」段落点。
4. 用户可见文本不出现 ML 等级、规则 ID、脚本名、环境变量，换成结果语言。

完成判据：
- 三问答全。
- 清单与方案回显完整。
- 下一步命令可直接粘贴。

## 红线

- 搭骨架只给新项目：project 插件不可用就停下，不静默跳过。
  - 骨架只含基础设施、必配组件与健康检查，禁业务代码。
- CRG 接入只补缺不覆盖，register 纯增量，不动其他项目仓库。
- 不臆造、失败不阻塞：扫不到留占位符。
- 不编栈、命令、约定、陷阱、版本。
- 生成物禁机器私有信息：不写本机绝对路径与真实人名，一律引用 KEY。
- 机器私有文件本体不进 git。
- 不碰既有 rules / pitfalls。
- 用户确认覆盖才重生成。
- 不碰业务源码：只建文档骨架、机制 rules、常用操作脚本入口。
- 常用操作先落 `scripts/` 薄入口。
- AGENTS.md 与 rules 只写入口。
- 缺脚本标待确认，不拿裸命令兜底。

## reference 决策表

| 要做什么 | 读哪 |
| --- | --- |
| 陷阱三层结构约定 | `ainmm:ainmm-norms` 的 `references/pitfalls-layout.md` |
| 代码探索方法论 | `ainmm:ainmm-norms` 的 `references/code-exploration.md` |
| 代码探索工具 | `code-review-graph:code-review-graph` |
| 观测台账机制 | `ainmm:ainmm-observation` 与 `nexusops-observability` |
| 知识内容方法论 | `ainmm:ainmm-knowledge` |
| 审计与深度契约 | `ainmm:ainmm-knowledge` 的 `audit.md` |
