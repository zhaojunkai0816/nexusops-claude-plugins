---
name: ainmm-self-improving
description: AINMM Self-Improving 持续学习闭环——任务收尾按五类学习事件（verified/refuted/insufficient/correction/outdated）提取沉淀、落既有载体零新载体、稳定模式两型升维（知识 ≥3 次进 rules / 重复操作 ≥3 次固化 skill·hook）、update 效果回写。当用户要「沉淀经验/记一下这次的教训/踩坑要不要记下来/用户纠正了什么记住/经验回写/学习事件提取/重复操作固化成 skill/这个流程每次都手写要不要沉淀成工具/Self-Improving/认知闭环」，或任务收尾做回写、问某次试错值不值得记时使用。不要用于：skill 使用观测报告（用 ainmm:ainmm-observation）、成熟度评估打分（用 ainmm:ainmm-guide）、memory 存放格式细节（见项目 AGENTS.md「记忆」段）、上下文初始化（/ainmm:initialize）、command/agent 编排层的设计（用户主动创建，不在本 skill 升维路由内）。
user-invocable: false
---

# ainmm-self-improving —— Self-Improving 持续学习闭环

学习不是任务结束后的复盘模块，而是贯穿发现/分析/执行/修复全过程的机制：任务收尾按**五类学习事件**提取沉淀 + 识别**重复多步操作**，落项目既有知识载体、稳定模式两型升维（知识进 rules / 操作固化 skill·hook），`/ainmm:update` 效果回写，下次任务注入——「结论沉淀 → 知识增强 · 能力固化 → 结构更新 → 下次推理更准、流程少手写」的认知闭环（更早发现 · 更少试错 · 更准归因 · 更稳修复）。

项目侧机制由 `/ainmm:initialize` 生成的 collaboration-contract 骨架与 AGENTS.md「记忆」段携带（SOP ② 注入 / ⑧ 提取钩子）；沉淀载体约束见下「架构」节。

## 架构（零新知识载体 + 操作固化能力载体）

知识沉淀的形态就是既有载体的条目——不建案例库、不加新知识文档类型、不在项目新建 rules 文件；操作固化走平台既有能力载体：

- **知识载体**：`.claude/memory/<name>.md` + 根 `MEMORY.md` 索引（本地个人工作记忆）+ `.claude/rules/known-bad-patterns.md` 反例条目（团队真相源，`/ainmm:initialize` 产的三层体系）。落 memory 前先过团队知识分流判据（见项目 AGENTS.md「记忆」段），团队级判例/约定优先落 rules/pitfalls/docs，memory 收个人工作态与时序细节。
- **能力载体**：项目 `.claude/skills/<name>/SKILL.md` 与 `.claude/settings.json` hooks——重复操作 ≥3 次跨会话、用户确认后固化（command/agent 是用户主动建的编排层，不在升维路由内）。
- **提取入口**：协作契约 SOP ⑧ 回写（`ainmm:ainmm-norms` 的 collaboration-contract.md——initialize 生成项目 rules 的骨架——携带钩子）。
- **注入入口**：SOP ② 状态恢复（同上，含项目 `.claude/skills/` 既有固化能力优先复用）。
- **回写入口**：`/ainmm:update` 对账三态 + 两型升维建议 + 固化效果对账。

## 何时用 / 何时不用

- **用**：任务收尾（SOP ⑧）提取学习事件 + 识别重复操作；用户说「沉淀一下/这次的教训记一下/用户纠正了什么/这个流程每次都手写」；`/ainmm:update` 做沉淀效果回写对账与固化提议。
- **不用**：skill 使用观测报告（`ainmm:ainmm-observation`——插件库维护视角的姊妹环）；memory 存放格式细节（项目 AGENTS.md「记忆」段）；成熟度评估（`ainmm:ainmm-guide`）；command/agent 编排设计。

## 0. 闭环全景与两环分工

