# 任务中断与自交接模板（HANDOFF）

> 触发判定（命中才读）：任务被中断、门控/失败循环反复不过、同向重试无进展、需换会话续做、guardian 上下文水位提醒或硬门触发后决定收手。

## 落点与命名

- 一律落 `.claude/handoff/`（整目录 gitignore、guardian 预算豁免，交接是会话过程状态不随任务散落）。
- 文件名 `handoff-<yyyyMMddHHmmss>-<slug>.md`（时间戳前缀必填：4 位年、各字段补零，目录字典序即时间序，`ls` 与扫描一眼排对；`<slug>` 小写连字符）。
- 一代一文件，`generation` 只增不减；脚本按目录内 `handoff-*.md` 扫代。

## frontmatter（必填）

```yaml
---
id: <短 id>
chain: <链 id>             # 同一任务跨代共享；新一代缺省继承链头，任务结束后新开
from: <session_id>
to: pending
type: continue            # continue | parallel
generation: 2             # 目录最大代 +1
commit: <sha | none>
dirty: false              # 工作树有未提交改动时 true，并在正文声明
created: <ISO 时间>
status: active            # active | blocked | done | superseded
supersedes: <上一代文件名 | none>   # 脚本按此继承链并收口，手改时按链头填
superseded_by: <新代 id | none>     # 被下一代接续时脚本回填，人工不填
delivery: <交付 id | none> # 可选：交付链消费方填，缺省不校验
unit: <单元 id | none>     # 可选：同上
---
```

- 只有 `status: active` 可拉起；`blocked` 等用户拍板、`done` 任务已终结、`superseded` 已被下一代接续。
- `commit` 必须能在当前仓库解析（`git cat-file -e`）；工作树有未提交改动而 `dirty` 未声明 `true` → 校验失败。
- 任务真完成写 `done`；需要再交接就跑 `handoff.sh new` 写下一代，**新代校验通过时脚本自动把同链旧代置 `superseded`**，更早的已在各自上一步置好，不用回头改。
- 不变式：每条链任何时刻最多一个非 `superseded` 的文件（链头）。十代链 = 九个 `superseded` + 一个链头，SessionStart 只认链头，旧代不会被复活。
- `to` 只作人读备注：认领状态由同目录 `.claims/<交接文件名>.json` 侧车记录（SessionStart 注入时认领，`spawn` 预认领；TTL 过期可接管，手动接管用 `handoff.sh release <file>`）。

## 模板（正文固定三节，其余按需）

```markdown
# HANDOFF — <一句话任务>

User ask (verbatim): <用户原话或关键约束原句；跨代交接必填，不改写成自己的总结>

Stopped by : loop | stuck | budget | boundary（停下原因，无则写 manual）
Budget used: <失败签名连败次数 / 已改文件数 / 关键预算占用>

## What is true        已验证的事实，每条附验证方式（命令 + 输出要点）
## What is done        已完成的改动，path:line + 验证方式；已提交的给 commit hash
## Agents              按需：在飞/已完成的子代理：名字、状态、产物落点（见「子代理的两种接手形态」）
## Executions          按需：长耗时工具/后台任务的执行记录（命令、状态、产物路径）
## What is ruled out   已排除的假设及证据 ← 本模板最有价值的一节（必填）
## Where it broke      错误签名（掩码后）、出现次数、最后的命令与输出要点
## Next move           具体的下一步动作（必填，不能是「继续排查」这类空话）
## Do not              刚刚浪费掉预算的那件事——下一个会话禁止重复（必填）
```

校验只认 `What is ruled out` / `Next move` / `Do not` 三节；`Agents` / `Executions` 等按实际情况写，没有就省略，别为凑格式空跑。

## 拉起与校验

```bash
bash plugins/guardian/scripts/handoff.sh new <slug>               # 生成骨架（frontmatter 代数/commit/脏声明已算好）
bash plugins/guardian/scripts/handoff.sh validate <file>          # 校验 frontmatter / commit / 脏声明 / 代数 / 关键节
bash plugins/guardian/scripts/handoff.sh prompt <file>            # 校验通过后输出新会话可直接粘贴的续做提示词
bash plugins/guardian/scripts/handoff.sh spawn <file>             # 显式手动认领并后台拉起后继会话（hook 不自动调用）
bash plugins/guardian/scripts/handoff.sh spawn <file> --force     # 被他会话认领时显式接管
bash plugins/guardian/scripts/handoff.sh release <file>           # 释放认领（上一个接手的会话已经结束）
bash plugins/guardian/scripts/handoff.sh status                   # 列代际、状态、认领（含拉起方）
bash plugins/guardian/scripts/handoff.sh lineage                  # 按代际输出「原会话 → 交接文件 → 接手会话」血缘链
```

