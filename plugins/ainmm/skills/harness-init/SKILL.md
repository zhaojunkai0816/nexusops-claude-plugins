---
name: harness-init
description: "用户要「初始化 AI 上下文、已有项目上车、生成 AGENTS.md、建项目上下文、补机制 rules、老项目对表上下文」时加载。已有项目的 harness 初始化方法论。"
user-invocable: false
allowed-tools: Read, Write, Edit, Grep, Glob, Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/*), Bash(python ${CLAUDE_SKILL_DIR}/scripts/*), Bash(py ${CLAUDE_SKILL_DIR}/scripts/*), Bash(nexusops-knowledge *), Bash(nexusops-plugins *), Bash(git branch *), Bash(git rev-parse *), Bash(git status *), Bash(git ls-files *), TodoWrite, AskUserQuestion, Skill
---

# harness-init

前置：
- 新项目先用 `ainmm:project-scaffold` 的「一、新建」搭骨架。已有构建文件或源码目录跳过。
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

## 阶段划分

- 阶段一 扫描与决策（步骤 1-4）。
- 阶段二 上下文骨架（步骤 5-8）。
- 阶段三 门禁与接入（步骤 9-11）。
- 阶段四 验证与输出（步骤 12）。

## 阶段一 · 扫描与决策

### 步骤 1：读模板与脚本

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/templates.py" list
python3 "${CLAUDE_SKILL_DIR}/scripts/templates.py" copy <模板> <目标> [--force]
python3 "${CLAUDE_SKILL_DIR}/scripts/templates.py" check <目标>
python3 "${CLAUDE_SKILL_DIR}/scripts/validate.py" agents AGENTS.md
python3 "${CLAUDE_SKILL_DIR}/scripts/validate.py" workspace .claude/commands/project-workspace.md
python3 "${CLAUDE_SKILL_DIR}/scripts/validate.py" config .
```

- 模板目录：`references/templates/`（`copy` 兼容省略 `.tmpl`）：
  - `AGENTS.md.tmpl`、`project-workspace.md.tmpl`。
  - `project.example.yaml.tmpl`、`known-bad-patterns.md.tmpl`。
- MEMORY.md 空索引用 `nexusops-knowledge memory init`，不读模板。
- 完成判据：`templates.py check` 与 `validate.py` 退出 0。行数超上限退 1，低于目标只提示。

### 步骤 2：扫项目现状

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

### 步骤 3：装配决策

| 决策 | 默认 | 何时读 reference |
| --- | --- | --- |
| Q1 知识库 | 只建根 `docs/` + README | 有既有知识载体、需求流、多模块 |
| Q2 版本模块 | 纯文档 / 无下游不启用 | 有发版产物、多模块 Maven、容器 CI |
| Q3 CRG | 有源码仓推荐接入 | 判布局、已就绪对账 |
| Q4 提交溯源 | 推荐开 | 纯人工 / 不接 AI 的仓可关 |
| Q5 分支保护 | 按当前主干默认受保护 | 无远端或纯本地仓置空 |
| Q6 规则预设 | 有技术栈且启用栈插件时推荐开 | 纯文档仓关 |
| 覆盖策略 | 未确认只补缺失 | 已有产物 |
| 插件子集 | 按栈裁剪，恒选 `ainmm` | 写 settings |

- 按需读 [assembly-decisions.md](references/assembly-decisions.md)（Q1-Q6 信号与推荐）。

- AskUserQuestion 分两批收齐八项（单次 ≤4 题），结果写「装配方案」：装什么、跳过什么、依据。
- Q4-Q6 是配置落盘的必答项，缺失记「待确认」，不按模板默认静默关闭。
- 用户未确认的分支不加载、不引用。
- 完成判据：八项各有确认结果或「待确认」。

### 步骤 4：机器私有与插件启用

| 载体 | 放什么 | 入库 |
| --- | --- | --- |
| `project.local.yaml`（`nexusops.env` 分节） | 机器私有值 | 否（gitignore） |
| `project.yaml`（顶层 `nexusops` 分节） | 团队共享配置 | 是 |
| `project.example.yaml` | 占位符 | 是 |

| 栈 | 启用插件 |
| --- | --- |
| Java | `java`、`jacoco`、`autotest`、`db` |
| Go | `go`、`autotest`、`db` |
| React | `react`、`web`、`ui`、`code-quality` |
| Vue | `vue`、`web`、`ui`、`code-quality` |
| FastAPI | `python`、`autotest`、`code-quality` |
| 交付链 | `code-review`、`agile-dev`、`code-review-graph` |
| 架构与图 | `architecture`、`diagramming` |
| 纯方法论 | `tdd`、`debug`、`performance` |
| 恒选 | `ainmm` |

- 前端部件必选 `ui`（设计系统）。架构篇条件步用 `architecture` / `diagramming`，缺失时交接标注待补，不阻塞初始化。

### 生成 project.yaml（团队共享配置）

钩子只读 `project.yaml`，示例模板不参与运行；只产模板不产配置，抄漏一节 hook 就静默失效。

- 缺则 `templates.py copy project.example.yaml.tmpl project.yaml` 后按装配方案填实；已存在只补缺键，不覆盖已有值。
- 必落键：`project.name`、`rules.provenance.enabled`、`rules.push.protected_branches`、`knowledge.enabled`。
- Q4 开：`rules.provenance.enabled: true`，同配 `tool_signature_map`（宿主未署名时兜底）。
- Q5：`rules.push.protected_branches` 按实况写；无远端写空数组，不省略键。
- Q6 开：先装预设并验证 `nexusops-plugins list -f json` 能加载，再写 `nexusops.preset`：机器级路径写 `project.local.yaml`，vendored 写 `project.yaml` 相对路径。
- 按装配方案补 `rules.lint.scan_paths`、`code_review_graph.enabled`、`autotest_loop`。

- 生成物引用 KEY，禁写实际值。
- 带 hook 的插件一律项目级启用；用户级全局会让 hook 在全项目触发。
- 完成判据：五项落盘或注明跳过（`project.yaml`、`project.example.yaml`、`project.local.yaml`、`.gitignore` 行、`settings.json`），且 `validate.py config <项目根>` 退 0。
- 机制细节见 [plugin-enablement.md](references/plugin-enablement.md)。

## 阶段二 · 上下文骨架

### 步骤 5：生成 project-workspace 命令

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/templates.py" copy project-workspace.md.tmpl .claude/commands/project-workspace.md
```

填实 → `templates.py check` + `validate.py workspace`。

- 目标：`.claude/commands/project-workspace.md`，成员 clone 后跑 `/project-workspace` 初始化本机工作空间。
- 填充来源：步骤 2 栈与版本、步骤 3 方案、步骤 4 KEY。
- 只写实际用到：能力清单只列本项目启用的 CLI / 服务，不套全家桶。
- 未用到的步骤写「无」，不删步骤（保持结构稳定，`/ainmm:harness-update` 好对账）。
- 纯文档仓保留读基线 / 体检 / 收尾，能力清单与依赖写「无」。
- 机器私有值只引用 KEY，不写值。
- 幂等：已存在只补缺。
- 用户确认覆盖才重生成。
- 不复用插件库自身的命令，不写插件库路径。
- 完成判据：两命令退出 0。

### 步骤 6：生成 AGENTS.md（100-200 行，地图）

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
- 完成判据：两校验退出 0；读文件自答三问全答上。

### 步骤 7：生成 docs 骨架

- 建 `docs/README.md`：`nexusops-knowledge docs new readme`。
- README 只保留 CLI 骨架的目录表 / 知识地图 / 跨目录约定：禁手加「现有文档」「索引」等逐文件清单，新文档靠 `rg` 检索。
- 已存在跳过。
- 有真实知识：`nexusops-knowledge docs new <type> --slug <kebab>` 建目录 + 首篇。
- 不建空目录、不建目录 README。
- 建议 `project.yaml` 配 `nexusops.knowledge.enabled: true`。
- 多模块建根 `docs/`。
- 模块不建（用户确认薄建除外）。
- 需求流目录真相源在步骤 6 的 AGENTS.md 补丁。
- 业务规则 / 决策只从人工确认来源沉淀，不反向生成。
- 既有布局偏差列迁移清单交 `/ainmm:harness-update`。
- 不另建 docs-convention.md。
- 完成判据：`docs/README.md` 存在且无逐文件清单，本次要建的目录已建，无目录 README。

### 步骤 8：生成 MEMORY.md 与机制 rules

MEMORY：

- 无 → `nexusops-knowledge memory init`，补 `.gitignore` 两行 `.claude/memory/` / `MEMORY.md`。
- 已有 → 不覆盖。
- 新记忆：`nexusops-knowledge memory new --slug <kebab> --description <摘要> --type <类型>`。
- 校验 `nexusops-knowledge memory check`。

机制 rules（缺才生成；`ainmm-norms` 即 `ainmm:ainmm-norms` 的 `references/`）：

| 文件 | 来源 |
| --- | --- |
| `verification-gates.md` | 本 skill `verification-gates.md` 按栈填 |
| `versioning.md` | 仅 Q2，读 `ainmm:version-management` |
| `known-bad-patterns.md` | 模板 copy 后每栈 3-5 条再 check |
| `.claude/pitfalls/<stack>-pitfalls.md` | cp `pitfalls/` 底稿加 Grep 特化 |
| `collaboration-contract.md` | 整文件 cp `collaboration-contract.md` |

载体分层边界（什么放 AGENTS / rules / pitfalls / docs）只由 AGENTS.md 模板的「上下文分层」段承载，不生成项目侧 `context-layering.md` 副本；完整方法论按需加载 `ainmm:ainmm-norms`。代码探索落 AGENTS.md 段，不落 rules。填实细节见 [rules-generation.md](references/rules-generation.md)。

完成判据：装配方案要求的文件逐一存在，已有机制文件与陷阱清单未被覆盖。

## 阶段三 · 门禁与接入

### 步骤 9：装 Gate0 git hooks

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/install-git-hooks.py" --project <项目根> [--husky <子包>/.husky] [--with-crg] [--force] [--dry-run]
```

- 落 `scripts/`：`commit-gate.sh`、`check-ai-signature.sh`、`provenance.mjs`。
- 接 `pre-commit` / `commit-msg` / `post-commit`。
- 安装器自检溯源开关：`project.yaml` 未开 `rules.provenance.enabled` 时打印提示；脚本装了不配开关等于不生效，把提示如实转述给用户。
- 模板在 [githooks/](references/templates/githooks/)。
- Q2 启用：拷 `version-gate.sh` 到 `scripts/`。
  - 源 `ainmm:version-management`，固定 `freeze`。
  - 脚本自动接 pre-commit。
- husky 项目传 `--husky <子包>/.husky`，相对路径按项目根解析。
- hooks 目录不在项目内（全局或上层 `core.hooksPath`）或项目不是 git 仓时，安装器退出 2：停下如实报告，不绕过，不在项目外写 hook。
- 幂等：已有项目脚本不覆盖（`--force` 覆盖），转发 hook 可重跑。
- 退出码：0 成功 / 1 部分跳过 / 2 用法或前置错误。
- 完成判据：`--dry-run` 无待写项；三转发 hook 在位；未启用版本则 pre-commit 无版本行。

### 步骤 10：观测脚手架清理

采集由插件级 hook 接管，台账落全局 `~/.nexusops/observation/`，不进 git。本 skill 不装任何观测脚手架。

- 全新项目零动作，输出说明采集现状。
- 旧版（≤0.10）清理：读 `.claude/settings.json` 扫 `.claude/observation/scripts/obs-capture.sh` 条目。
  - 若存在扁平旧格式（`"hook"` 单数键），先确认修成嵌套结构再移除，避免解析失败连累 permissions。
  - 确认后用 python3 移除观测条目并做 `json.loads` round-trip 校验，失败还原不落盘。
  - 旧 `.claude/observation/` 目录不自动删，提示用户自行归档或删除。
- 完成判据：无旧条目或已确认清理。

### 步骤 11：CRG 接入（Q3）

四件：图谱 + git hook、MCP 配置 + 权限白名单、AGENTS.md 代码探索段、验证。

- 细节见 [crg-integration.md](references/crg-integration.md)。
- 共享配置进 `project.yaml` 入 git。
- 机器私有路径覆盖放 `project.local.yaml`。
- `repo_root` 真相源在 `project.yaml` 的 `code_review_graph` 节与 `project.local.yaml`。
- 完成判据：四件逐一验证通过，或按装配方案注明跳过依据。

## 阶段四 · 验证与输出

### 步骤 12：验证与输出

1. 跑 `validate.py agents`、`validate.py workspace`、`validate.py config`，均退 0。
2. 读 AGENTS.md 自答三问；答不全补对应段。
3. 输出顺序：结论 → 文件清单 → 装配方案 → 下一步精确命令。
   - 默认 `/ainmm:ainmm-guide`。
   - 物料漂移 `/ainmm:harness-update`。
   - 数据积累 `ainmm:ainmm-observation`。
   - 跑需求流的项目按 AGENTS.md「目录结构」段落点。
   - 用户可见文本不出现 ML 等级、规则 ID、脚本名、环境变量，换成结果语言。

完成判据：
- 三问答全。
- 清单与方案回显完整。
- 下一步命令可直接粘贴。

## 红线

- 搭骨架只给新项目：project 插件不可用就停下，不静默跳过。
  - 骨架边界按 `ainmm:project-scaffold` 的初始化约束执行（只落骨架，禁业务代码）。
- CRG 接入只补缺不覆盖，register 纯增量，不动其他项目仓库。
- 不臆造：不编栈、命令、约定、陷阱、版本。
- 失败不阻塞：扫不到留占位符。
- 生成物禁机器私有信息：不写本机绝对路径与真实人名，一律引用 KEY。
- 机器私有文件本体不进 git。
- 不碰既有 rules / pitfalls。
- 用户确认覆盖才重生成。
- 不碰业务源码：只建文档骨架、机制 rules、常用操作脚本入口。
- 常用操作先落 `scripts/` 薄入口，AGENTS.md 与 rules 只写入口。
- 缺脚本标待确认，不拿裸命令兜底。

## reference 决策表

| 要做什么 | 读哪 |
| --- | --- |
| 陷阱三层结构约定 | `ainmm:ainmm-norms` `pitfalls-layout` |
| 代码探索方法论 | `ainmm:ainmm-norms` `code-exploration` |
| 代码探索工具 | `code-review-graph:code-review-graph` |
| 观测台账机制 | `ainmm:ainmm-observation` 与观测 CLI |
| 知识内容方法论 | `ainmm:ainmm-knowledge` |
| 审计与深度契约 | `ainmm:ainmm-knowledge` 的 `audit.md` |