```
任务执行（SOP ①-⑦，过程产物可回放：假设表/审查记录/驳回对话）
      │  收尾 SOP ⑧ 按学习事件清单提取（§1 五类）
      ▼
沉淀判据自判（§3 宁缺毋滥）→ 元数据补齐（§4 来源/边界/时间）
      │  落点路由（§5）
      ▼
项目知识库（memory / known-bad-patterns / pitfalls / AGENTS / gates）
  ＋ 能力载体（项目 .claude/skills/ 与 hooks——重复操作 ≥3 次固化，§5 操作型升维）
      │  代码变化 → CRG 图谱增量更新（既有 post-commit hook，不重复造）
      │  知识变化 → /ainmm:update 效果回写（§7 三态 + 固化效果对账）
      ▼
下次任务 SOP ② 按任务关键词注入已有沉淀（含已排除路径/用户纠正）
      → 更早发现 · 更少试错 · 更准归因 · 更稳修复
```

与 observation 飞轮的分工（两环并行不混）：

| | Self-Improving（本 skill） | observation 飞轮 |
| --- | --- | --- |
| 沉淀对象 | 项目业务知识（经验/陷阱/纠正） | 插件库 skill 体系（description/分级/取舍） |
| 视角 | 项目视角，知识进项目 git | 维护视角，数据进全局台账 |
| 执行入口 | SOP ⑧ 提取 + `/ainmm:update` 回写 | `ainmm:ainmm-observation` 报告 |

## 1. 学习事件类型学（五类）

任务收尾时按五类清单过一遍会话，逐类识别：

| 类型 | 什么算 | 必带内容 |
| --- | --- | --- |
| **verified** 已验证的判断 | 假设被证据确认、方案被 Gate/测试证实、根因结论成立 | 结论 + 证据 |
| **refuted** 被排除/被驳回 | 假设证伪的路径、结论被用户驳回、review block | **失败原因**（为什么错/为什么被驳回） |
| **insufficient** 证据不足 | 本次没查实、差什么证据 | 取证线索（下次先查什么） |
| **correction** 用户纠正 | 用户改了 AI 的方向/产出/偏好 | 用户纠正要点 + 正确做法 |
| **outdated** 知识过时 | 发现 memory/rules/AGENTS 与代码现状不符 | 哪条过时 + 现状是什么 |

- **correction 与 refuted 一律沉淀**，不进「值不值得」判断（§3）——用户纠正与失败路径本身就是最高价值信号。
- **outdated 不手改**：rules 是项目真相源，走 `/ainmm:update` 提议-确认流修正。

## 2. 捕获时机（轻量，不打断执行流）

- **过程中不要求边做边写**——执行流不打断；假设表（`debug:debug-method` 假设评分制）、审查 block 记录、用户驳回对话本身就是可回放的原始记录。
- **收尾在 SOP ⑧ 一次性结构化提取**：按 §1 五类清单过会话，产出新记忆条目 / 反例条目 / todo；**同时过一遍重复操作清单**——本次哪些操作是固定 ≥3 步、每次同序、上次会话也做过的（操作型沉淀入口，判据与固化见 §3/§5）。
- **收尾报 outcome（与提取并行，漏报可容忍）**：本会话实际用过且能判断效果的知识（skill / memory 条目 / rules 引用），跑一次观测采集自报成败。
  - 命令：`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/obs-capture.py" outcome <success|failure> --skills "<逗号分隔全名>" --memo "<一句话原因>"`（`${CLAUDE_PLUGIN_ROOT}` 不可用时 Glob 定位 `**/ainmm/scripts/obs-capture.py`）。
  - 纪律：结果只认双值、只在收尾报（任务中途判不了成败）、只报真用过的、失败的一句话原因最有价值（负例反哺原料）；采集免闸门（遥测非落盘知识），观测被关闭时静默跳过不报错。
- **中途打断/上下文压缩前**：学习事件清单随未完成工作落 `.claude/todo/<YYYYMMDD>-<slug>.md`（**日期在前**，slug 内容语义；待续清单本就含踩坑记录），下次会话可续提——学习事件不随会话蒸发。
- **todo 记录格式**：按 `ainmm:ainmm-norms` 协作契约 §3.2 执行，不在此重复。

## 3. 沉淀判据（agent 自判，宁缺毋滥）

沉淀的成本不在写，在下次 recall 时的信噪比——防腐化第一道在入口。

**必沉淀（不判断直接记）**：
- 用户纠正（correction 全量）
- 被驳回/被排除的路径（refuted 全量——不记下次重走一遍弯路）
- 绕了大弯才发现的（试错成本高，不记下次再付一遍）
- 反直觉的（「看起来该 X 其实要 Y」——不记下次还会踩）

