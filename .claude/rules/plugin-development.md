# 插件开发规范
> 本仓库（nexusops-plugins）新增/改动插件时遵守的硬约束。结构标准见 `plugin-dev:plugin-structure`；为什么这么定 / 机制细节 / 裁定史见 `docs/topics/plugin-development-notes.md`；载体分工见 `docs/domain/content-carriers.md`。

## 一、清单同步（marketplace + 插件目录）
- **新增插件**：`plugins/<name>/` 子目录 + `marketplace.json` 的 `plugins[]` 加项（`name`/`source`/`description`/`version`）+ 根 README 插件列表，三处同步。
- **删插件**：删目录必须同步删 marketplace 注册项 + README 条目（僵尸条目指向不存在的 source，加载报错）。
- `plugin.json` 与 `marketplace.json` 对应项的 `name`/`version`/`description` **逐字一致**（改一处必同步另一处）；**插件名 kebab-case**，唯一、小写连字符。

## 二、插件形态
### hook 型（子进程脚本，事件驱动）
- `hooks/hooks.json`（事件 → 脚本配置）+ `hooks/scripts/<name>.sh`。
- command 用 `${CLAUDE_PLUGIN_ROOT}` 可移植路径，**禁**写死绝对路径。
- **Windows 兼容（硬约束）**：
  - hooks.json 引脚本用 shell 形式（`bash "${CLAUDE_PLUGIN_ROOT}/…"` 双引号包路径，加 `"shell": "bash"` + `"onFailure": "continue"`）。
  - 工具事件（PreToolUse / PostToolUse / PostToolUseFailure）matcher 覆盖 Bash 命令的必须带 PowerShell——无 Git Bash 的 Windows 不注册 Bash 工具、只写 `Bash` 永不触发（`repo-hooks-assembly` 机检）；`if` 按工具限定，Bash/PowerShell 拆两组各写各的（防 ZCode 忽略 `if` 时双 handler 重复触发）。
  - 脚本内 bash/python 解释器走解析链（`command -v python3 || python || py` 后逐个 `--version` 探测——WindowsApps 的 `python3.exe` 商店 stub 会让 `command -v` 误命中），**禁**硬编码单名。
  - stdin JSON 的路径反斜杠归一正斜杠再用；mod（TS）侧解释器同链探测、不判平台（无 process 全局）。
  - why 与实例见 `docs/topics/plugin-development-notes.md`「hook/mod 的 Windows 兼容」节。
- **跨工具（ZCode 兼容，硬约束）**：
  - hook 事件只用两边共有的 `PostToolUse` / `SessionStart` / `Stop` / `PreToolUse`（门禁） / `PostToolUseFailure` / `UserPromptSubmit`（后两个 ADR-20261117 起纳入，vendored 双文档证实同名同形；ZCode 另有 PermissionRequest；deny 用 `permissionDecision` JSON，两边协议同形）。
  - 例外：`PreCompact` 仅 Claude Code 有（ZCode 无此事件，hook 自然不触发）——只允许承载不阻塞主链路的兜底注入/拦截（如交接兜底），禁把关键路径建在其上（ADR-20261123，自交接族谱 D2）。
  - ZCode 自动读同一 `hooks/hooks.json`、stdin 保留 Claude snake_case alias（`tool_input.file_path` / `stop_hook_active` / `cwd`）、输出同 `hookSpecificOutput.additionalContext`、注入兼容变量 `${CLAUDE_PLUGIN_ROOT}`（规范见 `docs/references/zcode-plugins/hooks.md`）。
  - **ZCode 的 PostToolUse 无 exit 2 反馈语义**：红线降级为 `additionalContext` + exit 0（Claude Code 侧保持 exit 2 + stderr），两边共用同一检查引擎。
  - ZCode 侧需用户开 `~/.zcode/cli/config.json` 的 `hooks.enabled: true`；`mod` 型进程内 hook 仅 Claude Code，ZCode 不适用，README 标注降级。
  - Stop 收尾复查 / PreToolUse 门禁 / FAILURE_MODE 开关的机制与裁定见 `docs/topics/hook-reliability-and-gates.md`。
