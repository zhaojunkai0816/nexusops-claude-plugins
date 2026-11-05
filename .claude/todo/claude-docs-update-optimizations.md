# Claude 官方文档更新 → 插件优化待办

> 来源：2026-10-21 重新抓取的 `docs/references/claude/`（官方文档全套快照）与仓库现状差集分析。
> 原则：一批一批改，每项独立可回退；**改完插件先不动 `plugin.json` 版本号**，发版前统一 bump + 同步 marketplace.json + 跑 `manifest-check.py`。
> 状态图例：[ ] 待办 · [~] 进行中 · [x] 完成 · [-] 搁置（含原因）

## 第一批：立即可做（低风险、直接收益）

- [x] **B1 `claude plugin validate` 纳入提交前清单**
  - 官方 CLI：manifest schema、组件路径存在/逃逸、严格对象未知键、保留名、hooks 变量引号全查；与自研 `manifest-check.py`（逐字一致/僵尸注册）互补。
  - 改：`CLAUDE.md` + `AGENTS.md`（同源）「本仓库开发任务」节、`.claude/rules/plugin-development.md` 提交清单（N1 落地删 CLAUDE.md 后仅改 AGENTS.md）。
  - 注意：CI/严格场景用 `--strict`；本仓产物若放 `bin/` 需 v2.1.281+ 才不告警。
  - ✅ 落地 2026-10-21：AGENTS.md「插件校验（官方 CLI）」行推广到全形态（mod 型 test 保留专行）、plugin-development.md Checklist 加通用 validate 项（mod 型行去重）。jacoco 实测通过（目录级 LICENSE/icon 警告仅影响门户提交，不影响校验结果）。
- [~] **B2 `claude plugin details` 量化 always-on token，精简 SKILL.md description**
  - always-on = 每组件 name + description + when_to_use；description+when_to_use 合计截断 1536 字符。
  - 先 `claude --plugin-dir plugins/<name> plugin details <name>` 测量记录，再挑最重的裁。
  - 裁完用 B5 的 eval 验证触发没坏（`tool_used: Skill` grader）。
  - 📊 基线（2026-10-21 全量实测，单位 tok/每会话）：**java 1,921** · **ainmm 1,060** · **agile-dev 1,023** · ui-ux-pro-max 709 · chrome-devtools-mcp 524 · pytest 478 · product-design 439 · jacoco 272 · devops 258 · security 188 · CRG 170 · playwright 156 · react 146 · skill-design 144 · code-review/debug/tdd ~130 · incident 100 · lucide-icons 97 · vercel×2 ~92 · python 92 · changelog 89 · modern-web-app 84 · webapp-testing 77 · antd 75 · a11y 67 · frontend-design 59 · playwright-cli 27 · mysql/yuque 0。全启用合计 ~9.2k tok。
  - ✂️ 第一轮裁剪（2026-10-21，三大户）：**java 1,921→1,400**（删 6 个「覆盖：」内容清单段——本就踩 skill-design「description 绝不总结内容」反模式 + 压超长开头）、**ainmm 1,060→919**（3 command 巨型 description 压半，执行细节归正文）、**agile-dev 1,023→978**（3 command 链路枚举压缩）。合计 -707 tok/会话。注意 **B3 的 `paths` 不减 always-on**（skill 列表仍展示 name+description）——降 token 靠 B2 裁描述 + N5 消费侧 skillOverrides。
  - ✅ 长尾第二轮（2026-10-21）：ainmm 919→**872**（norms/observation/self-improving 三 skill 压机制枚举）、agile-dev 978→**950**（product-reviewer/uiux-reviewer/product-spec-reviewer 三 agent 压评审机制细节）。**累计：ainmm 1,060→872（-18%）、agile-dev 1,023→950（-7%）**。剩余长尾：ui-ux-pro-max/chrome-devtools-mcp（收录插件内容禁改——只能消费侧 name-only，见 N5）；触发质量回归用 B5 eval 验证（跑的时机用户定）。
