---
name: jacoco-cli
description: 用 nexusops-jacoco CLI / Node MCP 做 Java 覆盖率全流程——跑测试后解析 .exec 存库（store）、看覆盖率找未测代码（show/report/analyze）、对比两次构建找退化（diff）、看趋势按分支过滤（trend/history）、给补测试建议（suggest）、直接 SQL 查 coverage.db、AI 反哺测试端到端工作流。当用户要「存覆盖率/看覆盖率库/覆盖率分析/对比覆盖率涨跌/覆盖率趋势/补测试建议/AI 反哺测试」，或提到 nexusops-jacoco、jacoco-cli、coverage.db、store coverage、diff coverage、MCP 覆盖率时使用。纯本地 CLI；maven 门禁查 jacoco skill；平台快照看 TestLedger ledger。
user-invocable: false
---

# jacoco-cli —— nexusops-jacoco 覆盖率 CLI

## 定位

跑完测试拿 `.exec` → 解析存库（SQLite）→ 分析 / 对比 / 趋势 / 补测建议。maven 插件接入、HTML/CSV 报告、门禁 ratchet → 查 `jacoco` skill。

**前置**：

- 已装 `nexusops-jacoco`（`npm i -g nexusops-jacoco-cli` 或 clone 仓后用 `./bin/nexusops-jacoco`）
- `.exec` 与 `target/classes` 必须**同一次构建产物**（重编译 → 探针失配 → 覆盖率全 0）
- 库默认 `.nexusops-jacoco/coverage.db`（`find . -name "coverage.db"` 找）

## 命令参考

| 命令 | 语法 | 用途 |
|---|---|---|
| report | `report <exec> --classfiles <dir> [--format table\|json\|csv] [--exclude <glob>]` | 一次性看 .exec（不存库） |
| store | `store <exec> --classfiles <dir> --label <id> [--db] [--fail-on-existing]` | 解析存库；label 唯一键 |
| history | `history [--db] [--format] [--prefix] [--pattern] [--last N]` | 列已存构建 |
| show | `show <label> [--db] [--format] [--include-mismatch]` | 某构建逐类覆盖率 |
| analyze | `analyze --by-exec … \| --label <id> [--top N] [--format json]` | Top N 未覆盖类（含方法维度） |
| diff | `diff <基线> <新> [--db] [--format json]` | 两构建对比；DELTA 负=退化 |
| trend | `trend [--db] [--prefix] [--pattern] [--last N]` | 多次构建涨跌 |
| suggest | `suggest --by-exec … \| --label … [--top N] [--format json\|md]` | 补测建议（不生成代码） |

## MCP 工具（Node，可选）

配置 `node …/mcp/server.mjs` 后，优先调 MCP（强制 JSON），等价 CLI：

| MCP | CLI |
|---|---|
| `report_coverage` | report |
| `analyze_coverage` | analyze |
| `suggest_tests` | suggest |
| `store_coverage` | store |
| `history_builds` | history |
| `show_coverage` | show |
| `diff_coverage` | diff |
| `trend_coverage` | trend |

相对路径相对**业务仓 cwd**。无 MCP 时直接跑 CLI 即可。

## AI 补测工作流（5 步）

```bash
# 1 全局            nexusops-jacoco report <exec> --classfiles <dir> --format json
# 2 聚焦 Top 10     nexusops-jacoco analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
# 3 补测建议        nexusops-jacoco suggest --by-exec <exec> --classfiles <dir> --top 10 --format md
# 4 写测试          AI 据 linesMissed + 源码写（suggest 不给代码）
# 5 验证            store before/after 两次 + diff before after
```

端到端细节 → `ai-feedback-loop` skill。

## 关键概念

- **失配（mismatch）**：class 与 .exec 不同源 → 覆盖率不可信。分析默认排除；同源重 store。
- **diff 方向**：`diff A B` = A→B，上升 = B 比 A 高。
- **与平台**：本地本插件；团队快照用 `ledger coverage report|analyze|tree`（TestLedger），勿混。

## 相关 skill（本插件）

- `jacoco` — maven 接入 / ratchet
- `ai-feedback-loop` / `build-coverage` / `analyze-coverage` / `suggest-tests` / `diff-coverage` / `trend-coverage` / `query-coverage-db`
