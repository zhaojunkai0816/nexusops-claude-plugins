# Claude 官方文档更新 → 插件优化待办

> 来源：2026-10-21 重新抓取的 `docs/references/claude/`（官方文档全套快照）与仓库现状差集分析。
> 原则：一批一批改，每项独立可回退；**改完插件先不动 `plugin.json` 版本号**，发版前统一 bump + 同步 marketplace.json + 跑 `manifest-check.py`。
> 状态图例：[ ] 待办 · [~] 进行中 · [x] 完成 · [-] 搁置（含原因）

## 第一批：立即可做（低风险、直接收益）

- [ ] **B1 `claude plugin validate` 纳入提交前清单**
  - 官方 CLI：manifest schema、组件路径存在/逃逸、严格对象未知键、保留名、hooks 变量引号全查；与自研 `manifest-check.py`（逐字一致/僵尸注册）互补。
  - 改：`CLAUDE.md` + `AGENTS.md`（同源）「本仓库开发任务」节、`.claude/rules/plugin-development.md` 提交清单（N1 落地删 CLAUDE.md 后仅改 AGENTS.md）。
  - 注意：CI/严格场景用 `--strict`；本仓产物若放 `bin/` 需 v2.1.281+ 才不告警。
- [ ] **B2 `claude plugin details` 量化 always-on token，精简 SKILL.md description**
  - always-on = 每组件 name + description + when_to_use；description+when_to_use 合计截断 1536 字符。
  - 先 `claude --plugin-dir plugins/<name> plugin details <name>` 测量记录，再挑最重的裁。
  - 裁完用 B6 的 eval 验证触发没坏（`tool_used: Skill` grader）。
- [ ] **B3 skill frontmatter `paths`——按栈限定自动加载**
  - 语义：仅约束「自动加载」，显式 `/调` 与 agent 经 Skill 工具显式加载不受影响，agile-dev 流程不受冲击。
  - 对象（栈绑定型 skill）：java 全部 16 个（`**/*.java`）、react-coding-method（tsx/jsx/ts/js）、pytest 5 个（`**/*.py`）、python-formatting（`**/*.py`）。
  - 语言无关型（tdd/debug/code-review/incident/db/security/a11y/changelog）不加。
- [ ] **B4 `when_to_use` 字段落地 + skill-design 规范更新**
  - 新字段：触发上下文与 description 分离，两者合计 1536 上限；「不要用于」边界迁过去，description 保短保触发。
  - 改：`plugins/skill-design/skills/skill-design-method/SKILL.md` description 写法节；references 官方快照标注需重抓。
  - 72 个 skill 全量迁移是长尾活，先立规范，逐插件渐进（每插件改动随发版走）。
- [ ] **B5 `claude plugin eval` 试点**
  - 官方评测：每用例 WITH/无插件双臂对照，Δ 是插件真实贡献；先手写用例（不花钱），跑的时机由用户定（每次运行是真实模型调用）。
  - 试点对象：触发型 skill 选 1 个（建议 a11y 或 debug）；格式见 `docs/references/claude/plugins/plugin-evals.md`「手动编写用例」。
- [ ] **B6 jacoco `bin/` 裸命令简化**
  - 官方新机制：插件根 `bin/` 启用即上 Bash PATH，裸命令可跑。现 SKILL.md 还在教手动解析插件根拼路径（skills/jacoco/SKILL.md:27 一带），改「优先裸命令、手动解析留作降级」；三个 jacoco skill 都要过一遍。
  - ⚠️ 补注（2026-10-21 审核核实）：claude.ai / Cowork **拒装**带顶级 `bin/` 的插件（host-marketplace.md:97）——本仓 CLI 消费不受影响；若日后收录插件用 `bin/`，README 需注明此限制。