- **lint 规则约定**：
  - 规则实现与文档收编独立仓 **nexusops-rules-cli**（Node/TS，`nexusops-rules` CLI）——本仓只留 hook 装配（hooks.json + 薄启动器，shell 只留解释器解析，不承载检测逻辑）与消费索引（`docs/references/lint-rules.md` 指向 CLI）。
  - 新增规则在 CLI 仓走「skill 文档化 → 实现 + 规则文档 + 测试 → 消费侧登记」；定位用 `nexusops-rules list / explain <规则ID>`；规则 ID 全局唯一 `<stack>-<规则名>`。
  - **不重复 L2 工具链**：格式化/通用 lint 归项目 Gate（prettier/ruff/checkstyle/eslint），hook 只做项目约定或 L2 快速投影；度量（crapper/mutator/dryer）归 `autotest:quality-metrics`（L3 周期跑）。
- 失败静默见第六节。

### skill 型（LLM 语义任务）
- `skills/<skill-name>/SKILL.md` 的 frontmatter：
  - `name`
  - `description`（三人称 + 强触发短语 + 关键用例前置；`description` 1–1024 字符，与 `when_to_use` 合计 ≤1,536；不写工作流总结——agent 会照描述跳过正文；不堆长负向清单，详细边界放正文/`when_to_use`；不设固定字符 KPI）
  - `argument-hint`（可选；只写「命令后跟一段什么描述」的人话示例，如 `<需求描述，如：做认证管理>`；**禁**写开关语法/选项清单——调用是「命令 + 一段描述」，选项由模型分析后经 AskUserQuestion 问）
  - `allowed-tools`
- **可见性**：方法论/规范/背景知识类设 `user-invocable: false`（藏 `/` 菜单、Claude 自动加载）；实操动作类留默认可 `/` 调。判据——用户会主动敲 `/` 的留可调，Claude 写代码时该自动引用的藏。
- **skill 不自带知识副本**：涉及项目规则的任务只写流程指令，规则真相源在项目 `.claude/rules/`。
- 正文对 Claude 写指令（祈使句），不写给用户。

### command 型（手动入口，首选）
- `commands/<name>.md`（frontmatter：`description`/`argument-hint`/`allowed-tools`；文件名即命令名，无 `name`）。仅 `/插件:名` 手动触发；command 不能被 Claude 自动或经 Skill 工具程序化调用——这是它与 skill 的硬边界。**调用形态 = 命令 + 一段描述**：`$ARGUMENTS` 当自由文本理解，**禁** `--flag` 语法；缺项按现状取默认（开工报一句），用户拍板的选项用 AskUserQuestion 问（单次 ≤4 题，超了分多次）。
- **手动入口一律 command 形态**：agile-dev design/director/quick · ainmm initialize/update/reorg/autotest · CRG setup/doctor。需要被 agent/流程加载的方法论与模块仍用 skill（ainmm-knowledge / ainmm-versioning / stack-loading-map 等）。
- **多阶段 command 写 TodoWrite 进度跟踪**：正文开头指导 Claude 开工用 TodoWrite 按各阶段建任务清单（进入置 in_progress、完成置 completed，用户全程看得到进度），`allowed-tools` 带 TodoWrite；单步查询类（status 等）不加。
- **编排 command 交互三件套**：开跑先预告人工决策点（哪些位置要用户拍板，不搞突然袭击）；重操作（fan-out / 覆盖率采集 / 两臂跑批）开工报预估量与耗时；收尾必给「下一步精确命令」（可直接粘贴 + 一行理由）。实践盘点与官方出处见 `docs/topics/command-ux-notes.md`。
- **AskUserQuestion 纪律**：选择题用弹窗、不用聊天文本（单次 ≤4 题，超了分批）；headless / 交互不可用时取默认值并记 open items，不卡死；用户说「你看着办」仍给具体推荐方案要一次显式确认，模糊授权不跳门。
- **command 正文只写本命令**：分工/边界写 description 一句 + 插件 README 一处；正文只留「不做（转交）」重定向句，禁跨入口职责矩阵（反模式二十一）。
- 需要随命令分发的参考文件放插件根 `references/`（命令内以 `../references/<文件>` 引用），不放 `commands/` 子目录（子目录会被解析成命名空间命令）。

