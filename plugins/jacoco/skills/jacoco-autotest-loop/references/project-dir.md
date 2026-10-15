# `.autotest-loop/` — 项目本地覆盖率闭环工作区

对齐 `.code-review-graph`：工具状态落在被测仓根下的隐藏目录。

> 下文 `$JACOCO_PLUGIN` = jacoco 插件根（CLI 与脚本所在插件）；`$LOOP_SCRIPTS` = `$JACOCO_PLUGIN/skills/jacoco-autotest-loop/scripts`。解析命令见 skill **jacoco-autotest-loop** 的 SKILL.md「安装与插件根解析」。

## 完整布局（初始化必齐）

Skill **jacoco-autotest-loop** 首次进仓或手动：

```bash
"$LOOP_SCRIPTS/init-autotest-loop.sh" <被测仓根>
```

| 路径 | 用途 | 提交？ |
| --- | --- | --- |
| `config.yaml` | 钉死本仓 `exec` / `classfiles` / `label` / `db` | ✅ 建议提交 |
| `coverage.db` | store 默认库 | ❌ |
| `process.md` | 人读轮次台账 | ✅ 可选 |
| `rounds/*.json` | analyze/suggest/diff 快照 | ❌ 默认忽略 |
| `rounds/README.md` | 命名约定 | ✅ |
| `README.md` | 目录说明 | ✅ |

## config.yaml

```yaml
db: .autotest-loop/coverage.db
label: unit-merged
exec: path/to/jacoco.exec
classfiles:
  - path/to/module/target/classes
```

路径相对**被测仓根**。skill 的 `scripts/cli-from-config.sh` 读此文件拼 CLI；`nexusops-jacoco` 本体可不读。

## rounds/

```text
YYYY-MM-DD-<label>-analyze.json
YYYY-MM-DD-<label>-suggest.json
```

用 `cli-from-config.sh archive analyze|suggest` 写入。

## 命令

```bash
# 推荐：走 config
"$LOOP_SCRIPTS/cli-from-config.sh" store
"$LOOP_SCRIPTS/cli-from-config.sh" archive analyze --top 10

# 或直接 CLI
"$JACOCO_PLUGIN/bin/nexusops-jacoco" store <exec> --classfiles <dir> --label <id>
# 默认 db → ./.autotest-loop/coverage.db
```

**MCP 可选**，闭环不依赖。

旧默认 `.nexusops-jacoco/coverage.db` 已废弃；可 `mv` 到 `.autotest-loop/` 或 `--db` 显式指向。
