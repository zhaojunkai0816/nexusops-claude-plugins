---
description: 知识库文档生命周期治理入口（手动触发，文档生命周期：保留 / 归位 / 蒸馏 / 删除 / 归档）——按载体半衰期治理 decisions/topics/backlog/requirements/debt/memory/todo：归位优先于删除，删除前必须有存活副本或事实不成立证据；默认只出方案不动文件，删除前分批确认。当用户要「治理知识库存量/清理 docs/清理 ADR/合并决策/删过时文档/清 memory/清 todo/清 backlog/文档太多/上下文太多/GC/整理知识库存量」时使用。不要用于：漂移对账（用 /ainmm:update）、老项目结构重组（用 /ainmm:update 的结构重组模式）、harness 效果评估（用 /ainmm:eval）、新增或改写知识（用 /knowledge:organize）。
argument-hint: "<治理范围，如：只治理 memory；可省略，默认全量>"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, AskUserQuestion, TodoWrite
---

# /knowledge:curate —— 文档生命周期治理（GC）

- **Windows 提示**：文中 `python3` 在 Windows 上按 `python3 → python → py` 择一执行。
- **进度跟踪**：开工先用 TodoWrite 建任务清单（preflight → scan → classify → confirm → apply → verify），进入置 in_progress、完成置 completed。
- **交互约定**：默认 dry-run；真相层（ADR / 需求 / 规则）逐项确认，缓存层（topics / backlog / memory / todo）可分批但每项带证据；过程产物先蒸馏后删除；收尾给「下一步精确命令」。

## 不做（转交）

- 发现漂移时不要顺手改语义——条目交 `/ainmm:update`，本命令只做生命周期动作。
- 老项目整体结构收敛 → `/ainmm:update` 的结构重组模式
- harness 效果评估 → `/ainmm:eval`
- 新增或改写知识内容 → `/knowledge:organize`

## 输入解析（不设参数语法）

把 `$ARGUMENTS` 当自由文本理解，不解析开关：

- **范围**：用户点名载体（如「只清 memory」「先看 ADR」）就只扫这些；没说按全量。
- **只看方案**：默认只出方案不动文件；用户说「直接删/执行」也先经确认门，批准后才动。
- **年龄阈值 / 语义评审**：用户点名才用阈值或语义核对；没说就按脚本默认年龄、不做语义评审。
- 范围说不清（全量还是某几类）→ AskUserQuestion 问一次。

## 清理策略：按载体半衰期分级

| 载体 | 性质 | 保留判据 | 清理动作 |
| --- | --- | --- | --- |
| [docs/decisions/](../../../docs/decisions/) ADR | 永久「为什么」层 | 仍约束现状；被完整取代或机制不存在才删 | 族谱合并 / 降级 / 删除 |
| [docs/requirements/](../../../docs/requirements/) | 已确认需求、验收基线 | 系统还在就保留 | 只剪过程态；系统消失/被替代才删 epic |
| [docs/topics/](../../../docs/topics/) | 研究/设计缓存 | 有独有增量，或仍服务现状 | 归位 / 精简 / 删除 |
| [docs/backlog/](../../../docs/backlog/) | 未确认想法 | 未否决 + 仍有价值 | 消费即销账；超期复评 |
| [docs/debt/](../../../docs/debt/) 台账 | 债务真相 | open / accepted | 已偿还且有验证证据 → 删详情 |
| [.claude/memory/](../../../.claude/memory/) | 会话经验缓存 | 活跃 pending 或未沉淀 | 已解决/已沉淀 → 删 + 索引同步 |
| [.claude/todo/](../../../.claude/todo/)、[.claude/plans/](../../../.claude/plans/) | 过程产物 | 仍有未完成项 | 完成 → 先蒸馏，再删 |
| `.claude/rules/` / `AGENTS.md` / `README` / 模块 README | living 现状说明 | 永远保留 | 只精简/改写，不删 |

**核心区分**：

- **真相层不设 TTL**：ADR、存活需求、domain、活债，不能因为“旧了”就删。
- **缓存层按完成度/TTL 清**：topics、backlog、memory、todo。
- **过程产物先蒸馏后删**：`.claude/todo/`、`.claude/plans/`、`.claude/specs/` 通常 gitignore，git 不兜底——决策进 ADR、未决进 TODO/backlog、经验进 memory/rules，再删。

## 四问决策树

1. **还是真的吗？** 对着代码、链接、命令、版本核对，不凭文档自证。
2. **只有这一份吗？** 是否已被 ADR、rules、模块 README 或代码覆盖；重复就删副本，不删唯一副本。
3. **该归谁？** 跨模块真相 → 根 `docs/`；单模块内部 → 模块 README；行为约束 → `.claude/rules/`；为什么 → ADR；会话经验 → memory；执行 → todo/ledger。
4. **还活着吗？** status、是否被 supersede、完成度、TTL、引用是否有效。

处置只有五种：**keep / relocate / distill / delete / archive（git）**。

信号分级：

- **强信号（可删）**：ADR 被完整取代、todo 全部完成、债务已偿还且有验证证据、功能已不存在、内容完全重复于更权威载体。
- **中信号（提议，人确认）**：零活跃引用、超过 TTL、实现的 feature 已移除。
- **弱信号（永不单独作为删除依据）**：文件旧、行数大、只是“看起来没人用”。

