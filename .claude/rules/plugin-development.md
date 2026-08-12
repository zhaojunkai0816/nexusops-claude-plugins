# 插件开发规范

> 本仓库（nexusops-plugins）新增/改动插件时遵守。结构标准见 `plugin-dev` skill 的 `plugin-structure`，本规则只记本仓库约定的硬约束。

## 一、仓库布局：marketplace + 多插件

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单（所有插件注册在这）
├── plugins/<plugin-name>/             # 每个插件一个子目录
│   ├── .claude-plugin/plugin.json
│   └── hooks/ 或 skills/...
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
- **skill 可见性 `user-invocable`**（默认 `true`，所有 skill 默认堆 `/` 菜单）：方法论/规范/背景知识类 skill（如编码规范、审查方法论、日志规范）设 `user-invocable: false`，从 `/` 菜单隐藏、Claude 相关时自动加载；实操动作/工作流类 skill（如脚手架、报告生成、初始化）保持默认可 `/` 调。判据——用户会主动敲 `/skill名` 发起的留可调，Claude 写代码时自动该引用的藏。详见官方文档 `docs/claude/skills/skills.md`（`user-invocable: false` 隐藏菜单 / `disable-model-invocation: true` 反向禁自动加载）。
- **skill 不自带知识副本**：涉及项目规则的任务（如审查），skill 只写流程指令，规则真相源在项目 `.claude/rules/`，一套 skill 装多项目各自读各自规则，不漂移。
- **正文对 Claude 写指令**（祈使句），不是写给用户看。

### 选型判据

- 任务靠**模式匹配 / bash** 能做 → hook 型
- 任务需要 **LLM 理解规则 / 语义** → skill 型
- 两者都需要（如改 .tsx 后自动扫红线 + 主动深审）→ 混合（skill 为主 + hook 兜底）

### 共同约束

- **不造 npm 包式结构**（package.json/rollup/tsconfig 那是 MCP server 型，hook 型 / skill 型都不需要）。

## 三、配置与代码分离（凭据隔离）

插件涉及凭据（webhook key、token）时：

- **凭据放用户全局目录**（`~/.claude/`，不进任何 git），**禁**进插件仓库。
- 脚本读凭据用"env 优先 + 文件 fallback + 都无静默退出"三段式。
- README / 文档 / 待续清单用占位符，**禁**写真实凭据值。

## 四、可配置行为分两种载体

插件行为需用户配置（如 code-review-graph 的单/多仓库）时：

- **简单标量凭据**（key/token）→ `~/.claude/.env`，bash `source` 读。
- **复杂结构配置**（列表/嵌套/多字段）→ `.claude/<plugin>.yaml`（项目根，纯 YAML），Python `pyyaml` 解析。
- 两种都**不进 git**（.env 在 `~/.claude/`，yaml 在项目根 .gitignore 排除）。
- 配置缺失 / `enabled: false` / 语法错 → 静默退出，不报错。
- 详见 rule `plugin-config.md`。

## 五、失败静默（硬约束）

hook 脚本**绝不阻塞 Claude 操作**：

- 全程 `set -uo pipefail` + `|| true` 兜底 + stderr 重定向到 `/dev/null`。
- 配置缺失、凭据缺失、命令失败、超时——一律静默 exit 0，不报错、不弹 stderr。
- curl 等外部调用加 `--max-time` 兜底超时。
- **hook 失败不能影响 Claude 本身的通知/编辑机制**。

## 六、安装与生效

- 本 marketplace 用 **git source** 安装（`~/.claude/settings.json` 的 `extraKnownMarketplaces`）。
- 插件改动 push 后**必须重启 Claude Code** 才生效（marketplace 缓存不自动刷新）。
- 默认分支（master）必须含最新插件内容——dev 开发完合 master 再 push。

## 七、提交规范

- commit message 中文 + conventional-commits（`feat`/`fix`/`docs`/`chore`）。
- **禁 AI 署名 trailer**（`Co-Authored-By` / `🤖 Generated with` 等），正文结束即结束。
- 提交前 `grep -rn "<真实凭据>" . --exclude-dir=.git` 扫一遍确认无残留。

## 红线

- **禁**插件代码/文档/待续清单写真实凭据值（占位符代替）。
- **禁**hook command 写死绝对路径（用 `${CLAUDE_PLUGIN_ROOT}`）。
- **禁**hook 脚本阻塞 Claude（失败必须静默 exit 0）。
- **禁**npm 包式结构（hook 型/skill 型都不需要 package.json/rollup/tsconfig，那是 MCP server 型才需要）。
- **禁**通用方法论 skill（java/react/pytest 等）读项目本地 `.claude/rules/`——skill 必须自包含通用，规则进自己的 reference；项目专属靠 agent 运行时 Grep 看代码现状，不假设项目有某个 rules 文件。**例外**：agile-dev 命令/agent（`/agile-dev:design`、`/agile-dev:dev` 调度下的角色 agent）读项目 `.claude/rules/` 拿项目特化的 Gate 命令/陷阱/契约实例化（存在则读、缺失跳过、不凭记忆，同 AGENTS.md 模式；通用方法论仍在 skill reference 不丢），详见 `known-bad-patterns.md` 反模式一例外条款。
- **禁**frontmatter 列表用内联数组（复杂配置用 YAML + Python pyyaml，不用 frontmatter）。
- **禁**删 `plugins/<name>/` 目录不同步清 `marketplace.json` 注册项（变僵尸条目指向不存在的 source）。
- **禁**commit 加 AI 署名 trailer。

## Checklist（新增/改动插件时）

- [ ] 插件在 `plugins/<name>/` 下，kebab-case 命名。
- [ ] `marketplace.json` 加了该项 + 根 README 插件列表更新。（删插件时同理：删目录 + 删 marketplace 注册项 + 删 README 条目，三处同步。）
- [ ] `plugin.json` 与 `marketplace.json` 对应项的 `name`/`version`/`description` **逐字一致**（改一处必同步另一处，防漂移）。
- [ ] `plugin.json` 齐全且 JSON 合法；hook 型有 `hooks/hooks.json`，skill 型有 `skills/<name>/SKILL.md`（frontmatter 齐全）。
- [ ] skill 可见性：方法论/规范类 skill 设 `user-invocable: false`（藏菜单、Claude 自动加载），实操动作类留默认可 `/` 调（skill 型）。
- [ ] hook command 用 `${CLAUDE_PLUGIN_ROOT}` 可移植路径（hook 型）。
- [ ] 凭据（若有）放 `~/.claude/`，插件代码不存 key，文档用占位符。
- [ ] 可配置行为：凭据用 `~/.claude/.env`（source），复杂配置用 `.claude/<plugin>.yaml`（Python pyyaml）；配置缺失/disabled 静默退出。
- [ ] hook 脚本失败静默 exit 0，不阻塞 Claude（hook 型）。
- [ ] dev 开发完合 master，push 两分支。
- [ ] 提交前扫凭据残留；commit 无 AI 署名。
- [ ] 改动 push 后告诉用户重启 Claude 才生效。
