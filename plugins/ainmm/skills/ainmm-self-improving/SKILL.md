---
name: ainmm-self-improving
description: "任务收尾沉淀经验与踩坑（用户纠正、被驳回路径、反直觉结论）、把重复操作升级为 skill/hook 并回写经验效果。当用户要「沉淀经验/记一下这次的教训/踩坑要不要记下来/用户纠正了什么记住/经验回写/重复操作固化成 skill/这个流程每次都手写要不要沉淀成工具/Self-Improving/任务收尾做回写/问某次试错值不值得记」时使用。"
user-invocable: true
argument-hint: "<沉淀范围，如：复盘本次会话经验；可省略>"
---

# ainmm-self-improving

## 收尾流程

收尾六步（对应协作契约 SOP ⑧）：

| 步 | 动作 | 完成判据 |
| --- | --- | --- |
| 1 | 按五类清单过会话 | 五类各判有 / 无，有则带齐必带内容 |
| 2 | 过沉淀判据黑白名单 | 每条候选答得上五问之一 |
| 3 | 补元数据三件套 | 无证据结论已删，边界能匹配 |
| 4 | 按落点路由写盘 | 团队级内容在 rules / pitfalls / docs |
| 5 | 跑近重复检查 | 无 ≥0.85 平行副本，或已合并改写 |
| 6 | 报 outcome + 摩擦事件 | 失败给一句话原因；纠正/驳回逐条上报；工具缺失跳过并说明 |

中途被打断或上下文压缩前，未提取完的学习事件落 `.claude/todo/<YYYYMMDD>-<slug>.md`，条目格式按 `ainmm:ainmm-norms` collaboration-contract「待办记录格式」（§3.2）。下次会话续提，事件不随会话蒸发。

## 知识载体

只落既有载体。不建案例库、不加新知识文档类型、不在项目新建 rules 文件。

| 载体 | 用途 |
| --- | --- |
| `.claude/memory/` + `MEMORY.md` | 本地个人工作记忆 |
| `known-bad-patterns.md` | 团队反例真相源 |
| rules / pitfalls / docs | 团队级判例与约定，优先于 memory |
| 项目 skills / hooks | 操作固化能力载体 |

落点：`.claude/skills/<name>/SKILL.md`、`.claude/settings.json`。

新建 memory：

```bash
nexusops-knowledge memory new --slug <kebab> --description <摘要> --type <类型>
```

- 落 memory 前先过团队知识分流判据，见项目 AGENTS.md「记忆」段。
- command / agent 是用户主动建的编排层，不进升维路由。
- 提取入口：协作契约 SOP ⑧ 回写。注入入口：SOP ② 状态恢复。
- 回写入口：`/ainmm:ainmm-update` 对账三态 + 两型升维建议 + 固化效果对账。

与 observation 分工：

| | Self-Improving | observation |
| --- | --- | --- |
| 沉淀对象 | 项目业务知识（经验 / 陷阱 / 纠正） | 插件库 skill 体系（description / 分级 / 取舍） |
| 视角 | 项目视角，知识进项目 git | 维护视角，数据进 `~/.nexusops/observation/` |
| 入口 | SOP ⑧ 提取 + `/ainmm:ainmm-update` 回写 | `ainmm:ainmm-observation` 报告 |

## 捕获时机

- 过程中不边做边写。假设表（`debug:debug-method` 假设评分制）、审查 block 记录、用户驳回对话本身就是可回放的原始记录。
- 收尾在 SOP ⑧ 一次性结构化提取，产出新记忆条目 / 反例条目 / todo。
- 提取时同过重复操作，判据见「沉淀判据」的操作型三条。
- outcome 与提取并行，漏报可容忍。只报本会话真用过且能判断效果的知识，采集中在收尾。

```bash
nexusops-observability outcome <success|failure> --skills "<逗号分隔全名>" --memo "<一句话原因>"
```

- 结果只认 success / failure，失败的一句话原因最有价值，是负例反哺原料。
- 采集免闸门。`command -v nexusops-observability` 为空时跳过并说明依赖未安装，不阻塞收尾。
- 观测被关闭时静默跳过，不报错。