**值得沉淀（自判，两条都满足才记）**：
- 可复用：别的任务/别的会话也会遇到
- 有边界条件：能写清什么条件下成立（无边界的一次性结论不记）

**不沉淀（防垃圾场）**：
- 一次性的任务进度（进 `.claude/todo/<YYYYMMDD>-<slug>.md`，日期在前，不进 memory）
- 顺手就能查到的（README/代码里明摆着的）
- 未验证的猜测（insufficient 只记取证线索，不记猜测本身）

**五问自检**——能回答其一才值得沉淀：这条沉淀回答了「任务怎么做 / 工具怎么用 / 出错怎么办 / 结果可靠吗 / 什么场景适用」中的哪个？一个都答不上 → 不沉淀。

**操作型判据（重复操作，三条都满足才记）**：

- **可复用**：固定 ≥3 步、每次同序、跨会话还会做（单会话内的重复不算——可能只是本次任务长）。
- **可指令化**：能写成步骤清单——写不清 = 流程还不稳定，不记不固化（固化了下次还得临场改）。
- **先查重**：项目 `.claude/skills/` 与插件库既有 skill 未覆盖（已有覆盖的直接用 + 提议改其边界，不重复造）。

## 4. 元数据纪律（有来源、有边界、有版本）

每条沉淀三件套（与项目记忆约定既有 frontmatter 兼容，不新增字段）：

- **有来源**：证据是什么（测试结果/日志/trace/用户原话/Git commit），写进正文——无证据的结论不沉淀。
- **有边界**：`description` 写清适用场景与不适用场景——**不匹配则不使用**（§6 注入时按边界匹配，边界不清宁可不用也不用错）。
- **有版本**：相对日期转绝对（项目记忆约定）；条目修订时**更新而非叠加**（一条一事实，发现重复即合并）。

## 5. 落点路由

按「架构」节的零新知识载体约束，逐事件落位：

| 事件类型 | 落点 | 形态 |
| --- | --- | --- |
| verified 可复用判断 | `.claude/memory/<name>.md`（type: project/reference） | 结论 + 证据 + 边界 |
| verified 踩坑类 | 双写：memory + `.claude/rules/known-bad-patterns.md`（既有约定） | 时序进 memory、结构化提炼进红线 |
| refuted | known-bad-patterns 反例条目（❌ 错 → 为什么错）或 memory（type: feedback） | **失败原因必带** |
| insufficient | memory（description 写清「下次先查什么」） | 取证线索 |
| correction | memory（type: feedback，既有 Why + How to apply 格式） | 用户纠正 |
| outdated | 不落盘——提示跑 `/ainmm:update` | 对账走 update 提议-确认 |
| 操作型（重复多步流程） | memory（type: project，记步骤清单 + 出现计数） | 步骤 + 计数，≥3 次升维固化（下） |

> **落点纪律**：correction/refuted 中含**团队级判例/约定**的部分必须落团队载体（known-bad-patterns/pitfalls/rules/docs），否则换机器即丢；分流判据见项目 AGENTS.md「记忆」段，不在本 skill 重复。

**写入检查（落 memory 前的确定性近重复检查，fail-open）**：新条目落盘前跑 `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/memory-write-check.py" --root <项目根> --text "<新条目正文>"`——与既有条目相似度 ≥0.85 → 不追加平行副本：合并改写进旧条目，或确属推翻旧知识时旧条目标 `superseded_by: <新条目名>` 后重写。检查零 LLM、写入即检、只警告不硬拒（防灌爆）；「该不该沉淀」的语义判断归 §3 沉淀判据，两者互补不互替。

**两型升维（固化纪律）**——同类沉淀第 **3** 次出现才固化，**一次不固化，稳定才固化**（从大量轨迹提取出稳定模式，才沉淀为经验实体）：

| 升维型 | 判据 | 固化目标 |
| --- | --- | --- |
| **知识型** | 同类学习事件 ≥3 次 | rules 自动加载层（known-bad-patterns 红线 / verification-gates 检查项） |
| **操作型** | 同类重复操作 ≥3 次跨会话 | **能力载体**（下表选型） |

