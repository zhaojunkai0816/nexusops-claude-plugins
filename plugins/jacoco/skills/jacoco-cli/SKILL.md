---
name: jacoco-cli
description: >
  Local nexusops-jacoco CLI/MCP for Java coverage from .exec — store/analyze/suggest/diff/trend
  against SQLite coverage.db. Use when the user wants local coverage analysis, AI unit-test
  feedback from jacoco.exec, mismatch handling, or mentions nexusops-jacoco / coverage.db /
  suggest tests. Coverage-driven补测方法论见 autotest-loop；平台 ledger/dogfood 见项目文档。
user-invocable: false
---

# jacoco-cli — local coverage CLI / MCP

## Scope

**In**: parse local `.exec` + `target/classes` → report / store / analyze / suggest / diff / trend.  
**Out（方法论）**: 怎么排队补测、怎么验收 → **autotest-loop**（仍用 `nexusops-jacoco`）。  
**Out（平台）**: `ledger` / Job dogfood → **项目文档**，不是本 skill。

## Setup

优先用**本插件内置** CLI（`bin/nexusops-jacoco` → `lib/nexusops-jacoco.jar`）：

```bash
# 插件根 = marketplace 安装目录或 ~/Code/nexusops-plugins/plugins/jacoco
$JACOCO_PLUGIN/bin/nexusops-jacoco --version
$JACOCO_PLUGIN/bin/nexusops-jacoco report <exec> --classfiles <dir> --format json
```

需 JRE 8+。备选：`npm i -g nexusops-jacoco-cli`（版本可能漂移，skill 默认按插件 jar）。

Default DB: **`.autotest-loop/coverage.db`**. 项目目录脚手架与 `config.yaml` → **autotest-loop** 插件（`init-autotest-loop.sh`）。闭环以 **CLI 为准**；MCP 可选。

## Commands (AI: prefer `--format json`)

| Goal | CLI | MCP（可选） |
| --- | --- | --- |
| One-shot | `report <exec> --classfiles <dir>` | `report_coverage` |
| Persist | `store` / autotest-loop `cli-from-config.sh store` | `store_coverage` |
| Hotspots | `analyze --by-exec … --top 10` or `--label <id>` | `analyze_coverage` |
| Suggest | `suggest --by-exec … --top 10 --format md` | `suggest_tests` |
| Diff | `diff <before> <after>` | `diff_coverage` |
| Trend | `trend [--prefix] [--last N]` | `trend_coverage` |
| List / show | `history` / `show <label>` | `history_builds` / `show_coverage` |

Prefer **CLI** for loops；MCP only if already wired.

## Local AI feedback (5 steps)

1. `report` / `analyze --top 10` — where to focus  
2. `suggest --format md|json` — signatures + missed lines/branches (**no codegen**)  
3. Write tests from `linesMissed` + source (not from vague suggestions alone)  
4. Re-run tests → new `.exec`  
5. `store` before/after + `diff` — verify DELTA  

## Rules

- Default **exclude mismatch** (`no_match`); fix with same-build re-store, not tool blame  
- `diff A B` = A→B; positive DELTA = B higher  
- SQL optional: `sqlite3 .autotest-loop/coverage.db`  
- Maven HTML / ratchet gate → sibling skill **jacoco**

## See also

- Command details: [reference.md](reference.md)  
- 循环方法论: plugin **autotest-loop**  
- 平台 Job / `ledger` → 项目内 dogfood 文档