### 摩擦上报

每条 correction / refuted 收尾时上报一条摩擦事件，供观测报告算「纠正密度」（条数 / 会话）：

```bash
nexusops-observability friction --type correction --layer reference --skill ainmm:ainmm-knowledge --memo "术语关系纠正：底纹词不是氛围词"
```

- `--type`：correction / refuted / insufficient。
  - verified / outdated 不上报。
- `--layer`：按「缺在哪一层」选 description / skill-body / reference / rule / scripts / knowledge。
  - 判不准用 unknown，不硬塞。
- `--skill`：关联 skill 全名。不关联写 `-`。
- 一条纠正报一条，memo 写正确做法一句话，不贴对话原文。
- 只做语义判断，不用关键词猜「好的 / 继续」是不是纠正。
- CLI 无该子命令（旧版）或观测关闭时静默跳过，不阻塞收尾。

## 五类学习事件

| 类型 | 什么算 | 必带内容 |
| --- | --- | --- |
| verified 已验证判断 | 假设被证据确认、方案被 Gate / 测试证实、根因结论成立 | 结论 + 证据 |
| refuted 被排除 / 驳回 | 假设证伪的路径、结论被用户驳回、review block | 失败原因（错因 / 驳回理由） |
| insufficient 证据不足 | 本次没查实、差什么证据 | 取证线索（下次先查什么） |
| correction 用户纠正 | 用户改了 AI 的方向 / 产出 / 偏好 | 纠正要点 + 正确做法 |
| outdated 知识过时 | memory / rules / AGENTS 与代码现状不符 | 哪条过时 + 现状是什么 |

## 沉淀判据

| 判定 | 条件 |
| --- | --- |
| 必记 | correction；refuted；试错成本高的绕路；反直觉结论 |
| 记 | 可复用，且有边界条件 |
| 不记 | 一次性进度；顺手可查；未验证猜测 |

- 必记项直接写，不判断。
- 不记项：进度进 todo，insufficient 只记取证线索。

五问自检：这条沉淀回答了「任务怎么做 / 工具怎么用 / 出错怎么办 / 结果可靠吗 / 什么场景适用」之一吗？都答不上不沉淀。

操作型判据，三条都满足才固化：

- 可复用：固定 ≥3 步、每次同序、跨会话还会做。单会话内重复不算，可能只是本次任务长。
- 可指令化：能写成步骤清单。写不清表示流程还不稳定，不记不固化。
- 查重：项目 `.claude/skills/` 与插件库既有 skill 未覆盖。已有覆盖就直接用，并提议改其边界，不重复造。

### 载体晋升门

决定「进哪个载体」前先过门，门按 AND 组合；一条都不过就不落，留在 todo 或丢弃：

| 门 | 一句话判定 |
| --- | --- |
| D1 决策性 | 是「选 A 而非 B」的决策，不是「系统有什么」的事实陈述 |
| D2 跨项目成立 | 换项目 / 人 / 迭代仍成立；只对本项目成立的进项目载体，不进插件库 |
| D3 非代码可推 | 代码 / 配置读不出，是隐性规则、陷阱、约定 |
| D4 非重复 | 既有载体无同义条目；有则合并改写，不新建 |
| D5 有边界可证伪 | 有适用范围与可判定条件，不是口号 |

| 载体 | 需同时满足 |
| --- | --- |
| 常驻 rules / known-bad-patterns | D1 + D2 + D3 |
| SKILL.md 正文 | D2 + D3 + D5 |
| references | D2 + D3 |
| memory | D5 + 有来源（个人工作记忆，允许项目局部） |
| docs / ADR | D1 + D2 + D5（细则见 `decision-hygiene`） |
| todo / outcome | 不设门，执行状态不是知识 |

- D2 不过 → 落项目 rules 或 memory，不提议进 `nexusops-plugins`。
- 门判不清 → 不收，留 todo 或 memory 记下次先查什么（宁缺毋滥）。
- D4 查重先跑确定性检查（见「写入检查」），语义重复再人工判。

## 元数据三件套

