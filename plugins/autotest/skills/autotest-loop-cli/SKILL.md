---
name: autotest-loop-cli
description: >
  Local nexusops-autotest-loop-cli CLI/MCP — dual-source coverage CLI, input auto-detected: JaCoCo
  .exec (Java) + istanbul JSON (frontend vitest/E2E/live) — report/store/analyze/suggest/diff/trend
  against SQLite coverage.db. Use when the user wants local coverage analysis, storing coverage into
  the台账 (label), AI unit-test feedback, mismatch/cross-source guard, frontend coverage-final.json /
  live 覆盖率入账, 覆盖率驾驶舱看板 (report serve) / 项目维度, or mentions nexusops-autotest-loop-cli /
  coverage.db / suggest tests. Do not use
  for: producing coverage data (Java 采集 jacoco:jacoco, 前端运行时采集 nexusops-fe-coverage-agent),
  coverage-driven test loop (autotest:autotest-loop), 前端插桩构建配置（nexusops-fe-coverage-agent）.
user-invocable: false
---

# autotest-loop-cli — 本地覆盖率 CLI / MCP

## Scope

**In**：覆盖率文件**双源自动识别** → report / store / analyze / suggest / diff / trend + **驾驶舱看板**（`report serve`，只读 127.0.0.1:7319）+ **项目维度**（`--project`，缺省 git 仓名推导）：  
- JaCoCo `.exec` + `classfiles`（Java：单元/运行时/jar/Docker 采集，采集法 → jacoco:jacoco；store 默认排除实体类词表 [dto, vo, entity, po]，`--no-default-exclude` 关闭）  
- istanbul JSON（前端：vitest / E2E / live 快照，配 `--source-root`；采集件 nexusops-fe-coverage-agent；默认排除不适用）  
- **项目归属**：`--project`（缺省 git 仓名推导）——**先归属后使用**，首轮 store 即注册；勿落 unassigned（与项目域互不可 diff）  
**Out（采集）**：Maven / javaagent / Docker 如何挂探针 → **jacoco:jacoco**。  
**Out（方法论）**：排队补测与验收 → **autotest:autotest-loop**。  
**Out**：任何具体业务仓、平台 Job、推送凭证规程——不在本 skill。

## 执行 CLI（裸命令优先）

插件启用即把插件根 `bin/` 挂上 Bash PATH——直接裸命令（优先内置 CLI，与 skill 版本绑定）：

```bash
nexusops-autotest-loop-cli --version
nexusops-autotest-loop-cli report <exec> --classfiles <dir> --format json
```

裸命令不可用（旧版本会话/PATH 未含插件 bin/）才降级手动解析插件根（本 SKILL.md 上两级目录，不猜安装缓存目录）：`AUTOTEST_PLUGIN="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"` 后跑 `"$AUTOTEST_PLUGIN/bin/nexusops-autotest-loop-cli"`。

需 **JRE 8+**。备选全局 `npm i -g nexusops-autotest-loop-cli`（易与插件 jar 漂移，默认不用）。

台账路径（CLI ≥2.5.0 四级解析链，所有带 `--db` 的命令共用）：`--db` 显式 > `$AUTOTEST_LOOP_DB` > cwd 既有 `.autotest-loop/coverage.db` > 全局缺省 `~/.autotest-loop/coverage.db`（多项目共库 SSOT；store 成功行前有 `ledger: <路径>` 显性落库位置）。目录脚手架 / `config.yaml` → **autotest:autotest-loop**（`scripts/init-autotest-loop.sh`）。闭环以 **CLI 为准**；MCP 可选。

## Commands（优先 `--format json`）

| Goal | CLI | MCP（可选） |
| --- | --- | --- |
| One-shot | `report <exec|json> [--source-root]` | `report_coverage` |
| Dashboard | `report serve [--port 7319]`（覆盖率驾驶舱，只读） | — |
| Persist | `store`；或 autotest-loop 的 `cli-from-config.sh store` | `store_coverage` |
| Hotspots | `analyze --by-exec … --top 10` 或 `--label <id>` | `analyze_coverage` |
| Suggest | `suggest … --top 10 --format md\|json` | `suggest_tests` |
| Diff | `diff <before> <after>` | `diff_coverage` |
| Trend | `trend [--prefix] [--last N]` | `trend_coverage` |
| List / show | `history` / `show <label>` | `history_builds` / `show_coverage` |

## 本地反馈五步

