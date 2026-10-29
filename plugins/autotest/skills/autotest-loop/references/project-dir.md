# `.autotest-loop/` — 项目本地覆盖率闭环工作区

对齐 `.code-review-graph`：工具状态落在被测仓根下的隐藏目录。

> 下文 `$AUTOTEST_PLUGIN` = autotest 插件根（CLI 与脚本所在插件）；`$LOOP_SCRIPTS` = `$AUTOTEST_PLUGIN/skills/autotest-loop/scripts`。解析命令见 skill **autotest-loop** 的 SKILL.md「安装与插件根解析」。

## 完整布局（初始化必齐）

Skill **autotest-loop** 首次进仓或手动：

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

路径相对**被测仓根**。skill 的 `scripts/cli-from-config.sh` 读此文件拼 CLI；`nexusops-autotest-loop-cli` 本体可不读。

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
"$AUTOTEST_PLUGIN/bin/nexusops-autotest-loop-cli" store <exec> --classfiles <dir> --label <id>
# 缺省走四级解析链（CLI ≥2.5.0）：cwd 既有 ./.autotest-loop/coverage.db 优先，
# 否则全局 ~/.autotest-loop/coverage.db。config.yaml 的 db 字段即显式 --db
# （cli-from-config.sh 恒带 --db，闭环恒钉工作区台账，不受解析链影响）。
```

**MCP 可选**，闭环不依赖。

旧默认 `.nexusops-autotest-loop-cli/coverage.db` 已废弃；可 `mv` 到 `.autotest-loop/` 或 `--db` 显式指向。CLI ≥2.5.0 起新项目裸调 CLI 的轮次缺省落全局台账（`~/.autotest-loop/coverage.db`）；要钉工作区就用 config.yaml + cli-from-config.sh（或手动 `--db`）。
