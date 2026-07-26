# 插件开发规范

> 本仓库（nexusops-plugins）新增/改动插件时遵守。结构标准见 `plugin-dev` skill 的 `plugin-structure`，本规则只记本仓库约定的硬约束。

## 一、仓库布局：marketplace + 多插件

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # marketplace 清单（所有插件注册在这）
├── plugins/<plugin-name>/             # 每个插件一个子目录
│   ├── .claude-plugin/plugin.json
│   └── hooks/...
└── README.md                           # 插件列表 + 安装说明
```

- **新增插件**：`plugins/` 下建子目录 + 在 `marketplace.json` 的 `plugins[]` 加一项（`name`/`source`/`description`/`version`）+ 更新根 README 插件列表。
- **插件名 kebab-case**：`wechat-notify`、`crg-auto-update`，唯一、小写连字符。

## 二、hook 型插件最简结构

本仓库插件都是 **hook 型**（非 MCP server 型），最简结构：

```
plugins/<name>/
├── .claude-plugin/plugin.json     # name + version + description + author
├── hooks/
│   ├── hooks.json                  # 事件 → 脚本配置
│   └── scripts/<name>.sh           # hook 脚本
└── README.md
```

- **不造 npm 包式结构**（package.json/rollup/tsconfig 那是 MCP server 型，太重）。
- **hooks.json 用 `${CLAUDE_PLUGIN_ROOT}`** 可移植路径，**禁**写死绝对路径：
  ```json
  "command": "bash ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/xxx.sh"
  ```

## 三、配置与代码分离（凭据隔离）

插件涉及凭据（webhook key、token）时：

- **凭据放用户全局目录**（`~/.claude/`，不进任何 git），**禁**进插件仓库。
- 脚本读凭据用"env 优先 + 文件 fallback + 都无静默退出"三段式。
- README / 文档 / 待续清单用占位符，**禁**写真实凭据值。
- 详见 memory `wechat-notify-key-separation`。

## 四、可配置行为分两种载体

插件行为需用户配置（如 crg-auto-update 的单/多仓库）时：

- **简单标量凭据**（key/token）→ `~/.claude/.env`，bash `source` 读。
- **复杂结构配置**（列表/嵌套/多字段）→ `.claude/<plugin>.yaml`（项目根，纯 YAML），Python `pyyaml` 解析。
- 两种都**不进 git**（.env 在 `~/.claude/`，yaml 在项目根 .gitignore 排除）。
- 配置缺失 / `enabled: false` / 语法错 → 静默退出，不报错。
- 详见 rule `plugin-config.md` + memory `config-yaml-python-parsing`、`wechat-notify-key-separation`。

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
- 详见 memory `plugin-marketplace-git-source-install`。

## 七、提交规范

- commit message 中文 + conventional-commits（`feat`/`fix`/`docs`/`chore`）。
- **禁 AI 署名 trailer**（`Co-Authored-By` / `🤖 Generated with` 等），正文结束即结束。
- 提交前 `grep -rn "<真实凭据>" . --exclude-dir=.git` 扫一遍确认无残留。

## 红线

- **禁**插件代码/文档/待续清单写真实凭据值（占位符代替）。
- **禁**hook command 写死绝对路径（用 `${CLAUDE_PLUGIN_ROOT}`）。
- **禁**hook 脚本阻塞 Claude（失败必须静默 exit 0）。
- **禁**npm 包式结构（hook 型插件不需要 package.json/rollup）。
- **禁**frontmatter 列表用内联数组（复杂配置用 YAML + Python pyyaml，不用 frontmatter）。
- **禁**commit 加 AI 署名 trailer。

## Checklist（新增/改动插件时）

- [ ] 插件在 `plugins/<name>/` 下，kebab-case 命名。
- [ ] `marketplace.json` 加了该项 + 根 README 插件列表更新。
- [ ] `plugin.json` + `hooks/hooks.json` 齐全，JSON 合法。
- [ ] hook command 用 `${CLAUDE_PLUGIN_ROOT}` 可移植路径。
- [ ] 凭据（若有）放 `~/.claude/`，插件代码不存 key，文档用占位符。
- [ ] 可配置行为：凭据用 `~/.claude/.env`（source），复杂配置用 `.claude/<plugin>.yaml`（Python pyyaml）；配置缺失/disabled 静默退出。
- [ ] hook 脚本失败静默 exit 0，不阻塞 Claude。
- [ ] dev 开发完合 master，push 两分支。
- [ ] 提交前扫凭据残留；commit 无 AI 署名。
- [ ] 改动 push 后告诉用户重启 Claude 才生效。