**孤儿 ≠ 过期**：troubleshooting 或 topic 可能零引用但正是需要时查的那一篇。

## 0. 预检（不阻塞）

```bash
nexusops-rules docs index --check
nexusops-rules docs check
nexusops-rules docs drift --report-unmanaged
nexusops-rules doctor context
git status --short
```

- CLI 缺失或命令失败：如实记录，继续用扫描脚本，不阻塞。
- `git status` / `git ls-files` 判断目标是 tracked 还是 gitignored——决定“删除有 git 兜底”还是“必须先蒸馏”。

## 1. 确定性扫描

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/clean-scan.py" --format json --only <carriers> --older-than <days>
```

- `${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位 `**/knowledge/scripts/clean-scan.py`。
- 脚本只读，输出每个条目的 `action`（keep / review / merge / distill / delete / blocked）、`reason`、证据（status / inbound_refs / age_days / checkboxes / tracked / stale_refs）。
- **事实以脚本为准**：不手算引用数、年龄、勾选数；脚本缺失/失败如实报，不回退到猜测。

## 2. 分类与取证

- 强信号条目：核对存活指针后进入待确认。
- `review` 条目：Read 正文 + 四问决策树；用户要求语义核对时只对 topics/backlog/requirements 做一跳引用对照（被引方 / 引用方 / ADR / rules），不递归、不评代码正确性。
- 每条给：`path` + 证据 + 建议动作 + `survivor`（事实去哪儿了；删除项必填）。

## 3. 确认

- `AskUserQuestion` 分批，单次 ≤4 题；真相层逐项，缓存层可批量但每项仍列出。
- 默认只出方案不动文件；用户在确认环节批准后才动文件，且按载体分批。单次提问最多 4 题，超了分多次连续问，不挤牙膏。
- 过程产物：先给蒸馏计划（决策→ADR、未决→TODO/backlog、经验→memory/rules），用户确认后才删。
- 用户说“你看着办”仍给具体方案并显式确认一次，不跳过门。

## 4. 落盘

- `delete`：tracked 文档删除后同步索引与相对链接；gitignored 过程产物先蒸馏再删。
- `relocate`：移到归属载体；跨模块真相进根 docs，单模块内部进模块 README；不新建第二份真相。
- ADR 族谱合并：
  - 同族决策合并进 `adr-YYYYMMDD-<族>.md`，每个决策保留 `D<n>`、原始日期、原文件名与完整正文；
  - 旧文件删除前，族谱决策索引必须已有旧文件名指针；
  - 更新所有引用旧文件名的文档（含 `docs/README.md` 索引）。
- 索引同步：`nexusops-rules docs index`（docs 自动索引）、`MEMORY.md`（memory 索引）、`docs/requirements/README.md`（状态总览）。
- **不自动 commit**：输出建议提交信息，由用户决定提交时机。

## 5. 复验与收尾

- 重跑 `docs index --check` 与 `docs check`；B 命中 >0 立即停下报告，不带着坏链收尾。
- 重跑 `clean-scan.py --only <已处理>`，列出剩余 `review` / `blocked`。
- 输出：删了什么 / 归位了什么 / 蒸馏到哪 / 阻塞项缺哪条 / 下一步精确命令。

## 输出格式

**对用户怎么说**：先说结论（哪些保留、哪些待复核、哪些建议删），再给每类的证据与存活副本，最后列需要你确认的项；用户可见文本不出现内部代号（枚举值、脚本名、环境变量），输出文件里可以保留原值。

```text
[decisions] 14 项  保留 11 / 待复核 3
  保留    docs/decisions/adr-...  族谱 ADR（含 D9）
  待复核  docs/decisions/adr-...  单篇 ADR，可考虑合并进族谱
[memory] 4 项  保留 3 / 待复核 1
  待复核  .claude/memory/...  路径引用已过时：../old-repo

小计：保留=...，待复核=...，合并=...，提炼=...，删除=...，阻塞=...
```

删除项必须带 `survivor`：例如 `survivor: adr-20261117-<族>.md#D3`、`survivor: .claude/rules/<规则>.md`、`survivor: docs/requirements/<story>.md`。没有存活指针的删除一律阻塞。

## 红线

- **docs 是真相源**：删除前必须证明事实在别处存活或已不成立；不允许“感觉没用”。
- **ADR 不按年龄删**：只删被完整取代/机制不存在的，或按族谱合并/降级的；合并前族谱索引必须有旧文件名指针。
- **需求不按年龄删**：系统还在就保留；只有系统消失/被替代才删 epic。
- **gitignored 过程产物先蒸馏后删**：todo/plans/specs 没有 git 兜底；未蒸馏不删。
- **tracked 文档删除与索引/链接同步同批完成**：不留孤儿索引行、不留死链。
- **保护集**：`.claude/rules/`、`AGENTS.md`、`README`、现行 ADR、存活需求、活模块 README、第三方 `docs/references/`——只精简不删除。
- **不建清理台账**：git log + ADR 就是台账，避免制造新的存量。
- **不自动 commit**：清理是高风险动作，提交由用户确认。
- **不改源码、不改规则语义**：本命令只维护上下文物料；规则修改走用户确认与 `/ainmm:update`。