- [ ] **N1 AGENTS.md 单真相源——CLAUDE.md 指向版退役**（内容级；裁定见 ADR [2026-10-21-project-instructions-agents-md-single-source](../../docs/decisions/2026-10-21-project-instructions-agents-md-single-source.md)）
  - 官方机制（memory.md §AGENTS.md）：v2.1.277+ 默认 `claude-md-or-agents-md`——无 CLAUDE.md 时**直读 AGENTS.md**，CLAUDE.md 存在则抢占不读；`~/.claude/CLAUDE.md`、托管 CLAUDE.md、`.claude/rules/` **不抢占、继续并行加载**（ainmm 机制 rules 体系不受影响）。
  - ① **本仓删 CLAUDE.md**（裁定 2026-10-21），AGENTS.md 头注释改「唯一项目指令真相源」——本仓现双文件同源维护，正是官方「删除早期的 AGENTS.md 解决方案」节点名要清理的形态。
  - ② ainmm `commands/update.md`:32,56,69 + `references/update-checklist.md`:91-103 改「默认不建 CLAUDE.md；已有且与 AGENTS.md 重复→删；确需 Claude Code 专属补充/老版本兼容→收敛为 `@AGENTS.md` 导入+专属段」。**废弃现 markdown 链接指向版模板**——`[AGENTS.md](AGENTS.md)` 链接启动时不展开进上下文，指向版从未真正生效（实质缺陷）。
  - ③ `commands/reorg.md` + `references/reorg-checklist.md`:13,45-46,83 同步；④ ainmm README.md:25-26 描述行措辞。
  - 陷阱注记（写进 update-checklist）：`CLAUDE.local.md` 也会抢占 AGENTS.md 直读（个人本地注记场景改用 `claude-md-and-agents-md` 设置）；老版本（<2.1.277）/Bedrock·禁遥测（<2.1.281）会话兜底用 `@AGENTS.md` 导入。
- [ ] **N2 内容修正（反模式违规 + 措辞过时）**
  - ① `plugins/pytest/skills/api-test-method/references/pytest-model.md`:62 删硬编码「根目录 CLAUDE.md『枚举 code+label 约定』」引用——踩 known-bad-patterns 反模式二（通用 skill 硬编码具体项目约定）。
  - ② 措辞过时 5 处「项目 `CLAUDE.md`（若有）」→「项目 `AGENTS.md`/`CLAUDE.md`（若有）」：java-coding-style SKILL.md:55、react-coding-method SKILL.md:66、code-review-method SKILL.md:147、code-review-graph setup.md:67、doctor.md:81。
- [ ] **N4 `/doctor prompt-audit` + `/context` 纳入维护流程**（内容级；2026-10-21 全插件复审新增）
  - 官方 `/doctor prompt-audit` 一把审项目指令文件（CLAUDE.md/AGENTS.md/`.claude/` 下 rules/skill/命令）的冗余与冲突——ainmm `commands/update.md` 体检项加一条「建议用户跑 prompt-audit」（项目侧 AGENTS.md/rules/MEMORY 冲突检测的官方补充）。
  - `/context` 用于验证指令加载现状——N1 落地验证（删本仓 CLAUDE.md 后确认 AGENTS.md + `.claude/rules/` 照常加载）就用它。
- [ ] **N5 消费侧上下文成本控制指引**（内容级；同上新增）
  - 本 marketplace 33 插件、70+ skill，全装消费者的 always-on 成本真实存在。根 README 增「消费侧瘦身」节：`skillOverrides` 低频 skill 置 `name-only`（不占描述预算）、`skillListingBudgetFraction`/`skillListingMaxDescChars` 调预算、按需启用插件。
  - 与 B2（生产侧裁 description/when_to_use）互补——生产侧减肥 + 消费侧按需，两头做。

## 第二批：值得排期（有设计取舍，先落 ADR 再动）

