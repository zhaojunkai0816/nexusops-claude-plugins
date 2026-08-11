# nexusops-plugins

NexusOps 团队的 Claude Code 插件 marketplace。参考阿里端到端交付 2.0 体系，落地为 Claude Code 插件：基础设施 + 原子能力插件（独立可调）+ feature-e2e-dev 端到端引擎（workflow 编排聚合 agent + loop 飞轮反哺物料）。

## 插件列表

### 基础设施

| 插件 | 说明 |
| --- | --- |
| [bark-notify](plugins/bark-notify/) | Claude Code 权限确认/AskUserQuestion 时推 Bark 到 iPhone（Notification permission_prompt + PreToolUse hook → Bark API） |
| [code-review-graph](plugins/code-review-graph/) | code-review-graph 图谱自动更新（git post-commit hook 提交即更新本仓库图谱 + /code-review-graph:setup :update :doctor 命令） |

### 原子能力插件（规范 + 技能 + agent，独立可调）

每个原子插件聚焦一种能力，含 agent（执行者，独立可调）+ 方法论 skill + 通用规范 skill/reference（去耦后跨项目适用）。agent 只引用项目本地 rules、不自带规则内容、不硬编码项目专属引用；通用规范进 skill/reference，项目专属规则留项目本地 .claude/rules/。各 agent 亦聚合在 feature-e2e-dev 引擎内供编排（命名空间区分不冲突）。

| 插件 | agent | skills / references |
| --- | --- | --- |
| [java](plugins/java/) | （纯规范，无 agent） | ddd-code-style（+ mybatis-plus ref）+ java-coding-style（+ java-code-style/enum-convention/util-selection/java-pitfalls ref）+ java-validation + java-logging + mapstruct + lombok |
| [react](plugins/react/) | （纯方法论，无 agent） | react-coding-method（框架级通用方法论；项目特化技术选型靠 agent Grep 现状，不绑 UI 库/样式/构建框架） |
| [ainmm](plugins/ainmm/) | （纯规范+skill，无 agent） | AI Native 成熟度评估 + 上下文脚手架：init 产 AGENTS.md/docs/MEMORY + 机制 rules + **文档库结构索引 docs/ainmm-docs-contents.md**（供 feature-e2e-dev 引擎落盘需规/详设，插件协作交接点）+ update 增量同步漂移；ainmm-guide skill 三合一（assess 五维度 0-100 + ML1-ML5 / evolve 提升路径 / project-rules 协作契约+验证门禁+known-bad-patterns+memory 约定）。借鉴 AINMM 框架 |
| [pytest](plugins/pytest/) | （纯规范+skill，无 agent） | api-test-method（+ pytest-ao-layer/assertion/db-assertion/model/allure/test-structure 6 个 ref）+ 6 个实操 skill（allure-report/ao-scaffold/ao-architecture-reviewer/api-test-case-design/bdd-flow-test/onboard-new-api） |
| [playwright](plugins/playwright/) | （纯方法论，无 agent） | ui-test-method（通用 Playwright 方法论；项目特化 UI 约定靠 agent Grep 现状） |
| [code-review](plugins/code-review/) | （纯方法论，无 agent） | code-review-method（审查者+被审者双视角，借鉴官方 superpowers） |
| [tdd](plugins/tdd/) | （纯方法论，无 agent） | tdd-method（红-绿-重构循环 + 铁律 + 反合理化清单；+ writing-good-tests ref 写好测试两原则/变异检查，借鉴官方 superpowers）。纯方法论、与语言无关，具体写法查 junit/pytest 等 |
| [product-design](plugins/product-design/) | （纯方法论，无 agent） | product-design-method（+ requirements-lifecycle/cases-e2e 2 个 ref，串联 pm- 系列产出工作流）+ pm-prd（写 epic `_index.md`）/ pm-story-split（拆 `story-*.md`，对齐三层体系）/ pm-brainstorm / pm-prioritize |
| [devops](plugins/devops/) | devops-engineer | devops-method |
| [junit](plugins/junit/) | （纯 skill，无 agent） | junit（JUnit5 写法） |
| [jacoco](plugins/jacoco/) | （纯 skill，无 agent） | jacoco（JaCoCo 覆盖率：maven 接入/报告/门禁）+ jacoco-cli（nexusops-jacoco CLI：解析 .exec 存库/分析/对比/趋势/补测建议/SQL 查库/AI 反哺测试工作流） |

### 端到端引擎（workflow 编排聚合 agent + loop 飞轮）

| 插件 | 说明 |
| --- | --- |
| [feature-e2e-dev](plugins/feature-e2e-dev/) | `/feature-e2e-dev:start <需求> [--to design\|code\|test] [--tier standard\|simple\|trivial]` workflow 编排聚合在引擎内的 5 个 agent（product-owner→architect→code-developer→code-reviewer→tester，敏捷构成）跑需求对齐→方案+质检→编码→自检→测试全链路，对应端到端交付 2.0。**需规（story）与呈现详设落项目文档库**（读 ainmm init 产的 docs/ainmm-docs-contents.md 决定落点，进 docs/requirements/、docs/spec/），工程产物落 .claude/specs/。architect 兼 spec 质检（原 business-analyst 并入）+技术方案+按需产呈现详设；code-developer 前后端全栈。仿官方 code-modernization 形态（workflow 驱动 + agent 聚合自包含）。内置 e2e-loop 飞轮：hook 自动扫工程产物完整性 + skill 分析 session log 反哺物料优化 |

