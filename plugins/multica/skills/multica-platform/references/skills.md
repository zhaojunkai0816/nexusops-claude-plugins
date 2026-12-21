# 技能导入与运行时注入

## 三层来源

| 来源 | 存在位置 | 是否自动进入 agent |
| --- | --- | --- |
| 仓库技能 | 仓库内 `.claude/skills/` 或 `.agents/skills/` | 随 workdir 被 Claude Code 原生发现；不注册为 workspace skill |
| workspace 技能 | workspace 技能表 | 需要绑定到 agent 或由平台注入 |
| 内置技能 | 服务端 `go:embed` | 每个 agent 都收到，例如 `multica-platform` |

- 仓库技能是项目契约的真相源；workspace 技能适合跨项目复用。
- 平台内置副本与项目同名技能描述可能相同，不代表项目技能已加载。
- 往角色指令或 brief 写技能指针前先确认路径存在；技能删除后指针同批撤回。

## 导入 workspace 技能

```bash
multica skill import --url https://skills.sh/owner/repo/skill --output json
multica skill import --file ./skill.zip --output json
multica skill import --url github.com/owner/repo/tree/main/path/to/skill --output json
```

- 支持的托管源：`clawhub.ai`、`skills.sh`、`github.com`。
- 本地归档支持 `.skill` 与 `.zip`；上传上限 16 MiB。
- 上限：单文件 1 MiB、附属文件合计 8 MiB、最多 512 个文件。
- 附属文件不能命名为 `SKILL.md`；服务端会静默丢弃或拒绝。
- `npx skills add` 只装到外部环境，Multica 无法管理和绑定，不要用它代替导入。

## 冲突策略

| 策略 | 行为 |
| --- | --- |
| `fail`（默认） | 同名直接返回 `conflict` 并非零退出 |
| `overwrite` | 原地更新；只允许原创建者，保留 id、创建时间与 agent 绑定 |
| `rename` | 新建带后缀的技能，保留原技能 |
| `skip` | 保留原技能并返回 `skipped` |

- 读取结果看 `status`、`reason`、`skill`、`existing_skill`。
- 不要为了绕开冲突创建第二个不同名技能；先向用户确认策略。

## 刷新

```bash
multica skill refresh <skill-id> --output json
```

- 从 `config.origin` 记录的上游重新下载并原地覆盖。
- 保留技能 id、创建者、创建时间、agent 绑定与标签。
- 会替换名称、描述、正文、来源配置与全部附属文件。
- 本地归档与运行时复制的技能没有可回源地址，刷新返回 422；应重新导入。
- 上游改名冲突返回 409，技能保持原样。

## 读取

```bash
multica skill list --output json
multica skill get <skill-id> --output json                  # 元数据
multica skill get <skill-id> --with-content --output json   # 正文
multica skill files list <skill-id>
```

默认只返回路径、大小与哈希；只有确实要读正文时才用 `--with-content`。

## Agent 绑定

```bash
multica agent skills add <agent-id> --skill-ids <skill-id>
multica agent skills set <agent-id> --skill-ids <skill-id>
multica agent skills list <agent-id> --output json
```

- `add` 追加，保留已有绑定。
- `set` 整体替换，未列出的会被删除；确认影响后再用。
- 创建 agent 不会自动绑定任何 workspace 技能。
- 绑定后运行一次 `skills list`，确认目标 id 在列表里，再宣称技能可用。
- 领取任务时先装 workspace 绑定技能，再追加内置技能。

## 运行时注入

平台把技能写入 provider 原生目录，由 CLI 自行发现：

| Provider | 注入路径 |
| --- | --- |
| Claude Code | `{workDir}/.claude/skills/{name}/SKILL.md` |
| CodeBuddy | `{workDir}/.codebuddy/skills/` |
| Codex | `$CODEX_HOME/skills/` |
| GitHub Copilot | `{workDir}/.github/skills/` |
| Cursor | `{workDir}/.cursor/skills/` |
| Kimi CLI | `{workDir}/.kimi/skills/` |
| 未知 provider | `{workDir}/.agent_context/skills/` |

- 附属文件按相对路径一起写入；`SKILL.md` 由 daemon 写，附属文件不得同名。
- 运行时 brief 写进 provider 的上下文文件（Claude 是 `CLAUDE.md`），用标记区块追加，保留仓库原有内容。
- brief 的 Skills 段只列名称，不复制正文；模型加载时读取 `description` 与正文。
- 同名冲突时目录名追加 `-multica`、`-multica-2`。
- `disable-model-invocation: true` 的技能仍写盘，但不进 brief 列表。

## 发现不等于触发

技能出现在 listing 里，只说明候选可见，不说明模型会加载。

- 角色 md、子代理 brief、平台前置段要显式写路径：`.claude/skills/<name>/SKILL.md` 或 `<plugin>:<skill>`。
- 不要依赖 description 自动命中。
- 验收时看 transcript 里的 `Skill` 调用或技能文件 `Read` 计数，不要只看 listing。
- listing 有数量上限，部分项目技能可能根本不在列表里。

## 插件技能

- Claude Code 插件技能以 `插件名:技能名` 命名空间暴露，不会被 workspace 技能覆盖。
- 插件技能不受运行时 `skillOverrides` 影响；需要禁用时用权限拒绝。
- 依赖插件技能时，在 instructions 里写完整命名空间名。

## 内容纪律

- 技能正文会落进每个绑定 agent 的任务目录，禁止写凭据、token、机器私有路径。
- 技能是“怎么做”的方法论；项目事实与项目清单放仓库文档或 project description。
- 复杂技能带 `references/` 与脚本时，走 workspace 目录导入或 Git 导入，不要用插件单文件资源。
