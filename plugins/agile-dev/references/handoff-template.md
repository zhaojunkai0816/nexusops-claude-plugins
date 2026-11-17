# 任务中断交接模板（HANDOFF）

> 触发判定（命中才读）：任务被中断、门控/失败循环反复不过、同向重试无进展、需换会话续做、或 guardian 失败循环提醒触发后决定收手。光停不交接等于把问题原样丢给下一个人——交接的价值在「下一个会话不用再花预算验证已经失败过的方向」。

写交接文档（默认 `<工作空间>/HANDOFF-<任务标识>.md`，或按项目约定落 `.claude/specs/<specId>/`），六节全写，顺序固定：

```markdown
# HANDOFF — <一句话任务>

Stopped by : loop | stuck | budget | boundary（停下原因，无则写 manual）
Budget used: <失败签名连败次数 / 已改文件数 / 关键预算占用>

## What is true        已验证的事实，每条附验证方式（命令 + 输出要点）
## What is done        已完成的改动，path:line + 验证方式；已提交的给 commit hash
## What is ruled out   已排除的假设及证据 ← 本模板最有价值的一节
## Where it broke      错误签名（掩码后）、出现次数、最后的命令与输出要点
## Next move           具体的下一步动作（不能是「继续排查」这类空话）
## Do not              刚刚浪费掉预算的那件事——下一个会话禁止重复
```

写法纪律：

1. **What is ruled out 必填**：每个被证伪的方向一行（假设 → 排除证据），哪怕只排除了一条也比空着强。
2. **Next move 必须可执行**：给出具体文件/命令/参数，接手者第一步就能动手。
3. **Do not 防复读**：刚失败 N 次的同一动作写进这里，附失败次数。
4. 交接写完再结束/换会话；guardian 文件预算被 deny 时，交接文档名以 `HANDOFF` 开头（自动豁免预算计数）。
5. 新会话接手时先读 What is ruled out 与 Do not，再动手；验证过的方向不重跑。
