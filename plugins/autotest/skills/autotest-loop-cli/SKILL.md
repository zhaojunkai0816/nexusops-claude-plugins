---
name: autotest-loop-cli
description: "本 skill 用于操作本地 nexusops-autotest-loop-cli 覆盖率 CLI / MCP。当用户要跑覆盖率 CLI、看覆盖率缺口、生成覆盖率报告、把覆盖率入台账、开 report serve 驾驶舱，或提到 nexusops-autotest-loop-cli / coverage.db / suggest tests 时使用。"
user-invocable: false
---

# autotest-loop-cli：本地覆盖率 CLI / MCP

## Scope

- In：覆盖率文件双源自动识别，report / store / analyze / suggest / diff / trend
- In：Java JaCoCo `.exec` + `classfiles`（单元 / 运行时 / jar / Docker 采集法 → jacoco:jacoco）
- In：前端 istanbul JSON（vitest / E2E / live 快照，配 `--source-root`）
- In：`report serve` 驾驶舱，只读 127.0.0.1:7319
- In：项目维度 `--project`，缺省 git 仓名推导
- In：store 默认排除实体类词表 [dto, vo, entity, po]，`--no-default-exclude` 关闭
- In：istanbul 采集件 nexusops-fe-coverage-agent，默认排除不适用
- In：项目先归属后使用，首轮 store 即注册，勿落 unassigned（与项目域互不可 diff）
- Out：Maven / javaagent / Docker 挂探针 → jacoco:jacoco
- Out：排队补测与验收方法论 → autotest:autotest-loop
- Out：具体业务仓、平台 Job、推送凭证规程

## 执行 CLI（裸命令优先）

插件启用即把插件根 `bin/` 挂上 Bash PATH，直接裸命令。内置 CLI 与 skill 版本绑定。

```bash
nexusops-autotest-loop-cli --version
```

裸命令不可用（旧会话 / PATH 未含插件 bin/）才降级手动解析插件根（本 SKILL.md 上两级目录，不猜安装缓存目录）：

```bash
AUTOTEST_PLUGIN="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"
"$AUTOTEST_PLUGIN/bin/nexusops-autotest-loop-cli" --version
```

需 JRE 8+。备选全局安装 `npm i -g nexusops-autotest-loop-cli`，会与插件 jar 漂移，默认不用。

台账路径四级解析链（CLI ≥2.5.0，所有带 `--db` 的命令共用）：`--db` 显式 > `$AUTOTEST_LOOP_DB` > cwd 既有 `.autotest-loop/coverage.db` > 全局缺省 `~/.autotest-loop/coverage.db`。

- 全局缺省是多项目共库 SSOT，store 成功行前打印 `ledger: <路径>` 显性落库位置。
- 目录脚手架与 `config.yaml` → autotest:autotest-loop（`scripts/init-autotest-loop.sh`）。
- 闭环以 CLI 为准，MCP 可选。

## 命令表（优先 `--format json`）

| Goal | CLI | MCP（可选） |
| --- | --- | --- |
| One-shot | `report <exec\|json> [--source-root]` | `report_coverage` |
| Dashboard | `report serve [--port 7319]` | — |
| Persist | `store`（或 `cli-from-config.sh store`） | `store_coverage` |
| Hotspots | `analyze --by-exec … --top 10`（或 `--label <id>`） | `analyze_coverage` |
| Suggest | `suggest … --top 10 --format md\|json` | `suggest_tests` |
| Diff | `diff <before> <after>` | `diff_coverage` |
| Trend | `trend [--prefix] [--last N]` | `trend_coverage` |
| List / show | `history` / `show <label>` | `history_builds` / `show_coverage` |

## 示例

```bash
# Java：report / store（默认排除实体类）
nexusops-autotest-loop-cli report target/site/jacoco/jacoco.exec --classfiles target/classes --format json
nexusops-autotest-loop-cli store target/site/jacoco/jacoco.exec --classfiles target/classes --label unit-01 --project myapp

# 前端 istanbul JSON：report / store（无需 --classfiles）
nexusops-autotest-loop-cli report coverage/coverage-final.json --source-root . --format json
nexusops-autotest-loop-cli store coverage/coverage-final.json --source-root . --label live-01

# 分析 / 建议 / 对比 / 趋势 / 驾驶舱
nexusops-autotest-loop-cli analyze --by-exec target/site/jacoco/jacoco.exec --classfiles target/classes --top 10 --format json
nexusops-autotest-loop-cli suggest --by-exec target/site/jacoco/jacoco.exec --classfiles target/classes --top 10 --format md
nexusops-autotest-loop-cli diff unit-01 unit-02 --format json
nexusops-autotest-loop-cli trend --last 10 --format json
nexusops-autotest-loop-cli report serve --port 7319
```

## 全参数

