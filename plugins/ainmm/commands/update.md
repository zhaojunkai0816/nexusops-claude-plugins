---
description: "AINMM 上下文增量同步与结构重组（手动触发）——项目演进后把漂移、过时、组织散乱的物料幂等对齐：强制迁移 MCP/机器私有配置到项目级标准载体、同步 memory、检测 rules 过时与退役契约对账（旧政策/旧规则 ID/CLI 版本下限）、Self-Improving 学习沉淀效果回写（更新/降权/停用+升维建议）、整理 docs、更新 AGENTS.md（含旧形态 CLAUDE.md 合并退役）、CRG 代码图谱接入对账、体检 ainmm 插件自己的 reference；老项目结构散乱走结构重组模式（扫全貌 → 动作表 → 确认后收敛）。当用户要『更新上下文/同步 memory/整理 rules/学习沉淀对账/经验效果回写/更新 AGENTS.md CLAUDE.md/CRG 接入对账/重组项目文档/整理插件 reference/上下文漂移了/物料过时了/重新组织上下文/重组项目结构/整理老项目/老项目上车/文档太乱/上下文碎片化/重新规划项目结构』时使用。"
argument-hint: "<同步范围，如：只同步 memory；可省略，默认全量>"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, TodoWrite, AskUserQuestion
---

# /ainmm:update —— 上下文增量同步与结构重组

> **Windows 提示**：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行（Windows 无 `python3` 常名）。

项目演进后，上下文物料（memory/rules/docs/AGENTS.md）和 ainmm 插件自己的 reference 都会漂移、过时、组织散乱。本命令 **幂等**增量同步：比对现状只补差、修漂移，已对齐的跳过（不像 `/project:new` 冷启动全量建骨架）。

默认走增量同步；老项目结构散乱、从没初始化过时走**结构重组模式**（读 `references/reorg-mode.md` 执行，完成后回到本模式的收尾）。

**进度跟踪**：开工先用 TodoWrite 按下方各阶段建任务清单——进入某阶段置 in_progress、完成即置 completed，让用户全程看得到进度。

**交互约定**：开跑先预告人工决策点——rules/pitfalls 语义修改前必经用户确认、第 0 步机械迁移直接落盘不逐项问；收尾必给「下一步精确命令」（默认 `/ainmm:eval` 评效果——update 只管保鲜，可直接粘贴 + 一行理由）。

## 输入解析（不设参数语法）

把 `$ARGUMENTS` 当自由文本理解，不解析开关：

- **范围**：用户点名类别（如「只同步 memory」「先看 docs」）就只扫这些；没说按全量。
- **只看报告**：用户说「先看报告/别改」时只出清单不写盘；否则按各步纪律落盘。
- **语义评审**：用户要求或变更面大时提议做；没说默认不做。
- 类别或是否写盘说不清 → AskUserQuestion 问一次（单次最多 4 题，超了分多次问）。

## 不做（转交）

- 首次冷启动建上下文骨架 → `/project:new`；本命令只做已初始化项目的增量同步或结构重组。
- 文档生命周期治理 → `/ainmm:curate`。
- harness 效果评估 → `/ainmm:eval`。

## 三类文件区分（不互搬，避免反模式一）

| 类别 | 位置 | 性质 | update 怎么维护 |
| --- | --- | --- | --- |
| **消费者项目上下文** | 项目根 `AGENTS.md`/`MEMORY.md`/`PREREQUISITES.md`/`docs`、项目 `.claude/memory/` | 项目自己真实在用 | 漂移检测 + 修正 |
| **消费者项目机制 rules** | 项目 `.claude/rules/`（verification-gates/collaboration-contract/known-bad-patterns 红线精选 + versioning 按形态选装）+ `.claude/pitfalls/`（各栈完整陷阱清单） | 项目自己真实在用 | 增量同步：加新/移除过时/合并重复，**修改前用户确认**（rules + pitfalls 都是项目真相源） |
| **ainmm 插件自带 reference** | `plugins/ainmm/skills/*/SKILL.md` + 各 skill `references/`（含编排入口 update/eval）+ README | 跨项目方法论骨架+常见技术栈范例 | 一致性自动修 + 语义只标记 |

**红线**：插件 reference 不复制全文当项目 rules；项目 rules 不被 update 自动改语义。

## 0. 强制迁移：MCP 与机器私有配置（每次 update 必跑，不询问）

本仓库已统一为「项目级配置、零常驻 MCP、单配置文件」形态。每次 update 先执行本步（用户说「只看不动」时只报告不写盘），**不依赖历史遗留信号**：

1. **移除退役 MCP 条目**：读 `.mcp.json` / `.mcp.json.example`，删除 `mcpServers` 下的 `antd` / `docker` / `mysql` / `yuque` / `chrome-devtools`（antd/docker/mysql 已改 CLI 型；chrome-devtools 默认不启用、插件层不再注册 MCP；yuque 插件已删除，条目留着只会起无效进程）。**保留** `code-review-graph` 与其他自定义 server；JSON round-trip 校验失败还原不落盘。
2. **CRG MCP command 去绝对路径**：`mcpServers.code-review-graph.command` 改为 `uvx`；本机 `.mcp.json` 若必须用绝对路径，保持本地不提交，`.mcp.json.example` 必须写 `uvx`。
3. **旧机器私有配置 → `project.local.yaml`**：项目根旧 `workspace.local` / `workspace.example` / `workspace.local.example` / 旧 `project.local.yaml`（KEY=value），或旧 `.claude/settings.local.json` 的 `env` 里有**我们约定的 KEY**（`MYSQL_*`、`CRG_UVX_PATH`、项目私有 KEY）→ 解析后合并进 `project.local.yaml` 的 `nexusops.env`（已有 KEY 不覆盖，冲突列清单）。
   - **旧版带组织前缀的生成 KEY 去前缀改名**：`<旧前缀>_REPO_<仓库名大写>` → `REPO_<仓库名大写>`，并同步改生成物里的引用。
   - **`DOC_AUTHOR`（含带前缀变体）已废弃** → 从 `project.local.yaml` / `project.example.yaml` 删除并清理生成物引用。
   - 工具自有 KEY（`NEXUSOPS_RULES_BIN`、`CRG_UVX_PATH` 等）原样保留。
   - 删除 `workspace.*` 与旧 `project.local.yaml`；Claude 的 `.claude/settings.local.json` 只保留它自己的权限条目（移除我们塞进去的 env）；`.gitignore` 补 `project.local.yaml`。
4. **生成/刷新模板与配置**：`project.example.yaml`（`nexusops.env` 只放 KEY + 空值/占位符，禁真实值）与 `.mcp.json.example`（CRG command `uvx`）写 git 可见位置；项目若有旧 `.claude/nexusops-plugins.yaml` / `.claude/ainmm-knowledge.yaml` → 分别迁移到 `project.yaml` 的 `nexusops.rules` / `nexusops.knowledge` 后删旧文件；`.gitignore` 排除 `project.local.yaml`、`.mcp.json`。
   - **MCP 本地 ↔ 模板对账**：本地 `.mcp.json`（gitignore）的 server 名与 command 形态 ↔ `.mcp.json.example`——example 只放标准命令与占位符（禁真实凭据/绝对路径）；本地多出的 server 团队需要则补占位符版，不需要则保持省略并在 README 说明。
5. **文档引用迁移**：项目 AGENTS.md / docs / rules / pitfalls 里 `workspace.local` / 旧 `project.local.yaml` 机械改为 `project.local.yaml`，`workspace.example` 改为 `project.example.yaml`，`.claude/settings.local.json` 的 env 引用改为 `project.local.yaml`；绝对路径引用按「路径漂移」节改相对或 KEY。
6. **输出**：列「删除的 MCP 条目 / 迁移的 KEY / 改写的文档引用 / 保留项」。本步是机械迁移，**直接落盘并列清单**，不逐项询问；用户说只看不动时同样只看不动。

## 1. 扫现状（按用户点名的类别，未点名则全量；收集漂移证据）

按类别收集漂移证据：

## 1.1 memory

**位置约定**（统一标准，漂移即错位）：
- **本地个人工作记忆**：正文 `.claude/memory/<name>.md`（一条一文件，frontmatter: name/description/metadata.type）+ 索引仓库根 `MEMORY.md`——**两者 gitignore，不进 git、不团队共享**（个人工作态才进 memory；团队级知识落 rules/pitfalls/docs，不进 memory）。
- `.gitignore` 须含 `.claude/memory/` 与 `MEMORY.md` 两行（缺即漂移，机械补）。
- **不写全局** `~/.claude/projects/.../memory/`（那是 harness 默认，本项目收在项目目录内，同样只在本机）。
- 约定真相源：项目 `AGENTS.md`「记忆」段（`/project:new` 生成），不在此复制。

