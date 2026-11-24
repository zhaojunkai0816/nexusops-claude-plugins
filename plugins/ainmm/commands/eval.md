---
description: AINMM 项目 harness 效果评估入口（手动触发，update 的姊妹——update 管过时没、eval 管有没有用）。盘点项目 AGENTS.md / .claude/rules/ / 项目 skills / 挂载插件的成本与证据，分层取证：skills 与带 evals 的插件跑 plugin eval 两臂真 Δ（with 挂载 vs without 裸跑），rules 用代理信号（成本×使用×陈旧×违反复发，高嫌疑提议临时下线对照）+ skill 静态质量门，出分级处置建议（保留/修 description/精简/合并下线候选），提议-确认不自动改。当用户要「评估 harness、rules 有没有用、skill 有没有用、该不该下线、harness 体检、上下文成本优化、跑 eval、看 Δ、对比裸跑基线」时使用。不要用于：漂移/过时对账（用 /ainmm:update）、skill 使用频率观测（用 ainmm:ainmm-observation）、需求开发。
argument-hint: "<评估范围，如：只评 skills；可省略，默认全量>"
allowed-tools: Read, Glob, Grep, Bash, TodoWrite, AskUserQuestion
---

# /ainmm:eval —— 项目 harness 效果评估（有没有用）

> **Windows 提示**：文中 `python3` 命令按 `python3 → python → py` 择一执行；解释器先用 `command -v` + `--version` 探测，跳过 WindowsApps 商店 stub。

项目 harness 的**效果体检**入口。与 `/ainmm:update` 的分工：update 管保鲜（内容过时没、引用漂移没），eval 管效果（每件 harness 资产**挂上去有没有用、值不值它的上下文成本**）——建议先跑 update 清陈旧，再跑 eval 评效果（陈旧资产先清，效果评估不被历史包袱污染）。本命令**只做编排与判读**：跑批调标准 CLI、汇总出确定性数字、按口径给处置建议；机制原理与 case 写作纪律的真相源在插件仓 `docs/topics/skill-eval-notes.md`（消费者项目无此文档时按本文件内联纪律执行）。

**进度跟踪**：开工先用 TodoWrite 按下方各阶段建任务清单——进入某阶段置 in_progress、完成即置 completed，让用户全程看得到进度。

**交互约定**：处置建议全走提议-确认（本命令不自动删改）；收尾必给「下一步精确命令」（按用户确认的处置项给对应动作，无处置给下月复评建议，可直接粘贴 + 一行理由）。

## 输入解析（不设参数语法）

把 `$ARGUMENTS` 当自由文本理解，不解析开关：

- **范围**：用户说「只评 skills / 只看 rules」就只评该面；没说按全量体检。
- **汇总既有结果**：用户说「看上次跑批结果」时只汇总不重跑（有 `job.json` 先看 `summary` 拿各插件完成度，failed 插件提示补跑）。
- **模型 / 成本上限**：默认按下方命令示例（sonnet-5 被测、haiku 4.5 判官、单次上限 5 美元）；用户指定按其指定。
- 范围说不清 → AskUserQuestion 问一次（单次最多 4 题，超了分多次问）。

## 定位与边界

- **做**：盘点 harness 资产（AGENTS.md / `.claude/rules/` / 项目 `.claude/skills/` / 挂载插件）→ 分层取证 → 分级处置建议 → 用户确认后落地改动。
- **不做**：不重复 update 的保鲜对账（陈旧只标记引用 update）；不自动删改任何文件（处置全走提议-确认）；不评生产代码。
- **证据分层（如实标注，不硬凑）**：skills 类可得**真 Δ**（两臂对照）；rules 类**没有真 A/B**（plugin eval 沙箱刻意排除项目配置），只用代理信号——这是机制边界不是偷懒，报告里如实写。

## 前置检查（缺失如实报，不静默降级）

