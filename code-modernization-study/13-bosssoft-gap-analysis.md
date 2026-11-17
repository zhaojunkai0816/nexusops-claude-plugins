# 13 · bosssoft-pcx-refactor/.claude 与官方插件的差距分析

> 对照对象：
> - 官方：`docs/references/claude-plugins-official/plugins/code-modernization/`
> - 项目：`/Users/zhaojunkai/Code/bosssoft/bosssoft-pcx-refactor/.claude/`
>
> 结论先说：**两者不是同一层东西，不能简单说谁强谁弱。**
> bosssoft 是一套深度绑定 pcx 业务的项目内迁移方法论；官方是一个可分发、可配置、带脚本判决和并行编排的通用插件。
> bosssoft 在「业务落地」和「项目约束」上明显更强；官方在「判决严谨性」「并行可控性」「观测与安全」上明显更完整。
> 真正该补的是官方那些**可机械验证的机制**，而不是把官方插件整体搬过来。

---

## 一、总体定位对比

| 维度 | 官方 code-modernization | bosssoft `.claude` |
|---|---|---|
| 形态 | 可分发插件（marketplace） | 项目内命令 + 角色 agent + 方法论 skill + 工作空间 |
| 通用性 | 任何语言/任何仓库 | 深绑 pcx：Java DDD + Vue 2 + autotest + 三仓只读 |
| 用户入口 | 13 个 command + 3 个运行时命令 | 4 个 command（start/status/verify/retro）+ 1 个缺失的 init |
| 流程 | 发现 → 计划 → 三条构建路线 → 证明 → 加固 | S0 意图 → S1 前置 → S2 盘点 → S3 分析/需规 → S3.5 优化 → S4 计划 → S5 基线 → S6 执行 → S7 审查/验证 → S8 保鲜 |
| 状态 | `analysis/` + `modernized/` | `.claude/refactor/<name>/` + `docs/` 真相源 |
| 判决 | 9 个 Python 脚本，固定规则 | 2 个 Python 脚本（proof-pack / trace_rules），规则更项目化 |
| 并行 | 6 个 workflow，分片/裁判/熔断/恢复 | 主会话手动调度 agent，有并行护栏但无 workflow |
| 观测 | 实时面板、地图、X-ray、机群、复核台、签署 | 手动 `/refactor-status`，无面板/hook |
| 安全 | 独立 harden 阶段 + 五类 finder + 双补丁 | 三仓只读 + 认证探针 + 写安全守卫；无独立安全扫描 |
| 测试自身 | TS 6 文件 + Python 7 文件 + hostile | 项目业务测试强；脚本自身无单测 |

---

## 二、bosssoft 做得比官方好的地方

先说强的，避免「官方什么都好」的误判。

### 2.1 业务落地深度

bosssoft 的 agent 和 skill 里写的是真实业务：

- `refactor-requirements-writer` 把分析稿翻译成 epic/feature/story + AC/R；
- 需求 ID 是追溯真相源（`LBR-*`、`LBR-001-AC8`）；
- `RULE_INDEX.md` 维护「分析稿编号 → 需求 ID」映射；
- DDD 五模块、Vue 2、AO 四层、H2/真实库断言都写进流程；
- S3.5 业务优化盘点（UI/UX、交互、代码、架构/数据/性能）。

官方是通用的，做不到这些。

### 2.2 老侧零改动更强

官方用 mtime 证明 `legacy/` 未改（`proof_pack.source_check`），这在 git checkout/容器/网络文件系统上不可靠。

bosssoft 用：

- `baseline.json` 记三仓 HEAD + dirty；
- `proof-pack.py` 逐仓 `git status --porcelain` + `rev-parse HEAD` 对比；
- 任一仓脏/HEAD 变化 → 全部 NOT PROVEN。

这比 mtime 强。

### 2.3 越界/漂移/review 漂移检查

官方没有这些。bosssoft 有：

- `newtreeBase..台账最新 proven 提交` 窗口 diff；
- 对照**全部迁移工作区**的计划文件集并集（多工作区并行不算越界）；
- `.claude/refactor/**` 自动豁免；
- `outOfPlanApproved` 按 glob + 理由豁免；
- proven 单元提交哈希后其文件再有提交 → 状态漂移；
- `REVIEW.md` 的 `reviewed_sha` 后 reviewed 文件有新提交 → 工作区级 PARTLY。

这些都是官方没有的，且非常实用。

### 2.4 P0 子条款追踪

bosssoft 的 `trace_rules.py` 支持：

