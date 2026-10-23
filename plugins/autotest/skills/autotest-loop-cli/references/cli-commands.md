# autotest-loop-cli reference

## report

```bash
nexusops-autotest-loop-cli report <exec> --classfiles <dir> [--format table|json|csv] [--exclude <glob>] [--include-mismatch] [--min-rate 0..1]
```

## store / history / show

```bash
nexusops-autotest-loop-cli store <exec> --classfiles <dir> --label <id> [--db .autotest-loop/coverage.db] [--fail-on-existing]
nexusops-autotest-loop-cli history [--db] [--prefix] [--pattern] [--last N] [--format json]
nexusops-autotest-loop-cli show <label> [--db] [--format json] [--include-mismatch]
```

## analyze / suggest

```bash
nexusops-autotest-loop-cli analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
nexusops-autotest-loop-cli analyze --label <id> --db <path> --top 10 --format json
nexusops-autotest-loop-cli suggest --by-exec <exec> --classfiles <dir> --top 10 --format json|md
```

`suggest` is structured inference only. Fully uncovered methods → weak suggestions; always open source at missed lines.

## diff / trend

```bash
nexusops-autotest-loop-cli diff <baseline> <new> [--db] --format json
nexusops-autotest-loop-cli trend [--db] [--prefix] [--pattern] [--last N] --format json
```

## MCP（可选）

MCP 形态由 npm 全局包附带提供（`npm i -g nexusops-autotest-loop-cli` 后按包内 README 配置 `report_coverage` / `store_coverage` / `analyze_coverage` / `suggest_tests` / `diff_coverage` / `trend_coverage` / `history_builds` / `show_coverage`）；插件内置 `bin/` 只提供 CLI，闭环不依赖 MCP。相对路径相对 MCP 进程 cwd（指向被测仓根）。