- [ ] **B7 marketplace 条目 `relevance` 块**——读 pom.xml 推 java、跑 docker 推 devops、cwd 推项目级插件；前提消费方托管设置 `pluginSuggestionMarketplaces` 加白。见 docs/references/claude/plugins/relevance.md。
- [ ] **B8 `userConfig` 迁移评估**——yuque/mysql 标量凭据改官方弹窗收集（sensitive 进安全存储）；需同步改写 `.claude/rules/plugin-config.md` 三载体分工。
  - 扩面（2026-10-21 复审）：迁移对象加 wechat-notify（`WECHAT_WEBHOOK_KEY`）、ainmm（`AINMM_OBS_ENABLED` 开关）；**先验证 userConfig 值对 hook 脚本（非 LLM 组件）的注入机制**——obs-capture.py 是 hook 读环境变量，官方 userConfig 面向组件配置，机制是否打通未验证，验证不过就只迁 LLM 组件消费的凭据。
- [ ] **B9 `dependencies` 显式声明**——agile-dev 对 java/pytest/devops/security/a11y 等声明依赖（支持 `^1.2` 约束）；可选做角色捆绑包薄插件。
- [ ] **B10 agent frontmatter 三件套（agile-dev）**——`skills:` 预加载（小而必用的审查清单）/ `memory: project`（code-reviewer 判例、tester 项目结构，衔接 ainmm self-improving 与记忆保鲜规则）/ `isolation: worktree`（developer 并行批编码）。
  - 增补（2026-10-21 复审）：再加 `permissionMode`（java/react-developer 改码角色）、`effort`/`maxTurns`（审查角色档位与回合护栏）。⚠️ 教训在先：`mcpServers`/`hooks` 两字段**对插件子代理忽略**（sub-agents.md frontmatter 表明示）——本仓 agent 全是插件 agent，新字段采用前先核插件子代理适用性。
- [ ] **B11 `${CLAUDE_PLUGIN_DATA}`**——ainmm 观测台账（现 `~/.claude/observation/`）评估迁官方持久目录（跨更新保留、卸载清理）。
- [ ] **B12 marketplace 顶级 `renames` / `forceRemoveDeletedPlugins`**——插件改名/下架运维字段，登记备用。
- [ ] **N3 monorepo 形态支持**（机制级；设计裁定见 ADR [2026-10-21-ainmm-multi-module-forms-monorepo](../../docs/decisions/2026-10-21-ainmm-multi-module-forms-monorepo.md)，官方依据 large-codebases.md——todo 原清单漏收录该文档）
  - initialize 2.5 检测扩**三分支**：single / multi（根+sibling 独立 git 子仓，现状）/ **monorepo**（单 git 仓多模块；信号：pnpm-workspace.yaml、根 package.json `workspaces`、lerna/turbo.json、根 pom.xml 多 `<modules>`、go.work、apps|packages|services 目录布局）。
  - 落地物料：根 AGENTS.md 仓库布局表（复用 multi 表模板，行对象子仓→模块目录）+ **模块级 `<module>/AGENTS.md` 薄版**（~30-60 行，官方嵌套按需加载；模块无独有复杂度默认不建）+ 机制 rules 仍集中根 `.claude/rules/`（模块专属红线可用 `paths: <module>/**` frontmatter）+ verification-gates 按模块限定填实（`mvn -pl <module> -am` / `pnpm --filter <pkg>`）+ docs/MEMORY 集中仓根 + CRG single mode + update 模块清单漂移对账。
  - 涉及：initialize.md（2.5/3/5.5）、ainmm-knowledge general-docs-layout.md、context-template.md、update.md+checklist。
- [ ] **N6 command→skill 形态迁移评估**（机制级评估；2026-10-21 全插件复审新增）
  - 官方定性：`.claude/commands/` 是**较旧格式**（仍支持，但缺 `name`/`paths` 字段、无支持文件捆绑），「新工作更倾向于 skill」。本仓 command 入口共 9 个：agile-dev（design/dev/director）、ainmm（initialize/update/reorg）、code-review-graph（setup/update/doctor）。
  - 迁移收益：统一形态 + `paths` 限定 + `context: fork` 可用 + skill 可被模型自动触发（command 仅用户敲）。commands 仍受官方支持，不急于迁；**采纳需新 ADR**（与 2026-08-12 command-not-workflow 裁定不冲突——那是 command vs workflow 脚本，这是 command vs skill 形态）。
  - 评估重点：update/doctor 这类「条件触发」入口迁 skill 后能否被模型适时自动加载（用户忘了敲命令的场景）；design/dev 仍是重交互入口，迁移动机弱。

