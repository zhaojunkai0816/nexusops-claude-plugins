# nexusops-plugins

NexusOps 团队的 Claude Code 插件 marketplace。

## 插件列表

### 基础设施

| 插件 | 说明 |
| --- | --- |
| [wechat-notify](plugins/wechat-notify/) | Claude Code 权限确认/问问题/Bash 执行前发企业微信群通知（PreToolUse + Notification hook → 企微 webhook） |
| [crg-auto-update](plugins/crg-auto-update/) | code-review-graph 图谱自动更新（PostToolUse 路由子仓库增量更新 + SessionStart 自启 daemon + /crg-setup /crg-update /crg-doctor 命令） |

### 原子能力插件（规范 + 技能 + agent，可独立用、可被编排）

每个原子插件聚焦一种能力，含 agent（执行者）+ 方法论 skill + 通用规范 skill/reference（去耦后跨项目适用）。agent 只引用项目本地 rules、不自带规则内容、不硬编码项目专属引用；通用规范进 skill/reference，项目专属规则留项目本地 .claude/rules/。

| 插件 | agent | skills / references |
| --- | --- | --- |
| [java-coding](plugins/java-coding/) | backend-developer, tech-lead | java-coding-method（+ java-code-style ref）+ java-validation + java-logging |
| [react-coding](plugins/react-coding/) | frontend-developer, ux-designer, ux-reviewer | react-coding-method（+ react-api-placement/react-design-values ref） |
| [project-rules](plugins/project-rules/) | （纯规范，无 agent） | project-rules（+ collaboration-contract/memory-convention/versioning/verification-gates/known-bad-patterns 5 个 ref） |
| [pytest](plugins/pytest/) | qa-engineer | api-test-method（+ pytest-ao-layer/assertion/db-assertion/model 4 个 ref）+ 6 个实操 skill |
| [playwright](plugins/playwright/) | ui-tester | ui-test-method |
| [code-review](plugins/code-review/) | code-reviewer | code-review-method |
| [product-design](plugins/product-design/) | product-owner, business-analyst | product-design-method（+ requirements-lifecycle/cases-e2e 2 个 ref）+ pm-brainstorm/prd/prioritize/story-split |
| [devops](plugins/devops/) | devops-engineer | devops-method |
| [junit](plugins/junit/) | （纯 skill，无 agent） | junit（JUnit5 写法） |
| [jacoco](plugins/jacoco/) | （纯 skill，无 agent） | jacoco（JaCoCo 覆盖率） |

### 业务引擎（编排原子插件）

| 插件 | 说明 |
| --- | --- |
| [feature-e2e-dev](plugins/feature-e2e-dev/) | `/feature-e2e-dev <需求>` 命令编排需求→设计→编码→测试→审查全链路，调度上述原子插件的 agents（类似官方 feature-dev）。自身不做具体活，只做"包工头" |

## 架构理念

两层设计：
- **原子插件**像工具箱里的螺丝刀/扳手——极致聚焦，只含一种能力的规范+技能+agent，无业务逻辑污染，可独立用。
- **业务引擎**`feature-e2e-dev` 是"包工头"——接收需求，调度原子插件的 agent 干活，自身不需要懂具体怎么写 Java/React，上下文极干净。

无限组合：开发纯前端项目只需编排 react-coding + playwright + code-review，底层原子插件不动。

## 安装

在 `~/.claude/settings.json` 注册本 marketplace + 启用插件：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "file",
        "path": "/Users/zhaojunkai/Code/nexusops-plugins/.claude-plugin/marketplace.json"
      }
    }
  },
  "enabledPlugins": {
    "wechat-notify@nexusops-plugins": true
  }
}
```

> `path` 改成本机 clone 仓库的实际路径。改完重启 Claude Code 生效。

## 仓库布局

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单
└── plugins/<plugin-name>/             # 每个插件一个子目录
    ├── .claude-plugin/plugin.json
    └── hooks/ 或 skills/...
```

新增插件：在 `plugins/` 下建子目录 + 在 `marketplace.json` 的 `plugins[]` 加一项。
