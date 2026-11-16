# 敏捷交付台账（delivery ledger）：需求级执行记录 + 可清理策略

> 2026-11-16 记录，未动代码。核心模型：`docs/` 知识库是唯一真相源；交付过程只是台账；git 是历史档案。台账按"日志"养，不按"知识文档"养——常态只留一行台账，详情卡临时保留，条件满足即删，git 兜底。
> 本文件只留待办与边界；落地后裁定进 `docs/decisions/`。

## 一、结论先行

- **真相源唯一**：需求 / spec / 架构 / ADR / 债务只在 `docs/`，交付台账只引用不复制。
- **台账常态只留一行**：`delivery/ledger.jsonl` 一行一个交付，永久保留；详情卡 `delivery/<year>/<id>.md` 临时保留、可删。
- **一个需求一张卡**：Intent / Plan / Decisions / Summary / TODO 是卡内 section，不是 5 个文件。
- **可删除判定 11 条**：结项、门控干净、测试真实执行、无未登记债务、决策已蒸馏、TODO 已清、知识库已同步、卡已入 git、冷却期已过。任一条不满足即保留。
- **git 兜底**：卡片删除前必已提交，ledger 记 `cardSha`；删除后 `git show <cardSha>:<path>` 可恢复全文。
- **复用 ainmm 任务台账**：`taskId = deliveryId`；ainmm 管执行事实（状态/时长/token/会话），delivery ledger 管交付摘要，docs 管真相。

## 二、三层模型

| 层 | 内容 | 落点 | 生命周期 |
| --- | --- | --- | --- |
| 真相层 | 需求 / spec / 架构 / ADR / 债务 | `docs/` | 永久，随知识演进 |
| 台账层 | 交付摘要索引 + 临时详情卡 | `delivery/ledger.jsonl` + `delivery/<year>/<id>.md` | 索引永久；详情卡按 11 条判定清理 |
| 历史层 | 代码、知识库演进、被删卡片 | git | 永久归档 |
| 工作层 | 实时执行状态 + 原始证据 | `.claude/specs/<deliveryId>/` | 随任务；证据按保留期清 |

`delivery/ledger.jsonl` 本身不是真相源，是**指针 + 摘要**；任何"应该怎么做"的问题回 `docs/`。

## 三、详情卡结构

### 3.1 路径与 frontmatter

```
delivery/<year>/<deliveryId>.md
```

```yaml
---
id: order-export
title: 订单导出
date: 2026-11-16
status: done            # active | done | blocked | superseded
epic: epic-order
feature: feature-export
risk: standard          # small | standard | high
task: order-export      # 对应 ainmm 任务台账 taskId
commits: [abc1234, def5678]
refs:
  story: docs/requirements/epic-order/feature-export/story-order-export.md
  spec: docs/spec/story-order-export.md
  adr: [docs/decisions/adr-20261101-export-format.md]
  debt: [DEBT-EXPORT-01]
---
```

### 3.2 五个 section

| Section | 写什么 | 不写什么 |
| --- | --- | --- |
| `Intent` | 目标、范围、非目标、约束、敏感路径、决策权 | 需求正文 |
| `Plan` | 单元拆分、优先级、依赖波次、文件范围、验收标准、风险 | 技术方案正文 |
| `Decisions` | 自主决定、用户拍板、被拒方案、待确认、遗留风险、已蒸馏链接 | ADR 正文 |
| `Summary` | 单元结果、提交、各门 verdict、测试计数、偏离与未做、知识库更新 | 测试日志全文 |
| `TODO` | 交付时快照：后续迭代、维护监控、技术债、待复核 SKIP、触发条件 | 长期 backlog 正文 |

交付后的持续维护项进项目根 `TODO.md` / backlog / 任务台账，不回头改旧卡；卡内 TODO 是"交付时还剩什么"的快照。

### 3.3 分级

| 级别 | 触发 | 卡内保留 | 附件 |
| --- | --- | --- | --- |
| small | quick / ≤10 文件 / 无新契约 | Intent + Summary + TODO | 无 |
| standard | 单 story | 完整 5 段 | 无 |
| large | 大批量 / ≥20 文件 / 敏感路径 | 完整 5 段 | 可选 `NOTES.md` / `VERIFICATION.md` |

