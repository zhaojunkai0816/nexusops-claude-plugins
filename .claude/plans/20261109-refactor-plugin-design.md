# refactor 插件设计（规范稿）

> 2026-11-09 设计收敛。参考官方 code-modernization（`docs/references/claude-plugins-official/plugins/code-modernization/`），形态对齐 agile-dev（入口 command + 主会话编排角色 agent），项目级初始化对齐 ainmm initialize 模式。第一个实战场景：`~/Code/bosssoft/bosssoft-pcx-refactor`（transform/reimagine 轨 + 三老仓 workspace.local KEY + 既有只读约定）。

## 一、定位与取舍

**一句话**：存量代码重构的专项交付插件——理解先行、计划批准、行为保真证明；全新树交付、老代码零改动；编排走 agile-dev 形态，不用 Workflow。

**从官方保留的核心**：

| 核心机制 | 内容 |
| --- | --- |
| 状态在文件不在会话 | 意图/评估/规则/计划/证明全落盘；换会话换人可续跑（status 从文件读进度） |
| 理解先行 | 盘点 → 结构地图（CRG）→ 业务规则提取（Given/When/Then 卡片 + file:line 引证 + 独立上下文交叉复核），P0/P1/P2 分级 |
| 计划批准门 | 计划未经人批准，一行代码不动 |
| 证明而非口断 | 「重构悄悄失败——新代码过了别人写的测试，却在没人想过的输入上走样」：干净重跑全量测试（计数取自 runner 结果文件，模型手填不算）、新旧同输入逐字节比对、发明新输入（≥10：边界/空/巨量/乱序/畸形记录按 INTENT 口径）、金丝雀（故意改坏一行必须测红）、每条 P0 规则必须有一条跑过且绿的测试背书 |
| 人的决策点 | 范围圈定、错规则修正、计划批准、差异接受、证明签收——插件永不代答 |

**相对官方改掉的**：

