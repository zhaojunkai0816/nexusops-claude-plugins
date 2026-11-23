# 任务中断与自交接模板（HANDOFF）

> 触发判定（命中才读）：任务被中断、门控/失败循环反复不过、同向重试无进展、需换会话续做、guardian 上下文水位提醒或硬门触发后决定收手。光停不交接等于把问题原样丢给下一个人——交接的价值在「下一个会话不用再花预算验证已经失败过的方向」。

## 一、落点与命名

- 一律落 `.claude/handoff/`（整目录 gitignore、guardian 预算豁免，交接是会话过程状态不随任务散落）。
- 文件名 `handoff-<yymmddhhmmss>-<slug>.md`（时间戳前缀必填：目录字典序即时间序，`ls` 与扫描一眼排对；`<slug>` 小写连字符）。
- 一代一文件，`generation` 只增不减；脚本按目录内 `handoff-*.md` 扫代。

## 二、frontmatter（必填）

```yaml
---
id: <短 id>
from: <session_id>
to: pending
type: continue            # continue | parallel
generation: 2             # 目录最大代 +1
commit: <sha | none>
dirty: false              # 工作树有未提交改动时 true，并在正文声明
created: <ISO 时间>
status: active            # active | blocked | done
delivery: <交付 id | none>
unit: <单元 id | none>
---
```

- 只有 `status: active` 可拉起；`blocked` 等用户拍板、`done` 不再续做。
- `commit` 必须能在当前仓库解析（`git cat-file -e`）；工作树有未提交改动而 `dirty` 未声明 `true` → 校验失败。
- 后继会话接手后更新同一文件 `status`（完成/受阻），或写下一代交接。

## 三、模板（frontmatter 下方七节固定）

```markdown
# HANDOFF — <一句话任务>

Stopped by : loop | stuck | budget | boundary（停下原因，无则写 manual）
Budget used: <失败签名连败次数 / 已改文件数 / 关键预算占用>

## What is true        已验证的事实，每条附验证方式（命令 + 输出要点）
## What is done        已完成的改动，path:line + 验证方式；已提交的给 commit hash
## Agents              在飞/已完成的子代理：名字、状态、产物落点（见五的两种接手形态）
## What is ruled out   已排除的假设及证据 ← 本模板最有价值的一节
## Where it broke      错误签名（掩码后）、出现次数、最后的命令与输出要点
## Next move           具体的下一步动作（不能是「继续排查」这类空话）
## Do not              刚刚浪费掉预算的那件事——下一个会话禁止重复
```

## 四、拉起与校验

```bash
bash plugins/guardian/scripts/handoff.sh validate <file>          # 校验 frontmatter / commit / 脏声明 / 代数 / 关键节
bash plugins/guardian/scripts/handoff.sh spawn <file>             # 后台拉起后继会话（HANDOFF_AUTOSPAWN=1 时）
bash plugins/guardian/scripts/handoff.sh spawn <file> --force     # 手动拉起（开关为 0 时）
bash plugins/guardian/scripts/handoff.sh status                   # 列代际与状态（缺省扫 .claude/handoff/）
```

- `spawn` 以 `claude -p` 短 prompt 只指向交接文件；清理 `CLAUDE_CODE_CHILD_SESSION`、设 `CLAUDE_CODE_FORCE_SESSION_PERSISTENCE=1`，detached 执行，输出落 `.claude/logs/handoff/<delivery>/sessions/<uuid>.jsonl`。
- 审计：validate / spawn / blocked 各写一行 `.claude/logs/handoff/<delivery>/events.jsonl`；`status` 与 exit code 是脚本的唯一结论出口（0 成功 / 2 校验不过或被止损拦截 / 1 意外异常）。
- 配置键（`HANDOFF_AUTOSPAWN` / `HANDOFF_MAX_GENERATIONS` / `HANDOFF_MAX_BUDGET_USD` / `HANDOFF_PERMISSION_MODE` / `HANDOFF_CLAUDE_BIN`）见 [guardian README](../README.md) 配置表。

## 五、子代理的两种接手形态

子代理不能跨主会话进程存活——spawn 拉起的后继是新进程，原子代理必死；compact 接手是同一会话，子代理还活着。Agents 节按形态写清处置：

- **compact 接手（同会话）**：子代理仍在跑/已完成，句柄经 `/tasks` 或名字找回，SendMessage 续跑即可——记「名字 + 干到哪」，不必落盘重派。
- **spawn 后继（跨进程）**：原子代理必死——其产物**必须先落盘**（agent 返回内容由主会话写文件），记「名字 + 产物路径」，后继主会话读产物重派新子代理，不指望原句柄。

主会话退出前先收割全部后台子代理产出落盘，再写交接——这是 Agents 节的第一条纪律。

## 六、止损

- 代数上限 `HANDOFF_MAX_GENERATIONS`（默认 5），超过拒绝拉起。
- 相邻两代 `commit` 相同判空转，拒绝拉起。
- guardian 70% 硬门在交接文件出现后自动放行；PreCompact 兜底同一压缩窗口只拦一代。

## 七、写法纪律

1. **What is ruled out 必填**：每个被证伪的方向一行（假设 → 排除证据），哪怕只排除了一条也比空着强。
2. **Next move 必须可执行**：给出具体文件/命令/参数，接手者第一步就能动手。
3. **Do not 防复读**：刚失败 N 次的同一动作写进这里，附失败次数。
4. **Agents 不留悬空句柄**：每个子代理一行（名字 / 状态 / 产物路径 / 下一步谁接）；跨进程接手形态的产物没落盘就等于没做。
5. 交接写完再结束/换会话；自动拉起在 `HANDOFF_AUTOSPAWN=1` 时由主会话执行 `spawn`，否则把交接路径告诉用户手动续接。
6. 新会话接手时先读 What is ruled out 与 Do not，再动手；验证过的方向不重跑。