**漂移检测**：
- **gitignore 缺行**：未排除 `.claude/memory/` / `MEMORY.md` → 机械补两行（自动修）。
- **团队知识误入 memory**：memory 条目实为团队级知识（知识库准入三判据命中）→ 列迁移清单（确认后搬归属载体——known-bad-patterns/pitfalls/docs ADR/domain 等，memory 留 reference 指针或删）。
- **位置漂移**：`MEMORY.md` 在 `.claude/memory/` 下而非仓库根 → 识别为漂移，建议迁移（根 `MEMORY.md` 索引 + `.claude/memory/` 正文）。
- **旧目录残留**：`.claude/agent-memory/` 等其他 memory 目录名存在（尤其空目录或未进 `.gitignore`）→ 列清单迁移到 `.claude/memory/` 后删除；空目录可直接删。
- **frontmatter 缺失**：正文缺 name/description/metadata.type 任一 → 标记补齐。
- **索引↔正文对账**：
  - 孤儿正文：`.claude/memory/` 有文件但根 `MEMORY.md` 索引无对应行 → 标记补索引或删正文。
  - 悬空索引：根 `MEMORY.md` 指向不存在的 `.claude/memory/<name>.md` → 标记删索引行或补正文。
- **过时 memory**：memory 是 point-in-time 观察，引用 `file:line` / 运行时行为前先核对当前代码；对象轴走 `nexusops-knowledge freshness`（确定性——条目引用源文件在条目落定后改过即 possibly_stale，memory 为 gitignore 例外显式纳入），命中项先核对当前代码再处置：过时则修正或删除（不保留"已知错误"的历史 memory），同步根 `MEMORY.md` 索引。

**修正动作**：补 frontmatter、修正/合并/删孤儿、位置漂移迁移、索引对账、`.gitignore` 补行、团队知识误入迁移（确认后）。

## 1.2 self-improving（学习沉淀效果回写）

沉淀不是写完就结束——学习类条目（memory 学习事件 + rules/pitfalls 反例）按三态对账。判据见本插件 `ainmm:ainmm-self-improving` skill 的 [SKILL.md](../skills/ainmm-self-improving/SKILL.md) §7，**不在此复制**。

**漂移检测**：
- **停用（过时）**：条目引用的 `file:line`/命令/路径已变（Grep 当前代码核对）→ 以现状为准修正或删除，同步索引。
- **降权（存疑）**：条目曾被命中但用户再次纠正/不适用 → 标注存疑并修订 description 边界（**不直接删**——失败本身是知识）。
- **两型升维建议**：同类沉淀出现 ≥3 次仍未升维 → 列升维候选——**知识型**提炼进 rules 自动加载层（known-bad-patterns 红线 / verification-gates 检查项）；**操作型**（重复多步流程）按选型固化项目 skill（`.claude/skills/`，语义流程）或 hook（`.claude/settings.json`，确定性检查），判定跨项目通用的提议进 nexusops-plugins 插件库（skill 形态为主，只提议 + 迁移草稿）。
- **outcome 存疑候选**：观测台账 outcome 事件（self-improving 收尾自报，1.70.0+）按 disputed 判据（failure ≥2 且 success=0 且跨 ≥2 会话）命中的知识/skill → 并入三态对账清单（降权/停用候选，用户确认后落盘；observe 只列清单，报告侧见 `ainmm:ainmm-observation` §4B）。
- **固化效果对账**：项目 `.claude/skills/` 里升维固化的 skill——grep 全局观测台账 `~/.nexusops/observation/events.log` 的 skill 事件拿触发证据，同类任务仍次次手写不走 → 修 description 触发词/范围或降级回 memory。
- **固化草稿期转正对账**：`disable-model-invocation: true` 的固化 skill（草稿区，见 `ainmm:ainmm-self-improving` §5 两区制）——grep 台账拿显式调用证据：同类任务验证有效 → 提议转正（去 flag，用户确认后生效区）；草稿期零调用零需要 → 提议撤回（降级回 memory 条目，不占 skill 位）。
- **效果体检指路**：对账中发现高成本零证据的 harness 资产（rules 常驻字节大 / 项目 skill 长期零触发）→ 建议用户跑 `/ainmm:eval` 做受控效果评估（两臂 Δ / 代理信号）；本命令不做效果实验，只管保鲜对账。

**修正动作**：三态处置 + 升维建议全部**列清单用户确认后落盘**（沿 rules 确认红线）；索引对账随 memory 类走。

## 1.3 rules

**增量同步原则**：rules 是项目自定真相源，update **可以加减但修改前必须与用户确认**（不自动改、不臆造）。

- 扫 `.claude/rules/*.md`（无该目录则跳过该类）。
- **过时检测**：判每条是否仍指向项目现状存在的东西——靠 **Grep 当前代码**核对（如 rule 提到某类名，Grep 项目确认该类还在；rule 提到某命令，确认构建配置还在用），**不读 rules 内容当通用知识**。疑似过时项标出让用户确认移除。
- **政策反转对账**：规则内容仍写已退役口径（如旧署名禁令、旧版本模型）不走本节，统一按 §1.16 退役契约对账处理——Grep 代码证不了政策，别把「引用还在」当「规定还对」。
- **新增检测**：探索代码库发现新踩坑/新约定未被 rules/pitfalls 覆盖（如新增了技术栈、新出现的陷阱模式），整理成候选条目，**与用户确认后新增**（陷阱尤其需要：随代码演进出新陷阱；新陷阱进对应栈的 `.claude/pitfalls/<stack>-pitfalls.md`，若是致命红线才同时提进 `.claude/rules/known-bad-patterns.md`）。
- **重复检测**：先跑 `nexusops-insight harness --root <项目根> --format json` 拿确定性清单（逐字 / 近重复 / 概念簇 / 跨 skill / 孤儿 / 路径噪音），再按 `ainmm:ainmm-norms` 的 `references/context-layering.md` 判读并提议：同域复述删副本改指针；跨域副本补 `投影：canonical=<路径>`；场景规则可加 `paths`；提交 / 凭据 / 发版 / 安全保持常驻。清单交用户确认后落盘。
- **体量分层对账**：`.claude/rules/*.md` 会话**全量自动加载**——单文件目标 ≤150 行（`known-bad-patterns.md` 硬上限 150）。超限或明显堆料 → 提议把完整陷阱/判例下沉 `.claude/pitfalls/<stack>-pitfalls.md`，rules 只留红线精选 + 索引与触发句（分层规则见 `ainmm:ainmm-norms` 的 `references/pitfalls-layout.md`，不在此复制）；用户确认后执行。
- **形态漂移**（版本模块）：无 `.claude/rules/versioning.md` 但项目出现版本化交付信号（新增 `CHANGELOG.md` / 已有发版提交 `chore(release): vX.Y.Z` / deploy 发版流水线 / 多模块版本依赖）→ 提议补装版本模块（rule + `version-gate.sh` 薄入口 + pre-commit 版本行，判定同 `ainmm:ainmm-init` 2.5）；已装但项目停发版/纯文档化 → 提议退场。两向都要用户确认。
- **版本规范内容升级（历史机制）**：已装 `.claude/rules/versioning.md` 的项目，Grep 规则内容判断是否仍是旧「人决定」模型——出现「AI 禁改版本字段 / 人只拍板何时发 / AI 不单独发版」或缺少「AI 直接决定 / version plan / 存量模式」→ 标为内容过期，**提议按 `project:version-management` 最新骨架改写版本纪律段与 AI 纪律段**（保留项目填实现状：当前版本号/模块布局/发版命令；补「发版模式」字段），用户确认后落盘。旧模型项目同时提示切到 `nexusops-plugins version plan`（发版推导）。
- **发版模式对账（历史机制）**：已装版本模块的项目看 `scripts/version-gate.sh` 的 `MODE`——可集中发版（有流水线，或无脚本但采用 Unreleased 累积 + 发布点统一发版）→ `MODE=freeze`；仅纯手工逐笔交付（每笔改动必须立即独立发版）→ `MODE=bump`。装错（可集中发版却 bump，版本号会变成提交计数器）→ 提议改 `MODE=freeze`；纯手工逐笔却 freeze → 改 `MODE=bump`；Maven 字面布局补 `POM_SYNC=1`。两向都要用户确认。
- **协作契约形态对账**：项目 `.claude/rules/collaboration-contract.md` ↔ `ainmm:ainmm-norms` 的 references/collaboration-contract.md 最新模板——缺新增条目（如「委派型任务：待确认点决策收账」§3.1）→ 提议补行（用户确认后落盘；只补缺失条目，不改项目特化内容——项目版是运行时真相源，模板只作补丁比对，不整体替换）。
- **所有加减改动修改前与用户确认**——update 提议，用户认可才落盘；不自动改、不臆造。

## 1.4 crg（CRG 接入对账）

**适用前提**：`.claude/code-review-graph.yaml` 存在（已接入）或 `ainmm:ainmm-init` 步骤 3 的 CRG 信号命中（如 `.mcp.json` 有条目）；两者皆无则跳过该类（未接入项目，update 只在有图谱诉求时提议接入，不主动推销）。