- [x] **B3 skill frontmatter `paths`——按栈限定自动加载**
  - 语义：仅约束「自动加载」，显式 `/调` 与 agent 经 Skill 工具显式加载不受影响，agile-dev 流程不受冲击。
  - 对象（栈绑定型 skill）：java 全部 16 个（`**/*.java`）、react-coding-method（tsx/jsx/ts/js）、pytest 5 个（`**/*.py`）、python-formatting（`**/*.py`）。
  - 语言无关型（tdd/debug/code-review/incident/db/security/a11y/changelog）不加。
  - ✅ 落地 2026-10-21：23 个 skill 全部插入 `paths:` frontmatter（java×16 `**/*.java`、pytest×5 `**/*.py`、python-formatting `**/*.py`、react-coding-method `**/*.{tsx,jsx,ts,js}` 四条列表式）；**pytest-bdd 额外加 `**/*.feature`**（Gherkin 主产物是 .feature，只限 .py 会漏触发）。
- [x] **B4 `when_to_use` 字段落地 + skill-design 规范更新**
  - 新字段：触发上下文与 description 分离，两者合计 1536 上限；「不要用于」边界迁过去，description 保短保触发。
  - 改：`plugins/skill-design/skills/skill-design-method/SKILL.md` description 写法节；references 官方快照标注需重抓。
  - 72 个 skill 全量迁移是长尾活，先立规范，逐插件渐进（每插件改动随发版走）。
  - ✅ 落地 2026-10-21：skill-design「description 写法」节新增 `when_to_use` 拆分要点（description 保短保触发、边界迁 when_to_use、合计 1536、Claude Code 扩展不承载核心行为、存量长尾随发版渐进）；官方快照 claude-code-skills-official.md 已从 2026-10-21 版 skills.md 重拷（含 when_to_use/命令并入 skills 说明，头注保留）。
- [x] **B5 `claude plugin eval` 试点**
  - 官方评测：每用例 WITH/无插件双臂对照，Δ 是插件真实贡献；先手写用例（不花钱），跑的时机由用户定（每次运行是真实模型调用）。
  - 试点对象：触发型 skill 选 1 个（建议 a11y 或 debug）；格式见 `docs/references/claude/plugins/plugin-evals.md`「手动编写用例」。
  - ✅ 落地 2026-10-21：debug 插件试点 `plugins/debug/evals/` 两用例——intermittent-race-trace（间歇性失败排查）+ stacktrace-root-cause（栈帧根因分析），各带 llm criteria + `tool_used: Skill` skill-fired 双评分器（结果 + 是否由 skill 产生两维）；`.gitignore` 排除 `plugins/*/evals/results/`。**跑**：插件根 `claude plugin eval .`（真实模型调用，时机用户定）；跑通后再给 debug 补反例用例（不过度触发检测——否定型 grader 语义待查）。
- [x] **B6 jacoco `bin/` 裸命令简化**
  - 官方新机制：插件根 `bin/` 启用即上 Bash PATH，裸命令可跑。现 SKILL.md 还在教手动解析插件根拼路径（skills/jacoco/SKILL.md:27 一带），改「优先裸命令、手动解析留作降级」；三个 jacoco skill 都要过一遍。
  - ⚠️ 补注（2026-10-21 审核核实）：claude.ai / Cowork **拒装**带顶级 `bin/` 的插件（host-marketplace.md:97）——本仓 CLI 消费不受影响；若日后收录插件用 `bin/`，README 需注明此限制。
  - ✅ 落地 2026-10-21：jacoco / jacoco-cli 改「裸命令优先、插件根手动解析留作降级」；jacoco-autotest-loop 拆两半——CLI 裸命令即可、**脚本路径**（`cli-from-config.sh`）仍需解析（脚本不在 bin/ 不上 PATH；脚本内部已 bin 优先 + PATH 兜底解析，无需改）。
