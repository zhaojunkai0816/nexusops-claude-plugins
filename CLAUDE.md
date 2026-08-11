# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 这是什么仓库

NexusOps 团队的 **Claude Code 插件 marketplace**（参考阿里端到端交付 2.0 体系）。**不是应用代码库**——没有 build/lint/test 工具链，产物是 Claude Code 插件（hook / skill / command / agent / workflow）。

- **改插件 → push → 重启 Claude Code 才生效**（marketplace 缓存不自动刷新）。
- 默认分支 `master`；开发在 `dev` 分支，开发完合 `master`，**两个分支都要 push**（消费方默认跟 `dev`，`master` 是稳定版）。
- 仓库托管在阿里云 codeup 私库（`git@codeup.aliyun.com:nexusops/ai/nexusops-plugins.git`）。

## 仓库布局

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单：所有插件注册在这
├── .claude/rules/*.md                 # 本仓库硬约束（会话自动加载，见下）
├── plugins/<plugin-name>/             # 每插件一个子目录
│   ├── .claude-plugin/plugin.json     # 插件清单
│   └── hooks/ 或 skills/ 或 commands/ # 插件组件
├── docs/claude/                       # vendor 官方 Claude Code 文档（本地参考，git 跟踪）
└── .claude/plans|todo|skills/         # 本地工作产物（不参与运行）
```

- `docs/` 其余子目录（superpowers / ui-ux-pro-max / vercel-* / claude-plugins-official）是**第三方参考源码，gitignore 排除**，本地查阅、不进 git。
- `.claude/plans/`、`.claude/todo/` 记录插件开发计划/待办；`.claude/skills/skill-judge/` 是本地 skill（评估 skill 质量）。

## 架构：三层设计（对应端到端交付 2.0）

- **基础设施（hook 型）**：事件驱动、无需语义理解。`bark-notify`（权限确认/AskUserQuestion 时推 Bark 到 iPhone）、`code-review-graph`（git post-commit hook 提交即增量更新图谱 + `:setup`/`:update`/`:doctor` 命令）。
- **原子能力插件（skill 型）**：每种能力一个插件（agent + 方法论 skill + reference），独立可调。java / react / pytest / playwright / code-review / tdd / product-design / devops / junit / jacoco / ainmm。agent 只引用项目本地 rules、不自带规则内容；通用方法论进 skill 的 references/。
- **端到端引擎（`feature-e2e-dev`）**：workflow 编排聚合在引擎内的 5 个 agent，自包含、无跨插件依赖；内置 loop 飞轮反哺物料。

## 插件形态与选型

| 形态 | 用途 | 结构 |
| --- | --- | --- |
| hook 型 | 事件驱动自动跑（发通知、跑 CRG 更新、lint 级模式匹配） | `hooks/hooks.json` + `hooks/scripts/*.sh` |
| skill 型 | 主动调用、LLM 语义任务 | `skills/<name>/SKILL.md` + `references/` |
| command | 用户 `/插件:command` 触发（如 `feature-e2e-dev:start`、`ainmm:init`） | `commands/*.md` |
| agent | 引擎内聚合执行者 | `agents/*.md` |
| workflow | 多 agent 确定性编排 | `workflows/*.mjs` |

- **SKILL.md frontmatter**：`name` / `description`（三人称 + 强触发短语「当用户要…/或提到…」）/ `argument-hint` / `allowed-tools`。
- 方法论/规范类 skill 设 `user-invocable: false`（藏 `/` 菜单、Claude 相关时自动加载）；实操动作类留默认可 `/` 调。

## feature-e2e-dev 引擎（最复杂的一块，读多文件才懂）

- `/feature-e2e-dev:start <需求> [--to design|code|test] [--tier standard|simple|trivial]` 入口在 `commands/start.md`；`--tier trivial` 跳质检/自检/测试，`--to` 控终点。
- **编排模型**：命令是「包工头」——workflow（`workflows/feature-e2e-dev.mjs`）调度 5 个 agent（product-owner→architect→code-developer→code-reviewer→tester），阶段门控、产物落盘。
- **关键设计（防权限坑）**：subagent **不调 Write**——后台 agent 的 Write 权限提示无法交互确认会被拒；改为 agent 经 **schema 返回内容**，workflow 把内容 return 给主会话，**主会话统一落盘**。
- **architect / code-reviewer 是独立会话**——不共享上游上下文，只读传入内容 + skill 规则，做「局外人」判定（对抗确认偏差）。
- **落盘分两路**：
  - 需规（story）+ 呈现详设（spec design）→ **项目文档库** `docs/requirements/...`、`docs/spec/...`（需求资产，跟 repo 走）
  - 工程产物（plan/tasks/review/test）→ **工作空间** `.claude/specs/<specId>/`（过程产物）
  - 文档库落点由 agent 读 **`docs/ainmm-docs-contents.md`**（`ainmm:init` 产的文档库结构索引）推断——这是 ainmm 插件与引擎的协作交接点。

## 本仓库开发任务（无 build/test）

- **校验清单 JSON**：`python3 -m json.tool plugins/<name>/.claude-plugin/plugin.json`（同 `marketplace.json`、`hooks/hooks.json`）。
- **发版**：改插件 `plugin.json` 的 `version` **必须同步** `marketplace.json` 对应项（name/version/description 逐字一致，防漂移）；`marketplace.json` 每个插件带 `version`，**只有 version 变了**消费方 `/plugin marketplace update` 才收得到更新。
- **提交前扫凭据残留**：`grep -rn "<真实凭据>" . --exclude-dir=.git`。
- **commit message**：中文 + conventional-commits（`feat`/`fix`/`docs`/`chore`），**禁 AI 署名 trailer**。
- **改动 push 后**：提醒用户重启 Claude Code 才生效。
- **本地即时调试**：`~/.claude/settings.json` 的 `extraKnownMarketplaces` 临时改 `file` 源（`path` 指向本仓库 `marketplace.json`），不用 push 即生效；生产用 git 源跟随 dev。

## 必须遵守的规则（详细版在 `.claude/rules/`，会话自动加载）

- `.claude/rules/plugin-development.md`：仓库布局、插件形态、配置与凭据分离、hook 失败静默 exit 0、提交规范、红线。
- `.claude/rules/plugin-config.md`：配置两种载体——简单标量凭据用 `~/.claude/.env`（bash source）；复杂结构用项目根 `.claude/<plugin>.yaml`（Python pyyaml）。都禁 frontmatter、禁进 git。
- `.claude/rules/known-bad-patterns.md`：写 skill/agent 的反模式——通用方法论 skill 自包含不读项目本地 rules、不硬编码具体项目业务名、description 带触发词、SKILL.md <500 行、hook 静默、同名 agent 靠命名空间区分不删、workflow 嵌套 ≤1 层。

## 代码访问

理解/查找本仓库或其他已注册仓库的代码，优先用 CRG MCP 工具（`mcp__code-review-graph__*`），显式传 `repo_root`。详见全局 `~/.claude/CLAUDE.md`。
