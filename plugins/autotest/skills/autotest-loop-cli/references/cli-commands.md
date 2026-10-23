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

## MCP

Configure `node …/mcp/server.mjs`. Relative paths resolve against MCP process cwd (set to the app under test).
