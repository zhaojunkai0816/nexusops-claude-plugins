---
name: autotest-loop
description: >
  Methodology to drive automated test coverage using the local nexusops-jacoco CLI
  (report/analyze/suggest/store/diff loop, ROI-ranked补测). Use when the user wants
  coverage-driven test writing, AI 反哺补测, local .exec feedback loop, or autotest-loop.
  Not for TestLedger ledger/platform dogfood (project docs only). CLI details in jacoco
  plugin jacoco-cli.
user-invocable: false
---

# autotest-loop

## First

Read [docs/autotest-loop.md](../../docs/autotest-loop.md).  
CLI flags → jacoco 插件 skill **`jacoco-cli`**；命令优先 **`$JACOCO_PLUGIN/bin/nexusops-jacoco`**（内置 jar），不是 `ledger`。

## One round

```text
跑测 → .exec+classes 同源
→ analyze / suggest（nexusops-jacoco 或 MCP）
→ ROI 排队写自动化
→ 再跑 → store+diff 验收
```

## Rules

- Tooling = **local CLI / MCP only**  
- `suggest` 不写代码；翻源码看 `linesMissed`  
- 默认排除 mismatch；失配靠同源重测，不瞎补  
- 验收用 `diff` 的类级 DELTA，勿只看全局%  

## Not this plugin

Platform `ledger allure|coverage …`、Job dogfood、`tlk_` → 各项目自己的 dogfood 规程。