### 敏捷团队角色 agent 集（独立可调，脱离流水线）

| 插件 | 说明 |
| --- | --- |
| [agile-dev](plugins/agile-dev/) | 8 个敏捷角色 agent：`product-owner` / `uiux-designer` / `architect` / `java-developer` / `react-developer` / `code-reviewer` / `tester` / `devops-engineer`，每个 `@agile-dev:<role>` 独立可调。只调单个角色做事（临时让 PO 评需求、让 uiux-designer 出线框、让 code-reviewer 看 diff）而不必拉起整条流水线时用。开发角色按语言/栈命名（java-developer / react-developer），以后加别的栈（python/vue 等）就是新 agent。与 feature-e2e-dev 引擎各自独立、互不依赖 |

## 架构理念

三层设计（对应端到端交付 2.0）：
- **基础设施**：通知、图谱自动化等事件驱动 hook，无需语义理解。
- **原子能力插件**：每种能力聚焦一个插件（agent + 方法论 skill + 规范 reference），独立可调（`/<plugin>:<agent>` 或 `/skill`）。agent 亦聚合在引擎内，靠命名空间区分不冲突（仿官方 feature-dev 与 code-review 同名 agent 共存）。
- **端到端引擎**`feature-e2e-dev` 仿官方 code-modernization：workflow 脚本编排聚合在引擎内的 6 个 agent，自包含无跨插件依赖；subagent 不碰文件、内容经 schema 返回、阶段门控、主会话落盘。内置 loop 飞轮反哺物料，让流水线越跑越好。

Harness 约束（agent 读项目本地 `.claude/rules/`，不凭记忆）+ Spec 流水线（需求对齐→质检→方案→编码→自检→测试）+ 独立会话质检（对抗确认偏差）+ 统计&Loop 飞轮（反哺优化）——对应 2.0 的"可追溯/可验证/可优化"。

## 安装

本 marketplace 托管在阿里云 codeup 私库，默认引用 `dev` 分支。在任意项目里跑：

```
/plugin marketplace add git@codeup.aliyun.com:nexusops/ai/nexusops-plugins.git#dev
/plugin install <plugin-name>@nexusops-plugins
```

- URL 末尾 `#dev` 指定 `dev` 分支；不带 `#` 会拉仓库默认分支（master）。
- `<plugin-name>` 见上方插件列表，例如 `java@nexusops-plugins`、`feature-e2e-dev@nexusops-plugins`，可多次 `/plugin install`。
- 私库走 SSH，需本机已配 codeup 的 SSH key（能 `git pull` 该仓库即可）。

## 更新

发布方 push 新版本后，消费方刷新本地副本：

```
/plugin marketplace update
```

然后**重启 Claude Code**（marketplace 缓存不自动刷新）。

> **版本触发条件**：`marketplace.json` 每个插件带 `version` 字段，只有 `version` 变了才当作新版本下发。所以每次发版要 bump 对应插件的 `version`（`marketplace.json` 与该插件 `plugin.json` 两处同步），否则 push 了 `/plugin marketplace update` 也收不到更新。

### 启用全部插件（项目级样板）

逐条 `/plugin install` 太累，可在**项目根** `.claude/settings.json` 写一份，把 marketplace 和全部插件一次配齐。这份配置随项目走，团队协作者 clone 后信任该目录即被提示安装：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "git",
        "url": "git@codeup.aliyun.com:nexusops/ai/nexusops-plugins.git",
        "ref": "dev"
      }
    }
  },
  "enabledPlugins": {
    "bark-notify@nexusops-plugins": true,
    "code-review-graph@nexusops-plugins": true,
    "java@nexusops-plugins": true,
    "react@nexusops-plugins": true,
    "ainmm@nexusops-plugins": true,
    "pytest@nexusops-plugins": true,
    "playwright@nexusops-plugins": true,
    "code-review@nexusops-plugins": true,
    "tdd@nexusops-plugins": true,
    "product-design@nexusops-plugins": true,
    "devops@nexusops-plugins": true,
    "feature-e2e-dev@nexusops-plugins": true,
    "agile-dev@nexusops-plugins": true,
    "junit@nexusops-plugins": true,
    "jacoco@nexusops-plugins": true
  }
}
```

> 写到**项目根 `.claude/settings.json`**（不是全局 `~/.claude/settings.json`），配置进 git 跟项目走，团队成员 clone 后即生效。
> `ref: "dev"` 跟 dev 分支；要跟稳定版改 `"master"`。改完重启 Claude Code 生效。
> 私库走 SSH，需本机已配 codeup 的 SSH key。
> 不想要的插件把对应行删掉或改 `false` 即可。

## 本机开发调试（可选）

在本仓库 clone 上开发时，可改用 `file` 源，改完即时生效、不用 push：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "file",
        "path": "/Users/zhaojunkai/Code/nexusops-plugins/.claude-plugin/marketplace.json"
      }
    }
  }
}
```

> `path` 改成本机 clone 仓库的实际路径。改完重启 Claude Code 生效。
> 同一台机器全局 `extraKnownMarketplaces` 同名只认一个源：开发机用 `file` 源即时调试，别的项目/别的机器用 git 源跟随更新。

## 仓库布局

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单
└── plugins/<plugin-name>/             # 每个插件一个子目录
    ├── .claude-plugin/plugin.json
    └── hooks/ 或 skills/...
```

新增插件：在 `plugins/` 下建子目录 + 在 `marketplace.json` 的 `plugins[]` 加一项。