### mod 型（进程内事件 hook + 界面，Claude Code v2.1.287+）
- 结构：`hooks/hooks.json`（`"modules": ["./register.ts"]`，可与 settings hooks 的 `hooks` 键共存）+ `hooks/register.ts`（`export function register(on)`，纯函数导出供测试）+ `tests/*.test.ts`。
- **observe 型 hook 必须 `next(e)` 直通 + `.catch` fail-open**；全程 try/catch、UI 状态静默清理，禁阻塞事件链。
- 遥测 hook 必须 `{ to: 'collector' }` matcher（不加 validate 不过）。
- `$` 只能传给**模块顶层**声明的函数（validate 硬约束）。
- README 注明版本基线（CLI v2.1.287+ / Desktop v2.1.286+ / VS Code 扩展 v2.1.299+；旧版本忽略 `modules` 静默降级）。**ZCode 无进程内 mod 能力**——mod 功能仅 Claude Code 可用，README 标注该侧降级（skill/hook 部分不受影响）。
- **范式与坑见 `docs/topics/mod-development-notes.md`（开发前必读）**。

### CLI 型与选型判据（工具能力，默认形态）
- 插件提供的是「连某工具/服务读写」的能力（MySQL/Docker/浏览器/组件知识）→ **skill 指令直接调标准 CLI，不写包装脚本**（`mysql` / `docker` / `curl` / `antd` / `chrome-devtools` AI 本来就会用），**不注册常驻 MCP server**。
- **前置检查（硬约束）**：skill 运行前先 `command -v <tool>`；缺失就把安装命令给用户（集中登记在根 `PREREQUISITES.md`），不静默跳过、不伪造结果。
- **零常驻进程**：agent 经 Bash 按需调用；连接信息从项目 `project.local.yaml` 读，不进仓库。
- **MCP 例外只有项目级 opt-in**：CRG 图谱读取端经项目 `.mcp.json` 按需配置（`.mcp.json.example` 用标准命令 `uvx`，不写绝对路径）；**禁**插件级 `.mcp.json` / `plugin.json` `mcpServers` 给每个会话强拉常驻进程。
- 需要 MCP 形态的用户按上游文档自行在项目 `.mcp.json` 配置，插件 README 指路，不代配。

选型判据：

- 模式匹配 / bash 能做 → hook 型；**纯手动入口（用户敲 `/` 触发、无需模型自动调）→ command 型**；LLM 理解规则/语义、需被 agent/流程加载 → skill 型；**工具/服务读写能力 → CLI 型**（skill + `scripts/`，不注册 MCP）；**进程内事件处理 / 界面呈现 / 交互确认 / skill 展开遥测**（现有形态做不到的）→ mod 型；兼有则混合（skill 为主 + hook 兜底）。
- **禁**插件自带常驻 MCP server（唯一例外：项目级 opt-in 的 CRG 读取端）；**禁**npm 包式结构（package.json/rollup 那是 MCP server 型；mod 型只配纯 tsconfig.json 供编辑器检查）。