- 条款表 `| RULE-017a | 说明 | 背书方法名 |`；
- 项目符号子条款 → `no-backing`（只列出不降档）；
- `RULE_INDEX.md` 锚点列 `Class#method`；
- 需求 ID 区间展开（`LBR-005-AC8–AC13`）。

官方只有父规则 + `named, not run`，没有子条款概念。对于「或 / 默认 / 兜底 / 回退」型 P0 规则，bosssoft 更细。

### 2.5 业务写安全

bosssoft 的 S5-pre 有一个官方没有的实战教训：

> 写端点负向用例必须用「随机不存在主键 + 非空未知银行名」等永不走新增/落库分支的组合，并加 autouse 守卫断言目标表行数前后不变。

这是真实写库事故后的加固，非常具体。

### 2.6 人工门与项目决策结合

bosssoft 三道门：

- 门①：只裁四类（行为变更/保真例外/契约差异/风险未知），保真事实默认接受，抽样 20%；
- 门②：计划完整性 + 优化项逐条处置；
- 门③：差异接受 + REVIEW 可交付 + 审查项收账 + 签收。

判据比官方的六个人工点更贴合本项目。

---

## 三、差距清单

下面按「影响判决正确性 → 影响流程可靠性 → 影响安全 → 影响体验」排序。

### P0：影响判决正确性的缺口

#### P0-1 单元集合来自证据账本，不是计划全集

**现状**：`proof-protocol.md` 明确写「单元集合只由证据账本驱动：`proof-pack.py` 的单元来自 `test-runs.json` 的 `suites` / `mutationChecks`；`UNITS.md` 里标 proven 不会创建单元」。

**问题**：如果某个计划单元没有登记 suite，它**根本不会出现在判决里**。一个做了一半、没写测试的单元，看起来像不存在，而不是 NOT PROVEN。

**官方做法**：`trace_rules.discover_modules` 枚举 `modernized/` 下所有已建模块，没有证据的模块评估为 NOT PROVEN / PARTLY。

**建议**：判决的单元全集 = `PLAN.md` 的单元 + `UNITS.md` 的单元 + `test-runs.json` 的单元 + `modernized/` 实际目录。任何计划内单元没有证据 → NOT PROVEN（或至少 PARTLY，但要有明确理由）。

**验收**：造一个「计划有 U99、证据账本没有」的工作区，`proof-pack.py` 必须输出 U99 NOT PROVEN。

#### P0-2 没有「结果文件比代码新」检查

**现状**：`proof-pack.py` 只解析 JUnit XML，不检查 XML mtime 与代码 mtime。

**问题**：改了代码但没重跑测试，旧 XML 仍然全绿 → 判决 PROVEN。这是最危险的假绿。

**官方做法**：`check_tests_state` 的 `stale`：`code_mtime > oldest_result + 2` → gap。

**建议**：每个 suite 的 JUnit 目录取最旧 mtime，与单元文件集的最新 mtime 比较；结果旧于代码 → gap（不是 fail，避免注释改动误杀，但必须显示）。

**验收**：改一个文件的 mtime（不改内容），重跑 proof-pack，判决从 PROVEN 降到 PARTLY，原因显示「结果文件旧于代码」。

#### P0-3 没有比较器自检

**现状**：`compare_cases` 直接比较两侧文件；没有「故意改坏一个字节必须报不同」的自检。

**问题**：

- 掩码可能覆盖全部输出；
- 正则可能写错导致所有差异被吃掉；
- 比较逻辑 bug 可能永远 identical；
- 空文件可能被当作相同。

**官方做法**：`compare.py.self_check` 翻转字节/数字首位，必须报不同。

**建议**：在 `compare_cases` 后增加 `self_check(cases)`：

1. 对每个有内容的 legacy 输出，找一个未被 mask 的字节，翻转，必须 differs；
2. 如果 mask 覆盖全部字节 → 该用例直接 fail；
3. 如果两侧都为空 → fail（不能拿空输出自证）。

**验收**：构造一个 mask `.*` 的用例，proof-pack 必须 NOT PROVEN。

#### P0-4 没有强制 fresh ≥10，也没有和开发用例去重

**现状**：skill 写「fresh-cases（发明用例 ≥10 条）」，但 `proof-pack.py` 只按 `comparisons` 列表统计，不数 fresh 输入数量，也不检查 fresh 输出是否与 dev 输出相同。

**问题**：

- 只录 1 条 fresh 也能 PROVEN；
- fresh 用例直接复用 dev 输出也能算；
- 状态行（如 `COMPLETED`）重复出现会被当成新输入。