**五面对账**：
- **yaml ↔ 工作区**：`.claude/code-review-graph.yaml` 的 `repos`/`repo_root` vs 实际 sibling git 仓清单（多出新 sibling 仓未入配置 → 提议补，用户确认；配置里的仓目录已不存在 → 提议移除，用户确认）。**形态对账**：单 git 仓（含 monorepo）应 `single`（repo_root=仓根，不按模块拆库）；根非 git 仓 + sibling 独立子仓才 `multi`——配置形态与实际布局不符 → 提议改，用户确认。
- **图谱已建**：每仓 `<repo>/.code-review-graph/graph.db` 存在且 >0 字节（缺 → 该仓没 build，`register` 过≠建过图）。
- **hook 已装**：每仓 `.git/hooks/post-commit` 存在且可执行。
- **MCP 条目**：`.mcp.json` 有 `mcpServers.code-review-graph` 且 **command 是 `uvx`**（或本机绝对路径，强制迁移第 2 步会改前者；`.mcp.json.example` 必须写 `uvx`）；`.gitignore` 排除 `.mcp.json`。
- **AGENTS.md「代码探索」段在位**：接入项目 AGENTS.md 应含该段（缺 → 机械补，模板见 `ainmm:ainmm-norms` 的 references/context-template.md「代码探索」段）；`.claude/code-review-graph.yaml` 的 `repo_root`/`repos` 与实际仓清单一致（新仓入配置后 yaml 补行；仓外参考仓路径在 `project.local.yaml` 的 KEY）。
  - **存量 rule 迁移**：`.claude/rules/code-exploration.md` 存在（旧版产物）→ 提议迁移——repo_root 速查并进 yaml、原则并进 AGENTS.md 段后删除文件（`.gitignore` 对应行一并清），用户确认后执行。

**修正动作**：

- 注册/建图/hook 类漂移 → 按 `code-review-graph:code-review-graph` skill「接入自理」幂等补差，或指引用户跑 `/code-review-graph:setup`（一键补齐；已就绪仓会全量重 build）。
- yaml/.mcp.json/example/AGENTS.md 段的补改 → **用户确认后落盘**（沿 rules 确认红线）。
- AGENTS.md 代码探索段与 yaml 速查机械同步可自动修（同 docs 落点对账待遇）。
- 存量 `.claude/rules/code-exploration.md` 迁移确认后执行。

## 1.5 docs：结构与内容形态对账

- 扫 `docs/` 下**项目自身文档**（排除 .gitignore 排除的第三方参考目录——如 `docs/superpowers/`/`docs/claude/` 等参考素材）。
- 有无孤儿（无引用的孤立文档）、有无 `docs/README.md` 目录表与知识地图。
- 补 `docs/README.md` 目录表与知识地图（引用 `ainmm:ainmm-norms` 的 `references/context-template.md` 的 docs/README.md 段，**不复制**）。
- **docs/README 职责对账**：`docs/README.md` 是唯一入口，只写定位/使用方式、目录表、知识地图、跨目录全局约定；发现逐文件手抄清单、生成索引段、单目录手册、状态跟踪 → 删除清单或收敛到详情文件，不逐目录建 README。
- **生成索引清理**：根 `docs/README.md` 或目录 README 存在 `## 索引` 生成段 → 展示条目后删除；`requirements/README.md` 的状态台账不删。

### 1.5.1 文档落点与知识结构对账

- **`.gitkeep` 占位对账**（机械项，自动修）：`docs/`、`requirements/`、`.autotest-loop/` 下目录**当前实际有 git 可见文件**（工作区存在的已跟踪文件，或未忽略的未跟踪文件）时，残留的 `.gitkeep` 占位删除；**空目录、只剩空子目录、只剩被 ignore 文件（如 coverage.db）、索引里有但工作区已删的文件，一律保留占位**（删了目录会从 git 消失）。ainmm 插件 hook 在 SessionStart/Stop 已自动兜底，此处对存量一次性清账。
- **文档落点对账**：AGENTS.md「目录结构」段的目录清单与 `docs/` 实际结构对账——新增目录但 AGENTS.md 没更新、或 AGENTS.md 列的目录在 `docs/` 不存在 → 漂移，用扫到的实际结构更新 AGENTS.md 对应段（机械同步，可自动修）。需求流组的落点约定（requirements/spec/backlog 各放什么，AGENTS.md「目录结构」段敏捷形态补丁）额外对 epic/feature 对账。
  - **知识目录漂移**：新出现某类知识目录（需求流 `docs/requirements/` 等 / 业务知识 `docs/domain/` `docs/decisions/` 等）→ 项目形态在长出新知识域，提议补齐对应知识结构（按规范结构对账，偏差项提议迁移 `/ainmm:update` 的结构重组模式，用户确认后落盘；需求流补 AGENTS.md 落点约定补丁）；代码已有 `debt-` 标记或架构评审/质量度量持续产债务而项目无 `docs/debt/` → 提议补技术债台账。
  - **术语表提议**：`docs/domain/` 已有多篇业务文档但无 `glossary.md` → 提议建术语表（懒填充不预填；每词条一小节——定义段 + 「别这么用」清单；规约见 `ainmm:ainmm-knowledge` 结构 reference 的 `domain/` 目录说明，audit 免深度契约）。
  - **知识保鲜对账**（已确认业务知识目录）：docs/README 知识地图与实际目录一致性；挂保鲜协议（frontmatter `source_files`/`anchor_commit`）的文档跑 `nexusops-knowledge docs drift --format json`（项目根执行）拿确定性清单（直接命中/间接影响/锚点问题/未纳管），命中 → 提示人工复核，确认态保护照旧不自动改写（协议与工具见 `ainmm:ainmm-knowledge` 的「保鲜与废弃」节）。
  - **未挂协议**的知识文档 → 提示纳管（补 source_files/anchor_commit）；对象轴新鲜度跑 `nexusops-knowledge freshness`（确定性）——引用源文件最后 git 提交晚于条目日期（+1 天缓冲）即 possibly_stale，gitignore 参考目录自动剔除，判据不可得如实标 unknown 不猜；命中提示人工复核，不自动改写（口径见 `ainmm:ainmm-knowledge` 的「保鲜与废弃」节）。
  - **技术债台账对账**（存在 `docs/debt/`）：复审日期已过的 open/接受条目 → 提示复审；标 repaid/已关闭仍留详情文件、无验证证据 → 提示核验后删。
  - 代码级条目的 `debt-` 标记与详情文件不一对一（有标记无文件/有文件无标记）→ 提示补登或删标记。
  - 条目只有一句话/编号、缺固定小节（成因与取舍/影响/偿还/证据）→ 提示补全；近期有架构评审/质量度量产出而台账长期未动 → 提示同步捕获（判据见 `ainmm:ainmm-knowledge` 的「保鲜」节）。
  - **ADR 序号制迁移**：`docs/decisions/adr-<序号>-*.md` 序数编号命名 → 提议改 `adr-YYYYMMDD-<slug>.md`（日期取文头决策日，缺则取 git 首次提交日），同步改标题序号与互链。
  - **topic 日期前缀迁移**：`docs/topics/*.md` 缺 `YYYYMMDD-` 前缀 → 提议改 `YYYYMMDD-<slug>.md`（日期取 frontmatter `confirmed` / `date`，缺则取 git 首次提交日），同步改 `name` 与引用它的链接。
  - **`design/` 目录退役迁移**：`docs/design/` 存在（旧结构产物）→ 提议迁移（用户确认）：机制/子系统详设 → `docs/architecture/<子系统>/<主题>.md`、前端呈现物 → `docs/ui/`，数字/序号前缀文件名一并改内容语义命名；清空后删目录，AGENTS.md 目录段与 docs/README 目录表同步。
  - **`ops/`、`infrastructure/` 目录退役迁移**：`docs/ops/` 或 `docs/infrastructure/` 存在 → 提议迁移（用户确认）：拓扑/中间件机制/发布机制设计 → `docs/architecture/<子系统>/<主题>.md`；操作步骤 → `docs/sop/<流程>.md`；选型理由 → `docs/decisions/`；配置键/默认值表 → 删除读源；故障记录 → `docs/troubleshooting/`；清空后删目录，AGENTS.md 目录段与 docs/README 目录表同步。
  - **SOP 形成与保鲜对账**（存在 `docs/sop/` 或 `docs/troubleshooting/`）：`last_verified` 超期且相关工具/版本已变 → 提示复核；同根因案例第 2 次复现且无 SOP → 提议形成 SOP（判据见 `ainmm:ainmm-knowledge` 的 SOP 形成节）；SOP 步骤与脚本双写 → 提议瘦身为脚本入口 + 确认点；流程消失或被脚本/skill 完全接管 → 提示删除或并入。
  - **执行清单误放迁移**：`docs/` 知识目录里出现任务清单/开发顺序/排期类文档（如 `docs/architecture/10-dev-order.md`）→ 提议迁仓库根 `TODO.md`（勾选制工作文件）并从知识目录删除，对应链接同步移除。
  - **派生镜像瘦身**：`docs/services/` 与存量 `docs/data-model/` 里出现字段表 / 端点清单 / 错误码对照 / 列字典 → 提议瘦身（用户确认）：保留行为语义、对外承诺、数据架构决策，删除可推导清单；清单直接读代码 / DDL / OpenAPI，**不生成替代文档**。存量 `docs/data-model/`：数据架构设计并入 `architecture/<子系统>/`，字段字典 / DDL 读模型代码 / 迁移脚本，清空后删目录。
  - **`services/` 承诺与清单分离**：出现模块/类落点清单或新旧仓映射 → 模块边界迁 `docs/architecture/` 或 `.claude/rules/`，新旧映射迁重构工作空间/ADR；端点/字段/错误码表直接删读 OpenAPI；目录只保留行为语义与对外承诺。
  - **旧版落点索引迁移（旧版 initialize 产物）**：`docs/ainmm-docs-contents.md` 或 `.claude/rules/docs-convention.md` 存在 → 提议迁移（核对 AGENTS.md 目录段补丁在位、缺行按 `ainmm:ainmm-knowledge` 补，然后删除旧文件——落点约定真相源唯一化为 AGENTS.md 目录段），用户确认后迁移。