1. 项目有 harness 资产（**发现式，以项目现状为准**，不假设 initialize 布局——没跑过 initialize、用别家约定的项目照样评）：AGENTS.md / CLAUDE.md / `.claude/rules/*.md` / `.claude/skills/*/SKILL.md` / 跨工具文件（`.cursor/rules/`、`.github/copilot-instructions.md` 等）任一存在；全无 → 如实报「无 harness 可评」。
2. 跑两臂需 claude ≥ 2.1.269、git ≥ 2.31（`claude --version` 探测；低了该维度标「跑不了」，其余维度照做）。
3. 观测台账 `~/.claude/observation/events.log` 存在性探测（使用证据来源；没有 → 使用维度标「无数据」）。
4. 成本预期告知：约 `cases × runs × 2` 次子进程 run；单 case 两臂 3 runs 实测约 14 分钟 / $1（sonnet-5 被测 + haiku-4.5 judge）。

## 1. 发现式盘点与成本（确定性，先做；以项目实际存在的文件为准，不假设任何布局）

- 扫项目实际存在的上下文承载文件，分四面：
  - **Claude 常驻面**（每会话无条件进上下文）：AGENTS.md 与 CLAUDE.md（**并存即标「双真相源重复」**——同内容两份是纯成本）、无 `paths` 的 `.claude/rules/*.md`。逐文件字符/行数与总量以 `harness-hygiene.py` 的 `metrics.always_loaded` 为准，不手算。
  - **Claude 条件面**（命中文件才进上下文）：带 `paths` 的 `.claude/rules/*.md`，按触发路径列出；不计入常驻成本，但计入维护面。
  - **Claude 按需面**（触发才进上下文）：`.claude/skills/*/SKILL.md`（行数 + description 长度 + references 体量）。
  - **跨工具面**（存在才列；不进 Claude 会话成本账，但占维护成本）：`.cursor/rules/`、`.windsurfrules`、`.clinerules`、`.github/copilot-instructions.md`、`.zcode/` 等——与 Claude 面内容重复的标「多工具重复维护」。
- 挂载插件清单（`claude plugin list` 或 installed_plugins.json）。
- 出**成本榜**：常驻面按「字节 × 暴露会话数」（观测台账有 harness 快照用实测会话数，无则按字节排）；按需面按潜在体积排（成本模型不同，分开列）。

## 2. 保鲜衔接（不重复 update）

- 引用失活检查只做**标记**：rules/AGENTS.md 引用的文件/命令/路径已不存在的，列进「先跑 `/ainmm:update`」清单；不在此修。

## 3. 使用证据（观测台账）

- 项目 skills：grep 台账 `skill-prompt`/`skill`/`skill-read` 行（`ainmm:ainmm-self-improving` §7 固化效果对账同款口径）——用过几次、哪些零触发。
- 项目 rules：**无使用信号**（自动加载没有触发事件）——如实标「只有成本证据，效果靠代理信号」。
- 台账缺该维度数据 → 标「无数据」，不推断。

## 4. 效果证据（能跑两臂的跑两臂）

- **项目 skills（真 Δ）**：skills 目录可作 skills-dir 插件跑 `claude plugin eval`；**前提是有 eval 用例**——没有就先按「case 写作纪律」（下节）给存量 skill 起草用例（1 正例 + 1 反例起步），用户确认用例后再跑批。缺用例又不想先写 → 该 skill 标「暂无 Δ 数据」。
- **挂载插件（真 Δ）**：插件自带 `evals/` 的按名跑；没带的标「无 Δ 数据，维护归插件仓」（消费者项目不代写插件用例）。
- 跑批口径（pin 模型是可比性前提；建议后台跑不阻塞对话；多插件逐个跑）：

```bash
mkdir -p .claude/reports/ainmm/eval/<name> && claude plugin eval <插件名或路径> --trust-plugin \
  --json .claude/reports/ainmm/eval/<name>/$(date +%Y-%m-%dT%H-%M-%S).json \
  --model claude-sonnet-5 --judge-model claude-haiku-4-5 \
  --no-publish --max-cost-usd 5
```