**官方做法**：`check_fresh` 要求 `inputs >= 10`，并按 legacy 输出哈希排除与 dev 相同的用例，空输出不算。

**建议**：

- `comparisons` 区分 `dev-cases.json` 与 `fresh-cases.json`；
- fresh 输入数 = 去重后的 `legacySha256` 集合，排除与 dev 输出相同的；
- `<10` → gap；`0` 或空 → fail；
- 报告列出被排除的用例及原因。

**验收**：只放 3 条 fresh → PARTLY；放 10 条但 8 条与 dev 输出相同 → 实际计数 2 → PARTLY。

#### P0-5 没有「结果 0 执行 / 空输出 / 全空」的完整覆盖

**现状**：

- suite 有 `total == 0` 检查（好）；
- 但 `compare_cases` 对两侧空文件视为 identical（`canonical_json_output` 返回 None，回退原文比较，空 == 空）。

**问题**：空输出不能证明行为；官方明确「every compared output was empty → fail」。

**建议**：在 case 记录里加 `empty`，全空 → fail；单条空 → 至少 gap，除非该用例明确允许空输出（例如「删除后查询为空」）。

**验收**：所有用例两侧都是空文件 → NOT PROVEN。

#### P0-6 没有容差，掩码只有 regex 且无理由

**现状**：`mask` 是 regex 列表；没有 `bytes` 区间、没有 `why`、没有数值容差。

**问题**：

- 浮点差异只能整段掩码，可能掩掉真实差异；
- 掩码没有理由，审计者不知道为什么忽略；
- 没有容差上限，容易放水。

**官方做法**：`mask` 支持字节/正则 + `why`；`tolerance` 支持 rel/abs + `why`，用 Decimal，上限 rel 1% / abs 1e-6。

**建议**：至少支持 `why` 和 `tolerance`；如果暂时不做容差，至少禁止「无理由 mask」。

**验收**：每个 mask 必须有 why，否则 proof-pack 报 gap。

#### P0-7 uplift 子场景没有脚本化证明

**现状**：`refactor-method` 只在 `characterization-tests.md` 里写「uplift 子场景用同套件两侧跑 + delta catalog」，但 `proof-pack.py` 没有：

- 基线测量 vs 手打；
- 测试文件是否被删/改（>25%）；
- 静默 delta 是否有测试命名站点。

**问题**：uplift 子场景的证明强度取决于人，不是脚本。

**官方做法**：`baseline_diff.py` + `uplift_checks.py` + 三项检查。

**建议**：如果要支持 uplift，补 `baseline_diff` 与 `tests_kept` / `deltas_covered`；如果不支持，明确在 INTENT 里禁用该轨，不要留半套。

#### P0-8 cases 路径无越界约束、无大小上限

**现状**：`compare_cases` 直接 `base / lid`，没有 `commonpath` 校验；`read_bytes()` 没有大小上限。

**问题**：

- `"legacy": "../../etc/passwd"` 可读任意文件；
- 大文件可拖垮脚本；
- 符号链接可逃逸。

**官方做法**：`read_file` 用 `realpath` + `commonpath`；`MAX_BYTES = 256MB`；`write_atomic` 拒绝符号链接。

**建议**：加 `inside(base, path)` + 大小上限 + 拒绝链接。

**验收**：case 路径 `../x` → NOT PROVEN/输入错误，而不是读取。

---

### P1：影响流程可靠性的缺口

#### P1-1 没有 workflow 层，规则抽取并行不可恢复

**现状**：`/refactor-start` 里写「按 ASSESSMENT 模块清单分片，逐片调 rule-extractor（并行；>10 个先问用户）」。没有 JS workflow，没有 spawn 顺序保证，没有 resume，没有统一缺口账。

**问题**：

- 主会话上下文被调度信息占满；
- 中断后无法只重跑失败分片；
- 无统一去重/合并；
- 无 P0 双审；
- 无覆盖率统计。

**官方做法**：`extract-rules.js` 的分片 + 裁判 + P0 panel + consolidate + 容量 + 缺口。

**建议**：做一个小型 workflow 或至少一个「分片清单 + 缺口清单」脚本：

- `make_shards.py` 等价；
- `extract-rules` 分片结果 JSON；
- 失败分片可重跑；
- 合并去重；
- 统计覆盖缺口。

**验收**：中断后能只重跑失败分片；报告能列出未抽取模块。

#### P1-2 没有规则引用裁判

