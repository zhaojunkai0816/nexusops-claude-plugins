# nexusops-plugins

NexusOps 团队的 Claude Code 插件 marketplace（插件清单以 [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) 为准）。参考阿里端到端交付 2.0 体系：基础设施 + 原子能力插件（独立可调）+ 第三方 skill 收录（vendor 单一维护源）+ agile-dev 交付编排（director/design/ui/quick 编排交付）。

**怎么读这份文档**：

- 第一次用 / 新人上手 → [使用手册](USER-GUIDE.md)：安装、选装、场景配方、排错
- 找插件 → 在 Claude Code 里用 `/plugin` 浏览，或直接看 [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json)；组件、配置与规则明细在插件 README（自研 `plugins/<name>/README.md`，收录 `external_plugins/<name>/README.md`）
- 装与更新 → [安装](#安装) / [更新](#更新)；项目级一次配齐见 [启用全部插件](#启用全部插件项目级样板)
- 本仓开发环境 → 运行 `/project-workspace`（或 `bash scripts/setup.sh`）：体检 / 依赖 / git hooks / 团队 CLI
- 理解设计 → [架构理念](#架构理念)

## 插件清单

插件清单以 [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) 为唯一真相源；在 Claude Code 里用 `/plugin` 浏览、安装，或直接读插件 README（自研 `plugins/<name>/README.md`，收录 `external_plugins/<name>/README.md`）看组件、配置与规则明细。外置质量工具（crapper / mutator / dryer）的安装与接线见 `code-quality` 插件。

## 架构理念

三层设计（对应端到端交付 2.0）：

- **基础设施**：通知、图谱自动化等事件驱动 hook，无需语义理解。
- **原子能力插件**：每种能力聚焦一个插件（agent + 方法论 skill + 规范 reference），独立可调（`/<plugin>:<agent>` 或 `/skill`）。agent 亦被 agile-dev 编排入口调度，靠命名空间区分不冲突（仿官方 feature-dev 与 code-review 同名 agent 共存）。
- **敏捷交付入口** `agile-dev`：入口 command 编排（主会话调 Agent 工具，不用 workflow 脚本）——director（智能调度总入口，含技术链）/ design（主会话当 PO 调度 PM + product-reviewer 评审门产需规）/ quick（小改动主会话直做），主会话调度角色 agent、阶段门控、产物落盘。线性链路用入口编排比确定性 workflow 灵活：按复杂度动态调度、门控失败当场返工/问用户。观测反哺交 harness（harness:observation 自进化观测报告），不重复造 loop 飞轮。

Harness 约束（agent 读项目本地 `.claude/rules/`，不凭记忆）+ Spec 流水线（需求对齐→质检→方案→编码→自检→测试）+ 独立会话质检（对抗确认偏差）+ 观测反哺（harness 自进化观测）——对应 2.0 的"可追溯/可验证/可优化"。

## 安装

本 marketplace 托管在阿里云 codeup 私库，默认引用 `dev` 分支。在任意项目里跑：

```
/plugin marketplace add git@codeup.aliyun.com:nexusops/ai/nexusops-claude-plugins.git#dev
/plugin install <plugin-name>@nexusops-plugins --scope project
```

- **默认项目级启用（`--scope project`）**：带 hook 的插件（java / react / vue / autotest / agile-dev / security / impeccable / guardian）一旦用户级全局启用，hook 会在**所有项目**的每次编辑 / Bash / Stop 触发——静默 exit 0 不等于零成本。可用户级常开的是 `harness`（跨项目观测采集设计如此）与纯 skill 收录插件（如 `code-review-graph`：无 hook、无常驻进程）。
- URL 末尾 `#dev` 指定 `dev` 分支；不带 `#` 会拉仓库默认分支（master）。
- `<plugin-name>` 以 `.claude-plugin/marketplace.json` 的 `name` 为准，例如 `java@nexusops-plugins`、`agile-dev@nexusops-plugins`，可多次 `/plugin install`。
- 私库走 SSH，需本机已配 codeup 的 SSH key（能 `git pull` 该仓库即可）。

## 更新

发布方 push 新版本后，消费方刷新本地副本：

```
/plugin marketplace update
```

然后**重启 Claude Code**（marketplace 缓存不自动刷新）。

> 安装/升级的常见坑与症状速查见 [docs/troubleshooting/plugin-install-update.md](docs/troubleshooting/plugin-install-update.md)。

> **版本触发条件**：`marketplace.json` 每个插件带 `version` 字段，只有 `version` 变了才当作新版本下发。所以每次发版要 bump 对应插件的 `version`（`marketplace.json` 与该插件 `plugin.json` 两处同步），否则 push 了 `/plugin marketplace update` 也收不到更新。

### 按项目栈启用（项目级样板，推荐）

所有插件都可直接在项目级安装；插件全表用 `/plugin` 浏览，或看 [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json)。按项目实际栈只开真用的——带 hook 的插件在无关项目里也会触发 lint / 提交门禁 / 观测采集。常用组合：

- Java 后端：`java` `jacoco` `autotest` `db` `code-review` `agile-dev` `harness` `code-review-graph`
- React / Vue 前端：`react` 或 `vue` `web` `autotest` `code-review` `agile-dev` `harness` `code-review-graph`
- Python / FastAPI：`python` `autotest` `code-review` `agile-dev` `harness` `code-review-graph`
- Go 后端：`go` `autotest` `db` `devops` `code-review` `agile-dev` `harness` `code-review-graph`
- 纯方法论 / 文档仓：`ainmm`（成熟度模型）+ `harness`（按需加 `tdd` `debug` `performance`）

项目级样板（只列三项示意，其余按上面组合追加）：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "git",
        "url": "git@codeup.aliyun.com:nexusops/ai/nexusops-claude-plugins.git",
        "ref": "dev"
      }
    }
  },
  "enabledPlugins": {
    "harness@nexusops-plugins": true,
    "agile-dev@nexusops-plugins": true,
    "code-review-graph@nexusops-plugins": true
  }
}
```

> 写到**项目根 `.claude/settings.json`**（不是全局 `~/.claude/settings.json`），配置进 git 跟项目走。
> 未列出的插件用 `/plugin` 安装后加一行；带 hook 的插件默认项目级启用，不在用户级全局开；`chrome-devtools-mcp` 需要时再开。

> **committed 声明 ≠ 机器已安装**：git 源插件在每台机器上仍需有安装记录——项目设置里的 `true` 只声明启用、不触发拉取（Claude Code 安全设计）。`/harness:project-new` 会自动核对并补装（已安装跳过，无需手动 `claude plugin install`）；队友全新机器先手动装一次 `harness` 才能跑初始化。
> `ref: "dev"` 跟 dev 分支；要跟稳定版改 `"master"`。改完重启 Claude Code 生效。

> 私库走 SSH，需本机已配 codeup 的 SSH key。
> 用户级 `~/.claude/settings.json` 不声明即不启用（启用只认 `enabledPlugins` 显式 `true`，缺省回落随 CLI 版本浮动，不赌缺省）；项目级 `true` 覆盖用户级 `false`。

### 上下文成本控制（消费侧瘦身）

每个启用插件的 skill，其 name + description（+ `when_to_use`，合计截断 1536 字符）**每轮常驻上下文**——本 marketplace 40+ 插件、70+ skill，全启用不是零成本。按项目实际控制：

- **按需启用**（最直接）：`enabledPlugins` 只开项目真用的栈；纯前端项目不必开 java/autotest/db/mysql。
- **`skillOverrides` 降为 `"name-only"`**：偶尔用、不想占描述预算的 skill，在 `.claude/settings.json` 里置 name-only（列表只留名字、不带 description；显式 `/调` 与 agent 语义加载不受影响）：

```json
{
  "skillOverrides": {
    "skill-name@plugin-name": "name-only"
  }
}
```

- **预算调节**（兜底手段）：`skillListingBudgetFraction`（skill 列表占上下文比例，默认偏小）/ `skillListingMaxDescChars`（单条描述上限）。
- **测量先行**：`/context` 看当前会话上下文构成，再决定裁谁（官方机制详见 `docs/references/claude/skills.md` skillOverrides 节）。

## 本机开发调试（可选）

在本仓库 clone 上开发时，可改用 `file` 源，改完即时生效、不用 push：

```json
{
  "extraKnownMarketplaces": {
    "nexusops-plugins": {
      "source": {
        "source": "file",
        "path": "<本机 clone 路径>/.claude-plugin/marketplace.json"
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
├── docs/                              # 项目知识库（docs/README.md 知识地图）：domain 概念 / decisions 设计裁定 ADR / references 参考资料 / topics 主题 / troubleshooting 排错
├── plugins/<plugin-name>/             # 自研插件，每个插件一个子目录
│   ├── .claude-plugin/plugin.json
│   └── hooks/ 或 skills/...
└── external_plugins/<plugin-name>/    # 第三方收录插件（有 upstream.json，整目录原样同步）
```

新增插件：自研在 `plugins/`、第三方收录在 `external_plugins/` 下建子目录 + 在 `marketplace.json` 的 `plugins[]` 加一项；插件清单不在根 README 重复维护。