### 1.5.2 子项目 README 对账

- **子项目 README 对账**：`web/README.md` / `autotest/README.md` 等子项目 README 的「开发规范 / 详见」段——指向已退役载体（如 `CLAUDE.md`）、旧 skill 名、旧组件库名 → 列清单改现行载体；相对链接按子包根解析，指向不存在的文件即断链。
- **版本与栈对账**：README 写的环境要求 / 技术栈版本 ↔ `package.json` / 锁文件 / 构建文件 / `PREREQUISITES.md`——如 README 写 Node 18 但锁文件与清单已是 24，改现状，不保留过期下限。

### 1.5.3 需求资产单源对账

`docs/requirements/`、`docs/spec/` 存在时，跑 `nexusops-insight harness` 的 `requirements-duplicate` / `spec-duplicate` 拿确定性清单，按两层单源收敛：

- `_index.md` ↔ `_feature.md` / story 重复：按项目模型收敛——无 `_feature.md` 时 feature 级规则只留 epic `_index.md`；有 `_feature.md` 时 `_index.md` 只留索引/状态/指针、规则留 `_feature.md`；story 一律引用，不重抄。
- `_baseline.md` ↔ story 重复：共享内容只留基线，story 改引用基线节锚点；机械样板（覆盖矩阵说明 / 基线文头 / 机械契约说明）移到 `docs/spec/README.md`，基线只留一行指针。
- ≥3 个基线共用同一段样板：按上一项下沉 README，删除各基线副本。

## 1.6 docs：知识保鲜与复盘对账

- 标记孤儿，不删第三方参考目录。
- **结构合规对账**：`docs/` 出现规范外顶层自造目录/错位文件/非规范命名 → 列迁移清单提议归拢进规范目录（本命令的结构重组模式执行），用户确认后迁移；不沿用自造结构做增量治理。
- **知识文档文头对账**（建议级，只提示不拦）：
  - 文头元数据（三键信封：`name`/`description`/`metadata`；`metadata` 按类型带 `type`/`status`/`originSessionId`/`confirmed`，`sop/` 另必填 `owner` 与 `last_verified`；状态用固定英文枚举）缺失或不完整 → 提示补（通用字段规约「可选但推荐」，ADR 决策人 / sop 负责人为必填，判据见 `ainmm:ainmm-knowledge` 的文头元数据节，不在此复制；同一字段 frontmatter 与 blockquote 两处重复 → 提示去重）。
  - 来源/关联指向 `.claude/specs/`、`.claude/todo/`、`.claude/plans/` 等 gitignore 过程产物 → 提示改指 ADR / `docs/` 长期文档（读者 clone 后不可见，链接即死链）。
  - `状态: deprecated` 的文档仍被 `docs/README.md` 目录表/知识地图或别的文档当有效引用 → 提示复核（改废弃指针 / 移出目录表 / 人工确认删除），**不自动删**。
  - `docs/flows/*.md` 缺文头「校准状态」（`设计稿`｜`已校准（<日期>）`）→ 提示补；`docs/spec/**/story-*.md` 缺反向 story 链接 → 提示补。
  - `docs/spec/` 根下平铺、只按 `feature-<kebab>/` 一层分组或任一非 `epic-<kebab>/feature-<kebab>/` 层级 → 提示按镜像目录迁移（story 同名，`feature-*.md` 改 `_baseline.md`，判据见 requirements-lifecycle §五/§十；跑 `nexusops-knowledge docs check --rule docs-spec-mirror-layout`）。
  - epic `_index.md` 的 `metadata.status` 缺失或用旧词（目标模型 / tobe / 草稿 / 评审中 / 已确认）→ 提议按 `planned / in_progress / implemented` 归一（按代码实际判，判据见 `product-design:product-design-method` 的 requirements-lifecycle 第七节）。

## 1.7 docs：文头、标识符与 spec 对账

- **标识符对账**（真相源是 `product-design:product-design-method` 的 requirements-lifecycle 第十二节，不在此复制规则）：story 文头缺 `id:` 或非 `<域>-<NNN>` 形态；正文出现裸序号（`AC5` / `R1` / 裸 `INV-N` / `ADR-0007` 短号）；ADR 文头缺同串 ID（`id: ADR-YYYYMMDD-<slug>` 或 `**ID**：…`）→ **列清单提议渐进迁移**，不自动改（语义层；存量迁移不强制一次改完，迁移前保持原样）。
  - 代码注释 / 测试用例 / OpenAPI 侧的 ID 引用不归 update（编码与审查门负责），update 只在文档侧定义缺失时列清单。
- **字段约束表对账**（真相源 requirements-lifecycle §二 / §十，不在此复制规则）：`planned` / `in_progress` epic 下，涉及输入、数据写入或状态流转的 story 缺字段约束表，或 `spec/` 字段卡片重抄了必填 / 长度 / 唯一 / 默认值 → **列清单提议补表或改为引用 `R<n>`**（语义层，用户确认）。补表取值必须产品侧确认，**不从代码反向抄**；确认不了的标 `[约束待确认]` 并列进 epic `_index.md`。`implemented` 的 epic 默认不动。
- **spec 决策 ID 对账**（真相源 requirements-lifecycle §五 / §十二 / §十三 + `product-design:product-design-method` 的 `requirements-lifecycle`，不在此复制规则；先跑 `nexusops-knowledge docs check --rule docs-spec-metadata --rule docs-spec-decision-id` 做确定性初筛）：`待实现` / `实现中` epic 的 story 交付设计与 feature 基线，以下即漂移：
  - 一次拍板一条 D（逐条实现规则也编号即泛滥）、非平凡技术决策缺 `D` 编号、同一决策在 story spec 与基线双源定义、引用编号在 docs 侧无定义处、域内 D 编号撞号（各 feature 从 1 重编，同域出现多个 `<DOMAIN>-D1`）、或两层间搬移后被改了号 → **列清单提议补编号 / 改成引用 / 全量重映射**（语义层，用户确认）。
  - **spec 文头对账**：`layer` 缺失或与文件形态不一致、`sources` 不含对应 story（story 层）/ 不足 2 个共享 story（feature 层）、`domain` 缺失导致域级 D 无法对账、决策未用固定四列表行（脚本无法提取）→ 提示补。
  - 代码 / 测试侧引用章节号（`§n.n`）或裸短号（`D-005`，未带 story/域前缀）或指向 `.claude/` 本地过程文件 → 只列清单提示（处置归编码与审查门，update 不改代码）。`implemented` 的 epic 默认不动。
- **spec 目录镜像对账**（真相源 requirements-lifecycle §一 / §五 / §十；跑 `nexusops-knowledge docs check --rule docs-spec-mirror-layout`）：`docs/spec/` 根下平铺、只按 feature 一层分组、目录名非 `epic-<kebab>/feature-<kebab>/`、文件名非 `story-*.md` / `_baseline.md`、story 缺同名需规或 `sources` 缺镜像路径、基线缺镜像 feature 目录 → **列清单提议迁移**。
  - 纯路径迁移不受「已实现 epic 默认不动」限制，文内相对链接（需规、基线、story 互链）同批修正。