**建卡门槛**：触达知识库、改契约/表结构、敏感路径八类之一、跨模块、大批量拆分、或用户明确要求留档。纯修复 / 纯配置 / 无知识库触达的小任务只进 ainmm 任务台账，不建卡。

## 四、台账行（ledger.jsonl）

### 4.1 一行一个交付

```json
{"id":"order-export","title":"订单导出","outcome":"订单导出接口上线，42 用例通过，无遗留阻塞","date":"2026-11-16","epic":"epic-order","status":"done","risk":"standard","task":"order-export","commits":["abc1234","def5678"],"card":"1a2b3c4","gates":{"spec":"PASS","quality":"PASS","qa":"PASS"},"tests":{"executed":42,"failed":0,"skipped":1},"refs":{"story":"docs/requirements/...","spec":"docs/spec/..."},"todo":"migrated:backlog#12"}
```

- `outcome` = 一句话结论；卡删除后，AI 与人都靠它回答"做了什么"。
- `card` = 详情卡的 git blob sha，恢复命令：`git show 1a2b3c4:delivery/2026/order-export.md`。
- `todo` = `empty` | `migrated:<目标>` | `open:<原因>`。
- 追加式写入，不改旧行；修正走新行 + `supersedes` 字段。

### 4.2 索引视图

- `delivery/INDEX.md` 从 ledger 生成，按年 / epic / status 分组，给人看。
- `/agile-dev:delivery list|show|search` 查询 ledger；不靠目录浏览。
- 规模参考：2000 个交付 = 2000 行 ledger + 少量活跃卡，单文件仍可读。

### 4.3 与 ainmm 任务台账

- `taskId = deliveryId`；ainmm 台账管状态、时长、token、会话回查线索（本地观测数据，不进 git）。
- delivery ledger 管交付摘要与知识库链接。
- 不重复记录 token / 时长；需要时用 `/ainmm-report` 查任务维度。

## 五、可删除判定（11 条全满足）

| # | 条件 | 判定来源 |
| --- | --- | --- |
| 1 | 已结项，无 wip | ledger `status=done` |
| 2 | 所有门 `PASS`，或仅 `SKIP(替代补验)`；无 `SKIP(未验)` | 门控记录 |
| 3 | 测试 `executed > 0`、`failed = 0`；skipped 原因已记 | Summary |
| 4 | 无未登记债务；每个 `DEBT-` 都有 `docs/debt/` 条目 | 债务扫描 |
| 5 | 长期裁定已蒸馏 ADR；无"待确认" | Decisions |
| 6 | TODO 为空，或全部迁到 backlog / 根 TODO / debt 且有链接 | TODO 区 |
| 7 | 知识库已同步，引用路径有效 | docs refs |
| 8 | 卡片已入 git，ledger 已记 `cardSha` 且可达 | git |
| 9 | 冷却期已过（标准 90 天 / 敏感 1 年），无审计冻结 | 日期 |
| 10 | **可发现**：ledger 有 `outcome`/`commits`/`docs`；commit 带 `Task: <id>` trailer；`resolve` 至少能按一种键命中 | ledger + git |
| 11 | **可恢复**：`cardSha` 可从 git 到达；归档时 `archive.digest` 校验通过 | git + archive |

**"执行没有问题"不能自我声明，也要"未来 AI 找得回来"**：零用例的绿、把 skipped 当覆盖、任何 `SKIP(未验)`，都不算干净；缺 `outcome`、commit 没带 `Task:` trailer、`resolve` 命中不了、`cardSha` 不可达，也不允许删卡。任一条不满足 → 保留卡，并在 gc 输出写明缺哪条。

### 5.1 清理动作

```
1. 确认 ledger 行已提交，含 cardSha + 验证摘要 + docs 链接
2. git rm delivery/2026/order-export.md
3. 提交 chore(delivery): gc order-export（已结项，索引保留）
```

删除后：ledger 行还在，git 历史能找回全文，`docs/` 里有真相。

### 5.2 永不自动删除的情况

- `SKIP(未验)` 未处置；
- 有 open TODO、待确认决策、未登记债务；
- 敏感路径 / 审计冻结 / 事故复盘关联；
- 卡未入 git 或 ledger 缺 `cardSha`；
- 知识库引用失效或未同步；
- 缺 `outcome`、commit 无 `Task:` trailer、`resolve` 命中不了。

### 5.3 可发现性与 AI 关联协议

