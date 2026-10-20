# 插件开发规范

> 本仓库（nexusops-plugins）新增/改动插件时遵守。结构标准见 `plugin-dev` skill 的 `plugin-structure`，本规则只记本仓库约定的硬约束。

## 一、仓库布局：marketplace + 多插件

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单（所有插件注册在这）
├── plugins/<plugin-name>/             # 每个插件一个子目录
│   ├── .claude-plugin/plugin.json
│   ├── upstream.json                  # 仅第三方收录插件有（见第三节）
│   └── hooks/ 或 skills/...
├── scripts/upstream.py                # 第三方收录插件的上游同步工具（见第三节）
└── README.md                           # 插件列表 + 安装说明
```

- **新增插件**：`plugins/` 下建子目录 + 在 `marketplace.json` 的 `plugins[]` 加一项（`name`/`source`/`description`/`version`）+ 更新根 README 插件列表。
- **删插件**：删 `plugins/<name>/` 目录时**必须同步删 `marketplace.json` 对应注册项**（+ 根 README 插件列表）。只删目录不清 marketplace → 注册项变僵尸条目，指向不存在的 `source`，marketplace 加载报错。改 `plugin.json` 的 `name`/`version`/`description` 时同理必须同步 `marketplace.json`，两处逐字一致。
- **插件名 kebab-case**：`wechat-notify`、`code-review-graph`、`java`，唯一、小写连字符。

## 二、插件形态：hook 型 + skill 型

本仓库插件两种形态，按任务性质选：

### hook 型（事件驱动自动跑）

bash 脚本响应 Claude 事件（PostToolUse/SessionStart/Notification 等），适合**无需语义理解**的自动化（发通知、跑 CRG 增量更新、lint 级模式匹配）。最简结构：

```
plugins/<name>/
├── .claude-plugin/plugin.json     # name + version + description + author
├── hooks/
│   ├── hooks.json                  # 事件 → 脚本配置
│   └── scripts/<name>.sh           # hook 脚本
└── README.md
```

- **hooks.json 用 `${CLAUDE_PLUGIN_ROOT}`** 可移植路径，**禁**写死绝对路径：
  ```json
  "command": "bash ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/xxx.sh"
  ```

### skill 型（主动调用，LLM 语义任务）

用户 `/插件名:skill名` 主动触发，Claude 加载 SKILL.md 按指令执行，适合**需要语义理解**的任务（规则审查、代码生成、流程编排）。最简结构：

```
plugins/<name>/
├── .claude-plugin/plugin.json          # name + version + description + author
├── skills/
│   └── <skill-name>/SKILL.md           # frontmatter + 指令正文
└── README.md
```

- **SKILL.md frontmatter**：`name`/`description`（三人称 + 强触发短语）/`argument-hint`/`allowed-tools`。
- **skill 可见性 `user-invocable`**（默认 `true`，所有 skill 默认堆 `/` 菜单）：方法论/规范/背景知识类 skill（如编码规范、审查方法论、日志规范）设 `user-invocable: false`，从 `/` 菜单隐藏、Claude 相关时自动加载；实操动作/工作流类 skill（如脚手架、报告生成、初始化）保持默认可 `/` 调。判据——用户会主动敲 `/skill名` 发起的留可调，Claude 写代码时自动该引用的藏。详见官方文档 `docs/references/claude/skills/skills.md`（`user-invocable: false` 隐藏菜单 / `disable-model-invocation: true` 反向禁自动加载）。
- **skill 不自带知识副本**：涉及项目规则的任务（如审查），skill 只写流程指令，规则真相源在项目 `.claude/rules/`，一套 skill 装多项目各自读各自规则，不漂移。
- **正文对 Claude 写指令**（祈使句），不是写给用户看。

### 选型判据

- 任务靠**模式匹配 / bash** 能做 → hook 型
- 任务需要 **LLM 理解规则 / 语义** → skill 型
- 两者都需要（如改 .tsx 后自动扫红线 + 主动深审）→ 混合（skill 为主 + hook 兜底）

### 共同约束

- **不造 npm 包式结构**（package.json/rollup/tsconfig 那是 MCP server 型，hook 型 / skill 型都不需要）。

## 三、第三方开源 skill 收录：单独插件 + upstream.json

收录第三方/社区开源 skill 时的硬约定（2026-10 起）：

- **一个第三方 skill = 一个独立插件**（`plugins/<上游skill名>/`，kebab-case），**禁**塞进既有自研插件（新增一律单独；历史存量 code-review 里的 code-review-skill 已于 2026-10-20 并入同插件 code-review-method 单 skill——其无 upstream.json、瘦身后已与上游断链，本就非同步收录，耦合顾虑不适用）。原因：上游同步是**整目录替换**，混装会把上游内容和自研内容耦死，单独插件才能一键无损更新、版本独立演进。
- **例外：skill 家族仓库全家收录用 `skills_root`**。上游是同一仓库的 skill 家族（如 ui-ux-pro-max-skill 的 `.claude/skills/` 下 7 个 skill）且**全家都要**时，一个插件 + upstream.json 声明 `"skills_root": true`、`upstream_path` 指向含全部 skill 的目录（`.claude/skills`），`update` 整目录替换本插件 `skills/`——上游新增 skill 自动带上。只要个别 skill 时仍一插件一 skill（未收的姊妹不要混进来）；插件 `skills/` 内仍**禁混装自研内容**（整目录替换会冲掉）。
- **收录 = 整目录原样拷贝，内容禁改**。上游真相源 = SKILL.md 正文指令、references、data、脚本逻辑——**禁**改写、删减、翻译、"顺手优化"。
- **配置允许改，用于适配插件仓库形态**（如装载路径指向、frontmatter 的 `user-invocable`/`allowed-tools` 按本仓库 skill 可见性规范调整、平台差异字段）。两条纪律：①能表达成机械替换的（路径改写如 `${CLAUDE_PLUGIN_ROOT}/.claude/skills/x` → `${CLAUDE_PLUGIN_ROOT}/skills/x`、frontmatter 加一行）必须声明在 `upstream.json` 的 `replacements`（glob + find + replace）——`update` 时自动重放，永不被上游覆盖；②`replacements` 表达不了的适配放**插件层**承载（`plugin.json`、插件级 hooks、插件 README），不进 `skills/<上游skill>/` 目录——整目录替换只动 skill 目录。**禁**手改 skill 目录内文件又不登记：下次 `upstream.py update` 直接冲掉。
- **可见性配置由用户指定，不自动套用**：收录第三方 skill 时**禁**自作主张给 frontmatter 加 `user-invocable` 等本仓库约定字段——默认保持上游原样（`replacements` 为空），用户明确要求后才加（2026-10-14）。
- **目录必备 `upstream.json`**（本仓库自定义登记文件，Claude Code 不解析）：上游 `upstream_repo`/`upstream_ref`/`upstream_path`、`vendored_sha`（**path 级最新 commit，不是仓库 HEAD**——上游别的文件变动不算"有更新"）、`vendored_date`、`mirror`、`copy_extra`（如 LICENSE，保留上游署名/许可证合规）、`replacements`。
- **上游同步只用 `scripts/upstream.py`**：`check`（联网对比，有更新 exit 1，可接 cron/CI）/ `update <name>|--all`（镜像克隆 → GitHub API 权威 HEAD 校验 → 整目录替换 → 重放 replacements → 刷新 upstream.json → 清单防漂移自检）/ `diff`（核对内容 ?= 上游 + 已声明改写，抓未登记手改）。**禁**手工下载/复制覆盖——绕过 SHA 记录和路径改写，与下次 update 冲突。
- **更新后同步发版**：bump `plugin.json` 的 `version` + `marketplace.json` 对应项（逐字一致），README 分工说明如有变化一并改。
- **署名尊重上游**：收录插件 `plugin.json` 的 `author` 必须署**上游作者**（公司名或 GitHub 用户名，附上游 URL），**禁**署自己/团队——代码是别人的，我们的工作只是收录与配置适配；LICENSE 必须随 skill 目录保留。
- **分工写清楚**：插件 README 和 `plugin.json` description 里写明本插件管什么、与哪些自研插件分工（上游能力关键词 + 中文分工说明），防止与自研方法论插件职责重叠。

## 四、配置与代码分离（凭据隔离）

插件涉及凭据（webhook key、token）时：

- **凭据放用户全局目录**（`~/.claude/`，不进任何 git），**禁**进插件仓库。
- 脚本读凭据用"env 优先 + 文件 fallback + 都无静默退出"三段式。
- README / 文档 / 待续清单用占位符，**禁**写真实凭据值。

## 五、可配置行为分两种载体

插件行为需用户配置（如 code-review-graph 的单/多仓库）时：

- **简单标量凭据**（key/token）→ `~/.claude/.env`，bash `source` 读。
- **复杂结构配置**（列表/嵌套/多字段）→ `.claude/<plugin>.yaml`（项目根，纯 YAML），Python `pyyaml` 解析。
- 两种都**不进 git**（.env 在 `~/.claude/`，yaml 在项目根 .gitignore 排除）。
- 配置缺失 / `enabled: false` / 语法错 → 静默退出，不报错。
- 详见 rule `plugin-config.md`。

## 六、失败静默（硬约束）

hook 脚本**绝不阻塞 Claude 操作**：

- 全程 `set -uo pipefail` + `|| true` 兜底 + stderr 重定向到 `/dev/null`。
- 配置缺失、凭据缺失、命令失败、超时——一律静默 exit 0，不报错、不弹 stderr。
- curl 等外部调用加 `--max-time` 兜底超时。
- **hook 失败不能影响 Claude 本身的通知/编辑机制**。

## 七、安装与生效

- 本 marketplace 用 **git source** 安装（`~/.claude/settings.json` 的 `extraKnownMarketplaces`）。
- 插件改动 push 后**必须重启 Claude Code** 才生效（marketplace 缓存不自动刷新）。
- 默认分支（master）必须含最新插件内容——dev 开发完合 master 再 push。

## 八、提交规范

- commit message 中文 + conventional-commits（`feat`/`fix`/`docs`/`chore`）。
- **禁 AI 署名 trailer**（`Co-Authored-By` / `🤖 Generated with` 等），正文结束即结束。
- 提交前 `grep -rn "<真实凭据>" . --exclude-dir=.git` 扫一遍确认无残留。

## 红线

- **禁**插件代码/文档/待续清单写真实凭据值（占位符代替）。
- **禁**hook command 写死绝对路径（用 `${CLAUDE_PLUGIN_ROOT}`）。
- **禁**hook 脚本阻塞 Claude（失败必须静默 exit 0）。
- **禁**npm 包式结构（hook 型/skill 型都不需要 package.json/rollup/tsconfig，那是 MCP server 型才需要）。
- **禁**通用方法论 skill（java/react/pytest 等）读项目本地 `.claude/rules/`——skill 必须自包含通用，规则进自己的 reference；项目专属靠 agent 运行时 Grep 看代码现状，不假设项目有某个 rules 文件。**例外**：agile-dev 命令/agent（`/agile-dev:design`、`/agile-dev:dev` 调度下的角色 agent）读项目 `.claude/rules/` 拿 Gate 命令/陷阱/契约实例化（机制 rules 是唯一运行时真相源、不加载 ainmm-norms skill 骨架——它是 init 的生成模板；存在则读、缺失如实标待确认、不凭记忆，同 AGENTS.md 模式；栈通用方法论仍在各栈 skill reference 不丢），详见 `known-bad-patterns.md` 反模式一例外条款。
- **禁**skill（含 references）反向引用消费它的 agent/插件命令——引用方向单向：agent → skill，skill 必须通用自包含不写「谁在用它」；「不要用于」边界指路指向 skill/插件名不指向具体 agent；分工说明只放插件 README / plugin.json description（例外：跨插件协作契约 reference 与观测事实陈述，详见 `known-bad-patterns.md` 反模式一「引用方向单向」）。
- **禁**agent/command 裸名引用 skill 或绕开自家收录版引外部源——引用一律完整 `插件名:skill名`；本 marketplace 已收录同源插件的用自家收录版；未收录的外部 skill 只作可选增强（「已装则载」+ 未装回退），MANDATORY 依赖先收录再引用（详见 `known-bad-patterns.md` 反模式一「引用优先自家收录版」）。
- **禁**frontmatter 列表用内联数组（复杂配置用 YAML + Python pyyaml，不用 frontmatter）。
- **禁**删 `plugins/<name>/` 目录不同步清 `marketplace.json` 注册项（变僵尸条目指向不存在的 source）。
- **禁**第三方收录插件手改上游**内容**（SKILL.md 正文指令 / references / data / 脚本逻辑）或手工下载覆盖——**配置**层适配（路径、frontmatter 可见性等）只允许经 `upstream.json` `replacements` 声明（update 自动重放）或放插件层文件承载，上游同步只走 `scripts/upstream.py`（未登记的手改会在下次 update 时丢失）。
- **禁**commit 加 AI 署名 trailer。

## Checklist（新增/改动插件时）

- [ ] 插件在 `plugins/<name>/` 下，kebab-case 命名。
- [ ] `marketplace.json` 加了该项 + 根 README 插件列表更新。（删插件时同理：删目录 + 删 marketplace 注册项 + 删 README 条目，三处同步。）
- [ ] `plugin.json` 与 `marketplace.json` 对应项的 `name`/`version`/`description` **逐字一致**（改一处必同步另一处，防漂移）；动过任一清单的提交前跑 `python3 scripts/manifest-check.py` 机械复验（改 marketplace 版本号**禁盲替换版本字符串**——同版本号的多插件会被连带误伤，2026-10 react 曾因此被 pytest 发版连抬两版）。
- [ ] `plugin.json` 齐全且 JSON 合法；hook 型有 `hooks/hooks.json`，skill 型有 `skills/<name>/SKILL.md`（frontmatter 齐全）。
- [ ] skill 可见性：方法论/规范类 skill 设 `user-invocable: false`（藏菜单、Claude 自动加载），实操动作类留默认可 `/` 调（skill 型）。
- [ ] skill（含 references）不反向引用消费它的 agent/插件命令——「不要用于」边界指路指向 skill/插件名；分工说明只放插件 README / plugin.json description（见 known-bad-patterns 反模式一「引用方向单向」）。
- [ ] agent/command 的 skill 引用均为完整 `插件名:skill名`（无裸名）；已收录同源插件用自家收录版；未收录的外部 skill 只作可选增强（见 known-bad-patterns 反模式一「引用优先自家收录版」）。
- [ ] hook command 用 `${CLAUDE_PLUGIN_ROOT}` 可移植路径（hook 型）。
- [ ] 凭据（若有）放 `~/.claude/`，插件代码不存 key，文档用占位符。
- [ ] 可配置行为：凭据用 `~/.claude/.env`（source），复杂配置用 `.claude/<plugin>.yaml`（Python pyyaml）；配置缺失/disabled 静默退出。
- [ ] hook 脚本失败静默 exit 0，不阻塞 Claude（hook 型）。
- [ ] 收录插件（有 upstream.json）：`vendored_sha` 是 path 级 commit；`python3 scripts/upstream.py diff <name>` 报零差异（内容 = 上游 + 已声明改写，无未登记手改）；`check <name>` 报"已是上游最新"；`plugin.json` 的 `author` 署上游作者（公司/GitHub 名 + URL），LICENSE 保留；上游有更新时先 `update` 再 bump version 同步 marketplace.json。
- [ ] dev 开发完合 master，push 两分支。
- [ ] 提交前扫凭据残留；commit 无 AI 署名。
- [ ] 改动 push 后告诉用户重启 Claude 才生效。
