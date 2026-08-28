# jacoco-cli reference

## report

```bash
nexusops-jacoco report <exec> --classfiles <dir> [--format table|json|csv] [--exclude <glob>] [--include-mismatch] [--min-rate 0..1]
```

## store / history / show

```bash
nexusops-jacoco store <exec> --classfiles <dir> --label <id> [--db .nexusops-jacoco/coverage.db] [--fail-on-existing]
nexusops-jacoco history [--db] [--prefix] [--pattern] [--last N] [--format json]
nexusops-jacoco show <label> [--db] [--format json] [--include-mismatch]
```

## analyze / suggest

```bash
nexusops-jacoco analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
nexusops-jacoco analyze --label <id> --db <path> --top 10 --format json
nexusops-jacoco suggest --by-exec <exec> --classfiles <dir> --top 10 --format json|md
```

`suggest` is structured inference only. Fully uncovered methods → weak suggestions; always open source at missed lines.

## diff / trend

```bash
nexusops-jacoco diff <baseline> <new> [--db] --format json
nexusops-jacoco trend [--db] [--prefix] [--pattern] [--last N] --format json
```

## MCP

Configure `node …/mcp/server.mjs`. Relative paths resolve against MCP process cwd (set to the app under test).