- **合并 spec 拆分**：一个平铺 spec 覆盖多个 feature（标题/正文出现多个 `feature-*`）→ 按 feature 拆成各自 `_baseline.md`，共享内容只留一处引用。
- **单 story 基线**：feature 只有 1 个 story 时，feature 级呈现设计并入该 story spec，不建 `_baseline.md`（基线只在 ≥2 story 共享非平凡设计时建）。
- **墓碑句清理**（真相源 = 项目 AGENTS.md「上下文保鲜」段；跑 `nexusops-knowledge docs check --rule docs-tombstone --rule docs-deprecated-word` 做确定性初筛）：living 文档（AGENTS.md / docs/ / README / rules）描述本仓自身演进史而非现状——「已退役 / 已删除 / 已迁移 /（原 X）」式注记 → **直接删句或改写为现状**。
  - 判据：删掉该句后文档仍完整描述现状 → 它是墓碑，没有任何受众——记得旧状态的人有 git，不记得的人被墓碑困惑；合法历史只进 git / `docs/decisions/` ADR / docs 文末状态段。
  - 豁免：ADR 记录裁定取代关系、状态节历史记录、README 来源节归属、外部世界弃用知识（Jackson/Python/Vue 等弃用事实是专家内容，保留）。「已废弃 / 已迁移 / deprecated」宽词命中 → 逐条自查再删留，不全删。

## 1.8 docs：过程产物与语义评审

- **文件名标签**：文件名带日期标签（`2026-11-04-*.md`）→ 与里程碑/版本标签同处理（按内容语义改名；`decisions/` 的 `adr-YYYYMMDD-<slug>.md`、`debt/` 的 `debt-YYYYMMDD-<域>-<3位序号>-<slug>.md`、`review/` 的带日期评审快照是规则例外）。
- **报告产物落点**：`docs/` 出现 AINMM 评估 / 安全审计 / 跑批归档等结论性报告 → 提醒迁 `.claude/reports/<插件>/`，除非团队明确手动共享；`docs/review/` 只收带日期与状态的设计评审快照。
- **旧脚手架空目录**：`.claude/scripts/` 只剩 `.keep`、`.claude/agent-memory/` 等旧目录 → 列清单确认删除；项目脚本统一根 `scripts/`，memory 统一 `.claude/memory/`。
- **过程产物载体对账**（`.claude/` 下，机械项用户确认后执行）：
  - `.claude/todo/` 文件非 `<YYYYMMDD>-<slug>.md`（日期在前；`todo-*.md`、`*-YYYY-MM-DD.md`、带里程碑标签都算漂移）→ 提议改名；已完成/过期的会话 todo → 提示删或并入根 `TODO.md`。
  - `.claude/specs/<specId>/pending.md` 旧形态残留 → 读入并入 `.claude/specs/DECISIONS.md`（按 specId 分组，一条一行）后删除；有交付卡的并入 `.claude/delivery/<id>/DECISIONS.md`。
  - `.claude/specs/decisions.md`（旧小写文件名）→ 改名 `.claude/specs/DECISIONS.md`；条目可按 specId 归入对应交付卡的 `DECISIONS.md`（同一任务只留一处），同步正文引用。
  - `.claude/specs/<specId>/TASKS.md` 有对应交付卡（`.claude/delivery/*/INTENT.md` 的 `task:` 匹配）→ 迁入 `.claude/delivery/<id>/TASKS.md` 并同步正文引用；交付卡内旧小写 `tasks.md` → 改名 `TASKS.md`。
  - `.claude/specs/<specId>/` 下其余旧小写固定名（`test-design.md` / `spec.md` / `plan.md` / `ui-design.md`）→ 同目录改名大写（`TEST-DESIGN.md` / `SPEC.md` / `PLAN.md` / `UI-DESIGN.md`），同步正文引用；`ui-states.json` / `ac-examples.json` 是数据文件不改，`pending.md` 走上一条并入。
  - `.claude/specs/DECISIONS.md` 与 `.claude/delivery/*/DECISIONS.md` 有历史「待你确认」未决条目 → 汇总提给用户（不自动删）；已拍板条目未折进归属载体 → 提示核对。
  - 根 `TODO.md` 存在但 AGENTS.md「目录结构」段没列 → 机械补一行。
- **decisions/ 边界**：`docs/decisions/` 出现任务清单/开发计划（→ 根 `TODO.md`）、状态跟踪（→ 删或折进结论）、业务规则（→ `docs/domain/`）→ 列清单提议迁移；只收写得出背景 + 被否备选的已拍板裁定。
- **语义评审（按需，不默认跑）**：结构检查（`docs check` 的 docs-* 规则组）管「写得对不对」，漂移检测（`docs drift`）管「素材变没变」，语义评审管「说法自相矛盾 / 与裁定相反」——三层各管一段，不互相替代。**只对变更文档做，只列清单不自动改**：
  - 取变更集：`git diff --name-only HEAD -- docs/` 合并未跟踪新文档（`git ls-files --others --exclude-standard -- docs/`）；用户点名路径时以点名为准。
  - 对每篇变更文档读正文 + frontmatter，再 Grep 引用它的文档（文件名 / 标题 / `refs` / `supersedes`）与被它引用的 ADR / rules——**只读一跳，不递归**。
  - 只报四类，每条给 `file:line` + 证据 + 建议动作：**矛盾**（结论与引用的 ADR / rules 相反）、**过期**（`source_files` 已变但正文未同步 / `confirmed` 早于 `anchor_commit`）、**双真相源**（同一事实在两处定义且未一处引用另一处）、**越界**（docs 定义编码规则或需求 ID，真相源应在 rules / requirements）。
  - 只列清单，用户确认后按归口载体落盘（规则进 rules、裁定进 ADR、需求进 requirements）；判不准的标 `unknown`，不硬凑。
  - 不评代码正确性、不替代 `docs check` / `docs drift`；不做多跳引用遍历（知识层只认声明式一跳）。

## 1.9 agents

- 根 `AGENTS.md` 是否存在。
- 技术栈/版本（pom.xml/package.json 等）是否与 AGENTS.md 写的一致 → 不一致即漂移。
- 目录结构是否与当前代码现状一致（Grep/Read 核对）。
- **工作树隔离段在位**：git 项目 AGENTS.md 应含「工作树隔离」段（缺 → 按 `ainmm:ainmm-norms` 的 references/context-template.md「工作树隔离」段机械补，分支名按 `git branch --show-current` 填；非 git 项目不补）；项目 `.claude/settings.json` 缺 `worktree.baseRef: head` → 机械补（已有不覆盖）。
- **monorepo 模块清单对账**：「仓库布局」表行 ↔ 实际模块目录——新模块目录未入表 → 补行（机械同步可自动修）；表列模块已删 → 提议清行（用户确认）；新模块确有独有复杂度 → 问是否补建模块级 `<module>/AGENTS.md`（默认不建，同 `ainmm:ainmm-init`；已存在模块 AGENTS.md 的技术栈/命令漂移按本节同法修，保持 ~30-60 行薄版体量）。
- **禁止事项载体去重**：AGENTS.md「禁止事项」只应留项目特有红线 + 一行指向项目规则的指针；发现这些通用红线在 AGENTS.md 重复 → 提议删副本，只留一处。不做「两边对得上」式同步——两处都自动加载，双写就是双份上下文。
- **载体重复对账**：同一规范事实（版本号/命令/约束）同时出现在 AGENTS.md 与 rules/docs → 按载体分工去重（AGENTS.md 管事实与地图，rules 管机制约束，docs 管细节；只留一处，其他改指针）。判据：删掉其中一处后仍能通过指针到达 → 那处就是重复。
- **修正**：用扫到的当前现状修正 AGENTS.md 过时段落，保持"地图而非手册"体量（~100-200 行）。
- **AGENTS.md 墓碑句**：描述已删/已迁机制的段落与注记（「已退役 / 已迁移 / 原 X」式）→ 删句改写为现状（判据与豁免同 docs 节「墓碑句清理」；模板条款见 `ainmm:ainmm-norms` 的 references/context-template.md「上下文保鲜」段）。

## 1.10 prerequisites