唯一关联链：

```
story id（docs frontmatter）
   ↕
ledger.id（delivery/ledger.jsonl）
   ↕
commit trailer：Task: <id>
   ↕
ainmm taskId（执行事实：时长/token/会话）
   ↕
archive.recordId（平台冷档）
```

三条发现路径：

1. **当前任务**：入口命令生成或接收 `deliveryId`；写 `.claude/specs/.active-delivery`；`ainmm-task-register start <id>`；每个交付提交带 `Task: <id>` trailer；分支名带 id。
2. **历史检索**：`delivery.py resolve` 按 id / commit sha / 文件路径 / 文档路径 / 标题 / 日期查 `ledger.jsonl`，返回 id + `outcome` + 卡/归档指针。
3. **冷档取全文**：`delivery.py show <id> --remote`；平台不可达 → ledger 摘要 + `git show <cardSha>`。

硬规则：

- **deliveryId 必须稳定可读**：有 story 用 story `id`；没有用 `<YYYYMMDD>-<slug>`；**禁用随机 UUID**。
- **交付提交必须带 `Task: <id>` trailer**，否则 `doctor` 报错，且不允许删卡。
- **ledger 行必须有 `outcome` 一句话结论**，卡删了也能知道"做了什么"。
- **`resolve` 找不到就明确报错**，AI 不许猜。
- 知识库文档不反向引用 taskID；ledger 单向链接 docs，保持真相源干净。

示例流程：

1. AI 看到 `src/export/...`，`git log` 看到 `Task: nexusops-plugins/order-export`；
2. `delivery.py show nexusops-plugins/order-export` → ledger 摘要；本地卡已删 → 平台 URL + `git show <cardSha>`；
3. 平台可访问 → 取全文和证据；不可访问 → 摘要 + git 历史仍够回答"做了什么、验证结果、改了哪些提交"。

### 5.4 风险矩阵

| 风险 | 具体场景 | 影响 | 对策 |
| --- | --- | --- | --- |
| 删后 AI 不知道 taskID | 新会话只看到代码 | 找不回决策、测试、偏离上下文 | ledger 永久在 git + commit trailer + `resolve` |
| 平台不可达 / 无权限 | 离线、CI、权限收回 | 档案打不开 | ledger 摘要 + `git show cardSha` |
| taskID 漂移 / 复用 | story 改名、quick 任务重名 | 关联到错误任务 | 稳定 ID + alias 表 + 平台 recordId |
| commit 与 task 断链 | 提交没写 taskID | 无法从代码反查 | commit `Task:` trailer 强制 + doctor |
| 证据丢失 | 删掉 evidence | 无法证明测试真跑过 | ledger 留计数摘要 + 可选证据包 |
| 平台记录可编辑 | 归档后被修改 | 审计失真 | 不可变版本 + digest 校验 |
| 平台保留期短 | 自动清理 | 档案消失 | 保留期 ≥ 审计要求 + 定期导出 |
| 知识库漂移 | docs 后来改了 | 旧结论误导 | refs + 复核标记 |
| AI 猜测 | 找不到记录 | 幻觉编造 | `resolve` 找不到就明确失败，禁止猜 |
| 跨仓 / 多仓 | taskID 不含 repo | 串账 | ID 带 repo 前缀 |
| CI / 离线 | 无网络 | 无法查询 | ledger / 卡在 git，平台只做增强 |

### 5.5 方案对比

| 方案 | repo 噪音 | AI 可发现 | 离线 / CI | 审计 | 复杂度 | 适用 |
| --- | --- | --- | --- | --- | --- | --- |
| A 全留 git | 高 | 强 | 强 | 强 | 低 | 低数量 / 高价值 |
| B 只平台 | 低 | 弱 | 弱 | 弱 | 中 | 不推荐 |
| C hybrid（ledger 在 git + 平台冷档） | 中 | 强 | 强 | 强 | 中 | **推荐** |

推荐 C：ledger 永久在 git，卡片短期在 git，平台只做冷副本，高风险不删。

## 六、`delivery gc` 命令

```
/agile-dev:delivery gc --dry-run
/agile-dev:delivery gc --apply --older-than 90d
```

- 逐卡检查 11 条；
- 输出「可删 / 阻塞（缺哪条）」；
- 没有 ledger 行或 `cardSha` 的一律不删；
- 默认 dry-run，`--apply` 才动文件；
- 删除前强制确认 ledger 行已提交。

