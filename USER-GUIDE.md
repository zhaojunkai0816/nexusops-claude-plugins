# nexusops-plugins 使用手册

> 写给第一次用、或者装了但没摸清的同事。
> 只想马上跑起来 → [第 1 章](#1-第一次安装约-10-分钟)；不知道装哪个 → [第 2 章](#2-我该装哪些)；出问题 → [第 7 章](#7-排错-faq)。

## 0. 先用 30 秒理解它

`nexusops-plugins` 是团队的 Claude Code 插件市场：把后端 / 前端规范、代码审查、测试、设计、安全检查和交付流程，打包成 Claude Code 能直接用的能力。

- **装之前**：你给 Claude 派活，它按通用习惯干。
- **装之后**：你给 Claude 派活，它按团队套路干——写 Java 自动守分层，提交前自动查凭据，做需求自动走「需规 → 方案 → 编码 → 评审 → 测试」。

四样东西，记住这四句就够：

| 名字 | 是什么 | 怎么用 |
| --- | --- | --- |
| 插件 plugin | 一个能力包 | 装一次，按项目启用 |
| 命令 command | 手动入口，如 `/superteam:director` | 必须你亲手敲 `/` |
| skill | 方法论 / 知识 | 描述任务时 Claude 自动加载，也可 `/` 手动调 |
| hook | 自动触发的小检查 | 不用管，装了就生效 |

最省事的起步路径：

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins#dev
/plugin install superteam@nexusops-plugins --scope project
```

重启 Claude Code，在项目根目录敲：

```text
/superteam:project-new
```

`/superteam:project-new` 会扫描项目、生成 `AGENTS.md` / `.claude/rules/` / `.claude/commands/project-workspace.md`，并把项目声明的其余插件补齐。第一次接触这套东西，走这一条就够。

## 1. 第一次安装（约 10 分钟）

### 1.1 检查前置

先跑一遍，缺什么补什么（完整版本与安装命令以团队 CLI 分发说明为准；项目初始化后由 `/project-workspace` 统一体检）：

| 项 | 检查命令 | 不满足怎么办 |
| --- | --- | --- |
| Claude Code ≥ 2.1.287 | `claude --version` | 升级 Claude Code（mod 类功能需要新版本） |
| 能访问 GitHub 仓库 | `git ls-remote https://github.com/zhaojunkai0816/nexusops-claude-plugins.git` | 配好 GitHub 访问权限 |
| Node ≥ 24 | `node -v` | `nvm install 24`（`nexusops-plugins` / `nexusops-host` / `nexusops-insight` / `nexusops-autotest` 要求 Node 24） |
| nexusops-plugins CLI | `command -v nexusops-plugins` | 取团队制品库的 tarball：`npm install -g ./nexusops-plugins-cli-<版本>.tgz` |
| nexusops-host（宿主适配） | `command -v nexusops-host` | 取团队制品库的 tarball：`npm install -g ./nexusops-plugins-host-<版本>.tgz` |
| nexusops-insight（质量度量 / 日志 / 体检） | `command -v nexusops-insight` | 取团队制品库的 tarball：`npm install -g ./nexusops-plugins-insight-<版本>.tgz` |
| nexusops-autotest（测试追溯 / 变异门） | `command -v nexusops-autotest` | 取团队制品库的 tarball：`npm install -g ./nexusops-plugins-autotest-<版本>.tgz` |
| 规则预设（技术栈规则） | `nexusops-plugins list -f json` | 解包预设 tarball 到 `~/.nexusops/preset`（步骤见 `/project-workspace` 的规则预设节） |
| uv | `uv --version` | 按 uv 官方文档安装；CRG 与 Python 工具链要用 |
| python3 + pyyaml | `python3 -c "import yaml"` | `pip install pyyaml`（图谱配置解析要用） |

`nexusops-plugins` 是团队的规则引擎，负责 lint、提交门禁、版本门禁；`nexusops-insight` 负责质量度量、日志清理与环境体检；`nexusops-host` 是宿主适配层，插件 hook 经它调用引擎；`nexusops-autotest` 负责 AC 覆盖追溯与样例变异门。**缺了不会报错，但相关检查会静默跳过**——会话启动时你会看到「React 代码检查未启用 / 安全检查未启用」这类提示，指的就是 `nexusops-host`。装上后重开会话自动恢复。

### 1.2 注册市场

在 Claude Code 里敲：

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins#dev
```

- `#dev` 表示跟着 `dev` 分支走；想要稳定版把后缀换成 `#main`。
- GitHub 仓库走 SSH，本机能 `git pull` 这个仓库就行。
- 一台机器上同名市场只认一个源：本机调试用 `file` 源后，别的项目不会再拉 git 源。

想把它写进配置随项目共享，见 [1.4](#14-让项目记住推荐) 的完整 `settings.json`。

### 1.3 装第一批

先装三个，覆盖 80% 日常：

```text
/plugin install superteam@nexusops-plugins --scope project
/plugin install better-project@nexusops-plugins --scope project
/plugin install code-review@nexusops-plugins --scope project
```

再按项目栈加一个：

```text
/plugin install java@nexusops-plugins --scope project     # Java 后端
/plugin install react@nexusops-plugins --scope project    # React 前端
/plugin install vue@nexusops-plugins --scope project      # Vue 前端
/plugin install python@nexusops-plugins --scope project   # Python / FastAPI
/plugin install go@nexusops-plugins --scope project       # Go
```

**为什么要 `--scope project`**：带 hook 的插件（java / react / vue / autotest / superteam / security / guardian）如果全局启用，会在**所有项目**的每次编辑、Bash、Stop 上触发。静默退出不等于零成本。适合用户级常开的是无 hook 的 `better-harness` 与纯 skill 收录插件（如 `code-review-graph`，无 hook）。

### 1.4 让项目记住（推荐）

把要用的插件写进项目根 `.claude/settings.json`，跟仓库走，队友拉代码后声明就在：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "git",
        "url": "https://github.com/zhaojunkai0816/nexusops-claude-plugins.git",
        "ref": "dev"
      }
    }
  },
  "enabledPlugins": {
    "better-project@nexusops-plugins": true,
    "better-harness@nexusops-plugins": true,
    "superteam@nexusops-plugins": true,
    "code-review@nexusops-plugins": true,
    "code-review-graph@nexusops-plugins": true,
    "java@nexusops-plugins": true
  }
}
```

两点必须知道：

- `true` 只代表**启用**，不会自动下载。新机器上每个插件仍需 `/plugin install` 一次。
- 第一次装 `superteam` 后跑 `/superteam:project-new`，它会按声明自动补装缺的插件（已装的跳过）。

### 1.5 验证装好了

命令行看台账：

```bash
claude plugin list
claude plugin details superteam@nexusops-plugins   # 组件清单 + 预估上下文成本
```

会话里验证：

- 敲 `/` 看菜单里有没有 `superteam:director`。
- 敲 `/context` 看 skill 有没有进上下文。
- 直接问 Claude：「列出你当前可用的 skill」。

`claude plugin details` 很好用：装之前想知道某个插件占多少常驻上下文，先看它。

### 1.6 更新与版本

发布方 push 新版本后：

```text
/plugin marketplace update
```

然后**重启 Claude Code**（marketplace 缓存不会自动刷新）。

命令行等价操作（在项目目录下执行，project scope 才生效）：

```bash
claude plugin marketplace update nexusops-plugins
claude plugin update superteam@nexusops-plugins -s project
```

三个高频坑，先记住：

- `install` 不升级：已装过的插件会报 `already installed`，版本记录不动。升级用 `update`。
- `marketplace update` 只刷新市场克隆，不迁移已装插件记录；只跑它会启动报 `Plugin not cached at ...`。
- 只有 `marketplace.json` 里的 `version` 变了才算新版本。内容改了没 bump，你 update 也收不到。

## 2. 我该装哪些

### 2.1 按项目类型抄作业

| 项目类型 | 建议插件 |
| --- | --- |
| Java 后端 | java、jacoco、autotest、db、code-review、superteam、better-project、better-harness、code-review-graph |
| Python / FastAPI | python、autotest、db、code-review、superteam、better-project、better-harness、code-review-graph |
| Go 后端 | go、autotest、db、devops、code-review、superteam、better-project、better-harness、code-review-graph |
| React 前端 | react、web、ui、antd、shadcn、vercel-composition-patterns、vercel-react-best-practices、autotest、code-review、superteam、better-project、better-harness |
| Vue 前端 | vue、web、ui、autotest、code-review、superteam、better-project、better-harness |
| 偏设计的前端 | 上面再加 ui-ux-pro-max、frontend-design、ui-style-presets、lucide-icons |
| 纯文档 / 知识库 | superteam（知识库）+ better-project（含成熟度评估）+ better-harness；按需加 tdd、debug、architecture、diagramming |
| 要查库 / 要部署 | 加 mysql、db、devops |
| 安全敏感 | 加 security |

> 知识库建设与整理的能力在 superteam 插件内（project-knowledge 等 skill）；可访问性清单在 ui 插件的 `ui` skill 里。两者都不是独立插件，抄作业时别找错安装名。

### 2.2 按角色装

| 角色 | 主要用 |
| --- | --- |
| 后端开发 | 栈插件 + autotest + db + code-review + superteam + better-project |
| 前端开发 | react/vue + web + a11y + antd + shadcn + autotest + code-review + superteam |
| 测试 | autotest + jacoco + performance + webapp-testing + playwright-cli |
| 设计 | ui-ux-pro-max + frontend-design + ui-style-presets + ui |
| 架构 / TL | architecture + diagramming + db + code-review + code-review-graph + better-project |
| 产品 | product-design + superteam（design 入口）+ better-project |
| 全员底座 | better-project + better-harness + code-review + guardian |

### 2.3 为什么不建议全装

每个启用插件的 skill 名称和描述都会常驻上下文（每轮对话都在）。本市场 40+ 个插件、几十个 skill，全开不是零成本。

- 先按项目栈启用，无关的栈不装。
- 想量化：`claude plugin details <plugin>` 看 always-on token 估算。
- 偶尔用又不想常驻的，直接在 `/plugin` 里关掉整块（见 [第 6 章](#6-上下文成本怎么控制)）。

### 2.4 常用全家桶（复制即用）

全栈交付平台类项目、不想逐个挑：把这段整份抄进项目根 `.claude/settings.json`，再走一遍装机。

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "git",
        "url": "https://github.com/zhaojunkai0816/nexusops-claude-plugins.git",
        "ref": "dev"
      }
    }
  },
  "enabledPlugins": {
    "better-project@nexusops-plugins": true,
    "better-harness@nexusops-plugins": true,
    "java@nexusops-plugins": true,
    "python@nexusops-plugins": true,
    "go@nexusops-plugins": true,
    "react@nexusops-plugins": true,
    "vue@nexusops-plugins": true,
    "web@nexusops-plugins": true,
    "jacoco@nexusops-plugins": true,
    "autotest@nexusops-plugins": true,
    "db@nexusops-plugins": true,
    "mysql@nexusops-plugins": true,
    "ui@nexusops-plugins": true,
    "code-quality@nexusops-plugins": true,
    "code-review@nexusops-plugins": true,
    "performance@nexusops-plugins": true,
    "superteam@nexusops-plugins": true,
    "architecture@nexusops-plugins": true,
    "diagramming@nexusops-plugins": true,
    "code-review-graph@nexusops-plugins": true,
    "devops@nexusops-plugins": true,
    "security@nexusops-plugins": true,
    "tdd@nexusops-plugins": true,
    "product-design@nexusops-plugins": true,
    "project@nexusops-plugins": true,
    "guardian@nexusops-plugins": true,
    "webapp-testing@nexusops-plugins": true,
    "ui-ux-pro-max@nexusops-plugins": true,
    "frontend-design@nexusops-plugins": true,
    "ui-style-presets@nexusops-plugins": true,
    "antd@nexusops-plugins": true,
    "shadcn@nexusops-plugins": true,
    "vercel-composition-patterns@nexusops-plugins": true,
    "vercel-react-best-practices@nexusops-plugins": true,
    "playwright-cli@nexusops-plugins": true,
    "lucide-icons@nexusops-plugins": true
  }
}
```