- 项目根 `PREREQUISITES.md` 是否存在（有源码/外部依赖的项目应有；纯文档仓可无 → 不算漂移）。
- **栈运行时对账**：pom.xml / package.json / pyproject.toml / go.mod / lock 文件的版本 ↔ 清单 §2（语言与工程栈）——新增栈、版本升级/降级 → 提议改对应行（用户确认后落盘）。
- **依赖服务对账**：compose / deploy 文件新增或移除服务 ↔ 清单 §6（部署与数据库）→ 提议增删行；远端服务保持「远端」标注。
- **插件 CLI 对账**：项目启用的 CLI 型插件/能力（mysql / docker / playwright-cli / antd / chrome-devtools / CRG）↔ 清单 §1；CRG 接入状态变化（新增/移除）→ 同步 §4（`uv`/`uvx` + `code-review-graph` + pyyaml）。安装命令与插件库根 `PREREQUISITES.md` 对应节对账，插件升级后命令变了 → 提议刷新。
- **提交守卫 CLI 对账**：`nexusops-plugins` 版本下限与规则 ID 统一按 §1.16 退役契约对账处理；清单 §1 缺该行或下限过旧 → 按 §1.16 提议补/改。
- **规则预设对账**：`project.yaml` / `project.local.yaml` 的顶层 `nexusops.preset` ↔ 清单 §1 预设行；旧的 `nexusops.rules.preset` 写法迁到顶层。用 `nexusops-plugins list -f json` 校验可解析，失败按清单安装步骤提示，不静默当未配置。
- **project.local.yaml KEY 对账**：`project.example.yaml` 的 KEY ↔ 清单 §0 的 KEY 索引 → 补缺失 KEY、删已退役 KEY（只列 KEY 与用途，**禁**把实际值写进清单）。
- **AGENTS.md 指针对账**：AGENTS.md「本地开发」段应有一行「环境预装与一键体检：见 `PREREQUISITES.md`」（缺 → 机械补）。
- **旧项目补建**：项目有源码/外部依赖但无 `PREREQUISITES.md` → 按 `ainmm:ainmm-norms` 的 `references/context-template.md`「PREREQUISITES.md 骨架」节生成（同 `ainmm:ainmm-init` 步骤 5，按项目实际裁剪，用户确认后落盘）。
- **修正**：只补缺失/改过时行，不整文件覆盖；清单不写机器私有值、不臆造版本。

## 1.11 claude

- 根 `CLAUDE.md` 默认**不应存在**——`AGENTS.md` 是唯一项目指令真相源：Claude Code ≥v2.1.277 在无 CLAUDE.md 时自动直读 AGENTS.md；`~/.claude/CLAUDE.md` 与 `.claude/rules/` 不参与抢占、照常并行加载（机制 rules 体系不受影响）。
- `CLAUDE.md` 存在即漂移 → **合并退役**（用户确认后执行）：
  - 与 AGENTS.md 重复的内容 → 随文件删除；
  - 独有的**通用**内容 → 并入 AGENTS.md 对应段（地图体量守 ~100-200 行）；
  - 独有的 **Claude Code 专属**指令 → 移 `.claude/rules/<主题>.md`（Claude Code 特有机制位，其他工具不读）；
  - 删除 CLAUDE.md——**不保留任何形态**（@导入版、指向版都不建；旧「markdown 链接指向版」本就从未生效——链接启动时不展开进上下文）。
- **不新建 CLAUDE.md**。

**陷阱**：

- `CLAUDE.local.md` 也会抢占 AGENTS.md 直读——个人本地注记场景建议把「项目说明」设置改为 `claude-md-and-agents-md`（两者兼得），别顺手建 CLAUDE.local.md。
- 直读形态的 AGENTS.md 不触发 InstructionsLoaded hook（本插件产物无此 hook，一般无感）。

## 1.12 observation

观测采集是**插件级**的（≥0.11：`plugins/ainmm/hooks/` → 全局台账 `~/.nexusops/observation/events.log`）。本类查台账健康、旧项目级台账迁移与旧版（≤0.10）项目级脚手架残留：

- **全局台账健康**：`~/.nexusops/observation/events.log`（`NEXUSOPS_OBSERVABILITY_HOME` 可覆盖）存在且有近期数据 → 健康；不存在或长期无新增 → 检查 ainmm 插件是否启用、userConfig 面板是否关了 `AINMM_OBS_ENABLED`、`command -v nexusops-observability` 是否可用（被关闭或 CLI 缺失则如实提示）；超 ~10MB 应已自动轮转（并入当月 `events-<YYYYMM>.log`），归档过大 → 归档提示（不删历史）。
- **旧项目级台账迁移**：项目 `.claude/logs/observation/` 下存在 `events.log*` / `events-*.log` / `detail-*.jsonl` → 提示 `nexusops-observability import --from <项目>/.claude/logs/observation` 一次性迁移（按整行幂等去重；旧文件保留一版回滚）。
- **旧版项目级脚手架残留（重要，残留会双采重复计数）**：项目 `.claude/settings.json` 的 hooks 里有 command 指向 `.claude/observation/scripts/obs-capture.sh` 的条目 → 列出来，**用户确认后移除**（插件级 hook 已接管采集）。
- **settings.json 格式体检**：① `python3 json.loads` 先确认 settings.json 能解析（解析失败即曾被坏 hooks 破坏）；② hooks 条目必须是 `{"matcher", "hooks": [{"type": "command", "command"}]}` 嵌套结构——发现旧版扁平格式（条目带 `"hook"` 单数键）→ 标记失效，**用户确认后修成嵌套结构**（旧版初始化会残留此格式，Claude Code 校验报 `Settings file failed to parse` 且 permissions 全部失效）。
- **旧目录归档提示**：项目存在旧版 `.claude/observation/` 目录（scripts/logs/README，区别于现行全局 `~/.nexusops/observation/` 与旧项目级 `.claude/logs/observation/`）→ 插件已不使用，历史日志含会话痕迹，提示用户自行归档或删除，**不自动删**。
- **Gate0 版本门禁（仅版本模块项目）**：**已启用版本模块的项目**对账 `scripts/version-gate.sh`（未启用版本模块的项目跳过——没装不是漂移）：缺失 → 提示从 `project:version-management` 补拷；`MODE` 与项目发版模式不符 → 提议改写（freeze ↔ bump，见「发版模式对账」）；Maven 字面布局 → `POM_SYNC=1`；脚本与 ainmm 模板比对，模板变了 → 提示重拷（用户确认后覆盖）。
- **提交门禁与署名校验（默认装，与版本模块无关，始终对账）**：`scripts/commit-gate.sh` / `scripts/check-ai-signature.sh` 与 ainmm 模板逐字比对，模板变了 → 提示重拷（用户确认后覆盖）。
  - **hook 内容对账**：根 `.git/hooks` / `core.hooksPath` 与子包 `.husky/`（如 `web/.husky`）都要看。
    - pre-commit 调 `commit-gate.sh`（版本模块项目加 `version-gate.sh`）；commit-msg 调 `check-ai-signature.sh`；缺任一即列漂移。
    - 路径从 hook 执行目录可解析：子包 `.husky` 里写 `bash scripts/version-gate.sh` 会解析到子包内不存在的脚本 → 改 `../scripts/...` 或根相对路径。
    - hook 里出现内联旧署名逻辑、退役规则 ID 或自写校验 → 列清单改接薄入口。
  - **溯源配置对账**：`check-ai-signature.sh` 已装但 `project.yaml` 缺 `nexusops.rules.provenance.enabled: true` → 提议开启（团队共享配置）；post-commit 缺 `check-ai-signature.sh --post-commit` → 提议补（本地台账）。用户明确不要溯源 → 写显式 `enabled: false` 并在 README 说明，不留隐式缺省。
  - **分工边界**：这些项目脚本管「人的提交」；模型侧提交纪律（AI 署名/凭据/debt 台账等）由已装插件 hook 零安装兜住，缺项目脚本 ≠ 模型侧裸奔，不重复装配。

## 1.13 路径漂移（跨 memory / docs / AGENTS.md）

文档正文里引用项目内文件的绝对路径（`/Users/<user>/...` 等本机路径——换机器即死链）→ Grep 扫描并列清单，机械改写为**相对项目根**（可自动修，改前列清单）；仓外参考仓等机器私有信息 → 收口 `project.local.yaml`（`nexusops.env` 分节，gitignore；模板 `project.example.yaml`），正文改引 KEY。

仓库外/环境专属路径不受限（`.mcp.json` command 的 `uvx`、`.claude/code-review-graph.yaml` 的 repo_root、project.local.yaml 本体、CRG `repo_root` 传参、服务器部署路径、sibling 仓机器位置——不入库文件或传参实情，本来就该绝对）。

## 1.14 插件自带 reference 类（plugin-refs）

**只体检 ainmm 自己的文档**，不碰消费者项目文件。体检项：

- **SKILL.md 对账**：`skills/*/SKILL.md`（ainmm-guide/ainmm-norms/ainmm-self-improving/ainmm-observation/ainmm-init/ainmm-knowledge + 编排入口 update/eval/organize/audit/curate；版本管理归 project 插件、不在本插件体检面）的 `description`/「何时读 reference」段与实际 reference 文件对账——引用的 reference 存不存在、描述准不准。
- **编排入口 command 对账**：`commands/update.md`、`commands/eval.md` 的存在性；两者均为手动触发 command（用户 `/` 调用，Claude 不自动调）；被 README 引用一致（新增/更名入口后 update/eval 分工与 README 表要同步）。
- **ainmm-norms 对账**：`skills/ainmm-norms/`（SKILL.md + references/collaboration-contract/pitfalls-layout/context-template/retired-contracts + scripts/check-ai-signature.sh）存在性。
  - 被 `ainmm:ainmm-init`（机制 rules 骨架 + 上下文模板）/ ainmm-guide 提升分支 / README 引用是否一致（新增/移动 skill 后 `ainmm:ainmm-init` 与 README 要同步）。