## 七、单一真相源与防漂移

1. **内容单源**：能在 `docs/` 找到的句子，卡里只能有链接；判断法「能不能原样粘回 docs，能就不该写在卡里」。
2. **引用可校验**：卡 frontmatter 的 `refs` 记录路径；`gc` / `status` 核对有效性，失效标「引用失效」。
3. **引用单向**：卡 → docs 允许；docs → 卡禁止（tracked 文档不引过程产物）。
4. **交付即蒸馏**：长期裁定 → ADR；债务 → `docs/debt/`；契约/模型变化 → 对应知识文档同批更新。Decisions 里只留「已蒸馏 → ADR-xxx」。
5. **Decisions 与 ADR 分工**：Decisions 记「这次交付为什么这么定」；ADR 记「团队长期为什么这么定」。

## 八、git 边界

| 内容 | git | 生命周期 |
| --- | --- | --- |
| `delivery/ledger.jsonl` / `INDEX.md` | ✅ | 永久 |
| 详情卡 `delivery/<year>/<id>.md` | ✅ | 活跃 + 冷却期；满足 11 条后删除，git 留存 |
| 知识库更新（story / spec / 架构 / ADR / debt） | ✅ | 永久 |
| 代码提交 | ✅ | 永久 |
| `.claude/specs/<id>/tasks.md` | ❌ | 随任务 |
| `.claude/specs/<id>/evidence/` | ❌ | 7–30 天 |
| `.claude/specs/<id>/state.json` | ❌ | 派生，可重算 |
| 凭据 / 密钥 | ❌ | 只放 `project.local` |

硬约束：tracked 的卡不得链接 `.claude/specs/` 里的 evidence；需要共享证据时走 CI artifacts。

## 九、实施拆分

### A. ADR（前置）

- [ ] 新 ADR：三层模型（docs 真相 / delivery 台账 / git 历史）、ledger.jsonl 与详情卡结构、11 条清理判定、cardSha 恢复机制。
- [ ] 检查是否取代/细化 [adr-20261104-delivery-decision-risk-ledger.md](../../docs/decisions/adr-20261104-delivery-decision-risk-ledger.md)。
- [ ] 更新 `docs/README.md` 索引与 `AGENTS.md` 仓库地图（新增 `delivery/`）。

### B. 台账与卡片模板

- [ ] 详情卡模板：frontmatter + Intent / Plan / Decisions / Summary / TODO 五段。
- [ ] `ledger.jsonl` schema 与追加命令。
- [ ] `INDEX.md` 生成器。
- [ ] 模板落 `plugins/agile-dev/` 的模板目录或 `scripts/`。

### C. 入口接线

- [ ] `/agile-dev:design`：起跑建卡写 Intent；定稿后补 refs。
- [ ] `/agile-dev:ui`：设计系统/规范仍进知识库；卡内只记引用与评审结论。
- [ ] `/agile-dev:director`：方案批准后补 Plan；执行中维护 `.claude/specs/<id>/tasks.md`；收尾补 Summary / TODO，写 ledger 行，执行蒸馏。
- [ ] `/agile-dev:quick`：满足建卡门槛时建卡；否则只写 ainmm 任务台账。
- [ ] agent 保持「只返回内容、主会话落盘」。

### D. 脚本机制（核心）

