---
name: jacoco-cli
description: >
  Local nexusops-jacoco CLI/MCP for Java coverage from .exec — store/analyze/suggest/diff/trend
  against SQLite coverage.db. Use when the user wants local coverage analysis, AI unit-test
  feedback from jacoco.exec, mismatch handling, or mentions nexusops-jacoco / coverage.db /
  suggest tests. Do not use for: producing .exec (sibling skill jacoco), coverage-driven test
  loop (jacoco-autotest-loop), non-Java coverage.
user-invocable: false
---

# jacoco-cli — 本地覆盖率 CLI / MCP

## Scope

**In**：本地 `.exec` + `classfiles` → report / store / analyze / suggest / diff / trend。  
**Out（采集）**：Maven / javaagent / Docker 如何挂探针 → 同插件 skill **jacoco**。  
**Out（方法论）**：排队补测与验收 → **jacoco-autotest-loop**。  
**Out**：任何具体业务仓、平台 Job、推送凭证规程——不在本 skill。

## 安装

```text
/plugin install jacoco@nexusops-plugins
```

更新后执行 `/plugin marketplace update` 并重启会话。

**执行 CLI（裸命令优先）**：插件启用即把插件根 `bin/` 挂上 Bash PATH——直接裸命令（优先内置 CLI，与 skill 版本绑定）：

```bash
nexusops-jacoco --version
nexusops-jacoco report <exec> --classfiles <dir> --format json
```

裸命令不可用（旧版本会话/PATH 未含插件 bin/）才降级手动解析插件根（本 SKILL.md 上两级目录，不猜安装缓存目录）：`JACOCO_PLUGIN="$(cd "$(dirname "<本 SKILL.md 绝对路径>")/../.." && pwd)"` 后跑 `"$JACOCO_PLUGIN/bin/nexusops-jacoco"`。

需 **JRE 8+**。备选全局 `npm i -g nexusops-jacoco-cli`（易与插件 jar 漂移，默认不用）。

默认库路径：**`.autotest-loop/coverage.db`**。目录脚手架 / `config.yaml` → 同插件 **jacoco-autotest-loop**（`scripts/init-autotest-loop.sh`）。闭环以 **CLI 为准**；MCP 可选。

## Commands（优先 `--format json`）

| Goal | CLI | MCP（可选） |
| --- | --- | --- |
| One-shot | `report <exec> --classfiles <dir>` | `report_coverage` |
| Persist | `store`；或 jacoco-autotest-loop 的 `cli-from-config.sh store` | `store_coverage` |
| Hotspots | `analyze --by-exec … --top 10` 或 `--label <id>` | `analyze_coverage` |
| Suggest | `suggest … --top 10 --format md\|json` | `suggest_tests` |
| Diff | `diff <before> <after>` | `diff_coverage` |
| Trend | `trend [--prefix] [--last N]` | `trend_coverage` |
| List / show | `history` / `show <label>` | `history_builds` / `show_coverage` |

## 本地反馈五步

1. `report` / `analyze --top 10`  
2. `suggest`（**不生成代码**）  
3. 据 `linesMissed` + 源码写测  
4. 再跑 → 新 `.exec`（采集见 **jacoco**）  
5. `store` + `diff` 看类级 DELTA  

## Rules

- 默认排除 mismatch；同源重测修复，勿据此乱补测  
- `diff A B` = A→B；正 DELTA = B 更高  
- 可选：`sqlite3 .autotest-loop/coverage.db`  
- HTML / ratchet / agent 挂载 → **jacoco**

## See also

- 命令细节：[references/cli-commands.md](references/cli-commands.md)  
- 采集四档：**jacoco**  
- 补测闭环：**jacoco-autotest-loop**
