# 插件开发规范（清单 / 生效 / 提交）

> 本仓库新增/改动插件时遵守的硬约束。
>
> - 编写期规则：[`plugin-authoring.md`](plugin-authoring.md)（按 `plugins/**`、`external_plugins/**` 等路径条件加载）
> - 结构标准：官方 plugin-dev 插件 + `plugin-authoring.md` 的团队约束各节（冲突时以本仓规则为准）
> - 机制与裁定史：`docs/topics/20261021-plugin-development-notes.md`
> - 载体分层：`harness:project-harness` 所在插件的 `references/loading-model.md`

## 清单同步（marketplace + 插件目录）

- **新增插件**：自研放 `plugins/<name>/`，第三方收录放 `external_plugins/<name>/`（带 `upstream.json`）；同时在 `marketplace.json` 的 `plugins[]` 加项（`name`/`source`/`description`/`version`），两处同步；根 README 不再维护插件列表。
- **删插件**：删目录必须同步删 marketplace 注册项 + README 条目（僵尸条目指向不存在的 source，加载报错）。
- `plugin.json` 与 `marketplace.json` 对应项的 `name`/`version`/`description` **逐字一致**（改一处必同步另一处）；**插件名 kebab-case**，唯一、小写连字符。

## 安装与生效

- **marketplace 注册（机器级）**：`~/.claude/settings.json` 的 `extraKnownMarketplaces`，或项目 `.claude/settings.json`（随项目共享，信任后注册）。
- **插件启用（项目级）**：`.claude/settings.json` 的 `enabledPlugins`，按项目栈裁剪、不全家桶。**带 hook 的插件（hook 型/mod 型）默认项目级启用**——用户级全局启用会让 hook 在所有项目的每次编辑/Bash/Stop 触发，静默 exit 0 不等于零成本。用户级常开只留给跨项目基础设施：`observability`（跨项目观测采集）与 `guardian`（跨项目运行时守护与上下文水位，用户明确要求全局安装）。
  - 启用判定只认 `enabledPlugins` 显式 `true`：缺省与 `false` 同为不启用（自研清单不声明 `defaultEnabled`，缺省回落随 CLI 版本浮动，不赌缺省）；项目级 `true` 覆盖用户级 `false`。
  - 装而未启用的死装定期跑 `bash scripts/update-plugins.sh --prune-disabled` 清理（装而未启用 ≠ 不存在——安装记录仍在，update 仍会刷它）。
- **committed 声明 ≠ 队友机器已安装**：git 源插件在每台机器上仍需 `claude plugin install <id>@nexusops-plugins --scope project`（项目 settings 的 `true` 只声明启用、不触发拉取）；安装命令随项目 `/project-workspace` 命令交付。跨项目常开的 `observability` / `guardian` 用 `--scope user` 安装。
- 插件改动 push 后**必须重启 Claude Code** 才生效；合回目标是 `dev` 并 push `dev`；**禁自动合并 master**——master 只在用户明确要求时合并。

## 提交规范

- **发版即一次提交**：不拆内容提交与发版提交——内容 + 版本同一提交。先 `git add` 内容，再跑 `bash scripts/release.sh --patch|--minor|--major <插件...> --message "<提交信息>"`（自动 bump/同步 marketplace/提交）；收录插件不手工发版。commit 中文 + conventional-commits（`feat`/`fix`/`docs`/`chore`）。
- **提交与发版在隔离工作树里做**：主工作区是集成检出，不承载写操作；写第一个项目内文件前按 guardian 写门提示派生隔离工作树，在 worktree 里 `git add` + `release.sh`；主工作区不暂存、不提交。共享索引与全仓门禁会让并发会话的提交互相卷带或被 commit-scope-guard 误拦，文件不重叠也不行。- **合回只到 dev**：worktree / 功能分支合回 `dev` 并 push `dev`；**禁自动合并 master**，master 合并只在用户明确要求时执行（默认分支不是合回目标）。合回走 `harness:worktree-integration` 的合并脚本：先 `--check`，再按判据选 `--ff` 或 `--merge`；判据与收尾见 [AGENTS.md](../../AGENTS.md)「合并方式」与 `harness:worktree-integration`。
- 本仓 git hooks 硬门（`.githooks/` + `core.hooksPath`，装机见 `scripts/setup.sh`）：
  - pre-commit 跑 `nexusops-plugins commit`（commit / signature / security-credential 规则组）。
  - `commit-scope-guard.py` 跨会话提交污染拦截：暂存文件最后编辑会话 ≠ 当前会话即拦，人工提交 / 归因不到放行，显式连带 `NEXUSOPS_ALLOW_CROSS_SESSION=1`（裁定见 [`adr-20261128-commit-scope-guard.md`](../../docs/decisions/adr-20261128-commit-scope-guard.md)）。
  - `repo-lint.py`（repo-* 规则组）+ `scripts/self-lint.sh`（eslint / prettier / ruff）。
  - CLI 缺失直接拦提交并给装机指引，不放行。