- [x] **N1 AGENTS.md 单真相源——CLAUDE.md 退役**（内容级；裁定见 ADR [adr-20261021-project-instructions-agents-md-single-source](../../docs/decisions/adr-20261021-project-instructions-agents-md-single-source.md)）
  - 官方机制（memory.md §AGENTS.md）：v2.1.277+ 默认 `claude-md-or-agents-md`——无 CLAUDE.md 时**直读 AGENTS.md**，CLAUDE.md 存在则抢占不读；`~/.claude/CLAUDE.md`、托管 CLAUDE.md、`.claude/rules/` **不抢占、继续并行加载**（ainmm 机制 rules 体系不受影响）。
  - ✅ 落地 2026-10-21：① 本仓已删 CLAUDE.md（两文件漂移差异先行合并——CLAUDE.md 独有的收录插件发版教训并入 AGENTS.md），AGENTS.md 头注释改「唯一项目指令真相源」；② ainmm update.md + update-checklist.md 改「**合并退役、一律删除**」——独有内容并入（通用→AGENTS.md 对应段；Claude Code 专属→`.claude/rules/`）后删文件，**不保留任何形态**（@导入/指向版都不建；用户二次裁定收紧，ADR 备选节已记录）；③ reorg.md + reorg-checklist.md B 表同步；④ ainmm README 措辞。陷阱注记（CLAUDE.local.md 抢占直读等）已写入 update-checklist「claude」节。
  - 本仓改动生效需**重启 Claude Code 后用 `/context` 验证**：Memory files 应含 AGENTS.md + `.claude/rules/` 全套（`.claude/rules/` 不受抢占影响）。
- [x] **N2 内容修正（反模式违规 + 措辞过时）**
  - ✅ 落地 2026-10-21：① pytest-model.md:62 硬编码「根目录 CLAUDE.md『枚举 code+label 约定』」引用已删（改自包含表述「项目已有枚举建模约定的以项目现状为准」）；② 5 处措辞已改「项目 `AGENTS.md`/`CLAUDE.md`（若有）」（java:55、react:66、code-review:147、CRG setup:67、doctor:81）。
- [x] **N4 `/doctor prompt-audit` + `/context` 纳入维护流程**（内容级；2026-10-21 全插件复审新增）
  - ✅ 落地 2026-10-21：ainmm update.md 输出节已加「体检建议」——`/doctor prompt-audit` 一把审项目指令文件（AGENTS.md + `.claude/rules/` + memory）冗余冲突、`/context` 核加载现状；N1 落地验证同样用 `/context`。
- [x] **N5 消费侧上下文成本控制指引**（内容级；同上新增）
  - ✅ 落地 2026-10-21：根 README「更新」节下新增「上下文成本控制（消费侧瘦身）」——按需启用 / `skillOverrides` name-only / `skillListingBudgetFraction`·`skillListingMaxDescChars` / `/context` 测量先行。

## 第二批：值得排期（有设计取舍，先落 ADR 再动）

- [x] **B7 marketplace 条目 `relevance` 块**——读 pom.xml 推 java、跑 docker 推 devops、cwd 推项目级插件；前提消费方托管设置 `pluginSuggestionMarketplaces` 加白。见 docs/references/claude/plugins/relevance.md。
  - ✅ 落地 2026-10-21：marketplace.json 十个栈/工具绑定插件加 relevance（java/react/pytest/python/devops/jacoco/db/mysql/playwright/webapp-testing，filesRead/cli 信号），`claude plugin validate .` 通过。语言无关型（tdd/code-review 等）与 CRG（装前无信号）不加。消费方要看到建议需托管设置 `pluginSuggestionMarketplaces` 白名单本 marketplace（README 样板已含全插件启用，短期价值在 Discover 置顶）。