- **结果归档约定**：JSON 落 `.claude/reports/ainmm/eval/<插件名>/<时间戳>.json`（中央归档按插件分目录，gitignore）；`plugins/<name>/evals/results/<时间戳>/report.html` 跑完一并归档同目录；`evals/results/` 只当临时产物目录。
- **跑批账本（可续跑）**：跑批开始先建账本——`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/job-ledger.py" init --file .claude/reports/ainmm/eval/<name>/job.json --id eval-<name> --kind eval-run --baseline "$(git rev-parse --short HEAD)" --item <插件名>`（逐插件登记）。
  - 每插件跑前 `item … claim <插件名>`、跑完（含退出码 1 的正常判定语义与 partial）`complete`、进程级失败（超时/崩溃/成本中断）`fail --reason`。
  - 中断重跑只做账本未完成项（`pending` 清单），已烧完的 batch 不重复——`--max-cost-usd` 是单次闸，账本是跨次闸。
- **退出码 1 ≠ 失败**：默认 `--threshold 1.0` 偏严（要求逐 run 全过）——判处置看 Δ 不看退出码；退出码 2（partial）如实报原因。
- **判别力预检**：两臂都满分（天花板效应）= case 测不出差异——加难 case 或收紧判据后重测，Δ=0 不可归因为「skill 无用」。
- 汇总（数字只出自脚本，不手算）：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/eval-report.py" .claude/reports/ainmm/eval/<name>/<时间戳>.json
```

`${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位 `**/ainmm/scripts/eval-report.py`。

- **项目 rules / AGENTS.md 段（代理信号，无真 A/B）**：五根信号交叉——成本超线（`metrics.always_loaded` 总量与单文件居前）、陈旧（步骤 2）、**违反复发**（`.claude/memory/` 的 correction/refuted 事件同类问题复发 = 规则没生效，措辞或删）、零证据长库龄、**载体卫生**（4.5 扫描：逐字 / 近重复 / 概念簇 / 跨 skill / 孤儿）。**高嫌疑**（成本高 + 零证据 + 无复发数据可查）→ 提议**临时下线对照**：下线窗口内同类 correction/返工率对比，样本 <20 会话不下结论——提议-确认后由用户安排窗口，不自动动文件。

## 4.5 载体卫生扫描（确定性，必跑）

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/harness-hygiene.py" --root <项目根> [--format json] [--only <规则ID,...>]
```

命中类型与读法：

- `always-loaded-duplicate`：同一行在 AGENTS.md 与 rules（或两个 rules）逐字重复——纯常驻成本，按载体分工删一处改指针。
- `always-loaded-near-duplicate`：归一化后近似重复的长行（改写式复述）——同样删一处改指针；两条都保留说明其中一条是投影，按 [`context-layering.md`](../skills/ainmm-norms/references/context-layering.md) 声明 canonical。
- `always-loaded-concept-duplicate`：同一概念簇（发版 / 静默 / 配置载体 / 产出落点）在多个常驻文件各有实质段落——先确认是否同域复述；是则收敛到唯一载体。
- `cross-skill-duplicate`：同一长行出现在 ≥3 个 skill / command / agent——跨角色样板段，优先抽到共享 reference 或改成指针；canonical 项目规范指针句豁免。
- `pointer-orphan`：`docs/` 知识文档没有从 AGENTS / rules / README / docs 索引可达的入链——常驻层指针缺失，补一行入口或确认该文档该删。
- `requirements-duplicate`：需求资产层重复（epic `_index.md` / feature `_feature.md` / story 之间）——按项目模型收敛：无 `_feature.md` 时规则留 `_index.md`，有 `_feature.md` 时 `_index.md` 只做索引、规则留 `_feature.md`，story 一律引用不重抄。
- `spec-duplicate`：spec 资产层重复（`_baseline.md` ↔ story，或 ≥3 个基线共用同一段样板）——共享设计只留基线、story 引用；机械样板下沉 `docs/spec/README.md`。
- `always-loaded-budget`：不是 finding，`metrics.always_loaded` 给逐文件与总字符/行数，用于成本评分与前后对比；带 `paths` 的规则不计入常驻。
- `rule-path-noise`：对自动加载规则写「以 `.claude/rules/...` 为准 / 存在则读」——删路径，保留「项目规则优先」一句。
- `auto-load-restatement`：对「规则自动加载」本身的复述（「项目规则已自动加载」等）——整句删掉，规则已在上下文里。
- `load-process-narration`：长篇描述「读 AGENTS.md/MEMORY + rules」的加载过程——一句「加载项目 rules」带过，加载是 harness 的事。
- `memory-rule`：`.claude/rules` 有记忆专用文件——本地记忆压到 AGENTS.md 三行后提议删文件。
- `prose-date`：正文变更史日期——删日期（ADR/debt ID、外部出处、格式示例除外）。
- `monster-table-cell`：表格单元格 >300 字——明细下沉小节或 reference。
- `summary-duplication`：SKILL.md 与自家 references 重复长行——只留一处。

命中不替代效果证据：作为 rules/AGENTS.md 的第五条代理信号并入判读；`memory-rule` 与高重复数直接列「精简/下线候选」，不需要真 A/B。

## 5. skill 静态质量门（项目 skills，语义检查）

逐 skill 过四条：① description 两段式（「当用户要…」触发词 + 「不要用于…」边界段）；② SKILL.md <500 行、条件性细节在 references；③ 与挂载插件既有 skill 查重（描述同能力 → 建议改用插件版并下线项目版）；④ 正文对 Claude 写指令（祈使句），不写给人看的教程腔。

## 6. 汇总与处置建议（交叉判读，全走提议-确认）

**对用户怎么说**：先说结论（哪些保留、哪些建议修、哪些建议下线），再给每条建议的依据，最后列需要你拍板的项；用户可见文本把「效果差异」说成人话（有/没有提升），内部指标名只在依据表里出现。

判读顺序：先看触发（skill-fired 指示器全灭 → 修 description 触发词，再谈内容价值），再看效果差异（Δ），最后与使用证据交叉：

| | Δ 高 | Δ ≈ 0 |
| --- | --- | --- |
| 使用零触发 | 修 description（内容有价值没被触发） | **下线/合并候选**（裸跑就会） |
| 使用高频 | 健康 | 精简或下线（模型已学会） |

分级输出：**保留**（健康）/ **修 description** / **精简**（高频 Δ≈0：删模型已会的段落）/ **合并下线候选**（Δ ≤ 0 连续两次重测，或死资产）。

rules 按代理信号给同款分级：

- 成本高 + 零证据 → 下线候选
- 违反复发 → 改措辞或删
- 载体卫生命中 → 精简或改指针
- `memory-rule` → 直接列下线候选

每条建议标注依据（哪个资产、哪个信号/case/指标行）；**llm judge 有噪声，结论级对比（下线/合并）runs ≥5 再定**。

## 7. 落地与回填

- 用户确认的建议由主会话执行（改 description/删段/下线文件），逐条报告改动。
- 结论回填：项目侧落 `.claude/memory/`（outdated/refuted 口径，交 `/ainmm:update` 收编）；插件库侧（本仓）回填 `docs/topics/skill-eval-notes.md` 状态段。

## case 写作纪律（给项目 skills 起草用例时）

1. 场景 prompt **不点名 skill**（自然任务让 skill 竞争触发，一次评测同时测内容与触发率）。
2. grader 双标配：质量 grader（两臂计分产 Δ）+ `tool_used: Skill` 触发 grader（自动降为指示器不污染 Δ）。
3. 含**反向 case**（不该触发的场景：`min: 0, max: 0` + `arm: both`）。
4. 判分优先确定性 grader（regex / tool_used / file_exists 零成本），llm judge 保守用。
5. **case 不与 SKILL.md 同一轮写作产出**（防过拟合）；用例起草后先给用户过目再跑批。

## 红线

- **不手算指标**：Δ 与汇总数字只出自 eval CLI JSON 与 eval-report.py；模型只解释。
- **处置提议-确认**：不自动改任何 harness 文件——每条建议标依据 + 需用户确认。
- **不伪造**：跑批失败 / partial / 无用例 / 无数据维度如实标注；样本不足不下结论。
- **载体卫生扫描必跑**：`harness-hygiene.py` 的命中逐条进报告，不手判、不漏跑；命中只作代理信号，不替代 Δ。
- **rules 无真 A/B 是机制边界**：如实标代理信号，不拿代理信号冒充 Δ。