## 第三批：新形态观察（experimental / 需验证）

- [ ] **B13 hooks `prompt`/`agent` 类型 + `PostToolBatch`**——lint hook 演进三档：机械红线（command exit 2）/机械提醒（additionalContext）/语义提醒（prompt 型，低频，真实模型调用有成本）。见 docs/references/claude/hooks.md。
- [ ] **B14 mod 形态**（JS 函数 hook + 界面窗格 + 工具拦截）——能力最强形态最重，等界面呈现类需求再评估。
- [ ] **B15 skill `context: fork`**——长流程实操 skill 子代理隔离跑；依赖主会话上下文的（webapp-testing 的 Smart Context Awareness）不适用，逐个甄别。
- [ ] **B16 LSP 搭配推荐**——官方 jdtls-lsp/typescript-lsp 代码智能插件写入 java/react 插件使用文档（消费侧自装，比自带 `.lsp.json` 稳）。
- [ ] **B17 `omitClaudeMd` 审查 agent 评估**——强化局外人判定；~~先确认该字段不影响 `.claude/rules/` 机制文件加载~~。
  - ✅ 已核实（2026-10-21）：该字段排除的是**整个项目指令层级**（sub-agents.md「启动时加载的内容」：含 `.claude/rules/` 自动加载与作为项目指令的 AGENTS.md），不止 CLAUDE.md；但 agile-dev 审查 agent 是**运行时显式 Read** 项目 rules/AGENTS.md（code-reviewer.md:43 等「存在则读」模式），不依赖自动加载 → 字段安全，可做（局外人判定更纯 + 省 agent 启动 token）。
- [ ] **B18 monitors/channels/scheduled-tasks**——experimental，持续观察；jacoco-autotest-loop 与 deploy 健康轮询是潜在场景。
- [ ] **N7 CRG `bin/` 包装评估**（机制级观察；2026-10-21 全插件复审新增）
  - 插件根 `bin/crg` 包一层 `uvx code-review-graph "$@"`——插件启用即 CLI 可用，消掉 initialize 5.8 / CRG 接入的「CLI 未装、agent 自装」摩擦，hook 与命令统一走裸命令。
  - 前置验证：① hook 执行的 shell 是否拿得到插件 `bin/` PATH（官方只证了 Bash 工具命令，hook 场景未证）；② `uvx` 每次冷启动延迟对 post-commit hook 可接受度。claude.ai 拒装 `bin/` 插件的限制不适用本仓 CLI 消费（B6 注）。
- [ ] **N8 agent-teams 与 agile-dev 编排关系观察**（同上新增）
  - 官方 agent-teams（experimental，`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`）：多 Claude 实例共享任务列表 + 相互通信，定位「并行研究/审查/竞争假设调试」，token 成本显著高于 subagent，官方自己也建议「先看有无更轻量选项」。
  - 潜在场景：agile-dev design 的 PM 并行头脑暴 + 相互质疑、code-reviewer 多视角并行审。experimental 期不动 agile-dev（command 编排的 subagent 模式是最轻量形态），出 experimental 后再评是否给重需求场景开 teams 通道。本仓 docs 已跟踪 agent-teams.md（6dae88f / a878a9a）。

## 发版提醒（本清单改动生效前置）

- 动过的插件统一 bump `plugin.json` version 并逐字同步 `marketplace.json`（name/version/description），跑 `python3 scripts/manifest-check.py`。
- push 后提醒用户重启 Claude Code（marketplace 缓存不自动刷新）。
