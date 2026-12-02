# 交付摘要（SUMMARY.md）模板

> `agile-delivery-flow` 交付工作空间模板。收尾时复制本文件，只写结果与证据指针，不写设计正文与审查全文。证据对账规则见 [delivery-workspace.md](../delivery-workspace.md)。

```markdown
---
commits: [<sha>, ...]
---

# 结果

- <做了什么，结论。>

# 提交

- <sha> — <一句说明>

# 门禁

- <门>：<verdict + 计数>（证据：<runner 命令 / 来源>）

# 测试

- 用例 <N> / 通过 <N> / 失败 <N>
- 变异覆盖率 <N> / 变异检出率 <N>

# 偏离与未做

- <偏离 PLAN 的项 + 原因。>
- <未做项 + 原因。>
```

- 每条结论与数字带证据指针。测试计数从结果文件重算，不手敲。
- 不写本地 `attachments/` 路径。
- 无偏离与未做项写「无」。