**现状**：`rule-extractor` 输出三栏分析稿 + 交叉复核（独立上下文按严重度）。但没有「每条规则一个裁判读引用区间」的机制；交叉复核是分片级，不是规则级。

**问题**：

- 规则可能引用不存在的行；
- 规则可能只由注释支撑；
- 幻觉规则可能进入需规。

**官方做法**：每规则一个 `legacy-analyst` 裁判，`confirmed/refuted/wrong-citation`。

**建议**：在 S3a 后加一个「规则裁判」步骤：

- 每条 P0 规则一个独立 agent；
- 只读引用区间；
- 输出 `confirmed/refuted/wrong-citation`；
- refuted 的规则不进需规；
- 结果写 `RULE_REVIEWS.json` 或 `ANALYSIS` 的裁判列。

**验收**：故意写一条引用不存在行的规则，裁判必须 refuted/wrong-citation。

#### P1-3 没有规则复核台账

**现状**：门①审需规/spec，但没有逐条规则的 `confirmed/wrong/discuss` 台账；`BUSINESS_RULES.md` 同款产物也不存在（用 ANALYSIS 代替）。

**问题**：

- 人不能逐条标记「这条规则错了」；
- 错规则可能成为 oracle；
- 没有「wrong 规则不作为测试 oracle」的机制。

**建议**：加 `RULE_REVIEWS.json`，即使规则写在 ANALYSIS 里，也给人一个逐条裁决的台账；下游测试生成读取它。

#### P1-4 没有独立安全扫描阶段

**现状**：`refactor-method` 的轨只有 transform/reimagine/uplift；没有 harden 等价阶段。安全靠项目规则/评审，不是专门扫描。

**问题**：

- 迁移后安全债没有系统盘点；
- 旧代码里的凭据没有隔离流程；
- 没有 CWE/CVE 报告。

**建议**：加 `security-auditor` 角色 + S7.5 安全扫描（或独立命令），至少覆盖：

- 注入/认证/访问控制/敏感数据/依赖 CVE；
- 凭据隔离；
- 覆盖缺口。

#### P1-5 没有观测层

**现状**：状态查询靠 `/refactor-status`；没有状态行、没有 X-ray、没有面板。

**问题**：

- 换会话要手动跑 status；
- 读老代码时模型不知道 ANALYSIS 里已有规则；
- 大批量执行时看不到进度。

**建议**：

- 先做 **prompt 上下文注入**（低成本的 X-ray）：读 `legacy/<system>` 文件时，把该文件的规则/调用关系附加为 context；
- 再做状态行；
- 面板/地图成本高，可复用 CRG。

#### P1-6 没有单页报告

**现状**：`.claude/report/` 是手工 Markdown；没有统一 `REPORT.html`。

**问题**：

- 给领导/审计看要手工整理；
- 证据分散；
- 没有「一眼看到判定/下一步」。

**建议**：做一个 `build_report.py` 等价：

- 读 `.claude/refactor/<name>/`；
- 输出单页 HTML（判定、单元、P0、证据、下一步）；
- 不信任文件 totals，从证据重算；
- 严格转义/CSP。

#### P1-7 `/refactor-init` 悬空引用

**现状**：`commands/refactor-start.md` 末尾写「项目级规范：`/refactor-init`（幂等重跑；三件套已就位时只补缺）」，但 `.claude/commands/` 只有 start/status/verify/retro，没有 `refactor-init.md`。

**问题**：用户按提示敲 `/refactor-init` 不存在。

**建议**：要么补 `refactor-init.md`（初始化 `.claude/rules` / skill / 配置三件套），要么删掉引用。

---

### P2：影响体验/扩展性的缺口

#### P2-1 没有前门与 preflight 命令

官方有 `modernize` 前门 + `modernize-preflight`。bosssoft 的 `/refactor-start` 直接进入 S0/S1，意图确认和前置检查混在一起。

**建议**：如果迁移频繁，拆出 `/refactor-preflight`（环境/老仓/新树/认证探针/五问）和 `/refactor-init`（项目级初始化）。

#### P2-2 没有地图/topology 产物

bosssoft 用 CRG 实时查询，没有落盘 `topology.json`。优点是不过时；缺点是无法离线、无法给报告/面板消费。

**建议**：需要报告/面板时再落盘；否则保持 CRG 实时。

#### P2-3 没有 portfolio/批量评估

如果未来要评估 73 个模块的全量迁移顺序，手动盘点成本高。

**建议**：`refactor/README.md` 已有全局顺序；可以加一个 survey 脚本统一计算规模/风险。

#### P2-4 没有 consolidatation（重复规则合并）