```bash
report <exec> --classfiles <dir> [--format table|json|csv] [--exclude <glob>] [--include-mismatch] [--min-rate 0..1]
report coverage-final.json [--source-root <dir>] [--format table|json|csv] [--min-rate 0..1]
report serve [--db <path>] [--port 7319]

store <exec> --classfiles <dir> --label <id> [--db <path>] [--project <name>] [--fail-on-existing]
store coverage-final.json [--source-root <dir>] --label <id> [--db <path>] [--project <name>] [--fail-on-existing]

history [--db <path>] [--prefix] [--pattern] [--last N] [--format json]
show <label> [--db <path>] [--format json] [--include-mismatch]

analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
analyze --label <id> --db <path> --top 10 --format json
suggest --by-exec <exec> --classfiles <dir> --top 10 --format json|md

diff <baseline> <new> [--db <path>] --format json
trend [--db <path>] [--prefix] [--pattern] [--last N] --format json
```

## 本地反馈五步

1. `report` 或 `analyze --top 10`。
2. `suggest` 只做结构化推断，不生成代码。fully uncovered 方法给弱建议，须翻 missed lines 源码定性。
3. 据 `linesMissed` 加源码写测。
4. 再跑采集得新 `.exec`（采集法 → jacoco:jacoco）。
5. `store` 加 `diff` 看类级 DELTA。

## Rules

- 禁基于 mismatch 补测，因为 mismatch 是 `.exec` 与 `classfiles` 不同源，补测消除不了，同源重测才解决。
- `report` 默认排除 mismatch，`--include-mismatch` 纳入。
- 禁反向读 `diff A B` 的 DELTA，因为 `diff A B` 是 A→B，正 DELTA 表示 B 覆盖率更高。
- 禁在两轮间改 `--source-root`，因为跨轮 diff 靠同一基准根对齐，换了根路径就对不上。
- HTML / ratchet / agent 挂载 → jacoco:jacoco。
- 可选直查台账：`sqlite3 .autotest-loop/coverage.db`。

## 双源输入与退出码

- 输入格式自动识别（`.exec` 魔数 / JSON 首字符），歧义宁可报错。
- istanbul 输入给 `--classfiles` / `--exclude` → exit 1。
- exec 输入缺 `--classfiles` → exit 2。
- `--source-root` 是路径规范化基准根，缺省调用方 cwd。
- 跨源防护：`diff` 拒绝 java×web（exit 1）。
- `store` 同标识跨源覆盖拒绝（exit 1），同源幂等覆盖不变。
- `history` 表格带 SOURCE 列（JAVA / WEB）。
- istanbul 分支维度不入台账（行 / 语句 / 函数三维）。

## 看板 / 项目维度 / 默认排除 / label

- 驾驶舱 `report serve` 只读，主机 127.0.0.1，默认端口 7319。
- 项目=租户域 IA：首页跨项目总览、单轮明细包路径过滤、趋势。
- 项目先归属后使用：首轮 store 即注册，`--project <名>` 缺省从当前 git 仓名推导。
- `unassigned` 是保留字（拒绝作项目名）且为独立分组，unassigned 轮与项目轮 diff 互拒。
- Java `.exec` 默认排除实体类，词表 [dto, vo, entity, po] 全段匹配，repository 不误伤。
- `--no-default-exclude` 关闭默认排除，store 全量入账。
- istanbul 输入不适用默认排除，传 `--no-default-exclude` 明确报错。
- label canonical 四形态，序号同项目内自增，新轮建议纯数字：
  - `<链前缀>-<序号>`：unit-01 / autotest-02 / live-14，闭环三链专属。
  - `<主题>-<序号>`：security-1。
  - `r<序号>`：r01，说不出主题的默认。
  - `<主题>`：before / after 一次性对照。
  - `autotest-r1` 旧形态容忍不提示。
- store 软提示：label 不合规范时 stderr 出 `[hint]` 结构化建议。
  - `unit-` / `autotest-` / `live-` 链前缀豁免，失败路径不提示，退出码与 stdout 不变。
- 看板首页逐项目卡片，绝不跨项目合并数字。
- 域内列表 / 明细 / 趋势，包路径过滤为纯呈现层，API 契约零改动。
- 跨项目防护：diff 异项目（含一方 unassigned）→ exit 1 `cross-project diff not supported`。
- `history` 表格带 PROJECT 列，`show` stderr 提示 build project。

## MCP（可选）

MCP 形态由 npm 全局包附带提供。`npm i -g nexusops-autotest-loop-cli` 后按包内 README 配置 report_coverage / store_coverage / analyze_coverage / suggest_tests / diff_coverage / trend_coverage / history_builds / show_coverage。插件内置 `bin/` 只提供 CLI，闭环不依赖 MCP。相对路径相对 MCP 进程 cwd（指向被测仓根）。