- [ ] `plugins/agile-dev/scripts/delivery.py`：单脚本多子命令，Python stdlib（JSONL + git subprocess + 简单 XML/文本解析）。
- [ ] `plugins/agile-dev/scripts/delivery.sh`：解释器解析链（`python3 → python → py`，逐个 `--version` 探测，跳过 WindowsApps stub），exec Python。
- [ ] 子命令：`init` / `verify` / `close` / `status` / `resolve` / `show` / `index` / `gc` / `doctor`（平台归档后置时再加 `archive`）。
- [ ] `resolve`：按 id / commit sha / 文件路径 / 文档路径 / 标题 / 日期查 ledger，返回 id + `outcome` + 卡/归档指针；找不到明确报错，禁止猜。
- [ ] `show`：本地卡优先；卡已删 → ledger 摘要 + 归档 URL + `git show <cardSha>` 恢复命令。
- [ ] 提交 trailer 校验：交付提交缺 `Task: <id>` 时 `doctor` 报错，且该卡不允许 `gc`。
- [ ] `verify`：解析 `evidence/` 的 JUnit XML / runner 输出，算 `executed / failed / skipped`；模型不能手敲计数。
- [ ] `close`：校验卡内五段、写 ledger 行、算 cardSha（`git hash-object`）、重建 INDEX；`--evidence` 缺失或解析失败不得标 done。
- [ ] `gc`：11 条判定；默认 dry-run；`--apply` 只 `git rm` 可删文件、打印建议 commit message，不自动提交；缺 ledger 行 / cardSha 一律不删。
- [ ] `doctor`：重复 id、缺 cardSha、死链、孤儿卡、INDEX 漂移。
- [ ] 退出码：`0` 成功/全部可删；`1` 有阻塞/不干净；`2` 输入或环境错误。
- [ ] `/agile-dev:delivery gc|list|show|search|doctor` command；`/agile-dev:status` 薄壳调 `delivery.py status`。
- [ ] `scripts/tests/test_delivery.py`：干净卡、`SKIP(未验)`、零用例、open TODO、待确认决策、未登记 DEBT、缺 cardSha、索引重建、doctor 死链等 fixtures。
- [ ] `references/delivery-ledger.md`：调用方式、出参、退出码、11 条判定与 schema；不内嵌脚本逻辑。

### E. 自动采集（可选，后置）

- [ ] `PostToolUse` + `Bash` matcher hook：记录测试/构建命令、退出码、测试总数。
- [ ] 归属用 `.claude/specs/.active-delivery` 标记文件。
- [ ] 静默、非阻塞、跨 Claude Code / ZCode。

### F. mod 面板（可选，后置）

- [ ] 等 ledger + state 稳定后再评估；仅 Claude Code，ZCode 降级为 status 命令。

### G. 规则与索引

- [ ] ainmm initialize 是否创建 `delivery/` 与对应忽略项。
- [ ] nexusops-rules 新规则：卡不得复制 docs 正文、tracked 文档不得链接 `.claude/specs/`、evidence 不得入 git、ledger 行缺 cardSha 不得删卡。
- [ ] 插件 README / PREREQUISITES 说明。

## 十、验收标准

- [ ] 100 个交付：`ledger.jsonl` 100 行，详情卡只保留活跃/冷却期内的少量。
- [ ] 删除一张干净卡后：ledger 行仍在，`git show <cardSha>:<path>` 能恢复全文。
- [ ] 存在 `SKIP(未验)` / open TODO / 待确认决策 / 未登记债务的卡，`gc` 拒绝删除并列出原因。
- [ ] `docs/` 无交付过程副本；卡的 refs 全部指向长期载体。
- [ ] `delivery gc --dry-run` 对每张卡输出「可删 / 阻塞」及依据。
- [ ] 卡片删除后，`INDEX.md` 仍能从 ledger 重建。
- [ ] tracked 卡无 `.claude/specs/` 链接；docs 无反向引用。
- [ ] `delivery.py verify` 从 evidence 解析计数；手敲计数不能进 ledger。
- [ ] `delivery.py close` 对缺段、缺 evidence、解析失败的卡拒绝标 done。
- [ ] `delivery.py doctor` 能抓重复 id、缺 cardSha、死链、孤儿卡、INDEX 漂移。
- [ ] 退出码 `0/1/2` 与 `references/delivery-ledger.md` 一致；`gc --apply` 不自动 commit。
- [ ] `python3 -m unittest discover plugins/agile-dev/scripts/tests` 全绿。

## 十一、待拍板

- [ ] 详情卡冷却期：标准 90 天 / 敏感 1 年是否合适。
- [ ] 卡片是否必须入 git 才能删（建议是，否则无法恢复）。
- [ ] ledger 用 JSONL（推荐，追加式、行 diff）还是 Markdown 表。
- [ ] 建卡门槛的具体阈值。
- [ ] 是否把 `delivery/` 纳入 ainmm initialize 标准产物。
- [ ] 自动采集 hook 是否进第一版。
- [ ] mod 面板是否立项。
- [ ] 平台选型：接哪家平台，是否有不可变版本、导出 API、满足审计的保留期。
- [ ] taskID 命名：`<repo>/<deliveryId>` vs 平台分配 UUID；别名表怎么维护。
- [ ] 交付提交是否强制 `Task: <id>` trailer（建议是；用 commit-msg 检查或 review gate）。
- [ ] `resolve` 的检索面：是否索引文件路径 / 文档路径 / 提交 sha（建议都做）。
- [ ] 低交付量（如 <100）时是否根本不做平台归档，直接全留 git。
- [ ] 归档是否包含 evidence bundle；平台存储配额与访问权限。
- [ ] 归档后本地卡保留期：直接删 vs 再留 30 天。

