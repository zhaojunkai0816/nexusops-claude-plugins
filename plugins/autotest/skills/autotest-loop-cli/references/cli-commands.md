# autotest-loop-cli reference

## 2.0.0 双源输入（JaCoCo .exec + istanbul JSON，自动识别）

```bash
# 前端 istanbul JSON（vitest / E2E / live 快照）——无需 --classfiles
nexusops-autotest-loop-cli report coverage/coverage-final.json --source-root <仓根> --format json
nexusops-autotest-loop-cli store  coverage/coverage-final.json --source-root <仓根> --label live-<id>

# 输入格式自动识别（.exec 魔数 / JSON 首字符），歧义宁可报错
# istanbul 输入：给 --classfiles / --exclude → exit 1 报错；exec 输入缺 --classfiles → exit 2
# --source-root：路径规范化基准根（缺省调用方 cwd）；跨轮 diff 对齐前提 = 两轮基准根一致
# 跨源防护：diff 拒绝 java×web 对比（exit 1）；store 同标识跨源覆盖拒绝（exit 1，同源幂等覆盖不变）
# history 表格带 SOURCE 列（JAVA/WEB）；istanbul 分支维度本期不入台账（行/语句/函数三维）
```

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