- **ainmm-init 底稿对账**：`skills/ainmm-init/references/`（verification-gates.md 门禁底稿 + pitfalls/ 陷阱底稿）存在性；被 init 步骤 8 机制 rules 生成流程、ainmm-guide 与 README 引用一致（底稿移动/更名后引用方要同步）。
- **ainmm-self-improving 对账**：`skills/ainmm-self-improving/`（SKILL.md 单文件自包含）存在性；被 collaboration-contract（SOP ②⑧ 钩子）/ AGENTS.md「记忆」段（写入时机）/ update（self-improving 对账类）/ README 引用是否一致（skill 方法论引用一律走 `ainmm:ainmm-self-improving` 命名空间，不复制内容）。
- **版本模块对账（project:version-management）**：项目已装 `.claude/rules/versioning.md` / `scripts/version-gate.sh` 时，按 `project:version-management` 的 references 逐项比对；未启用版本模块的项目跳过（没装不是漂移）。方法论与模板真相源在 project 插件，本命令只做漂移对账，不复制内容。
- **ainmm-observation 对账**：`skills/ainmm-observation/`（SKILL.md 执行口径）、`hooks/hooks.json` 是否全部经 `obs-hook.sh` 调 `nexusops-observability`（全局采集）、`command -v nexusops-observability` 是否可用；被 `ainmm:ainmm-init` / ainmm-guide 评估 reference / README 引用是否一致（改观测架构后 `ainmm:ainmm-init` 的步骤 10 与 README 表要同步）。
- **交叉链接失效**：reference 间 `[x](y.md)` 指向不存在的文件 → 标记/修。
- **README 表格过期**：`plugins/ainmm/README.md` 的 skill/入口表与实际一致（新增/改入口或 skill 后要同步，如 update、ainmm-observation）。
- **来源唯一维护**：来源 URL 只在 README「来源与致谢」一处维护（AINMM 框架 + 淘天《AI Coding 工程化》+ AgentLoop《AI Coding 的观测与科学降本》三个来源），skill/reference 不重复写 URL（避免多处漂移）。
- **体量**：reference >500 行 → 提示拆分（反模式六：SKILL.md <500 行，细节移 reference；reference 同样不宜过长）。

## 1.15 可执行运维入口对账

- 扫 AGENTS.md「本地开发」与 `.claude/rules/verification-gates.md`：常用操作写成裸命令序列（`mvn` / `pnpm` / `uv run` / `pytest` / `docker compose` 等）或只写「记得先 clean」式口头约定 → 列漂移，提议改为脚本入口。
- Gate1/3/4 引用的 `scripts/*.sh` 不存在 → 补薄脚本或改引用；已有自定义脚本只引用、不覆盖。
- 缺入口时先落 `scripts/<动词>.sh`（起服务/构建/检查/测试），Java 构建脚本内置坏桩防护；用户拒绝生成则保留漂移项，不标同步完成。

## 1.16 退役契约对账（政策 / 规则 ID / CLI）

**每次 update 必跑**：旧口径残留会让 AI 继续按已废弃的规则执行，而且不会报错。

- **读登记表**：Read `ainmm:ainmm-norms` 的 [references/retired-contracts.md](../skills/ainmm-norms/references/retired-contracts.md)，按每个契约的旧签名 Grep 项目 living 物料。
  - 扫描面：项目内全部 tracked Markdown（含子项目 README，如 `web/README.md` / `autotest/README.md`）、`.claude/rules/`、`.claude/pitfalls/`、`scripts/`、git hook 与 `.husky/`；不要只扫根 README。
  - 豁免历史与过程载体：`docs/decisions/`、`docs/review/`（带日期评审快照）、`CHANGELOG.md`、文末状态段、`.claude/delivery/`、`.claude/specs/`、`.claude/plans/`、`.claude/todo/`、`.claude/handoff/`；命中只标记不改写。
  - 分组处置：现行文档必修 / `docs/backlog/` 等规划稿可延后 / 历史快照不改。
  - 命中处置：现状描述改现行口径；旧脚本重拷模板或改接薄入口；退役规则 ID / 死豁免删除；判不准标 `unknown` 交用户确认。改项目 rules / AGENTS.md 前仍按 §1.3 红线先确认。
- **项目自有退役契约**：从项目 `AGENTS.md`、`docs/decisions/`、`.claude/delivery/*/DECISIONS.md`、`.claude/specs/DECISIONS.md` 提取已退役/已替换对象（旧组件库、旧目录、旧服务名、旧 skill 名、旧载体链接）。
  - 扫 living 文档与子项目 README 的残留引用；对照 `AGENTS.md` 的现行指针，子项目 README 仍列旧 skill/组件名 → 列清单改现行。
  - 例：旧组件库名仍出现在 spec / rules / `PRODUCT.md`；子项目 README 仍链接已删除的 `CLAUDE.md`。
  - 处置：现行文档改现状或删；规划稿可延后；ADR / 评审快照 / 交付卡不改。
- **规则 ID 对账**：跑 `nexusops-plugins list` 拿当前 ID；扫 `project.yaml` 的 `nexusops.exemptions.ignore[].rule`、`.claude/rules/` 与 hook 参数。
  - `nexusops-plugins explain <ID>` 返回不存在 → 退役 ID 或死引用；删死豁免，改引现行 ID。
- **CLI 版本下限对账**：`nexusops-plugins --version` ↔ 项目 `PREREQUISITES.md` §1 的版本下限。
  - 能力探测：`nexusops-plugins explain signature-unknown-identity`、`nexusops-plugins config nexusops.rules.provenance -f json`（允许空对象）；任一不可用即 CLI 过旧，旧规则可能仍在执行。
  - 清单缺 `nexusops-plugins` 行或下限低于插件当前要求 → 提议补/改（用户确认）。
- **输出**：列「旧口径命中文件 / 退役规则 ID / CLI 版本差」三类清单，处置项逐条确认。

## 1.17 项目骨架漂移（条件）

- 项目有构建文件 / `.scaffold.json` / 前端部件，但骨架与团队标准漂移（依赖 / 脚本 / 配置缺失或落后）→ 按 `project:project-scaffold` 的「二、对账」节对账，三分类处置（缺→补 / 漂→问 / 按需→跳），用户确认后补齐；不覆盖项目自有配置。

## 2. 列漂移清单

先输出「发现什么过时/错位/孤儿/失效链接」，用户说只看报告则到此为止不写盘。

## 3. 修正（默认写盘）

处置分三档：**自动修** = 机械一致性，直接写；**确认后落盘** = 动语义或项目真相源，逐项问；**只列清单** = 规范语义供人工定，不改。

**消费者项目**

- **memory**（自动修）：补 frontmatter、索引↔正文对账、合并/删孤儿、`.gitignore` 补 `.claude/memory/`+`MEMORY.md` 两行；位置漂移迁到统一约定——根 `MEMORY.md` 索引 + `.claude/memory/` 正文；团队知识误入 memory 的迁移确认后执行。
- **rules**（确认后落盘）：新增 / 移除过时 / 合并重复，每项先问；协作契约缺模板新增条目（如「委派型任务：待确认点决策收账」）一并提议补行。rules 是项目自定真相源，update 只提议。**版本机制升级**：已装版本模块的项目——`.claude/rules/versioning.md` 旧「人决定」内容按最新骨架改写、`scripts/version-gate.sh` 的 `MODE` 按发版模式切换（freeze ↔ bump）与 pre-commit 行同步，均经用户确认后落盘。
- **self-improving**（确认后落盘）：三态处置（有效保留 / 存疑修订 / 过时清理）+ 两型升维建议（知识进 rules / 操作固化 skill·hook；选型见 `ainmm:ainmm-self-improving` SKILL.md §5）。
- **docs**：
  - **自动修**：补 docs/README 目录表与索引、标记孤儿（不删第三方参考目录）；AGENTS.md 目录段按实际结构对账；文档正文里的绝对路径改写为相对项目根（先列清单，环境专属路径不动）；根 `TODO.md` 存在时 AGENTS.md 目录段补一行；**过期 `.gitkeep` 清理**（判据见上「`.gitkeep` 占位对账」——空目录/ignore-only 一律保留，机械项，ainmm hook 日常已自动兜底）。
  - **确认后落盘**：文档形态漂移（通用项目长出需求流目录）→ 补 AGENTS.md 落点约定补丁（不产 rules 薄索引）；落点约定缺 flows 行 → 按 `ainmm:ainmm-knowledge` 结构 reference「需求流目录」节补丁补；缺知识库准入判据行 → 按 `ainmm:ainmm-knowledge` 补；存量 `docs/ainmm-docs-contents.md` / `.claude/rules/docs-convention.md` 迁移合并（真相源唯一化 AGENTS.md）。
    - story ID / 裸编号 / ADR 短号 → 按第十二节列渐进迁移清单（**文件名承载 ID**——`story-<域>-<NNN>` 如 `story-todo-001`：改名为语义简短标识，frontmatter `id:` 不变，同步索引与正文链接，代码注释里的文档路径引用改指稳定 ID）。
    - `.claude/todo/` 命名与过期清理、`specs/<specId>/pending.md` 并入对应交付卡 `DECISIONS.md` 或 `.claude/specs/DECISIONS.md`；`.claude/specs/` 旧小写固定名（`decisions.md` / `tasks.md` / `test-design.md` / `spec.md` / `plan.md` / `ui-design.md`）→ 改名大写；`decisions/` 误放 → 载体分流迁移。
  - **只列清单**：知识库过程态污染（「待确认」/ 批次计划 / 调研基线 / flows 欠校准 / 单体大杂烩 / 里程碑命名）→ 退役处置清单；文头元数据行缺失、deprecated 仍被当有效引用、flows 缺校准状态、spec 缺反向 story 链接、epic 旧状态词 → 提示补，不改语义。
