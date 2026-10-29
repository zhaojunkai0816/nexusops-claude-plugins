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

## See also

- 命令细节：[references/cli-commands.md](references/cli-commands.md)  
- 采集四档：**jacoco:jacoco**  
- 补测闭环：**autotest:autotest-loop**