- [x] **B8 `userConfig` 迁移评估**——yuque/mysql 标量凭据改官方弹窗收集（sensitive 进安全存储）；需同步改写 `.claude/rules/plugin-config.md` 三载体分工。
  - ✅ 机制已验证（2026-10-21）：hook 进程环境注入 `CLAUDE_PLUGIN_OPTION_<KEY>`（官方明示，manifest-reference「引用保存的值」）；MCP/LSP 配置可 `${user_config.KEY}` 替换（sensitive 完整替换）；shell 形式 hook 命令里 `${user_config.*}` 被拒（从环境读）。
  - ✅ 落地：**ainmm `AINMM_OBS_ENABLED` 迁 userConfig**（boolean 开关，/config 面板配置；obs-capture.py 读 `CLAUDE_PLUGIN_OPTION_*` 优先、`.env` 同名 key 回退——两段式零破坏）；`plugin-config.md` 升三载体（userConfig 首选 / .env 兼容回退 / YAML 复杂结构），过时 wechat-notify 例子（插件已下架）换 yuque。
  - ✅ 二轮落地（2026-10-21 窗口开）：**yuque/mysql 已迁**——plugin.json 声明 userConfig（token/password sensitive 进安全存储、host/port/database 带默认）、.mcp.json env 切 `${user_config.*}` 官方引用，两插件 1.0.0→1.1.0、validate 双过、README 配置节重写（存量 .env 用户面板重配一次，mysql 高级项仍走进程环境透传）、plugin-config.md 例更新。wechat-notify 已下架跳过。**userConfig 迁移全量完成，本项彻底关单。**
- [x] **B9 `dependencies` 显式声明**——agile-dev 对 java/pytest/devops/security/a11y 等声明依赖（支持 `^1.2` 约束）；可选做角色捆绑包薄插件。
  - ✅ 落地 2026-10-21：agile-dev plugin.json `dependencies` 九插件裸名（java/react/pytest/devops/security/a11y/code-review/tdd/product-design——交付链角色承载件）。**裸名不用版本约束**：约束解析依赖依赖方打 git release tag（本仓只 bump marketplace version 不打 tag），等打 tag 流程建立后再加 `^`。角色捆绑包不做（dependencies 已覆盖其职能）。
- [x] **B10 agent frontmatter 三件套（agile-dev）**——`skills:` 预加载（小而必用的审查清单）/ `memory: project`（code-reviewer 判例、tester 项目结构，衔接 ainmm self-improving 与记忆保鲜规则）/ `isolation: worktree`（developer 并行批编码）。
  - ✅ 落地 2026-10-21：code-reviewer `memory: project`（判例跨会话沉淀，衔接记忆保鲜）。**评估否决项**（均核过插件子代理适用性）：❌ `permissionMode`——sub-agents.md:234 明示插件子代理忽略（连同 `hooks`/`mcpServers`，三字段都不支持）；❌ `skills:` 预载——预载注入全文，我们的审查 skill 是全量方法论正文，预载=每次全量注入无收益；❌ `isolation: worktree`——现行编排是原地编辑落盘，worktree 隔离改变交付语义（改动落在临时分支需合并回），等做并行批编码改造时再启用；❌ `effort`/`maxTurns`——无观测证据支撑具体档位，不拍脑袋加。
- [x] **B11 `${CLAUDE_PLUGIN_DATA}`**——ainmm 观测台账（现 `~/.claude/observation/`）评估迁官方持久目录（跨更新保留、卸载清理）。
  - ✅ 评估结论（2026-10-21）：**不迁**。官方定位是插件私有依赖缓存（node_modules/venv/生成代码，卸载即删——manifest-reference 明示）；观测台账要**跨卸载存活 + 用户可直接查看/归档**（update-checklist 台账健康检查、轮转/归档流程都指向 `~/.claude/observation/`），迁了反而丢数据访问性。机制上 hook 可用 `${CLAUDE_PLUGIN_DATA}`（已核），但定位不匹配。
- [x] **B12 marketplace 顶级 `renames` / `forceRemoveDeletedPlugins`**——插件改名/下架运维字段，登记备用。
  - ✅ 登记（2026-10-21）：本仓暂无插件改名/下架计划；真要动时查 `docs/references/claude/plugins/marketplace-reference.md`（`renames` 旧名→新名映射保消费方设置连续、`forceRemoveDeletedPlugins` 删目录时清理消费端）。默认分支双轨（dev/master）下改名要两分支同步。