1. `report` / `analyze --top 10`  
2. `suggest`（**不生成代码**）  
3. 据 `linesMissed` + 源码写测  
4. 再跑 → 新 `.exec`（采集见 **jacoco:jacoco**）  
5. `store` + `diff` 看类级 DELTA  

## Rules

- 默认排除 mismatch；同源重测修复，勿据此乱补测  
- `diff A B` = A→B；正 DELTA = B 更高  
- 可选：`sqlite3 .autotest-loop/coverage.db`  
- HTML / ratchet / agent 挂载 → **jacoco:jacoco**

## 双源输入（2.0.0，自动识别）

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

## 看板 / 项目维度 / 默认排除 / label 规范（2.1–2.4）

```bash
# 覆盖率驾驶舱看板（只读，127.0.0.1，默认端口 7319）：项目=租户域 IA、首页跨项目总览、单轮明细包路径过滤、趋势
# 台账路径四级解析链（≥2.5.0，下同）：--db > $AUTOTEST_LOOP_DB > cwd 既有 ./.autotest-loop/coverage.db > ~/.autotest-loop/coverage.db
nexusops-autotest-loop-cli report serve [--db <path>] [--port 7319]

# 项目归属：**先归属后使用**——首轮 store 即注册（--project <名>；缺省从当前 git 仓名推导）
nexusops-autotest-loop-cli store <input> --label <label> --project <name>
# unassigned 为保留字（拒绝作项目名）且是独立分组：unassigned 轮与项目轮 diff 互拒，勿让轮次落 unassigned

# Java .exec 默认排除实体类：词表 [dto, vo, entity, po] 全段匹配（repository 不误伤），store 默认生效
nexusops-autotest-loop-cli store <exec> --classfiles <dir> --label unit-01                # 默认排除
nexusops-autotest-loop-cli store <exec> --classfiles <dir> --label unit-01 --no-default-exclude   # 全量
# istanbul 输入不适用默认排除（传 --no-default-exclude 明确报错）
```

- **label canonical 四形态**：`<链前缀>-<序号>`（unit-01 / autotest-02 / live-14，闭环三链专属）/ `<主题>-<序号>`（security-1）/ `r<序号>`（r01，说不出主题的默认）/ `<主题>`（before/after 一次性对照）；序号**同项目内**自增，新轮建议纯数字（`autotest-r1` 旧形态容忍不提示）
- **store 软提示**：label 不合规范时 stderr 出 `[hint]` 结构化建议；`unit-/autotest-/live-` 链前缀豁免、失败路径不提示，退出码与 stdout 不变
- 看板能力：首页跨项目总览（逐项目卡片，绝不跨项目合并数字）、域内列表/明细/趋势、包路径过滤（纯呈现层过滤，API 契约零改动）
- **跨项目防护**：diff 异项目（含一方 unassigned）→ exit 1 `cross-project diff not supported`；history 表格带 PROJECT 列；show stderr 提示 build project

## 命令全参数

```bash
nexusops-autotest-loop-cli report <exec> --classfiles <dir> [--format table|json|csv] [--exclude <glob>] [--include-mismatch] [--min-rate 0..1]

nexusops-autotest-loop-cli store <exec> --classfiles <dir> --label <id> [--db <path>] [--fail-on-existing]
nexusops-autotest-loop-cli history [--db] [--prefix] [--pattern] [--last N] [--format json]
nexusops-autotest-loop-cli show <label> [--db] [--format json] [--include-mismatch]

nexusops-autotest-loop-cli analyze --by-exec <exec> --classfiles <dir> --top 10 --format json
nexusops-autotest-loop-cli analyze --label <id> --db <path> --top 10 --format json
nexusops-autotest-loop-cli suggest --by-exec <exec> --classfiles <dir> --top 10 --format json|md

nexusops-autotest-loop-cli diff <baseline> <new> [--db] --format json
nexusops-autotest-loop-cli trend [--db] [--prefix] [--pattern] [--last N] --format json
```

`suggest` is structured inference only. Fully uncovered methods → weak suggestions; always open source at missed lines.

## MCP（可选）

MCP 形态由 npm 全局包附带提供（`npm i -g nexusops-autotest-loop-cli` 后按包内 README 配置 `report_coverage` / `store_coverage` / `analyze_coverage` / `suggest_tests` / `diff_coverage` / `trend_coverage` / `history_builds` / `show_coverage`）；插件内置 `bin/` 只提供 CLI，闭环不依赖 MCP。相对路径相对 MCP 进程 cwd（指向被测仓根）。

## See also

- 采集四档：**jacoco:jacoco**  
- 补测闭环：**autotest:autotest-loop**