操作型固化选型（`/ainmm:update` 对账时提议、用户确认后落盘）：

| 操作特征 | 固化载体 | 落点 |
| --- | --- | --- |
| 人工按步骤执行、需人确认/回退的流程（发版/数据订正/权限/交接） | SOP | `docs/sop/<流程>.md`（形成判据与生命周期以 `knowledge:knowledge-writing` 方法论 SOP 节为准） |
| 每次靠语义理解执行的多步流程 | skill | 项目 `.claude/skills/<name>/SKILL.md` |
| 确定性模式匹配/脚本可做（lint 级检查、通知） | hook | 项目 `.claude/settings.json`（hook 静默红线：失败不报错不阻塞） |

- **SOP 与能力固化的分工**：人执行的重复流程先落 SOP（高风险首次执行前写，其余第 2 次前补）；跨会话 ≥3 次且可指令化再固化 skill/hook，SOP 瘦身为「何时调 skill + 人工确认点」。

- **command / agent 不进升维路由**——那是用户主动创建的编排层（如项目 `.claude/commands/`、`.claude/agents/` 的自建编排；插件编排入口一律 skill 形态），self-improving 只自动提议 skill / hook。
- **通用性路由**：判定跨项目通用（不依赖本项目业务名/结构）→ 提议进 nexusops-plugins 插件库（skill 形态为主，只提议 + 给迁移草稿，人在插件仓库走 plugin-dev 流程发版）——项目环发现模式 → 插件库沉淀 → observation 台账验证使用，两环接成完整自循环。
- **固化产物质量底线**：description 两段式边界（「当用户要…」触发词 + 「不要用于…」边界段）；SKILL.md <500 行、细节移 references。
- **两区制生效（草稿 → 转正）**：升维固化的项目 skill 落盘先带 `disable-model-invocation: true`（草稿区：用户 `/` 可显式调、Claude 不自动加载——未验证的方法论不自动触发）；同类任务再出现 1–2 次验证流程稳定 → `/ainmm:update` 对账时提议转正（去 flag，用户确认）。hook 型固化以「先手动接一次验证无误报」为草稿等价物，再进 settings.json。
- **固化后处置**：原 memory 条目改指向（description 改「流程已固化为 skill x」，正文保留步骤与计数），不删历史。

**与项目记忆约定「不保留已知错误的旧 memory」的兼容性**——两者不冲突：

- 负样本（refuted）沉淀的是**「为什么错」的结构化知识**（时间点上的失败原因 + 反例形态），不是过时的事实陈述。
- 过时事实（outdated：曾经对、现在错）不保留——走 update 以现状为准修正或删除（项目记忆约定）。
- 判别一句话：内容是「这个做法为什么错」→ 保留（反例）；「这个信息已经变了」→ 删（过时）。

## 6. 注入（下次任务消费）

- **SOP ② 状态恢复**：按任务关键词查根 `MEMORY.md` 索引 + 已加载的 rules——**含已排除路径（refuted）与用户纠正（correction）**，同类问题不重走已证伪的弯路。
- **匹配纪律**：条目边界与当前任务不符 → 不使用（§4 的边界就是为这一步写的）；命中后发现不适用 → 记 correction/outdated，进 §7 效果回写。
- 效果：探索空间被压缩（「给 Agent 开天眼」）——更少试错 = 更少 token + 更快收敛，这是 Self-Improving 的直接产出。

## 7. 效果回写（/ainmm:update 对账三态）

沉淀不是写完就结束，update 对账按三态处理：

- **更新（有效）**：引用的 file:line/命令/路径仍成立、边界仍准 → 保留。
- **降权（存疑）**：命中后发现不适用/被再次纠正 → 标注存疑并修订边界——**不是直接删**，失败本身是知识。
- **停用（过时）**：引用的代码/命令/路径已变 → 以现状为准修正或删除（项目记忆约定）。

另两项对账：同类沉淀 ≥3 次未升维 → 两型升维建议（知识型进 rules / 操作型固化 skill·hook，用户确认后落盘，见 §5）；索引↔正文对账（既有）。