- commit-msg 跑署名校验 + 注入 `Provenance-Session` 溯源键；post-commit 追加溯源台账 `.claude/logs/provenance/commits.jsonl`（溯源失败静默，政策见 ADR-20261121）；提交前 `nexusops-plugins commit` 扫凭据残留为手动兜底（hooks 已自动跑）。
- 自研脚本纪律：语言选型与跨平台硬约束见 [`script-conventions.md`](script-conventions.md)；`.mjs` 文件头职责注释 + 导出函数 JSDoc 带 `@param`/`@returns`；hook 日志写入走 CLI（`nexusops-host` 内置），插件侧禁带 hook-log 库副本（`repo-hook-log-guardian-only` 机检）；`nexusops-host.sh` 通用 launcher 复制件与 java canonical 逐字一致（repo-host-launcher-sync 机检）。

## 红线（清单 / 生效 / 提交）

- 配置与凭据红线（真实值、用户级自造配置、committed `.mcp.json` / 模板绝对路径或明文）见 [`plugin-config.md`](plugin-config.md) 红线与禁止项。
- **禁**删插件目录（`plugins/<name>/` 或 `external_plugins/<name>/`）不同步清 marketplace 注册项。
- **禁**带 hook 的插件（hook 型/mod 型）用户级全局默认启用——装在项目 `.claude/settings.json`，避免 hook 在所有项目触发；例外只有 `observability`（跨项目观测采集）与 `guardian`（跨项目运行时守护与上下文水位）。

## Checklist（提交前）

- [ ] 自研插件在 `plugins/<name>/`、收录插件在 `external_plugins/<name>/`，kebab-case；两处同步（目录 / marketplace.json）。
- [ ] 动过任一清单的提交前跑 `python3 scripts/manifest-check.py`（版本号按 name 定位条目改，禁盲替换字符串）。
- [ ] 改名或删除插件、skill、agent、command 后连坐清一遍：`.claude/settings.json` 与用户级 `enabledPlugins` 的键、`scripts/verify.sh` 等脚本里的路径、规则与文档里的指针（含节号）、被取代的 ADR 双向同步；节号指针一律改「文件名 + 节名」。
- [ ] 动过插件脚本（.mjs/.py/.sh）或 `.githooks/`：跑 `python3 scripts/repo-lint.py` + `bash scripts/self-lint.sh`（eslint / prettier --check / ruff check+format）；hook 日志走 CLI（插件侧无 hook-log 副本）、`nexusops-host.sh` 复制件与 java canonical 逐字同步后提交。
- [ ] 新写/大改的 skill、command、agent 过机检总入口 `python3 plugins/component-authoring/scripts/check.py <目标>` 零 ERROR：按路径判类型，自动跑排版（含 references）、重复、措辞、command、agent、xref 六项检查（xref 含引用经济性：重复指针、自指、末尾参考清单、装饰点名、AI 内容链接写法），只统计目标范围内的命中；存量按反模式十九「顺手收」，不要求一次清零。
- [ ] 动过 `docs/` 知识文档：跑 `nexusops-knowledge docs check`（ERROR 零命中）。
  - `docs-*` 规则随 `nexusops-knowledge` 包发布，版本以私有制品库 latest 为准；对照 `npm view @nexusops/plugins-knowledge version` 与本机 `nexusops-knowledge --version`，落后再升级。
  - 或直接跑 `bash scripts/verify.sh` 总检（一致性 + 测试 + 脚本语法/跨平台扫描 + 官方插件校验；`--changed` 只验变更插件，`--skip-official` 跳过官方 CLI）。
- [ ] 插件启用按项目级交付：带 hook 插件写项目 `.claude/settings.json`、本机 `claude plugin install --scope project` 补装、安装命令进项目 `/project-workspace` 命令；用户级仅 `observability` / `guardian`。
- [ ] 改 marketplace description 时保持一句话说明（≤150 字）；插件清单以 `.claude-plugin/marketplace.json` 为准，不再维护根 README 插件表格（见 `known-bad-patterns.md` 反模式十七）。
- [ ] 插件产出物落点：报告进 `.claude/reports/<插件>/`（整根 gitignore），项目日志进 `.claude/logs/<来源>/`，工作空间与工具原生目录不搬；发版走 `scripts/release.sh`（内容 + 版本同一提交，收录插件不涉及）。
- [ ] 合回 `dev` 并 push `dev`；**禁自动合并 master**（只在用户明确要求时合）。提交前扫凭据残留；改动 push 后提醒用户重启 Claude Code 生效。
