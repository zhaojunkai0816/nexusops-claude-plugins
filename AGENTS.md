# AGENTS.md

## 仓库布局

```
nexusops-plugins/
├── .claude-plugin/marketplace.json    # 插件注册清单
├── .claude/rules/*.md                 # 会话自动加载的硬约束
├── .claude/pitfalls/*.md              # 完整判例（按需读，不自动加载）
├── plugins/<name>/                    # 自研插件，每插件一目录（.claude-plugin/plugin.json + 组件）
├── external_plugins/<name>/           # 第三方收录插件（有 upstream.json，整目录原样同步）
├── docs/                              # 项目知识库（知识地图见 docs/README.md）
├── MEMORY.md                          # 本地记忆索引（正文 .claude/memory/）
├── scripts/                           # 开发入口：setup / test / verify / release / update-plugins
└── .githooks/                         # 提交硬门
```

- clone 后跑一次 `/project-workspace`（或 `bash scripts/setup.sh`：装依赖 + `core.hooksPath .githooks` + 环境体检）。
- `docs/` 下 superpowers / ui-ux-pro-max / vercel-* 与 `docs/references/claude-*|cursor-*` 是第三方本地参考，gitignore。查官方文档口径先 grep `docs/references/claude/`（本机中文快照，48 篇）；版本行为、changelog、已知 bug 快照里没有，直接上网。快照与实测冲突以实测为准。`.claude/plans/`、`.claude/todo/` 是 gitignore 过程产物，禁入库；todo 文件名 `YYYYMMDD-<kebab-slug>.md`。

## 本地记忆

索引 `MEMORY.md` + 正文 `.claude/memory/`，本地 gitignore，不入库、不共享；一条一事实，过时即删。团队级知识落 `docs/` 或 `.claude/rules/` / `.claude/pitfalls/`。

## 架构：三层

- **基础设施（hook 型）**：`code-review-graph`（增量图谱 + 提交更新日志）、`observability`（跨项目观测采集：全事件快照、模式提炼与进程内补采，写全局台账）、`guardian`（hook + mod：会话运行时守护与接续——失败循环哨兵、并发写冲突硬门、上下文水位与强制交接、hook 日志）。
- **原子能力插件（skill 型）**：每能力一插件（agent + 方法论 skill + reference）。栈专项 java / react / vue / web / autotest / performance / jacoco；通用 code-review / tdd / product-design / architecture / diagramming / ainmm（成熟度模型）/ harness（harness 工程化、知识库、观测报告、协作规范）。
- **敏捷交付入口 `agile-dev`**：command 编排角色 agent 或主会话直做，阶段门控、产物落盘；观测交 `harness:harness-observation`。
- **项目入口（mod 型）**：`dashboard`——`/dashboard` 启动并打开 NexusOps 项目驾驶舱（覆盖率台账 UI），服务随会话退出。

插件全表见 `.claude-plugin/marketplace.json`；形态判据见 `docs/domain/plugin-forms-and-visibility.md`。

## 插件形态

| 形态 | 结构 / 用途 |
| --- | --- |
| hook 型 | `hooks/hooks.json` + `hooks/scripts/*`，事件驱动自动跑 |
| mod 型 | `hooks/hooks.json` 的 `modules` 键指向 `hooks/<entry>.ts` + `tests/*.test.ts`，进程内事件 hook / 界面（Claude Code v2.1.287+） |
| command 型 | `commands/<name>.md`，手动 `/插件:名` 触发 |
| skill 型 | `skills/<name>/SKILL.md` + `references/`，模型语义加载 / 流程程序化调用 |
| CLI 型 | skill 直调标准 CLI，不写包装脚本、不注册常驻 MCP |
| agent | `agents/*.md`，入口编排内聚合执行者 |

手动入口一律 command 形态；方法论用 skill，自闭环的可同时留 `/` 显式调（双角色，配 `argument-hint`）。

## Skill 设计三原则

上下文窗口是公共资源，skill 触发后全文进上下文。

- **简洁至上**：只写 AI 不知道的程序性知识（内部流程、接口约定、团队裁定、真踩坑）；公共 API 用法、教科书因果、可推导解释一律不写。
- **自由度匹配**：高风险易错操作（迁移 / 发版 / 凭据 / 并发）给精确脚本与极窄参数；启发式任务（评审 / 设计 / 文案）给方向、信任推理。
- **单职责**：一 skill 一类问题，越聚焦触发越准、上下文越省。