## 三、第三方开源 skill 收录
- **一个第三方 skill = 一个独立插件**（`plugins/<上游skill名>/`），**禁**塞进既有自研插件；`skills/` 内**禁混装自研内容**（上游同步整目录替换会冲掉）。
- **例外**：同仓库 skill 家族**全家收录**用 `skills_root: true` + `upstream_path` 指向含全部 skill 的目录（上游新增自动带上）；只收个别仍一插件一 skill。
- **数据收录形态**：上游是**非 skill** 的数据/资产库（如风格卡库）时，`target` 字段声明插件内落点目录（如 `presets/`）——update 只整目录替换该处，自研 skill/README 在插件层不受影响；配套 `exclude`（glob 剔除无用文件）与 `flatten_files`（子目录单文件上提为 `<子目录名>.<扩展名>`）同为声明的机械变换，update/diff 两侧对称应用。其余红线（原样/禁手改/署名）同样适用。裁定见 `docs/decisions/adr-20261117-vendor-governance.md`。
- **收录 = 整目录原样拷贝，内容禁改**（SKILL.md 正文/references/data/脚本逻辑：禁改写、删减、翻译、顺手优化）。
- **配置适配只走两条道**：①机械替换（路径改写、frontmatter 加行）声明在 `upstream.json` 的 `replacements`（update 自动重放）；②其余适配放**插件层**（plugin.json / 插件 README / 插件级 hooks）。**禁**手改 skill 目录内文件又不登记。
- **可见性配置由用户指定**：默认保持上游原样，**禁**自作主张加 `user-invocable` 等字段。
- **目录必备 `upstream.json`**：`upstream_repo`/`upstream_ref`/`upstream_path`/`vendored_sha`（**path 级** commit，非仓库 HEAD）/`vendored_date`/`mirror`/`copy_extra`（LICENSE 必收）/`replacements`。
- **上游同步只用 `scripts/upstream.py`**（check / update / diff；机制见 notes 文档），**禁**手工下载覆盖。
- **更新后同步发版**：bump version + marketplace.json 逐字同步；README 分工说明有变一并改。
- **署名尊重上游**：`plugin.json` 的 `author` 署上游作者（附 URL），**禁**署自己/团队；LICENSE 随目录保留。
- **分工写清楚**：插件 README + plugin.json description 写明管什么、与哪些自研插件分工。

## 四、配置与凭据分离
- **全部项目级**：团队共享 `.claude/settings.json`（`enabledPlugins`/`permissions.allow`，工具自己的权限）；我们自己的配置统一进仓库根 `project.yaml`（共享，入库）/ `project.local.yaml`（机器私有，gitignore）/ `project.example.yaml`（模板），顶层键 `nexusops` 分节。MCP `.mcp.json` / `.mcp.json.example` 与 CRG 等工具原生载体不纳入统一。**禁**用户级自造配置文件。
- 凭据只放项目 `project.local.yaml`（gitignore）或 `userConfig`（仅插件自带 MCP/LSP 时，`sensitive: true` 进安全存储）；**禁**进插件仓库、**禁**落 tracked 项目文件。
- 文档一律占位符，**禁**真实凭据值。
- 配置载体格式与解析全文见 rule `plugin-config.md`（真相源）：hook 配置缺失 / `enabled: false` / 语法错 → 静默退出；工具脚本如实报错。

## 五、失败静默（硬约束）
hook 脚本**绝不阻塞 Claude**：`set -uo pipefail` + `|| true` 兜底 + stderr 重定向 `/dev/null`；配置/凭据缺失、命令失败、超时一律静默 exit 0；curl 加 `--max-time`。