- 有来源：证据写进正文，测试结果 / 日志 / trace / 用户原话 / Git commit 都行。无证据不沉淀。
- 有边界：description 写清适用与不适用场景。边界不清宁可不用，也不用错。
- 有版本：相对日期转绝对。修订更新不叠加，一条一事实，重复即合并。

与项目记忆约定既有 frontmatter 兼容，不新增字段。

## 落点路由

| 事件类型 | 落点 | 形态 |
| --- | --- | --- |
| verified 可复用判断 | memory（project / reference） | 结论 + 证据 + 边界 |
| verified 踩坑类 | memory + known-bad-patterns | 时序进 memory，提炼进红线 |
| refuted | known-bad-patterns 或 memory | 现象 → 错因 |
| insufficient | memory | description 写「下次先查什么」 |
| correction | memory（feedback） | Why + How to apply |
| outdated | 不落盘，提示 `/ainmm:ainmm-update` | update 修正或删除 |
| 操作型重复流程 | memory（project） | 步骤清单 + 出现计数 |

落点纪律：correction / refuted 中含团队级判例与约定的部分必须落团队载体（known-bad-patterns / pitfalls / rules / docs），否则换机器即丢。编码陷阱跨项目通用且同类复发 ≥2 次 → 提议升 `ainmm:ainmm-init` 的 `references/pitfalls/` 对应栈底稿。该栈无底稿时先建文件再收录，单条不成清单。人在插件仓库发版。

### 纠正落在哪一层

同一纠正先判「缺在哪一层」，再定改哪个载体；层判不准就落 memory 记一句下次先查什么，不硬塞：

| 缺的层 | 典型现象 | 改哪里 |
| --- | --- | --- |
| description | 该用的 skill 没加载，或不该用的被加载 | skill description 触发词 / 边界 |
| skill-body | 流程步骤、顺序、判据错 | SKILL.md 正文 |
| reference | 某栈 / 某场景的条件性细节错 | references/ 对应文件 |
| rule | 团队约束、偏好、红线没被遵守 | rules / known-bad-patterns |
| scripts | 工具用法、命令、环境前置错 | scripts/ 或前置检查 |
| knowledge | 领域术语、事实、决策错 | reference / docs / 知识库 |
| 一次性执行 | 本次参数 / 路径错，换个任务不复现 | 不沉淀，记 todo 或 outcome |

- 一条纠正只改一层。同一现象跨两层才拆两条。
- 从「正确做法缺在哪个位置」反推层，不从错误现象猜。
- 摩擦上报的 `--layer` 用同一套层名，保持观测与落点同口径。
- 层判不准 → memory 记一句下次先查什么，复现后再判（宁缺毋滥）。

写入检查：新条目落盘前跑确定性近重复检查，fail-open：

```bash
nexusops-insight memory-check --root <项目根> --text "<新条目正文>"
```

相似度 ≥0.85 时不追加平行副本：合并改写进旧条目；确属推翻旧知识时旧条目标 `superseded_by: <新条目名>` 后重写。检查零 LLM、写入即检、只警告不硬拒。「该不该沉淀」的语义判断归沉淀判据，两者互补不互替。

## 高风险评审门

高风险载体（新增或修改常驻 rules 红线、known-bad-patterns 条目、SKILL.md 核心判据或 description 触发边界、插件库 pitfalls 底稿）落盘前，必须派发独立盲审子代理 `ainmm:gate-reviewer`（`omitClaudeMd: true` 且只读）：写的人不评自己的人。

- 委派输入只给：草稿正文、目标载体类型、目标载体路径。不给写作者的推理与结论。
- 评审返回 `PASS` 才落盘。
- 评审返回 `FAIL` 或 `BLOCKED` 就改稿或留 todo，不自我盖章。
- 低风险载体（memory / todo / outcome / 一次性报告）不设门。
- 子代理不可用（工具缺失 / 环境不允许）→ 如实说明并留 todo，不跳过门直接落盘。
- 改稿后再评重新派发 `ainmm:gate-reviewer`，不复用写作者会话。

## 两型升维

同类沉淀第 3 次出现才固化。一次不固化，稳定才固化。