## 十二、平台化冷归档（可选，后置）

> 定位：平台是**冷归档副本**，不是唯一档案。docs 是真相，ledger 行是长期指针，git 是兜底，平台只是按 taskID 打开全文的地方。

### 12.1 四层

| 层 | 内容 | 永久 |
| --- | --- | --- |
| `docs/` | 需求 / spec / 架构 / ADR / 债务 | ✅ 真相源 |
| `delivery/ledger.jsonl` | taskID、提交范围、门控、测试计数、docs 链接、归档引用 + digest | ✅ 必须留 git |
| 详情卡 | 五段叙事 | 稳定后归档并删除 |
| 平台冷归档 | 卡片 + 可选证据包的不可变副本 | 按平台保留策略 |

### 12.2 归档前置条件

- [ ] 交付已结项、冷却期已过（标准 90 天 / 敏感 1 年）。
- [ ] 11 条清理判定全部通过，其中必须显式满足：ledger 有 `outcome`、交付提交带 `Task:` trailer、`resolve` 能命中、`cardSha` 可达、archive digest 校验通过。
- [ ] 卡片已提交 git，ledger 已记 `cardSha`。
- [ ] 平台归档成功，返回 `recordId` 与 `digest`，digest 与本地卡一致。
- [ ] taskID 全局稳定（建议 `<repo>/<deliveryId>`），平台 `recordId` 另存。
- [ ] 平台记录不可变/带版本、可导出备份、保留期满足审计要求。

### 12.3 ledger archive 块

```json
"archive": {
  "system": "内部交付平台",
  "taskId": "nexusops-plugins/order-export",
  "recordId": "T-2026-0842",
  "url": "https://.../tasks/T-2026-0842",
  "digest": "sha256:...",
  "archivedAt": "2027-02-14"
}
```

### 12.4 脚本动作

- [ ] `delivery.py archive <id> --provider <name>`：导出卡片（+可选证据包），校验 digest，写 ledger `archive` 块；平台不可达时失败退出，不假装归档。
- [ ] `delivery.py show <id>`：本地卡优先；否则 ledger 摘要 + 归档 URL + `git show <cardSha>` 恢复命令。
- [ ] `gc` 增强：有有效 `archive.digest` 才允许删本地卡；否则只删 evidence。
- [ ] `doctor` 增强：归档块缺失、digest 不匹配、recordId 冲突、孤儿归档。
- [ ] provider 适配器：平台地址/token 放 `project.local`，provider 配置放 `.claude/agile-dev.yaml`；标准 CLI/`curl`，不注册常驻 MCP。

### 12.5 不能只归档到平台

- 敏感路径八类；事故复盘 / 审计冻结 / 监管要求；
- 有未了结 TODO / 待确认决策 / 未登记债务；
- 平台保留期不足或不支持不可变版本；
- 跨仓库交付（taskID 映射易断）。

### 12.6 落地顺序

1. 先做本地机制（ledger + 卡 + gc），不接平台；
2. 手动归档 10 张稳定低风险旧卡做试点，校验 digest；
3. 平台 API 稳定后接 provider，`gc` 把归档成功作为删卡前置；
4. 平台能存对象存储时，再归档 evidence bundle。

## 十三、明确不做

- 不为一个需求建 5 个文件；5 个 section 在同一张卡里。
- 不把交付台账当知识库或真相源。
- 不无限保留所有详情卡；满足 11 条即清理，git 兜底。
- 不在缺 ledger 行 / cardSha 时删卡。
- 不复制需求 / spec / 架构正文。
- 不提交原始 XML、日志、截图、coverage。
- 不引入 workflow 扇出；不先做 mod 面板。
- 不把平台归档当唯一档案或真相源；平台不可达 / digest 未校验时不删本地卡、不假装归档。
- 不在未记录 taskID / recordId 映射时依赖平台检索。