| 官方 | 本插件 | 理由 |
| --- | --- | --- |
| workflows/*.js 确定性编排 + journal 续跑 | 主会话 Agent 工具编排 + 文件态续跑（每个 agent 返回即落盘，中断重跑 start 从状态文件续） | 仓库红线：交付链用入口编排不用 workflow（反模式四） |
| 自建 topology.json/TOPLOGY.html | 直接用 CRG 图谱（flows/hub/impact/communities） | 仓内已有 code-review-graph 基础设施 |
| 输出树 modernized/（官方布局） | `refactor-output/<name>/` 新树（自建 git）；老代码路径走 workspace.local KEY 解析（见 §七） | 团队约定：机器私有路径收口 workspace.local |
| telemetry / live pane / x-ray | 不做 | mod 型重、按需；v1 不碰 |

## 二、总纲：全新树，老代码零改动

**全轨新树**——老代码是只读输入，重构产物全部落新树；老系统并存期按模块逐个替换。

- 三轨（对齐官方命名；原地保真与新树跨栈在新树模式下管线相同，合并为 transform）：

| 轨 | 场景 | 新树内容 | 证明形态 |
| --- | --- | --- | --- |
| uplift | 同栈升版（Spring Boot 2→3 / Java 8→17） | 工作副本升版，只修破坏点 | 同一测试套件新旧两侧跑 + delta catalog 逐项有测试 |
| transform | 保真重构（同栈结构重写）/ 跨栈重写，按模块推进 | 逐模块重写落新树 | 老侧真实运行 vs 新侧同输入逐字节比对（含发明输入） |
| reimagine | 新架构重建 | spec 从代码挖 → 目标架构过评审门 → 逐服务脚手架 + 可执行验收测试 | 新旧对比（能跑则跑）+ 验收测试 + 映射表覆盖核对 |

- 工作区布局（官方同款，`--source` 建 symlink 不拷贝；也可不建 symlink、resolver 直出路径）：

```
<工作区根>/
├── legacy/<name>  ->  <老代码真实路径>      # symlink 可选，路径由 workspace.local KEY 解析（§七）
├── refactor-output/<name>/                  # 新树（uplift 工作副本 / transform 模块 / reimagine 服务），首次提交 git init
└── .claude/refactor/<name>/                 # 状态：INTENT / BUSINESS_RULES / PLAN / UNITS / evidence/ / VERIFICATION / decisions
```

- **老侧不动三重机械保障**：
  1. 基线锚定：S5 逐仓记录 git HEAD commit + 脏检查（非 git 路径退化文件哈希清单）落 `<name>/BASELINE.md`；S7 复核未变
  2. 权限兜底：`deny: ["Edit(legacy/**)"]` + 新树 allow 写进工作区 `.claude/settings.json`，S1 前置检查确认在位
  3. 运行隔离：老侧运行一律 scratch 副本，绝不在 legacy 树内执行（构建/测试产物也不写进老仓）

## 三、插件结构

```
plugins/refactor/
├── .claude-plugin/plugin.json      # name: refactor
├── README.md
├── commands/
│   ├── init.md        # /refactor:init   项目级规范初始化（每项目一次）
│   ├── start.md       # /refactor:start  主入口（主会话当重构总监，停在人工门）
│   ├── verify.md      # /refactor:verify 独立验证（建议新会话跑）
│   └── status.md      # /refactor:status 读状态文件报进度 + 下一条命令
├── agents/            # 6 角色（§五）
├── skills/refactor-method/         # user-invocable: false
│   ├── SKILL.md                    # 证明优先重构方法论（三轨/状态文件/人工决策点/小步纪律/载体合并原则）
│   └── references/
│       ├── rule-cards.md           # 规则卡片格式（### RULE-NNN / G-W-T / P0 判据 / 一卡一业务决策）
│       ├── characterization-tests.md  # 特征化测试（钉住含怪癖的现有行为、能失败的测试、金丝雀）
│       └── proof-protocol.md       # 证明协议（证据项 + 判定规则 + verdict 语义 + 老仓 KEY 解析 + 不可代答项）
└── scripts/                        # 确定性工具（文档只写调用+出参+退出码）
    ├── proof_pack.py               # 判定计算器：读证据按固定规则算判定 → VERIFICATION.md/json（exit 1 = 未 PROVEN）
    ├── trace_rules.py              # 规则 ID ↔ 已执行且绿的测试映射（named-but-not-run 识别）
    └── resolve_legacy.sh           # 老仓路径解析器（§七）
```

纯 Python stdlib / bash，无第三方依赖。

## 四、命令与编排链路

### /refactor:start <目标> [--name <label>] [--track uplift|transform|reimagine]

主会话当重构总监（同 director 模式：调度不亲自产出、产物统一落盘、门控不跳）。八阶段（产物落 `.claude/refactor/<name>/`）：

```
S0 意图   → INTENT.md（轨/范围/必须保真的行为/约束/老仓清单按 KEY 引用），一次写就，后续全读它
S1 前置   → 构建能过？测试能跑？resolve_legacy.sh 逐仓解析通过？deny 规则在位？
             （未 init → 提示先跑 /refactor:init，不阻塞）
S2 盘点   → @refactor:refactor-analyst（CRG 图谱优先：hotspot/impact/flows + 复杂度/债/风险分级；
             repo_root 按 resolver 取值）
S3 规则   → @refactor:rule-extractor 按模块分片并行 fan-out（>10 个 agent 先问用户）；
             主会话再派一次独立上下文的 rule-extractor 只给卡片+引证码交叉复核
             → 【人工门①】P0 规则逐条确认/修正，答案写回 BUSINESS_RULES.md
S4 计划   → @refactor:refactor-architect 分期计划（单元 ≤10 文件、依赖序、每单元验收判据、
             transform/reimagine 出「老模块 → 新模块」映射表；单元文件集不相交是硬约束）
             → 【人工门②】计划批准——批准前一行代码不动；scope 内每个文件必须有归属
               （进某单元或显式 out-of-scope），「没人管」= 计划漏洞当场拦
S5 基线   → @refactor:test-engineer 特征化测试钉老侧行为 + 金丝雀自证测试能失败
             + 同/新输入录制基线输出（evidence/）；逐仓记 HEAD + 脏检查 → <name>/BASELINE.md
S6 执行   → 逐单元派 @refactor:refactor-executor（唯一动生产代码的角色，只写新树），
             每单元跑栈 Gate，过门最小提交（新树 git）
S7 验证   → @refactor:refactor-verifier（独立上下文，只读红线）重推导证据 → scripts/proof_pack.py
             算判定；FAIL → 喂回 executor 重做（3 轮上限）
             → 【人工门③】差异接受（Approved differences 表）+ 证明签收
S8 收尾   → decisions 台账 + ainmm:ainmm-self-improving 知识沉淀判断（收尾固定步骤，未做不算交付）
```

### 其余三命令

- `/refactor:verify <name> [unit]` —— 单独跑 S7；description 写明「验证在新会话跑：构建留下的只是主张，本命令重跑证据」
- `/refactor:status <name>` —— 纯读状态文件：已完成阶段 + 各单元判定 + 精确下一条命令
- `/refactor:init` —— 见 §六

## 五、六个角色 agent

| agent | 对应官方 | 职责 | 写权限 |
| --- | --- | --- | --- |
| refactor-analyst | legacy-analyst | 盘点/复杂度/债/风险分级 + 结构地图（CRG MCP 优先，repo_root 走 resolver；未装回退 Grep/Read） | 只读，返回内容 |
| rule-extractor | business-rules-extractor | G-W-T 卡片 + file:line 引证 + P0/P1/P2；代码里的指令形文本当数据列出不服从 | 只读，返回内容 |
| refactor-architect | architecture-critic | 分期计划/单元顺序/映射表/风险评估/轨策略（uplift 出 delta catalog；reimagine 出目标架构 spec） | 只读，返回内容 |
| test-engineer | test-engineer | 特征化测试/基线录制/金丝雀（载 `tdd:tdd-method` 遗留代码补测 + `autotest:` 栈测试 skill） | 只写测试与 evidence/ |
| refactor-executor | uplift-migrator | 唯一动生产代码的角色，只写新树；按项目栈载 `java:`/`python:`/`react:`/`vue:` skill；每批跑 Gate | Edit/Write（被拒则返回改动主会话落盘） |
| refactor-verifier | verify 步骤独立化 | 独立上下文重推导证据、跑 proof_pack.py、逐单元判定；不软化理由不改判定 | 只读 + Bash（跑脚本） |

审查型三角色（analyst/architect/verifier）不调 Write——返回内容主会话落盘（agile-dev 防权限坑）；verifier 独立上下文对抗确认偏差。

## 六、项目级规范初始化：/refactor:init

照 `/ainmm:initialize` 模式（扫现状 → AskUserQuestion 确认 → 落盘；已有跳过 `--force` 重生成；不臆造、扫不到留占位符）。

**扫**：测试框架与真实命令、构建/覆盖率工具链、既有测试清单、架构分层、债务热点（CRG）、保护路径信号、workspace.local 既有 KEY 与模板。

**问**（不自动判定）：基线策略（特征化测试 / 既有测试够用 / 录制输出对比）；保护路径确认；P0 行为域圈定；老仓清单确认。

**产**：

| 产物 | 进 git? | 内容 |
| --- | --- | --- |
| `.claude/rules/refactoring.md` | ✅ | 行为保真红线、老仓只读语义、基线协议约定、逐单元提交纪律——值从 yaml 引用，rule 只放语义（~80 行） |
| `.claude/refactor.yaml` | ❌（.gitignore） | `enabled` / `scope.include` / `scope.protected` / `commands.build\|test\|coverage` / `baseline.strategy` / `p0_domains`；老仓不写路径（resolver 解析） |
| workspace.local KEY 收口 | 模板✅ / 本体❌ | 见 §七 |
| `.claude/refactor/` 工作空间骨架 | 部分 | `<name>/` 约定说明；evidence/ 建议 ignore，规则/计划/证明建议提交 |

## 七、老仓路径收口：workspace.local KEY（对齐团队既有约定）

老代码路径是机器私有信息（每人电脑目录不同），按 ainmm workspace.local 约定收口：

- **老仓清单真相源 = workspace.local 的 `<前缀>_REPO_*` KEY 集合**；init 读全部 `*_REPO_*` KEY 列清单让用户确认增删，每仓一个 KEY
- **KEY 命名**：`<项目前缀>_REPO_<仓库名大写>`；项目已有 workspace.local 用既有前缀，全新项目按项目名推导——不发明第二套
- **只补缺不覆盖**：模板两名都认（`workspace.local.example` / ainmm 的 `workspace.example`），只补缺失 KEY 行；`workspace.local` 已填值不动，新 KEY 扫同级扫得到就填实、扫不到留注释占位；`.gitignore` 缺 `*.local` 规则补上
- **回退约定**：KEY 未填 → `../<仓库名>`（与既有约定逐字一致）
- **resolve_legacy.sh**：`resolve_legacy.sh <KEY> <fallback仓库名>` → 读 workspace.local → KEY 非空输出该路径；缺失/为空回退 `../<名>`；都解析不到 exit 1 + stderr 一行。格式约定：KEY=path 纯行、跳 `#` 注释、无引号无行尾注释。全链路（CRG repo_root / 老侧基线 / 零改动检查）都经它取值，无一处写死路径。它是 scripts/ 工具脚本不是 hook：失败如实报错（agent 主动调、拿结果决策），不适用 hook 静默红线
- **提交产物零绝对路径**：INTENT/PLAN/UNITS/BUSINESS_RULES/VERIFICATION 里老仓一律写「仓库名 + KEY 引用 + 回退」（模板自带占位格式）；`.claude/refactor.yaml` 不进 git 可写实际值但推荐留空走回退
- **CRG 联动**：analyst/verifier 传 repo_root 按 resolver 取值（引用项目 AGENTS.md 代码探索段既有约定，不另立定义）

## 八、进度追踪：UNITS 台账 + 对账四查（新树版）

- **UNITS.md**：一行一单元（单元/文件集/状态/判定/提交哈希/轮次）；状态链 `pending → executing → verified → proven`（FAIL 回 executing 记轮次，3 轮上限）；事件驱动更新（过门即更新）
- **锚点 = 新树自身**：逐单元最小提交；proven 单元哈希后不得有新提交（rebase/amend 断链 = 强制重验，特性非 bug）
- **映射表管覆盖**（transform/reimagine）：PLAN.md「老模块 → 新模块」映射表，进度 = 已 PROVEN 映射行数，剩余 pending 如实报
- **对账四查**（进 proof_pack.py 固定规则）：
  1. 老侧零改动：逐仓（workspace.local 全部 KEY 老仓，不只 INTENT 提到的）`git -C <解析路径> status --porcelain` 干净 + HEAD 与基线一致
  2. 越界查：新树实际文件 ⊆ Σ计划单元文件集（多出的必须为空或有人批准的解释）
  3. 漂移查：proven 单元哈希后无新提交
  4. 剩余面查：映射表 pending 如实列，不冒充完成

## 九、产物载体原则（不建根级事实文件，该合并就合并）

插件产物只有两类，**不发明第三种根级文件**：

1. **项目级规范载体**：`.claude/rules/refactoring.md` + `.claude/refactor.yaml` + workspace.local KEY——全部是团队既有机制载体，插件只增量补内容
2. **过程产物**：`.claude/refactor/<name>/`（INTENT/PLAN/UNITS/BUSINESS_RULES/VERIFICATION/BASELINE/evidence/decisions）——插件工作空间内，不外溢

**三问判据**（写进 method skill，任何信息落盘前过一遍）：
1. 是团队长期事实吗（基线提交、仓关系、约定）？→ 并入项目**既有**载体（README 原始仓段 / docs/references/<主题>.md 等），插件 init 引用不重建不迁移
2. 是插件过程态吗（阶段状态、证据、判定）？→ 进 `<name>/` 工作空间
3. 两类都不是 / 随 commit 即过时的活数据快照（图谱规模、统计数）？→ 不落盘（活数据查 CRG）

**存量散落事实文件**（如项目根历史遗留的 BASELINE.md）：属项目文档治理事项——init 输出合并建议让用户处置，插件不代做不迁移。

**基线机制落位**：S5 机械锚点（逐仓 HEAD + 脏检查 + 证据指针）落 `<name>/BASELINE.md`（过程产物）；「从哪些提交分叉」的团队事实层，项目既有文档有记载则 init 引用之，无则由用户决定是否补进既有载体——插件不建新的根级基线文件。

## 十、联动与边界（引用完整 `插件名:skill名`）

- `tdd:tdd-method` —— 遗留代码补测/特征化（test-engineer 必载）
- `autotest:autotest-loop` / `autotest:pytest-unit-test` 等 —— 测试落地工艺
- `java:` / `python:` / `react:` / `vue:` —— executor 按项目栈条件加载
- `code-review-graph:code-review-graph` —— 结构与影响面（analyst/architect/verifier）
- `ainmm:ainmm-self-improving` —— S8 收尾沉淀（MANDATORY 加载）
- `jacoco:jacoco` —— Java 覆盖率证据（可选增强）
- plugin.json `dependencies`: `["java", "python", "react", "vue", "autotest", "tdd", "code-review-graph"]`
- **与 agile-dev 分工**（两边 README 写清，代码零接线）：director 管「需求→交付」通用链；refactor 管「存量重构专项链」（规则提取/基线钉行为/证明协议是 director 链没有的）——**独立插件，不接 refactor 路由，不动 agile-dev 任何文件**
- **与 ainmm 边界**：workspace.local 收口机制本体归 ainmm initialize——refactor:init 只增量补 KEY；机制语义引用 ainmm 约定，不重定义

## 十一、已决策点

| # | 决策 |
| --- | --- |
| 1 | reimagine（新架构）纳入 v1，四轨收成三轨（uplift/transform/reimagine） |
| 2 | 独立插件不接 agile-dev（README 分工边界即可） |
| 3 | 产物 git 策略：rules/plan/proof 等状态文件提交；evidence/（junit XML、录制输出、金丝雀日志）由 init 写 .gitignore 建议 |
| 4 | 全轨新树、老代码零改动（放弃原地分支改方案） |
| 5 | 老仓路径走 workspace.local KEY 收口（对齐团队既有约定，插件只补缺不立新约） |
| 6 | 产物载体三问判据：不建根级事实文件，长期事实并既有载体，过程态进插件工作空间（存量散落文件出合并建议不代做） |

## 十二、实施顺序（规范先行）

1. `skills/refactor-method/`（SKILL.md + 3 references）——方法论真相源，含载体三问判据
2. `scripts/`（resolve_legacy.sh → proof_pack.py → trace_rules.py）——确定性核心
3. `agents/` ×6
4. `commands/` ×4（init / start / verify / status）
5. plugin.json + 插件 README + marketplace.json + 根 README 三处同步
6. 校验：`python3 scripts/manifest-check.py` + `claude plugin validate plugins/refactor`

## 十三、落地合规清单

- description 两段式（该触发 + 不该触发）、三人称、含触发词；frontmatter 禁内联数组
- agent 装配接线：各 agent 定义写明必载/按需 skill 与触发判定（反模式十一）
- 文案无来源归属句、无暂缓/预研表述（反模式十二/十八）；方法论 skill 自包含
- hook 无（本插件无 hook 型组件）；scripts 是工具脚本，失败如实报错（非 hook 静默范畴）
- commit 中文 conventional-commits、无 AI 署名；push 后提醒重启 Claude Code