- [x] **N3 monorepo 形态支持**（机制级；设计裁定见 ADR [adr-20261021-ainmm-multi-module-forms-monorepo](../../docs/decisions/adr-20261021-ainmm-multi-module-forms-monorepo.md)，官方依据 large-codebases.md——todo 原清单漏收录该文档）
  - ✅ 落地 2026-10-21：initialize 2.5 检测扩**三分支**（single / multi / **monorepo**——信号：pnpm-workspace.yaml、根 package.json `workspaces`、lerna/turbo.json、根 pom.xml 多 `<modules>`、go.work、apps|packages|services 目录布局；与 multi 判定口径 = 模块是否独立 git 仓）；根 AGENTS.md 仓库布局表（行对象=模块目录）+ **模块级 `<module>/AGENTS.md` 薄版**（~30-60 行，嵌套按需加载，默认不建、用户确认后生成，模板在 general-docs-layout「落位」节）+ verification-gates 按模块限定填实（`mvn -pl` / `pnpm --filter`）+ CRG single（repo_root=仓根）+ update/checklist 模块清单漂移对账与形态对账。改动：initialize.md（description/2.5/2.6/3/4/5.5/5.8/7/红线）、general-docs-layout.md、context-template.md、update.md、update-checklist.md。
  - 待实测：拿真实 monorepo 项目跑 `/ainmm:initialize` 验证三分支判定与模块级 AGENTS.md 生成（发版后验证）。
- [x] **N6 command→skill 形态迁移评估**（机制级评估；2026-10-21 全插件复审新增；原裁定 ADR adr-20261021-command-skill-dual-form 已被 2026-11-05 全量迁移裁定取代——见 docs/decisions/adr-20261105-command-to-skill-full-migration.md）
  - 官方定性：`.claude/commands/` 是**较旧格式**（仍支持，但缺 `name`/`paths` 字段、无支持文件捆绑），「新工作更倾向于 skill」。本仓 command 入口共 9 个：agile-dev（design/dev/director）、ainmm（initialize/update/reorg）、code-review-graph（setup/update/doctor）。
  - 迁移收益：统一形态 + `paths` 限定 + `context: fork` 可用 + skill 可被模型自动触发（command 仅用户敲）。commands 仍受官方支持，不急于迁；**采纳需新 ADR**（与 2026-08-12 command-not-workflow 裁定不冲突——那是 command vs workflow 脚本，这是 command vs skill 形态）。
  - 评估重点：update/doctor 这类「条件触发」入口迁 skill 后能否被模型适时自动加载（用户忘了敲命令的场景）；design/dev 仍是重交互入口，迁移动机弱。

## 第三批：新形态观察（experimental / 需验证）

- [-] **B13 hooks `prompt`/`agent` 类型 + `PostToolBatch`**——lint hook 演进三档：机械红线（command exit 2）/机械提醒（additionalContext）/语义提醒（prompt 型，低频，真实模型调用有成本）。见 docs/references/claude/hooks.md。
  - 搁置（2026-10-21）：react/pytest 机械红线 lint（exit 2）现状够用、零成本；prompt 型语义提醒是真实模型调用，等 lint 误报率高到值得付费再说。PostToolBatch 批量检查同理——现单文件 PostToolUse 延迟可接受。
- [-] **B14 mod 形态**（JS 函数 hook + 界面窗格 + 工具拦截）——能力最强形态最重，等界面呈现类需求再评估。
  - 更新（2026-10-21）：mod 形态已由另一条线落地首例——CRG 图谱新鲜度守护（60b683c，observe 型遥测 + 自动追平）；后续 mod 候选评估见 `docs/topics/mod-opportunities.md`。本项转日常演进，不在本清单追踪。
- [x] **B15 skill `context: fork`**——长流程实操 skill 子代理隔离跑；依赖主会话上下文的（webapp-testing 的 Smart Context Awareness）不适用，逐个甄别。
  - ✅ 评估结论（2026-10-21）：**不落地**。官方自述 context: fork 仅对「带明确任务」的 skill 有意义——纯指南型（「使用这些 API 约定」类）fork 后子代理拿到指南无任务可执行会空转；我们 72 个 skill 绝大多数是方法论指南型，webapp-testing 明确依赖主会话上下文。新增任务型长流程 skill（如未来的批量重构执行器）时再个案评估。
