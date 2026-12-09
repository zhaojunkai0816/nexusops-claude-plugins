# 装配决策信号（Q1-Q6）

> SKILL.md 步骤 3 读本文件：按步骤 2 证据判断 Q1 知识库 / Q2 版本模块 / Q3 CRG / Q4 提交溯源 / Q5 分支保护 / Q6 规则预设的候选与推荐，再回主流程用 AskUserQuestion 确认。用户已明确的项不重复问；未确认的分支不加载、不引用。

## 通用布局信号

- 产物形态：`package.json` 的 `exports` / `files` 与 `bin/`，`pom.xml` / `build.gradle` 应用还是库。
- 脚本集合：`scripts/` 与 `deploy/`，纯 `*.md` 仓库。
- 工作区三分支（口径 = 模块是否独立 git 仓）：单仓、multi（sibling 独立 git 子仓）、monorepo（单仓多模块）。
- monorepo 信号：`pnpm-workspace.yaml`、根 package.json `workspaces`、lerna / turbo.json。
- monorepo 目录与构建信号：`go.work`、apps / packages / services 各含构建文件、根 pom.xml 多 `<modules>`。

## Q1 知识库

- 先盘点既有知识载体与规范结构的偏差（形态与处置见 `ainmm:ainmm-knowledge` 结构 reference「存量迁移」节）。
- 既有布局不是遵循对象：自造目录 / 散落文件列迁移清单（确认后交 `/ainmm:harness-update` 的 docs 结构对账归拢）。
- 外部 wiki / 文档站只留入口指针不复制。
- 「仓库即知识库」按产物形态例外。
- 无既有载体 → 初始化只建根：步骤 7 跑 `nexusops-knowledge docs new readme` 建 `docs/` + README，不预建子目录。
- 目录按需创建：有真实知识要落时再跑 `nexusops-knowledge docs new <type> --slug <kebab>`。本次扫到已有可归位的知识（散落文档、既有 ADR），按归属新建对应目录并迁入，不建空目录。
- 需求流目录只在用户确认要跑需求流时建。
  - 信号：已有 `docs/requirements/` 等需求目录。
  - 或用户明说要跑 `/agile-dev:design` / `/agile-dev:director`。
  - 不因扫到 DDD 自动建。
- 多模块形态加一问「知识库落根 docs/，模块是否按需薄建」。
  - multi = workspace 根、monorepo = 仓根。
  - 默认不建。
  - monorepo 薄建对象是模块级 AGENTS.md，而非模块 docs/。
- 确认结果含需求流目录 → 步骤 7 建目录 + 步骤 6 AGENTS.md 目录段补丁。
- 存量系统：不从代码反向生成现状文档，只从既有方案 / 复盘提炼（人工确认后落 `decisions/` / `domain/`）。

## Q2 版本模块

| 信号 | 推荐与动作 |
| --- | --- |
| 发版产物给下游（库 / 基础组件）、多模块 Maven、容器 / CI 交付（`deploy/`、Dockerfile、`CHANGELOG.md`、`chore(release): vX.Y.Z` 提交） | 置首推荐「启用」→ 步骤 8 生成 versioning.md + 步骤 9 装版本门禁 |
| 纯文档仓库、无发版产物的脚本 / 配置集合、无下游消费版本的个人工具 | 推荐「不启用」，两步都跳过，不引用 `project:version-management` |
| 用户明说不要 | 不问，直接标「不启用」 |

- 门禁形态 `nexusops-plugins version check`（freeze / bump / pom-sync）。
  - 判定细节 `nexusops-plugins explain version-*`。
- `check-ai-signature.sh`（署名校验 + 溯源）与版本无关，默认装（步骤 9）。
- `project:version-management` 设 `disable-model-invocation: true`。
  - Claude 不能经 Skill 工具调它，直接 Read 其 references。

## Q3 CRG 接入

| 信号 | 推荐 |
| --- | --- |
| 信号全绿（`project.yaml` 的 `nexusops.code_review_graph.enabled` + `.mcp.json` 条目 + `graph.db` >0 字节） | 「已就绪」：只补 AGENTS.md 代码探索段 + 步骤 11 对账 |
| 有源码仓 | 置首推荐「接入」，附一句收益（结构化查调用链 / 影响面，token 中位省 ~65x）→ 步骤 6 写段 + 步骤 11 落地 |
| 纯文档 / 无源码仓 | 「不接入」，两处都跳过 |

- CLI 可用性：`which code-review-graph` 不在 PATH 不等于不能用。
  - `uvx code-review-graph --version` 再验。
  - CLI 未装不是「不接入」理由，确认后 agent 自装。
- workspace 之外的协作仓：代码 import 基座包名、文档提及 → 路径收 `project.local.yaml` 的 KEY。
- 后续 agent 遇图谱需求时按 `code-review-graph:code-review-graph` skill 的「接入自理」再问用户。

## Q4 提交溯源

- 概览信号：仓库有 Claude Code / ZCode / Cursor 提交记录、启用带 hook 的插件、团队要求提交可追溯到会话。
- 有上述信号：推荐开（`rules.provenance.enabled: true` + `tool_signature_map` 兜底署名）。
- 纯人工、不接 AI 的仓：可关。
- 无会话环境时脚本自动跳过，不写空行；开关不开则提交不带 `Provenance-Session`，无任何报错。
- 装完自检：`nexusops-plugins config nexusops.rules.provenance` 能返回 `enabled: true` 才算落盘。

## Q5 分支保护

- 信号：`git branch` 有 `master` / `main` 主干；CI 或团队约定禁直推。
- 推荐：把主干写进 `rules.push.protected_branches`，AI 直推会被安全 hook 拒绝。
- 无远端 / 纯本地仓：写空数组 `[]`，保留键不省略（缺键 = 未配置，与「明确不保护」语义不同）。

## Q6 规则预设

- 信号：步骤 2 扫到技术栈且有对应栈插件（java / react / vue / python / pytest / playwright）。
- 推荐开：规则包由团队预设仓 `nexusops-claude-plugins-preset` 分发，`project.yaml` 或 `project.local.yaml` 的 `nexusops.preset` 声明后 CLI 自动加载。
- 纯文档仓：关。
- 分发三选一（预设名优先）：
  - 预设名：预设解包到机器级 `~/.nexusops/preset`（单套扁平），`project.yaml` 写 `nexusops.preset: nexusops`；一次解包多项目复用。
  - 项目内 vendored：预设解包到项目目录，`project.yaml` 写相对项目根路径（按项目 pin 版本时用；入库或 gitignore 按项目定）。
  - 机器私有覆盖：机器级目录不在缺省位置时，`project.local.yaml` 写绝对路径。
- 声明前必须验证：`nexusops-plugins list -f json` 能加载出栈规则。
- CLI 对「已声明但加载失败」fail-closed（退 2），装不好不要写半截配置；装不了记「待确认」。

> 结构不是一次定死：已初始化项目 docs 结构变化（开始跑需求、从纯文档变应用）由 `/ainmm:harness-update` 做 docs 结构漂移对账提示重选（用户确认后才落盘）。