装机三步（settings.json 已含市场注册，放在项目里随仓库共享）：

```text
/plugin marketplace add zhaojunkai0816/nexusops-claude-plugins#dev
/plugin install better-project@nexusops-plugins --scope project
/superteam:project-new     # 或已有项目跑 /project-workspace：按 enabledPlugins 声明补装其余插件
```

- 这是「交付项目常用集」；chrome-devtools-mcp 默认不在内（默认不启用，要浏览器深度取证再单独装）。
- 按栈裁剪：不做前端删 react / vue / web / ui 系；不用 MySQL 删 mysql。better-harness 管组件设计与评审规范，没有 hook，可以用户级常开，方便在任何项目里审项目自建的 skill、command、agent。
- `true` 只是启用声明，新机器仍要 install 一次（见 [1.4](#14-让项目记住推荐)）；装完重启 Claude Code。

## 3. 日常怎么用（场景配方）

### 3.1 第一次接入一个项目

```text
/superteam:project-new
```

会扫项目现状，生成上下文骨架（AGENTS.md、rules、知识库索引、`/project-workspace` 命令），并按配置补齐插件。老项目结构太乱时，后续可用 `/superteam:project-sync` 按类别增量对账收敛。

### 3.2 从需求做到交付

```text
/superteam:design 做一套设备台账管理，支持导入导出和权限分级
/superteam:director 按 features/ 里的定稿需求实现
```

- `design` 产出需规（epic / feature / story 三层）并过独立产品评审。
- `director` 是唯一技术链入口：技术方案 → 测试设计 → 分批编码 → spec 合规 + 代码质量两段评审 → 部署 → 验收。
- 大批量任务会拆成细粒度单元，逐单元过门、过门即最小提交。

### 3.3 小改动直接做

```text
/superteam:quick 修一下列表页筛选重置后不分页的问题
```

不派角色 agent，主会话自己按「架构 → 实现 → 测试 → 审查 → 提交」直线执行。适合约 ≤10 文件、单栈、无新接口契约的改动；超界它会建议转 `director`。

### 3.4 设计页面 / 重设计

```text
/superteam:ui 把设备详情页重做一版，信息密度高一点
```

先对齐项目设计资产（`PRODUCT.md` / `DESIGN.md` / `design-tokens.json`），再出可落地设计规格（线框、令牌、状态、文案、a11y），不写代码；视觉评审与实测走 `/ui:critique` 与 `/ui:audit`。

### 3.5 纯写代码

不用敲命令，直接描述任务即可，对应 skill 会自动加载：

```text
帮我给订单模块加一个批量取消接口，按我们的 Java 规范写
```

需要指定角色时用 agent：

```text
@superteam:react-developer 实现这个表格的列配置弹窗
@superteam:architect 给这个需求出技术方案
```

### 3.6 代码审查

```text
/code-review:review
```

按改动规模分诊审查角度，多角度并行审查，出分级报告（严重 / 一般 / 建议），落到项目 `.claude/reports/` 下。

只想快速看 diff 也可以直接说「review 一下当前改动」。

### 3.7 补测试

```text
/autotest:gaps
```

采集覆盖率 → 找缺口 → 按测试分层设计场景 → 落测试代码 → 跑门禁。适合「覆盖率不够 / 关键路径没测 / 接口边界没覆盖」。

`autotest` 插件本身还带 pytest、Playwright、测试设计的方法论 skill；代码质量度量（CRAP/变异/重复）归 `code-quality` 插件。写具体测试时直接描述即可。

### 3.8 修 bug

直接描述现象即可，`debug` skill 会按系统化排查六步走。要留档时：

```text
用 debug 方法论排查这个 500，产出根因和回归测试
```

修复小改动配合 `/superteam:quick`，修完让 `/code-review:review` 过一遍。

### 3.9 安全

```text
/security:audit
```

项目安全审查：攻击面盘点、密钥/依赖/配置检查，出分级报告。

```text
/security:pentest
```

授权范围内的全链路渗透演练。**仅限有书面授权的目标**，核心工具缺失会直接停工。

### 3.10 存量重构

```text
/refactor:init
/refactor:start 把支付模块从 Java 8 迁到 Java 25
/refactor:verify
/refactor:status
```

重构走独立交付链：老代码零改动、新树交付、脚本证明行为保真。新需求开发不要用它，走 `superteam`。

### 3.11 架构与图

直接说「用 C4 画一下现在的服务架构」「给这个改造出演进路线」即可，`architecture` 与 `diagramming` 会按证据建模并出 Mermaid / DOT 图源文件。

### 3.12 查数据库 / 写 SQL

配置好 `project.local.yaml` 里的 `MYSQL_*` 后，直接说「查一下订单表结构和最近一周的失败记录」。`mysql` 插件通过 CLI 只读查询，不注册常驻进程。

库表设计与零停机迁移的方法论在 `db` 插件，问「这个索引设计合理吗」「怎么做不停机加字段」即可。

### 3.13 代码图谱

本插件收录官方 `code-review-graph` 的 7 个场景 skill；图谱接入与维护走官方 CLI：

```text
code-review-graph install     # 首次接入（MCP 配置 / hooks / 指令注入）
code-review-graph build       # 首次全量建图
code-review-graph status      # 查看图谱状态
```

接入后直接问「谁调用了这个方法」「改这个接口影响哪些页面」，Claude 会按场景自动触发图谱 skill（探索 / 变更审查 / PR 审查 / 调试 / 重构 / 建图）。多仓工作区调 MCP 工具须显式传 `repo_root=<仓库绝对路径>`，注意事项见项目 `AGENTS.md`。

### 3.14 会话太长 / 要换人接手

```text
/guardian:handoff
```

生成交接笔记和一段可直接粘贴到新会话的续做提示词。看守卫状态用 `/guardian:status`。

### 3.15 维护项目知识库

```text
/superteam:project-sync       # 代码演进后，把文档 / rules / memory 对齐
/better-harness:harness-audit       # 插件级或混合 Harness 完整只读审计
/better-harness:harness-optimize    # 基于审计设计并实施分批优化
/superteam:knowledge audit      # 知识库只诊断
/superteam:knowledge organize   # 知识库整理到规范态
/superteam:knowledge curate     # 文档生命周期清理（默认只出方案）
/superteam:self-improve         # 观测 + 交付过程 → 沉淀与 skill 优化
```

### 3.16 新项目初始化

`/superteam:project-new` 是 `superteam` 插件的项目初始化入口：新项目一步搭工程骨架（`superteam:project-scaffold`）+ 建 AI 上下文与协作规范（设计判定归 `better-project:project-harness`）；已有代码项目只建上下文。可直接 `/` 调用，直接说「按团队基线搭一个新项目骨架」也会触发。

```text
/superteam:project-new       # 新项目：一步搭骨架 + 建 AI 上下文；已有项目只建上下文
/superteam:project-sync      # 存量项目骨架漂移 / 上下文漂移对账
```

按团队基线搭骨架（技术栈、依赖、分层、镜像、设计令牌）+ 建 AGENTS.md / rules / 知识库索引 / `project-workspace` 命令；存量项目的骨架漂移与上下文漂移统一走 `/superteam:project-sync`。它只定标准，具体编码规范由各栈插件负责。

## 4. 命令速查

手动命令按插件分组；数量随版本增长，以 `/` 菜单为准。没列出的能力都是 skill——直接描述任务就会触发。

| 命令 | 一句话 | 典型场景 |
| --- | --- | --- |
| `/superteam:director` | 全链交付编排 | 需求定稿后从方案做到验收 |
| `/superteam:design` | 产出定稿需规 | 有想法，先把它变成需求文档 |
| `/superteam:ui` | 产出设计规格 | 设计 / 重设计页面与交互 |
| `/superteam:quick` | 小改动直做 | ≤10 文件、单栈、无新契约 |
| `/superteam:project-new` | 项目初始化（骨架 + 上下文） | 新项目 / 已有项目第一次接入 |
| `/superteam:project-sync` | 团队标准增量同步 | 代码/文档漂移；老项目结构散乱 |
| `/better-harness:harness-audit` | 插件级 / 混合 Harness 只读审计 | 插件架构与组件体检 |
| `/better-harness:harness-optimize` | 插件级 / 混合 Harness 优化落地 | 基于审计改插件结构 / 上下文 / 组件 |
| `/superteam:knowledge` | 知识库治理 | audit / organize / curate 三种模式 |
| `/superteam:self-improve` | 经验沉淀与 skill 优化 | 观测台账 + 交付过程找可沉淀项 |
| `/autotest:gaps` | 覆盖率驱动补测 | 覆盖率不足、关键路径没测 |
| `/code-review:review` | 多角度并行审查 | 合并前 / 交付前把关 |
| `/guardian:handoff` | 生成交接 | 会话中断、换人、续做 |
| `/guardian:status` | 守卫看板 | 看失败循环 / 预算 / 日志 |
| `/refactor:init` | 重构规范初始化 | 第一次在项目里做重构 |
| `/refactor:start` | 重构主入口 | 存量重构专项 |
| `/refactor:verify` | 独立验证 | 重构结果复核（建议新会话） |
| `/refactor:status` | 重构进度 | 看阶段与单元台账 |
| `/refactor:specs` | 存量逆向需规 | 从代码整理出需求文档 |
| `/superteam:project-migrate` | 存量项目对表迁移 | 老项目补规范、升版本基线 |
| `/performance:analyze` | 分层性能诊断 | 慢接口、页面卡顿、找瓶颈 |
| `/performance:test` | 压测与负载 | 容量评估、性能基线 |
| `/security:audit` | 项目安全审查 | 上线前 / 例行安全体检 |
| `/security:pentest` | 授权渗透演练 | 仅限书面授权目标 |

> 命令只能手动敲，Claude 不会自己调用；skill 反过来——描述清楚任务它就会自动加载，也能 `/插件:skill` 手动调用（`/superteam:project-new` 是 command，方法论在 `superteam:project-scaffold` / `better-project:project-harness` skill）。插件级 / 混合 Harness 与组件设计、审计、评分归 `better-harness`（入口 `/better-harness:harness-audit`、`/better-harness:harness-optimize`）；项目级 Harness 的设计、审计与治理按 `better-project:project-harness` skill 执行。

## 5. 配置放在哪

### 5.1 插件启用配置

- 项目级：项目根 `.claude/settings.json` 的 `enabledPlugins`，入库、跟项目走。
- 用户级：`~/.claude/settings.json`，只建议放 `better-harness` 和纯方法论插件。
- 项目级 `true` 覆盖用户级 `false`；删条目会回到默认启用，想彻底关必须显式写 `false`。

### 5.2 项目配置三件套

| 文件 | 放什么 | 是否入库 |
| --- | --- | --- |
| `project.yaml` | 团队共享配置：lint 范围、规则豁免、知识库索引、受保护分支 | 入库 |
| `project.local.yaml` | 机器私有：数据库连接、工具绝对路径、个人开关 | 不入库（gitignore） |
| `project.example.yaml` | 模板，只放占位符 / 空值 | 入库 |

统一由 `nexusops-plugins` 解析，读取时 `project.local.yaml` 深合并覆盖 `project.yaml`。机器私有值写在 `nexusops.env` 分节，shell 用 `nexusops-plugins env` 展平后读取：

```yaml
nexusops:
  env:
    MYSQL_HOST: db.internal
    MYSQL_USER: readonly
    MYSQL_PASSWORD: "***"
    GUARDIAN_CONTEXT_MODE: warn
```

完整字段与语义见 [project.example.yaml](project.example.yaml) 与[配置规范](.claude/rules/plugin-development.md)，不要在各插件文档里找第二份字段表。

### 5.3 凭据铁律

- 只放 `project.local.yaml`（gitignore）或插件自带的用户级安全存储。
- 不进 git、不进 tracked 文件、不贴群聊和对话。
- 文档里只写占位符。

### 5.4 临时关掉某个插件

```bash
claude plugin disable <plugin>@nexusops-plugins -s project
claude plugin uninstall <plugin>@nexusops-plugins -s project
```

项目 `.claude/settings.json` 里把它改成 `false` 也可以。带 hook 的插件影响其他项目时，先确认它是不是被全局启用了。

## 6. 上下文成本怎么控制

四档手段，从粗到细：

1. **按需启用**（最有效）：`enabledPlugins` 只开项目真用的栈。纯前端项目不必开 java / jacoco / mysql。
2. **按插件关**：在 `/plugin` 管理器里关，或 `claude plugin disable <p>@nexusops-plugins -s project`。插件 skill 只能这样管——`skillOverrides` 对插件技能不生效。
3. **调预算**：`skillListingBudgetFraction`（skill 列表占上下文比例）与 `skillListingMaxDescChars`（单条描述上限），作为兜底。
4. **给非插件 skill 降描述**：`skillOverrides` 设成 `name-only`，列表只留名字、描述不再常驻，`/` 菜单仍可见：

   ```json
   {
     "skillOverrides": {
       "some-skill": "name-only"
     }
   }
   ```

测量先行：`/skill-doctor` 看每个 skill 的实际成本与使用频率（需 v2.1.252+），`/context` 看当前会话构成，`claude plugin details <plugin>` 看单插件成本，再决定裁谁。

## 7. 排错 FAQ

| 现象 | 原因 | 怎么办 |
| --- | --- | --- |
| 装了 / 改了插件没反应 | marketplace 缓存不自动刷新 | 重启 Claude Code |
| 启动报 `Plugin not cached at ...` | 只刷了市场克隆，没更新插件记录 | 在项目目录跑 `claude plugin update <p>@nexusops-plugins -s project`，再重启 |
| `install` 报 already installed，版本没变 | install 幂等，不升级 | 用 `claude plugin update` |
| 有新版本但 update 不到 | `marketplace.json` 的 `version` 没 bump | 找维护方发版（bump 版本 + push） |
| 子目录开会话插件不生效 | project scope 按启动目录解析，不继承父目录 | 在项目根启动，或在子目录 `-s local` 单独装 |
| 会话启动提示「XX 检查未启用」 | `nexusops-plugins` CLI 缺失 | `npm install -g @nexusops/plugins-cli`（Node 24），重开会话 |
| 命令菜单里找不到 | 没装 / 装到了别的 scope / 没重启 | `claude plugin list` 核对，重启 |
| 仓库拉不下来 | 访问权限没配好 | 能 `git ls-remote` 该仓库即可 |
| hook 太吵或影响别的项目 | 插件被用户级全局启用 | 改项目级启用，或 `enabledPlugins` 置 `false` |
| 插件删了但启动报错 | 项目里还有僵尸 `enabledPlugins` 条目 | 同步删除项目配置里的对应行 |
| `skillOverrides` 设了没效果 | 插件 skill 不归它管 | 用 `/plugin` 关插件，或改 `enabledPlugins` |
| 想彻底卸载 | — | `claude plugin uninstall <p>@nexusops-plugins -s project` |

更细的安装 / 升级坑见 [插件安装与升级排错](docs/troubleshooting/plugin-install-update.md)。

建议的排查顺序：

1. `claude plugin list` 看装没装、什么 scope、什么版本。
2. 确认会话启动目录就是项目根。
3. 重启会话。
4. 还不行再查上面的专项排错。

## 8. 插件产物去哪了

| 产物 | 位置 |
| --- | --- |
| 审查 / 安全 / 评估报告 | `.claude/reports/<插件名>/` |
| hook 与运行日志 | `.claude/logs/` |
| 交接笔记 | `.claude/handoff/` |
| 需求文档 | `features/<epic>/<feature>/story-*.md` |
| 技术方案 | `features/<epic>/<feature>/spec.md` |
| 需求契约状态 | `features/<epic>/<feature>/contract.json` |
| 交付过程状态 | `.claude/specs/`、`.claude/delivery/` |
| 代码图谱 | `.code-review-graph/` |
| 项目观测台账与报告 | `.claude/logs/observation/`、`.claude/reports/superteam/` |

报告和日志默认 gitignore，是过程产物；要团队共享时手动拷进 `docs/`。

## 9. 维护者备忘

- 默认分支 `main`，日常开发在 `dev`；开发完合 `main`，**两个分支都要 push**。
- 发版即一次提交：`git add` 内容后跑 `bash scripts/release-plugins.sh --patch|--minor|--major <插件...> --message "<信息>"`，自动 bump、同步 marketplace、提交。
- 只有 `version` 变化消费方才能收到更新；改内容不 bump = 白推。
- 收录的第三方插件不手工改内容，用 `python3 scripts/sync-external-plugins.py update <插件名>` 同步。
- 本机即时调试：把 `extraKnownMarketplaces` 临时改成 `file` 源指向本仓 `marketplace.json`，不用 push。
- 提交前总检：`bash scripts/check-repo.sh`；单插件校验：`claude plugin validate plugins/<name>`。

## 附录：插件全表

> 与 [marketplace.json](.claude-plugin/marketplace.json) 对账收录；数量与一句话说明以它为准，本表做分类速览。

### 基础设施与平台

| 插件 | 管什么 |
| --- | --- |
| code-review-graph | 官方代码图谱 skill 集（7 个场景）：探索、变更 / PR 审查、调试、重构、建图；接入走 CLI |
| guardian | 过程守卫：失败循环、并发写冲突、上下文水位、交接、hook 观测 |
| dashboard | 项目驾驶舱：`/dashboard` 启动本地网页（总览、覆盖率、门禁流水、观测） |

### 交付编排与通用方法论

| 插件 | 管什么 |
| --- | --- |
| superteam | 团队实践体系：敏捷交付（17 角色 agent + director / design / ui / quick / status）、项目初始化与团队标准、知识库、版本与 worktree、自改进 |
| better-project | 项目级 AI 工程体系（Harness）建设、治理与审计 + AINMM 成熟度评估（project-harness、ainmm-guide） |
| better-plugin | Claude Code 插件架构：定位与边界、Manifest 与组件组织、依赖与 Bundle、Marketplace 与发布 |
| better-harness | 插件级与混合 Harness 规范 Owner：组件设计、评审、写作与架构编排 |
| code-review | 审查方法论 + `/review` 多角度并行 + pr-reviewer |
| product-design | PM 方法论：脑暴、PRD、story 拆分、优先级 |
| tdd | 红-绿-重构循环与遗留代码补测 |
| debug | 错误分类、系统化排查六步、分布式调试 |
| incident | 事故分级、止血、runbook、复盘模板 |
| refactor | 存量重构三轨交付：升版 / 保真重构 / 新架构重建 |
| architecture | 架构建模：C4、依赖影响、演进规划、风险评审 |
| diagramming | 图格式选型与交付：Mermaid / DOT / PlantUML / Structurizr |
| project | 团队项目初始化标准与模板渲染 |
| component-cli | 把自研组件库封装成 agent 可查询的离线 CLI |

### 技术栈

| 插件 | 管什么 |
| --- | --- |
| java | Java 后端规范：DDD、校验、日志、缓存、并发、单测、迁移、Maven 配置与依赖治理 |
| python | FastAPI 栈规范：质量门禁、分层、契约、异步、可观测 |
| go | Go 服务 / gRPC / CLI / worker 规范与质量门禁 |
| react | React 方法论：目录、组件库选型、状态管理、陷阱 |
| vue | Vue 3 方法论 + 规范 / Pinia / 性能 / 测试专项 |
| web | 跨框架前端公共层：组件测试、前端性能量化 |
| antd | antd 组件知识 CLI：API / 示例 / 迁移 / 诊断 |
| shadcn | shadcn/ui 官方 skill：读项目配置查装组迁组件、主题预设、注册表 |
| migrate-radix-to-base | radix 底座迁 Base UI 迁移执行 skill（存量 radix 项目迁移期启用，迁完可关） |
| vercel-composition-patterns | React 组件组合模式与 API 设计 |
| vercel-react-best-practices | React / Next.js 性能优化 70 条 |

### 数据与部署

| 插件 | 管什么 |
| --- | --- |
| db | 数据库方法论：schema 设计、索引、零停机迁移、SQL 性能取证 |
| mysql | MySQL 只读查询通道（CLI，零常驻进程） |
| devops | 本地 Docker 部署：镜像构建、compose 编排、健康门控与回滚 |

### 测试与质量

| 插件 | 管什么 |
| --- | --- |
| autotest | pytest 接口测试 + Playwright UI 测试 + 补测闭环 + 质量硬门 |
| jacoco | JaCoCo 四档覆盖率采集与 ratchet 门禁 |
| code-quality | 代码质量度量硬门：CRAP 风险分、变异幸存者、结构重复（crapper / mutator / dryer） |
| webapp-testing | 「帮我测一下这个网页」六步交互实测引导 |
| playwright-cli | 用命令直接驱动浏览器干活，快照落文件 |
| performance | 性能验证通用层 + k6 场景与阈值 |
| chrome-devtools-mcp | Chrome DevTools 深度取证（默认不启用） |

### 设计

| 插件 | 管什么 |
| --- | --- |
| ui | UI 专业能力：一个自包含 `ui` skill（设计规格、体验架构、视觉与交互、专项界面、设计系统、评审与 a11y）+ 13 个日常命令（init/tokens/document/extract/design/shape/polish/distill/harden/critique/audit/verify/adapt） |
| ui-ux-pro-max | 可搜索的设计知识库：风格、配色、字体、UX 准则 |
| frontend-design | 大胆美学方向：字体、主色、动效、破格构图 |
| ui-style-presets | 84 个品牌官网风格卡，按气质选卡并灌注视觉值（产品版式走 ui-ux-pro-max） |
| lucide-icons | Lucide 图标搜索 / 下载 / 定制 |

### 安全

| 插件 | 管什么 |
| --- | --- |
| security | 安全编码清单、前端反调试、`/audit`、`/pentest` |

### 开发插件

| 插件 | 管什么 |
| --- | --- |
| better-plugin | Claude Code 插件架构设计与治理：插件边界、Manifest、组件组织、依赖与 Bundle、Marketplace 与版本发布 |
| better-harness | 组件（skill/command/agent/hook/rules）设计规范、评审评分、写作规范与 Harness 架构 |

> 完整一句话说明与分工边界见 [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json)；每个插件的组件清单、配置与规则明细在其目录下的 `README.md`。

## 相关文档

- [README.md](README.md) —— 插件总表与架构理念
- [project-workspace](.claude/commands/project-workspace.md) —— 本仓开发环境体检与初始化
- [插件安装与升级排错](docs/troubleshooting/plugin-install-update.md) —— CLI 坑与症状速查
- [.claude/rules/plugin-development.md](.claude/rules/plugin-development.md) —— 清单同步、启用与发版纪律
