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

- **基础设施（hook 型）**：`code-review-graph`（增量图谱 + 提交更新日志）、`guardian`（会话运行时守护与接续：失败循环哨兵 + 并发写冲突硬门 + 上下文水位强制交接 + hook 日志）。
- **原子能力插件（skill 型）**：每能力一插件（agent + 方法论 skill + reference）。栈专项 java / react / vue / web / autotest / performance / jacoco；通用 code-review / tdd / product-design / architecture / diagramming / ainmm（成熟度模型）/ harness（harness 工程化、知识库、观测、协作规范）。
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

手动入口一律 command 形态（默认进模型 Skill 列表；禁带 `disable-model-invocation`，实测该键连用户 `/` 菜单一并藏掉）；需被 agent / 流程加载的方法论用 skill，内容自闭环的可同时留 `/` 显式调（双角色，配 `argument-hint`）。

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

### 工作树隔离（未提交改动与本任务文件重叠时）

- 开工前 `git diff --cached --name-only` + `git diff --name-only` 取未提交文件，与计划改动求交集；未跟踪不算。无交集在主工作区做。
- 有交集 → 从当前分支最新本地提交派生 worktree（分支 `wt/<本次任务短名>`，如 `wt/guardian-concurrency`；Claude Code 会话优先用 EnterWorktree 工具，name 传同款分支名），改动 / 验证 / 提交都在工作树分支；主工作区未提交改动不 add、不提交、不覆盖。
- 收尾：提交后确认干净（残留停下清点，不 `--force`）→ 能立即合回就 `git merge --no-ff wt/<slug>`，否则在 `.claude/todo/<日期>-merge-pending.md` 记一行；开工先扫 merge-pending 与 `git branch --list 'wt/*'`，冲突停下报告，不擅自 stash、不覆盖未提交改动。
- 清理（合并后必做，不留僵尸 worktree）：分支已合回主分支 → `git worktree remove <路径>` + `git branch -d wt/<slug>`；挂 merge-pending 未合回的先保留 worktree（还要用），其交接合并完成后同样执行这两步清掉。

## 发版与提交

- 提交信息中文 + conventional-commits（`feat` / `fix` / `docs` / `chore`）；commit-msg 兜底机写 AI 署名（宿主已注入则跳过，映射见 `tool_signature_map`）与会话 id（`Provenance-Session`），不剥除。
- 单提交发版：`git add` 内容后跑 `scripts/release.sh`（自动 bump + 同步 marketplace + 提交）。全量 / 里程碑升版只覆盖自研插件，收录插件版本跟上游走。

## 代码访问

理解 / 查找代码优先用 CRG MCP（`mcp__code-review-graph__*`，显式传 `repo_root`）；MCP 未接入用 `code-review-graph` CLI 读同一图谱。`repo_root` 见 `project.yaml` 的 `nexusops.code_review_graph`（缺省项目根）与 `project.local.yaml`。