## 六、安装与生效
- **marketplace 注册（机器级）**：`~/.claude/settings.json` 的 `extraKnownMarketplaces`，或项目 `.claude/settings.json`（随项目共享，信任后注册）。
- **插件启用（项目级）**：`.claude/settings.json` 的 `enabledPlugins`，按项目栈裁剪、不全家桶。**带 hook 的插件（hook 型/mod 型）必须项目级启用**——用户级全局启用会让 hook 在所有项目的每次编辑/Bash/Stop 触发，静默 exit 0 不等于零成本；唯一可用户级常开的是 `ainmm`（跨项目观测采集设计如此）。用户级想彻底关闭须显式 `false`（删条目回到 `defaultEnabled: true`），项目级 `true` 覆盖用户级 `false`。
- **committed 声明 ≠ 队友机器已安装**：git 源插件在每台机器上仍需 `claude plugin install <id>@nexusops-plugins --scope project`（项目 settings 的 `true` 只声明启用、不触发拉取）；安装命令随 `PREREQUISITES.md` 交付。
- 插件改动 push 后**必须重启 Claude Code** 才生效；master 必须含最新内容（dev 开发完合 master 再 push）。
## 七、提交规范
- **发版即一次提交**：不拆内容提交与发版提交——内容 + 版本 + `CHANGELOG.md` 同一提交。先 `git add` 内容，再跑 `bash scripts/release.sh --patch|--minor|--major <插件...> --message "<提交信息>"`（自动 bump/同步 marketplace/提交/生成 CHANGELOG 并 amend）；收录插件不手工发版；`CHANGELOG.md` 不手写。commit 中文 + conventional-commits（`feat`/`fix`/`docs`/`chore`）。
- **原生 AI 署名放行**（工具自加的 `Co-Authored-By` 等是跨工具溯源显示层，裁定见 ADR-20261121）；规则只提醒疑似编造人类身份（`signature-unknown-identity`），**禁**模型编造人名署名。
- 本仓 git hooks 硬门（`.githooks/` + `core.hooksPath`，装机见 `PREREQUISITES.md`）：pre-commit 跑 `nexusops-rules commit`（commit / signature / security-credential 规则组）+ `repo-lint.py`（repo-* 规则组）+ `scripts/self-lint.sh`（eslint / prettier / ruff）；**CLI 缺失直接拦提交并给装机指引，不放行**。
- commit-msg 跑署名校验 + 注入 `Provenance-Session` 溯源键；post-commit 追加溯源台账 `.claude/logs/provenance/commits.jsonl`（溯源失败静默，政策见 ADR-20261121）；提交前 `nexusops-rules commit` 扫凭据残留为手动兜底（hooks 已自动跑）。
- 自研脚本纪律：语言选型与跨平台硬约束见 `script-conventions.md`；`.mjs` 文件头职责注释 + 导出函数 JSDoc 带 `@param`/`@returns`；hook-log.mjs 等装机复制件一律与 canonical（见文件头声明）逐字一致，改一处必 cp 同步全部（repo-lint repo-hook-log-sync 机检）。
## 红线
- **禁**插件代码/文档/待续清单写真实凭据值（占位符代替）。
- **禁**插件自带常驻 MCP server（插件级 `.mcp.json` / `plugin.json` `mcpServers`）——每个会话一个子进程会拖垮机器；工具能力一律 CLI 型（skill + `scripts/`）。唯一例外：CRG 图谱读取端，经项目 `.mcp.json` 按需 opt-in。
- **禁**用户级自造配置文件（`~/.claude/nexusops.*` 等）；机器私有值与凭据都只放项目 `project.local.yaml`（gitignore）。
- **禁**committed `.mcp.json` / 配置模板写绝对路径或明文凭据（用标准命令 + `project.local.yaml`）。
- **禁**hook command 写死绝对路径（用 `${CLAUDE_PLUGIN_ROOT}`）。
- **禁**hook 脚本阻塞 Claude（失败必须静默 exit 0）。
- **禁**带 hook 的插件（hook 型/mod 型）用户级全局默认启用——装在项目 `.claude/settings.json`，避免 hook 在所有项目触发；唯一例外 `ainmm`（跨项目观测采集）。
- **禁**mod 阻塞事件链——observe 型 `next(e)` 直通；拦截/改写型 `.catch` fail-open。
- **禁**npm 包式结构。
- **禁**通用方法论 skill 读项目本地 `.claude/rules/`（自包含通用，规则进自己 reference；项目专属靠 agent 运行时 Grep）。**例外**：agile-dev 编排入口（command）/agent 读项目 rules 拿机制实例化（存在则读、缺失如实标待确认、不凭记忆；不加载 ainmm-norms 骨架），详见 `known-bad-patterns.md` 反模式一例外条款。
- **禁**把需要模型自动/流程加载的方法论或模块做成 command（command 不可被模型自动或经 Skill 工具程序化调用）；纯手动入口一律 command 形态（调用简单），不新增 `disable-model-invocation` 的入口 skill。
- **禁**skill（含 references）反向引用消费它的 agent/插件命令——引用方向单向 agent → skill；分工说明只放插件 README / plugin.json description（例外：跨插件协作契约 reference 与观测事实陈述）。
- **禁**agent/command 裸名引用 skill 或绕开自家收录版引外部源——一律完整 `插件名:skill名`；已收录同源用自家版；未收录外部 skill 只作可选增强，MANDATORY 依赖先收录再引用。
- **禁**frontmatter 列表用内联数组。
- **禁**删 `plugins/<name>/` 不同步清 marketplace 注册项。
- **禁**插件文案写来源归属句——「提炼自 XX」整句删（项目名与「团队实践」泛化都不要，删除不是换词）；项目文档锚点、条件逻辑绑定项目专属库名同禁（锚点指自家插件/skill，团队 base 库用泛称）；外部开源/官方文档借鉴只在 README 保留引用（尊重开源）；环境配置示例不受限（known-bad-patterns 反模式十二）。
- **禁**文档索引层堆料——根 README 插件列表与 marketplace.json description 只写一句话说明（是什么 → 管什么 → 分工边界，≤150 字），组件/配置/规则明细沉插件 README；表格只做索引（单格 10 秒读不完即 monster cell），流程性内容用列表不用表格（known-bad-patterns 反模式十七）。
- **禁**`.claude/rules/` 单文件无节制膨胀——rules 会话**全量自动加载**，单文件目标 ≤150 行；完整反例/判例/清单下沉 `.claude/pitfalls/`（按需读），rules 只留红线精选 + 索引与触发句（已知实例：`known-bad-patterns.md` 红线层 + `pitfalls/plugin-authoring-pitfalls.md` 完整判例）。
- **禁**第三方收录插件手改上游内容或手工下载覆盖（只走 upstream.py + replacements）。
- **禁**模型编造人类身份署名（原生工具自署放行，溯源政策见 ADR-20261121）。
## Checklist（新增/改动插件时）
- [ ] 插件在 `plugins/<name>/` 下，kebab-case；三处同步（目录 / marketplace.json / 根 README）。
- [ ] `plugin.json` 齐全且 JSON 合法；形态文件齐（hook 型 hooks.json、command 型 commands/<name>.md、skill 型 SKILL.md、mod 型 modules + register.ts）。
- [ ] 动过任一清单的提交前跑 `python3 scripts/manifest-check.py`（版本号按 name 定位条目改，禁盲替换字符串）。
- [ ] 动过插件脚本（.mjs/.py/.sh）或 `.githooks/`：跑 `python3 scripts/repo-lint.py`（repo-process-artifact / repo-git-hooks-active / repo-hook-log-sync / repo-component-reference-target 等 repo-* 规则组）+ `bash scripts/self-lint.sh`（eslint / prettier --check / ruff check+format）；hook-log 复制件改动与 guardian canonical 逐字同步后提交。
- [ ] 动过 `docs/` 知识文档的提交前跑 `nexusops-rules docs index --check` 与 `nexusops-rules docs check`（ERROR 零命中）。
  - `docs-*` 规则组版本门槛：基础规则需 CLI ≥ 2.1.0、docs-file-link 需 ≥ 2.3.0、docs-story-status-field / docs-story-constraint-table 需 ≥ 2.8.0、docs-spec-metadata / docs-spec-decision-id 需 ≥ 2.11.0、docs-spec-mirror-layout 需 ≥ 2.12.0、docs-tombstone / docs-deprecated-word 需 ≥ 2.14.0、docs-header-schema 等需 ≥ 2.16.0。
  - 或直接跑 `bash scripts/verify.sh` 总检（一致性 + 测试 + 脚本语法/跨平台扫描 + 官方插件校验；`--changed` 只验变更插件，`--skip-official` 跳过官方 CLI）。
