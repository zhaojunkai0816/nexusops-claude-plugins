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
- `docs/` 下 superpowers / ui-ux-pro-max / vercel-* 与 `docs/references/claude-*|cursor-*` 是第三方本地参考，gitignore；查官方文档口径先 grep `docs/references/claude/`（本机中文快照 48 篇），版本行为与 changelog 直接上网。`.claude/plans/`、`.claude/todo/` 禁入库；todo 文件名 `YYYYMMDD-<kebab-slug>.md`。

## 动作授权

默认只改工作区文件；commit、发版、合并、push 仅在用户明确要求时执行。细则见 [`plugin-development.md`](.claude/rules/plugin-development.md)「动作授权」。

## 本地记忆

索引 `MEMORY.md` + 正文 `.claude/memory/`，本地 gitignore，不入库、不共享；一条一事实，过时即删。团队级知识落 `docs/` 或 `.claude/rules/` / `.claude/pitfalls/`。

## 插件架构

- **基础设施（hook 型）**：`observability`（跨项目观测采集）、`guardian`（会话运行时守护与接续：失败循环哨兵、并发写冲突硬门、上下文水位与强制交接、hook 日志）。
- **原子能力插件（skill 型）**：每能力一插件（agent + 方法论 skill + reference）。栈专项 java / react / vue / web / autotest / performance / jacoco；通用 code-review / tdd / product-design / architecture / diagramming / ainmm / harness。
- **敏捷交付入口 `agile-dev`**：command 编排角色 agent 或主会话直做，阶段门控、产物落盘。
- **项目入口（mod 型）**：`dashboard`（`/dashboard` 启动覆盖率台账 UI，服务随会话退出）。
- **第三方收录**：`external_plugins/<name>/`，原样收录官方 skill 集（如 `code-review-graph`，接入走官方 CLI `code-review-graph install`）。

插件全表见 `.claude-plugin/marketplace.json`；形态判据见 `docs/domain/plugin-forms-and-visibility.md`。

## 插件形态

hook 型（`hooks/hooks.json` + `hooks/scripts/*`，事件驱动自动跑）/ mod 型（`hooks/hooks.json` 的 `modules` 指向 `hooks/<entry>.ts` + `tests/*.test.ts`，进程内事件 hook / 界面）/ command 型（`commands/<name>.md`，手动 `/插件:名` 触发）/ skill 型（`skills/<name>/SKILL.md` + `references/`，模型语义加载）/ CLI 型（skill 直调标准 CLI，不注册常驻 MCP）/ agent（`agents/*.md`，入口编排内聚合执行者）。

手动入口一律 command 形态；方法论用 skill，自闭环的可同时留 `/` 显式调（双角色，配 `argument-hint`）。

## Skill 设计三原则

- **简洁至上**：只写 AI 不知道的程序性知识（内部流程、接口约定、团队裁定、真踩坑）。
- **自由度匹配**：高风险易错操作（迁移 / 发版 / 凭据 / 并发）给精确脚本与极窄参数；启发式任务给方向、信任推理。
- **单职责**：一 skill 一类问题。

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
| 组件机检 | `python3 plugins/component-authoring/scripts/check.py <目标>` |

- 质量工具（crapper / dryer / mutator）装 `~/.nexusops/tools`，日志 `~/.nexusops/logs`。
- 第三方收录插件整目录不检、脚本原样保留。

### 合并方式

- 分支基于当前集成分支：快进，无节点，哈希不变。
- 落后、需要任务边界或分支已共享：`--no-ff`，原提交哈希不变，新增一个节点。
- 有按哈希记录的溯源台账时，不用 rebase / squash。
- 合回目标 `dev` 并 push `dev`；禁合并 `master`（仅用户明确要求时合）。操作走 `harness:worktree-integration` 脚本：先 `--check`，再选 `--ff` 或 `--merge`。

## 发版与提交

提交信息中文 + conventional-commits（`feat` / `fix` / `docs` / `chore`）；发版、hook 硬门、署名与会话 id 注入见 [`plugin-development.md`](.claude/rules/plugin-development.md)「提交规范」。

## 代码访问（code-review-graph）

理解 / 查找代码优先用 CRG 图谱；场景 skill 见 `external_plugins/code-review-graph/skills/`。

- 图谱维护走官方 CLI：`code-review-graph install` / `build` / `update` / `status`；图谱在 `.code-review-graph/graph.db`。
- 调 `mcp__code-review-graph__*` 显式传 `repo_root=<仓库绝对路径>`（例外：`cross_repo_search_tool` / `list_repos_tool`）；`repo_root` 见 `project.yaml` 的 `nexusops.code_review_graph` 与 `project.local.yaml`。
- CRG MCP 工具是 deferred：先 ToolSearch 载入再调；调用失败回退 Grep / Read 并注明原因。
- 图谱只含已提交改动，查未提交改动前先 `code-review-graph update --repo <仓库路径>`；图谱只缩小阅读范围，动手前仍要读实现与测试。
- MCP 配置变更后需重启会话生效。