手动生成交接用 `/guardian:handoff`（`new → 补全正文 → validate → prompt`，用户明确要求时才 `spawn`）。

- `spawn` 以 `claude -p` 短 prompt 只指向交接文件；清理 `CLAUDE_CODE_CHILD_SESSION`、设 `CLAUDE_CODE_FORCE_SESSION_PERSISTENCE=1`，detached 执行，输出落 `.claude/logs/handoff/<delivery>/sessions/<uuid>.jsonl`。
- 认领：首个 SessionStart 认领交接；`spawn` 用新会话 id 预认领并记 `parent`（拉起方）与 `child`；被存活会话持有期间不重复拉起（`--force` 显式接管）。
- 认领侧车：`.claude/handoff/.claims/` 记录认领状态，过期时间由 `HANDOFF_CLAIM_TTL`（分钟，默认 1440）控制。
- 血缘：`lineage` 子命令与 `/guardian:status` 输出「原会话 → 交接 → 接手会话」链。spawn 审计、认领侧车与后继 SessionStart 日志三处都带父/子会话 id，可互相追溯。
- 审计：validate / spawn / release / blocked 各写一行 `.claude/logs/handoff/<delivery>/events.jsonl`。
- 结论出口：`status` 输出与 exit code 为唯一出口（0 成功 / 2 校验不过或被止损拦截 / 1 意外异常）。
- 配置键（`HANDOFF_MAX_GENERATIONS` / `HANDOFF_MAX_BUDGET_USD` / `HANDOFF_PERMISSION_MODE` / `HANDOFF_CLAUDE_BIN` / `HANDOFF_CLAIM_TTL`）见 [guardian README](../README.md) 配置表。

### 长耗时执行（可选）

跑过长耗时命令或后台任务时，在 `Executions` 记一行实际状态与产物路径（命令、running/done/unknown、产物）。接手时先看产物是否已存在，再决定是等、直接消费还是重跑；不确认状态就一律重跑等于浪费。

## 子代理的两种接手形态

子代理不能跨主会话进程存活：spawn 拉起的后继是新进程，原子代理必死；compact 接手是同一会话，子代理还活着。Agents 节按形态写清处置：

- compact 接手（同会话）：子代理仍在跑/已完成，句柄经 `/tasks` 或名字找回，SendMessage 续跑即可；记「名字 + 干到哪」，不必落盘重派。
- spawn 后继（跨进程）：原子代理必死，其产物必须先落盘（agent 返回内容由主会话写文件）；记「名字 + 产物路径」，后继主会话读产物重派新子代理，不指望原句柄。

主会话退出前先收割全部后台子代理产出落盘，再写交接；这是 Agents 节的第一条纪律。

## 止损

- 代数上限 `HANDOFF_MAX_GENERATIONS`（默认 5），超过拒绝拉起。
- 相邻两代 `commit` 相同判空转，拒绝拉起。
- 交接被存活会话认领时拒绝拉起，避免双后继；确认旧会话已结束再 `release` 或 `--force`。
- 方向证据不足、需要用户拍板或原假设不成立：接手会话把交接标 `status: blocked` 停手，等人工处置；不猜着继续。
- guardian 70% 硬门在交接文件出现后自动放行；PreCompact 兜底同一压缩窗口只拦一代。

## 写法纪律

1. User ask 保留原话：用户原始需求与关键约束逐字或近逐字段保留（尤其「腿脚不好」这类口语约束），不改写成自己的总结；约束丢失比事实丢失更致命。
2. What is ruled out 必填：每个被证伪的方向一行（假设 → 排除证据），哪怕只排除了一条也比空着强。
3. Next move 必须可执行：给出具体文件/命令/参数，接手者第一步就能动手。
4. Do not 防复读：刚失败 N 次的同一动作写进这里，附失败次数。
5. Agents 不留悬空句柄：每个子代理一行（名字 / 状态 / 产物路径 / 下一步谁接）；跨进程接手形态的产物没落盘就等于没做。
6. Executions 记状态不记愿望：长耗时工具/后台任务写实际状态与产物路径，`done` 必须有可读产物；无法确认写 `unknown` 并注核实方式。
7. 交接写完再结束/换会话；把交接文件路径告诉用户，由用户决定何时续接。用户明确要求「直接拉起」时才手动执行 `spawn`，hook 不自动拉起后继会话。
8. 接手先判方向：先读 `What is ruled out` / `Do not`，再按 `What is true` / `Where it broke` 核对原方向是否还成立；证据不足、需要用户拍板或原假设不成立 → 标 `status: blocked` 停手，不猜着改。方向成立再动手，验证过的方向不重跑。

子代理水位满时走的是「收敛 + 结构化返回」而不是 handoff：父会话收到结果后决定接受或重派新子代理，子代理不写交接文件、不拉起后继会话。
