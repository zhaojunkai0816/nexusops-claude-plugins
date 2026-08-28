---
name: autotest-loop
description: >
  Methodology to drive automated test coverage using the local nexusops-jacoco CLI
  (report/analyze/suggest/store/diff loop, ROI-ranked补测). Use when the user wants
  coverage-driven test writing, AI 反哺补测, local .exec feedback loop, or autotest-loop.
  Not for TestLedger ledger/platform dogfood (project docs only). CLI details in jacoco
  plugin jacoco-cli. On first use in a repo, initialize .autotest-loop/ fully.
user-invocable: false
---

# autotest-loop

## First（初始化）

被测仓根若**没有**完整 `.autotest-loop/`，先脚手架（**不要只建空目录**）：

```bash
$AUTOTEST_LOOP_PLUGIN/bin/init-autotest-loop.sh <被测仓根>
```

应得到：

```text
.autotest-loop/
  README.md
  config.yaml      # 必填 exec / classfiles / label / db
  process.md
  rounds/README.md
  rounds/.gitkeep
  coverage.db      # store 后出现；gitignore
```

然后**立刻**改 `config.yaml` 钉死本仓路径（相对仓根）。TestLedger server 示例见该仓已提交的 config。

读 [docs/autotest-loop.md](../../docs/autotest-loop.md) + [docs/project-dir.md](../../docs/project-dir.md)。  
CLI flags → jacoco 插件 **`jacoco-cli`**。

## CLI vs MCP

| | |
| --- | --- |
| **CLI（默认）** | 闭环只靠 `nexusops-jacoco` / `cli-from-config.sh` 即可 |
| **MCP** | 可选；给 Agent 少敲 shell，**不是**前置条件 |

## One round

```text
1. 同源跑测 → 更新 config 指向的 exec/classes
2. cli-from-config.sh store
3. cli-from-config.sh archive analyze --top 10
4. cli-from-config.sh archive suggest --top 5
5. ROI 排队写自动化（翻源码看 linesMissed）
6. 再跑 → store 新 label 或同 label → diff 验收
7. 在 process.md 记一节；rounds/*.json 已归档
```

便捷命令（仓根、`JACOCO_PLUGIN` 已设或 jacoco/autotest-loop 同级安装）：

```bash
$AUTOTEST_LOOP_PLUGIN/bin/cli-from-config.sh store
$AUTOTEST_LOOP_PLUGIN/bin/cli-from-config.sh archive analyze --top 10
$AUTOTEST_LOOP_PLUGIN/bin/cli-from-config.sh archive suggest --top 5
$AUTOTEST_LOOP_PLUGIN/bin/cli-from-config.sh analyze --top 10 --format json
```

覆盖 label：`AUTOTEST_LOOP_LABEL=unit-$(date +%Y%m%d) … store`

## Rules

- Tooling = **local CLI**（MCP 可选）  
- `suggest` 不写代码；翻源码看 `linesMissed`  
- 默认排除 mismatch；失配靠同源重测  
- 验收用 `diff` 类级 DELTA，勿只看全局%  
- 每轮至少 `archive analyze` + `archive suggest`（或手写同等 JSON 进 `rounds/`）

## Not this plugin

Platform `ledger allure|coverage …`、Job dogfood、`tlk_` → 各项目自己的 dogfood 规程。