**固化效果对账（升维出的 skill）**：观测台账 `~/.claude/observation/events.log` 的 `skill` 事件采集**所有** Skill 工具触发（含项目级 skill，不按插件过滤）——对账时 grep 台账拿「固化后用没用」的客观证据：固化后同类任务仍次次手写不走 skill → description 边界没写好（修两段式边界）或流程其实不稳（降级回 memory 条目）；hook 型固化（无人受益/误报频发）靠 update 人工对账修正——固化不是终点，效果闭环。

## 8. 反模式（正反成对）

**反模式一：什么都沉淀（把 memory 当流水账）**
- 反例：每次任务结束把过程叙述全写进 memory——索引膨胀，下次 recall 全是噪音。
- 为什么错：沉淀的成本不在写，在信噪比；垃圾场比空库更糟（真正的经验被淹没）。
- 正例：按 §3 判据过滤——进度进 todo、猜测不记、能查到的不记、五问答不上的不记。

**反模式二：把「保留负样本」做成「保留过时事实」**
- 反例：发现 memory 里写的端口已变，于是在旁边追加「注意：新端口是 X」——新旧两段并存。
- 为什么错：两条半对半错的信息比一条错的更误导；违反项目记忆约定「以现状为准」。
- 正例：过时事实走 update 修正/删除；负样本只沉淀「为什么错」的结构化反例（known-bad-patterns 反例条目）。

**反模式三：收尾不提取（终点式回写的老毛病）**
- 反例：任务交付只交结论，假设表/被驳回方案随会话蒸发——下次同类问题从头再试。
- 为什么错：Self-Improving 的产出就在过程产物里，不提取等于没学。
- 正例：SOP ⑧ 按五类清单过一遍——correction/refuted 全量、verified 按判据、outdated 转 update。

**反模式四：什么都固化（skill 膨胀）**
- 反例：两步小操作也建 skill；确定性检查（grep 级模式匹配）固化成 skill 而不是 hook——每次靠语义加载，贵且不如脚本可靠。
- 为什么错：载体成本在 recall 信噪比；skill 一旦触发全程在上下文，膨胀比 memory 更贵（memory 只在 recall 时进）。固化太滥与 §3 垃圾场同病。
- 正例：≥3 次跨会话 + 可指令化才固化；按选型表匹配特征——语义流程进 skill、确定性检查进 hook。

## 自检（任务收尾提取学习事件时）

- [ ] 用户纠正全部提取（correction 一律沉淀，type: feedback）。
- [ ] 被排除路径/被驳回结论带失败原因（refuted 全量）。
- [ ] 证据不足的记了「下次先查什么」（insufficient 只记取证线索，不记猜测）。
- [ ] 每条沉淀有来源（证据）、有边界（description 适用/不适用）、有绝对日期。
- [ ] 不沉淀清单过了（进度进 todo、能查到的不记、五问答不上的不记）。
- [ ] 发现知识过时没有手改——提示跑 `/ainmm:update`。
- [ ] 重复操作过了识别：固定 ≥3 步、跨会话重复的流程已记操作型沉淀（步骤清单 + 计数）。
- [ ] 固化候选不重复造：项目 `.claude/skills/` 与插件库既有 skill 已覆盖的直接用，不再建。
- [ ] 索引同步：根 `MEMORY.md` 已加对应行。

## 与 ainmm 其他能力的衔接

- **协作契约 SOP ②⑧ 钩子**：`ainmm:ainmm-norms` 的 collaboration-contract.md（initialize 生成项目 rules 的骨架）携带注入与提取入口；AGENTS.md「记忆」段的写入时机含学习事件提取。
- **/ainmm:update**：效果回写三态（更新/降权/停用）+ 两型升维（知识 ≥3 次进 rules 自动加载层 / 操作 ≥3 次固化项目 skill·hook，用户确认后落盘）+ 固化效果对账（grep 观测台账 `~/.claude/observation/events.log` 拿 skill 用没用证据）。
- **跨项目通用操作 → 插件库**：升维时判定通用的操作提议进 nexusops-plugins（只提议 + 迁移草稿），observation 环台账验证使用——两环接成完整自循环。
- **ainmm-guide 评估**：学习闭环活跃度（memory/known-bad-patterns 学习事件 + 已固化 skill/hooks 更新痕迹）是 D5 自进化的证据。
