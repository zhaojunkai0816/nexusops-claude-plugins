# `.autotest-loop/` — 项目本地覆盖率闭环工作区

对齐 `.code-review-graph`：工具状态落在被测仓根下的隐藏目录。

> 下文 `$AUTOTEST_PLUGIN` = autotest 插件根；`$LOOP_SCRIPTS` = `$AUTOTEST_PLUGIN/skills/autotest-loop/scripts`。解析命令见 skill autotest-loop 的 SKILL.md「脚本路径解析」节。

## 完整布局（初始化必齐）

Skill autotest-loop 首次进仓或手动：

```bash
"$LOOP_SCRIPTS/init-autotest-loop.sh" <被测仓根>
```

| 路径 | 用途 | 提交？ |
| --- | --- | --- |
| `coverage.db` | store 默认库 | 不提交 |
| `process.md` | 人读轮次台账 | 可选 |
| `rounds/*.json` | analyze/suggest/diff 快照 | 默认忽略 |
| `rounds/README.md` | 命名约定 | 提交 |
| `README.md` | 目录说明 | 提交 |

## 配置（project.yaml，唯一真相源）

路径钉死在项目根 `project.yaml` / `project.local.yaml` 的 `nexusops.autotest_loop` 分节（相对路径按项目根解析，字段与解析链见 `autotest:autotest-loop-cli`）：

```yaml
nexusops:
  autotest_loop:
    db: .autotest-loop/coverage.db
    label: unit-merged
    exec: target/site/jacoco/jacoco.exec
    classfiles:
      - target/classes
```

CLI 裸命令按分节自动注入缺项；旧仓存量 `.autotest-loop/config.yaml` + `cli-from-config.sh` 兼容保留（旧 config 的 db 字段等价于显式 `--db`）。

## rounds/

```text
YYYY-MM-DD-<label>-analyze.json
YYYY-MM-DD-<label>-suggest.json
```

用 `nexusops-autotest-loop-cli archive analyze|suggest`（或 `cli-from-config.sh archive`）写入。

## 命令

```bash
# 推荐：裸命令，配置按 project.yaml 分节注入
nexusops-autotest-loop-cli store
nexusops-autotest-loop-cli archive analyze --top 10

# 显式参数（一次性直析）
nexusops-autotest-loop-cli store <exec> --classfiles <dir> --label <id>
```

db 未配置时走解析链：`--db` > `$AUTOTEST_LOOP_DB` > 分节 db > cwd 既有 `.autotest-loop/coverage.db` > 全局缺省。

MCP 可选，闭环不依赖。