- **agents**（自动修）：用当前现状修正 AGENTS.md 过时段落（技术栈 / 目录 / 约定漂移），保持「地图而非手册」；与 rules/docs 重复的规范事实改为指针，只留一处。
- **claude**（确认后删）：CLAUDE.md 合并退役——独有通用内容并入 AGENTS.md、Claude Code 专属移 `.claude/rules/`，然后删文件。不新建、不保留任何形态。
- **crg**（列清单 + 指引）：漂移项按 `code-review-graph:code-review-graph` skill「接入自理」幂等补差，或指引用户跑 `/code-review-graph:setup`（一键补齐；逐仓增量修走手册 skill「接入自理」）；`.mcp.json` / example / 配置 yaml 的补改随强制迁移第 2/4 步落盘，其余确认后落盘。
- **observation**（确认后执行）：旧版项目级观测 hooks 条目移除（双采会重复计数；改 settings.json 前确认）；台账归档只提示，不删历史。

**插件 reference（只体检 ainmm 自己的文档）**

- 自动修机械项：失效交叉链接、README 表格过期、SKILL.md「何时读 reference」与实际文件对账、AINMM 出处标注统一。
- 语义内容漂移只列清单，不改——规范语义人工定。

## 4. 输出

列改动清单（改了/新建了/建议人工确认了哪些）+ 提示下一步：

```
改了：强制迁移（删 MCP 条目 3 个 / CRG command 去绝对路径 / workspace.local 3 个 KEY 并入 project.local.yaml）、memory 索引对账（补 2 条/删 1 孤儿）、AGENTS.md 技术栈段、README 表格
收敛：CLAUDE.md 已合并退役（独有内容并入 AGENTS.md/rules 后删除，如有）
建议人工确认：.claude/rules/verification-gates.md 的 Gate3 命令可能过时（项目已换构建工具）/ 缺测试作用域（受影响集命令 + 全量触发条件）
体检建议：官方 /doctor prompt-audit 一把审 AGENTS.md + .claude/rules/ + memory 的冗余与冲突；/context 的 Memory files 列表可核指令加载现状（AGENTS.md 与 rules 是否都在）

下一步：跑 /ainmm:ainmm-guide 让 AI 重新评估成熟度（看同步后分数变化）。
```

## 自检（update 执行后）

**对用户怎么说**：先说结论（哪些物料已同步、哪些需要你确认），再按类别给变更清单，最后列未处理项与下一步；用户可见文本不出现内部代号（规则 ID、脚本名、环境变量），需要指代时换成结果语言。

- [ ] 强制迁移（第 0 步）：退役 MCP 条目（antd/docker/mysql/yuque/chrome-devtools）已删、CRG command 已改 `uvx`、`workspace.local` 已并入 `project.local.yaml`、`.example` 模板与 `.gitignore` 已补；保留项已列清单。
- [ ] memory：位置统一（根 `MEMORY.md` + `.claude/memory/` 正文）、frontmatter 齐、索引对账、`.gitignore` 两行在位、团队知识误入已列迁移清单。
- [ ] self-improving：学习沉淀三态对账（停用/降权）与升维建议均已列清单用户确认。
- [ ] rules：过时项移除/新陷阱新增/重复合并，每项都已用户确认落盘；版本模块形态漂移与历史机制升级已对账（补装/退场/旧「人决定」规范改写/发版模式门禁切换均经确认）；协作契约缺新增条目已对账；体量分层已对账（单文件超 150 行已提议下沉 `.claude/pitfalls/`）；**verification-gates 测试作用域对账**：Gate3/Gate4 缺受影响集命令或全量触发条件时，列「建议人工确认」补（不自动改语义）。
- [ ] 可执行运维入口：常用操作有脚本入口、AGENTS.md/rules 无裸命令序列、Gate 引用的脚本存在；缺脚本项已列漂移（用户拒绝生成的不标完成）。
- [ ] docs：`README.md` 有目录表与知识地图、无生成索引段、无孤儿（或已标记）、AGENTS.md 目录段与实际结构对账（或已修）、文档形态漂移已对账；过期 `.gitkeep` 已清（空目录/ignore-only 的占位按判据保留）。
  - 技术债台账复审/关闭证据/`debt-` 代码标记对账已提示（有 `debt/` 时）。
  - **对象轴新鲜度已跑**（`nexusops-knowledge freshness`）：possibly_stale / unknown 分组已列出、命中项提示人工复核未自动改写。
  - **做了语义评审时**：变更文档已与引用方/ADR/rules 做一跳对照，矛盾/过期/双真相源/越界 findings 已列清单且未自动改。
- [ ] 文头/标识符：文头元数据行、deprecated 引用、flows 校准状态、spec `sources` 与镜像路径对应、epic 状态词已提示；story ID / 裸编号 / ADR 短号已列渐进迁移清单。
  - **字段约束表对账已列清单**（涉输入 story 缺表 / spec 重抄取值，取值未从代码抄）。
  - **spec 决策 ID 对账已列清单**（缺 D 编号 / story spec 与基线双源定义 / 域内撞号 / 章节号或裸短号引用 / 引用悬空 / 搬移改号；spec 文头 layer/sources/domain 与决策表格式）。
  - 文件名日期标签已处理；`.claude/todo/` 命名、`specs/pending.md` 旧形态、根 `TODO.md` AGENTS.md 行已对账；`decisions/` 边界误放已列清单。
- [ ] agents：AGENTS.md 过时段已修正、与当前代码一致；禁止事项只留项目特有红线 + rules 指针，跨载体重复杂条目已列为去重项。
- [ ] claude：项目指令单真相源 = AGENTS.md（CLAUDE.md 已删 / 已收敛为 @AGENTS.md 导入 + 专属段 / 本就不存在，三者任一）。
- [ ] observation：台账健康（或已提示缺失/被关闭原因）、旧版项目级观测 hooks 已移除（或已标记）、settings.json hooks 嵌套格式（扁平格式已修或已标记）、已启用版本模块项目的 scripts/version-gate.sh 已装/与模板一致且 MODE 正确（未启用版本模块≠漂移）、提交门禁与署名校验脚本始终与模板一致且 hook 接薄入口、溯源配置与 post-commit 台账已对账。
- [ ] 退役契约：旧签名与项目自有退役对象扫过全部 living Markdown（含子项目 README）、旧脚本/hook、退役规则 ID 与 `nexusops-plugins` CLI 版本下限；现行文档已处置，ADR / review / delivery 等历史载体豁免。
- [ ] 旧脚手架残留：`.claude/scripts/` 只剩 `.keep`、`.claude/agent-memory/` 等旧目录已列清单；`docs/` 下结论性报告已提示迁 `.claude/reports/<插件>/`。
- [ ] plugin-refs：交叉链接有效、README 表格同步（含 ainmm-observation）、出处统一（AINMM + 淘天两 URL）、无 >500 行 reference。

## 红线

- **强制迁移是机械项，直接落盘并列清单**——MCP 条目移除、CRG command 去绝对路径、workspace.local → project.local.yaml、模板/.gitignore 补齐，不适用「rules 修改需确认」红线；改动前用户要只看报告时先给报告。
- **改项目 `.claude/rules/` 前必须用户确认**——可加新/移除过时/合并重复，但每项修改前与用户确认才落盘，不自动改、不臆造。rules 是项目自定真相源，update 只提议。
- **不改插件 reference 的规范语义**——只修机械一致性（链接/表格/标注/体量提示）。语义漂移列清单让人工定。
- **不改源码**——只维护上下文物料。
- **语义评审只提议不自动改**：语义评审的 findings 全列清单交用户确认；业务意图回源已确认知识（`confirmed`），不从代码反推；不做多跳引用遍历（知识层只认声明式一跳，结构查询归 CRG）。
- **不删第三方 docs/ 目录**（.gitignore 排除的）。
- **失败不阻塞**：扫不到就跳过、留建议，不报错中断。
