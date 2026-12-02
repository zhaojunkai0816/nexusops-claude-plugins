# DECISIONS 条目模板

> `agile-delivery-flow` 交付工作空间模板。决策与风险一条一行，写进 `.claude/delivery/<id>/DECISIONS.md`。同一任务只有一个台账。

```markdown
- 决定：<结论>（理由：<一句>；回退：<一句>）
- 风险：<一句>（影响：<面>；回退：<一句>）
- 审查整改：<严重度> + <file:line> + <处置 fix / defer / accept>
```

- 能自主决定的直接定并记理由与回退。
- 需用户拍板的一次汇总问清，敏感与不可逆项必须问。
- 台账保持简短，一条一行，不写长篇。