- [x] **B16 LSP 搭配推荐**——官方 jdtls-lsp/typescript-lsp 代码智能插件写入 java/react 插件使用文档（消费侧自装，比自带 `.lsp.json` 稳）。
  - ✅ 落地 2026-10-21：java/react README 增「搭配推荐：代码智能 LSP」节（/plugin install jdtls-lsp / typescript-lsp@claude-plugins-official；与 CRG 图谱分工——LSP 管精确符号定位、图谱管调用链/影响面）。
- [x] **B17 `omitClaudeMd` 审查 agent 评估**——强化局外人判定；~~先确认该字段不影响 `.claude/rules/` 机制文件加载~~。
  - ✅ 已核实（2026-10-21）：该字段排除的是**整个项目指令层级**（sub-agents.md「启动时加载的内容」：含 `.claude/rules/` 自动加载与作为项目指令的 AGENTS.md），不止 CLAUDE.md；但 agile-dev 审查 agent 是**运行时显式 Read** 项目 rules/AGENTS.md（code-reviewer.md:43 等「存在则读」模式），不依赖自动加载 → 字段安全，可做（局外人判定更纯 + 省 agent 启动 token）。
- [-] **B18 monitors/channels/scheduled-tasks**——experimental，持续观察；jacoco-autotest-loop 与 deploy 健康轮询是潜在场景。
  - 搁置（2026-10-21）：仍 experimental；jacoco-autotest-loop 现走 CLI 循环（agent 驱动）够用，deploy 健康轮询由 devops-engineer agent 承担。出 stable 后若要无人值守循环再启用。
- [-] **N7 CRG `bin/` 包装评估**（机制级观察；2026-10-21 全插件复审新增）
  - 搁置结论（2026-10-21）：两个前置都没过——①插件 `bin/` 只上「Bash 工具 shell」的 PATH（官方原文），CRG 的 post-commit hook 跑在 **git 环境**（Claude 会话外）吃不到 bin/，包装对 hook 无效；②CRG 正在另一条线做 mod 改造（register.ts 在途），避免冲突。等 CRG 改造落地后会话内 CLI 装机摩擦仍真实再评。
  - 原提案：插件根 `bin/crg` 包一层 `uvx code-review-graph "$@"`——插件启用即 CLI 可用，消掉 initialize 5.8 / CRG 接入的「CLI 未装、agent 自装」摩擦，hook 与命令统一走裸命令。
  - 前置验证：① hook 执行的 shell 是否拿得到插件 `bin/` PATH（官方只证了 Bash 工具命令，hook 场景未证）；② `uvx` 每次冷启动延迟对 post-commit hook 可接受度。claude.ai 拒装 `bin/` 插件的限制不适用本仓 CLI 消费（B6 注）。
- [-] **N8 agent-teams 与 agile-dev 编排关系观察**（同上新增）
  - 搁置结论（2026-10-21）：仍 experimental（`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`），token 成本显著高于 subagent 且官方自荐「先看更轻量选项」；agile-dev 的 command 编排 + subagent 是最轻量形态，不动。出 stable 且出现「队友需相互质疑」的重需求（如多 PM 对抗评审）再评。
  - 官方 agent-teams（experimental，`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`）：多 Claude 实例共享任务列表 + 相互通信，定位「并行研究/审查/竞争假设调试」，token 成本显著高于 subagent，官方自己也建议「先看有无更轻量选项」。
  - 潜在场景：agile-dev design 的 PM 并行头脑暴 + 相互质疑、code-reviewer 多视角并行审。experimental 期不动 agile-dev（command 编排的 subagent 模式是最轻量形态），出 experimental 后再评是否给重需求场景开 teams 通道。本仓 docs 已跟踪 agent-teams.md（6dae88f / a878a9a）。

## 发版提醒（本清单改动生效前置）

- 动过的插件统一 bump `plugin.json` version 并逐字同步 `marketplace.json`（name/version/description），跑 `python3 scripts/manifest-check.py`。
- push 后提醒用户重启 Claude Code（marketplace 缓存不自动刷新）。