- [ ] `claude plugin validate plugins/<name>` 通过（manifest schema/组件路径/严格对象未知键/保留名/hooks 变量引号；与 manifest-check.py 互补；CI 用 `--strict`）。
- [ ] mod 型：`claude plugin test` 全绿 + README 版本基线；observe 型 `next(e)` 直通 + `.catch` fail-open；遥测 hook 带 `{ to: 'collector' }` matcher。
- [ ] 正文过可读性机检：`python3 scripts/repo-lint.py` 的 repo-prose-structure / repo-command-boundary-matrix 零 ERROR、repo-prose-layout 零 WARN（块 ≤300 字、标题不跳级、command 无边界矩阵——反模式二十/二十一）。
- [ ] 纯手动入口用 command 形态（`commands/<name>.md`）；需要模型/流程加载的方法论与模块用 skill；skill 可见性按判据设 `user-invocable`；skill 不反向引用消费方；skill 引用完整 `插件名:skill名`、已收录同源用自家版。
- [ ] lint 规则档位：确定性标准一律 **ERROR 拦截**；WARN 只给「检测本身是启发式、强拦必误报」的规则，误报用作用域/AST/项目配置解决，不靠降档（见 `known-bad-patterns.md` 反模式九）。
- [ ] 新 skill 交付链接线：消费 agent 装配清单（必载/按需+触发判定）+ 纪律类审查门对照；工具/直驱型豁免（见 `known-bad-patterns.md` 反模式十一）。
- [ ] hook command 用 `${CLAUDE_PLUGIN_ROOT}`；hook 失败静默 exit 0；python 解释器按解析链 + `--version` 探测（跳过 WindowsApps stub）；凭据放 `project.local.yaml`、文档占位符；配置缺失/disabled 静默退出。
- [ ] 插件启用按项目级交付：带 hook 插件写项目 `.claude/settings.json`、本机 `claude plugin install --scope project` 补装、安装命令进 `PREREQUISITES.md`；用户级仅 `ainmm`。
- [ ] 工具/服务类插件用 CLI 型（skill 指令直调标准 CLI，不写包装脚本），不注册常驻 MCP；skill 开头有 `command -v <tool>` 前置检查与安装指引（登记 `PREREQUISITES.md`）；MCP 只保留项目级 opt-in 的 CRG；`.mcp.json.example` 用标准命令不写绝对路径。
- [ ] hook 跨工具：事件只用 ZCode 共有的 PostToolUse/SessionStart/Stop；ZCode 侧红线走 additionalContext（exit 2 仅 Claude Code）；mod 型标注仅 Claude Code。
- [ ] lint 规则改动走 CLI 仓流程（实现 + 规则文档 + 测试 + 消费侧登记），本仓只改 hook 装配与 `docs/references/lint-rules.md` 索引；规则 ID 全局唯一 `<stack>-<规则名>`；确定性规则 B，W 仅限启发式。
- [ ] 收录插件（有 upstream.json）：`vendored_sha` path 级；`upstream.py diff <name>` 零差异 + `check <name>` 已是最新；author 署上游 + LICENSE 保留；上游有更新先 `update` 再 bump。
- [ ] 插件文案无项目名关联（来源归属/项目文档锚点/项目专属库名——见 `known-bad-patterns.md` 反模式十二）；插件内容无暂缓/不确定/预研表述（讨论落 `docs/topics/`——见反模式十八）。
### 发布、文案与提交
- [ ] 改根 README 插件列表 / marketplace description 时保持一句话说明（≤150 字）；根 README 表格只做索引不塞明细，流程性内容用列表（见 `known-bad-patterns.md` 反模式十七）。
- [ ] 守 `.claude/rules/` 体量：单文件目标 ≤150 行（常驻自动加载）；超出把完整反例/判例/清单下沉 `.claude/pitfalls/`，rules 留红线 + 索引——下沉的是条件性明细，不是必读操作步骤（反模式十四判据：条件性不是行数）。
- [ ] 插件产出物落点按 `artifact-locations.md`：报告进 `.claude/reports/<插件>/`（整根 gitignore），项目日志进 `.claude/logs/<来源>/`，工作空间与工具原生目录不搬；发版走 `scripts/release.sh`（内容 + 版本 + CHANGELOG 同一提交，收录插件不涉及）。
- [ ] dev 开发完合 master，push 两分支；提交前扫凭据残留；署名只放行工具原生自署（禁编造人类身份）；改动 push 后提醒用户重启 Claude Code 生效。