| 升维型 | 固化目标 |
| --- | --- |
| 知识型 | rules 自动加载层（红线 / 检查项） |
| 操作型 | 能力载体，按下表选型 |

### 操作型固化选型

`/ainmm:ainmm-update` 对账时提议，用户确认后落盘。

| 操作特征 | 固化载体 | 落点 |
| --- | --- | --- |
| 人工按步骤、需确认 / 回退的流程 | SOP | `docs/sop/<流程>.md` |
| 每次靠语义理解执行的多步流程 | skill | 项目 `.claude/skills/<name>/SKILL.md` |
| 确定性匹配 / 脚本可做 | hook | 项目 `.claude/settings.json` |

- 人工流程例：发版 / 数据订正 / 权限 / 交接。
- SOP 形成判据与生命周期以 `ainmm:ainmm-knowledge` 的 SOP 节为准。
- 人执行的重复流程先落 SOP：高风险首次执行前写，其余第 2 次前补。
- 跨会话 ≥3 次且可指令化再固化 skill / hook，SOP 瘦身为「何时调 skill + 人工确认点」。
- hook 遵守静默红线：失败不报错、不阻塞。
- 通用性路由：判定跨项目通用（不依赖本项目业务名 / 结构）→ 提议进 nexusops-plugins 插件库，skill 形态为主。
- 只提议 + 迁移草稿，人在插件仓库走 plugin-dev 流程发版。
- 固化产物质量：description 写能力句 + 正向触发词，SKILL.md < 500 行，细节移 references。
- 两环衔接：项目环发现模式 → 插件库沉淀 → observation 台账验证使用。

### 两区制（草稿 → 转正）

- 草稿：升维固化的项目 skill 落盘先带 `disable-model-invocation: true`。
- 草稿区用户 `/` 可显式调，Claude 不自动加载，未验证的方法论不自动触发。
- 转正：同类任务再出现 1–2 次验证流程稳定后，`/ainmm:ainmm-update` 对账时提议去 flag，用户确认。
- hook 等价物：先手动接一次验证无误报，再进 settings.json。
- 固化后处置：原 memory 条目 description 改「流程已固化为 skill x」，正文保留步骤与计数，不删历史。

## 注入

- SOP ② 状态恢复：按任务关键词查根 `MEMORY.md` 索引 + 已加载的 rules。
- 项目 `.claude/skills/` 既有固化能力优先复用。
- 注入含 refuted 与 correction，同类问题不重走已证伪的弯路。
- 条目边界与当前任务不符 → 不使用。边界就是为这一步写的。
- 命中后发现不适用 → 记 correction / outdated，进效果回写。

## 效果回写

本 skill 收尾只提示，不执行对账。三态（更新 / 降权 / 停用）与固化效果对账（grep `~/.nexusops/observation/events.log` 的 `skill` 事件）由 `/ainmm:ainmm-update` 按「self-improving（学习沉淀效果回写）」节执行。

## 负样本与过时事实

- 负样本（refuted）沉淀错因的结构化知识：时间点上的失败原因 + 反例形态，不是过时的事实陈述。
- 过时事实（outdated：曾经对、现在错）不保留，走 update 以现状为准修正或删除。
- 判别一句话：内容是「这个做法的错因」→ 保留。
- 内容是「这个信息已经变了」→ 删。

## 反模式

| 反模式 | 反例 | 正例 | 错因 |
| --- | --- | --- | --- |
| 保留过时事实 | 端口已变，旁边追加新端口，新旧并存 | 走 update 修正或删除 | 半对半错比一条错更误导 |
| 收尾不提取 | 只交结论，假设表随会话蒸发 | 五类清单过一遍，correction / refuted 全量 | 不提取等于没学 |
| 未验证就固化 | 一次成功就建 skill | 进草稿区，再验证 1–2 次 | 样本不足会固化偶然路径 |
| 团队判例只写 memory | 用户纠正口径只记 memory | 落 rules / pitfalls / docs | 换机器即丢，团队不可见 |
| 猜测当结论 | 没查实就写「结论是 X」 | 写「下次先查 Y」并标 insufficient | 猜测会被下次会话当事实注入 |