多个模块可能有同一规则（如金额舍入）。bosssoft 没有跨模块合并机制。

**建议**：如果规则数量增长，在规则抽取后加一个「同行为合并」步骤。

#### P2-5 没有遥测/指标自动化

bosssoft 有 `session-metrics.py`，但没有统一指标（规则数、P0 数、返工轮次、门次数）落盘。

**建议**：在 `REFRESH.md` 里已有指标项；可以加脚本从状态文件自动汇总。

---

## 四、差距总表（按优先级）

| 编号 | 缺口 | 影响 | 官方对应 | 建议优先级 |
|---|---|---|---|---|
| P0-1 | 单元集合来自账本 | 漏判 | `discover_modules` | P0 |
| P0-2 | 无结果过期检查 | 假绿 | `stale` | P0 |
| P0-3 | 无比较器自检 | 假绿 | `self_check` | P0 |
| P0-4 | fresh 不强制 ≥10 | 证明弱 | `check_fresh` | P0 |
| P0-5 | 空输出算相同 | 假绿 | `empty` | P0 |
| P0-6 | 无容差/掩码无理由 | 放水/误判 | `tolerance`/`mask why` | P0/P1 |
| P0-7 | uplift 无脚本证明 | 证明弱 | `baseline_diff`+`uplift_checks` | P1 |
| P0-8 | cases 路径无约束 | 安全 | `inside`/`MAX_BYTES` | P0 |
| P1-1 | 无 workflow | 规模/恢复 | `extract-rules.js` | P1 |
| P1-2 | 无规则裁判 | 幻觉 | 裁判 agent | P1 |
| P1-3 | 无规则复核台账 | 错规则成 oracle | `RULE_REVIEWS` | P1 |
| P1-4 | 无安全扫描 | 安全债 | `harden` | P1 |
| P1-5 | 无观测层 | 体验 | hooks/pane/xray | P2 |
| P1-6 | 无单页报告 | 交付 | `build_report` | P2 |
| P1-7 | `refactor-init` 悬空 | 体验 | — | P2 |
| P2-1 | 无前门/preflight | 体验 | `modernize`/`preflight` | P2 |
| P2-2 | 无 topology 产物 | 离线/报告 | `map` | P2 |
| P2-3 | 无 portfolio | 全量评估 | `portfolio-assess` | P2 |
| P2-4 | 无规则合并 | 规则膨胀 | `consolidate` | P2 |
| P2-5 | 无指标自动化 | 复盘 | telemetry/REFRESH | P2 |

---

## 五、如果只做五件事

按投入产出比排序：

1. **P0-2 + P0-3 + P0-5**：给 `proof-pack.py` 加「结果过期 / 比较器自检 / 空输出」三项。一天内可完成，直接堵住最大的假绿风险。
2. **P0-1**：单元全集从计划/台账/证据三方取并集；无证据的计划单元判 NOT PROVEN。半天到一天。
3. **P0-4**：fresh ≥10 且与 dev 去重。半天。
4. **P1-2 + P1-3**：每规则裁判 + `RULE_REVIEWS.json`。两到三天。
5. **P1-4**：安全扫描阶段（哪怕只做「凭据隔离 + 依赖 CVE + 注入 grep」）。两三天。

做完这五件，bosssoft 的证明体系会从「项目内很强」变成「接近官方严谨度 + 项目深度」。

---

## 六、不要照搬的地方

1. **不要引入 `legacy/` 符号链接模型**：bosssoft 已经用 `workspace.local` KEY + 三仓解析，更适合多仓。
2. **不要用 mtime 做老侧零改动**：bosssoft 的 git HEAD + dirty 更强。
3. **不要做通用 marketplace 插件**：bosssoft 是项目内方法论，拆成插件反而增加维护成本。
4. **不要默认开遥测**：内部项目没必要，且合规风险。
5. **不要为了「像官方」而加 UI**：面板成本高；优先做状态行/上下文注入/报告。

---

## 七、结论

bosssoft 的 `.claude` 是一套**业务深度很强、流程门控很细、状态产物很丰富**的项目内迁移体系；官方的 `code-modernization` 是一套**判决严谨、并行可控、观测完整**的通用插件。

差距不在「谁更懂迁移」，而在：

- bosssoft 把很多判断交给了人和文档；
- 官方把很多判断交给了脚本和不变量。

补全的方向不是重写，而是**把 bosssoft 已有的强流程，接上官方那套可机械验证的判决与缺口机制**。

具体改法见 [14-bosssoft-action-plan.md](14-bosssoft-action-plan.md)。