内容手术：语义性修改逐文件 Read 后逐处 Edit 人工判断，禁脚本批量替换；阈值 / 裁定 / 命令 / 落点 / 引用不可变。

## 本仓库开发

| 任务 | 入口 |
| --- | --- |
| 装机 | `/project-workspace`（或 `bash scripts/setup.sh`） |
| lint / 格式化 | `bash scripts/self-lint.sh` |
| 全量总检 | `bash scripts/verify.sh` |
| 测试 | `bash scripts/test.sh`（`--node` / `--python`） |
| 本机插件刷新 | `bash scripts/update-plugins.sh` |
| 清单校验 | `python3 scripts/manifest-check.py`、`claude plugin validate plugins/<name>` |
| 发版 | `bash scripts/release.sh --patch\|--minor\|--major <插件...> --message "<信息>"` |

- 组件机检：`python3 plugins/component-craft/scripts/check.py <SKILL.md、command.md、agent.md 或目录>`，按路径判类型，只统计目标范围内的命中。
- 质量工具（crapper / dryer / mutator）装 `~/.nexusops/tools`，日志 `~/.nexusops/logs`。
- 第三方收录插件整目录不检、脚本原样保留。

### 工作树隔离（写文件前先派生 worktree）

- 主工作区是集成检出，不承载写操作。会话在写第一个项目内文件之前，从当前分支最新本地提交派生 worktree（分支 `session-<会话前8位>-<任务短名>`，如 `session-d57cf133-worktree-naming`；会话前 8 位取 `nexusops-host session-id`；Claude Code 会话优先用 EnterWorktree 工具，name 传同款分支名），改动 / 验证 / 提交都在工作树分支。建树后跑 `bash scripts/worktree-setup.sh` 补齐 node_modules 与 project.local.yaml（EnterWorktree 建树同样适用）。
- 判据是写动作，不是开工时的 git status：读代码、只读排查留在主工作区；一旦要落文件，先开 worktree。主工作区保持干净，任何分支完成即可合回，不互相等待。
- 不入库的协作产物（`.claude/logs/`、`.claude/todo/`、`.claude/memory/`、`.claude/handoff/`）可直接写主工作区，不触发隔离。
- 主工作区不 `git add`、不提交：索引与门禁全仓共享，并发会话的提交会互相卷带、互相拦截，文件不重叠也不行。
- 收尾与清理：提交后在 worktree 内确认干净（残留停下清点，不 `--force`）→ `bash scripts/worktree-merge.sh <分支>` 合回；主工作区不干净或冲突时脚本停下并列出阻塞文件，在 `.claude/todo/<日期>-merge-pending.md` 记一行。开工先扫 merge-pending 与 `git branch --list 'session-*'`，冲突停下报告。合并后 `git worktree remove <路径>` + `git branch -d`，不留僵尸 worktree；挂 merge-pending 的先保留，交接合并完成后同样清掉。
- 主工作区里非本会话的未提交改动不 stash、不覆盖、不代为提交，交所属会话收口；用户裁定另一分支 / worktree 为主时，按裁定清理主工作区副本。
- 误在主工作区写下的改动迁到 worktree：优先临时 WIP 提交；必须暂存时 `git stash push -u -m "<唯一标记>"`，进 worktree 后用 `git stash apply <sha>` 恢复并 drop 该条（stash 栈全仓共享，禁裸 `git stash pop`，避免取走其他会话的条目）。

## 发版与提交

提交信息中文 + conventional-commits（`feat` / `fix` / `docs` / `chore`）；单提交发版、hook 硬门、署名与会话 id 注入见 [`plugin-development.md`](.claude/rules/plugin-development.md)「三、提交规范」。

## 代码访问

理解 / 查找代码优先用 CRG MCP（`mcp__code-review-graph__*`，显式传 `repo_root`）；MCP 未接入用 `code-review-graph` CLI 读同一图谱。`repo_root` 见 `project.yaml` 的 `nexusops.code_review_graph`（缺省项目根）与 `project.local.yaml`。
