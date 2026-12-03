# hook 日志字段与动作

> 适用项目级 `.claude/logs/hook/`。guardian 写入端与 `/guardian:logs` 查看器共用本表；host CLI 写入的 lint / commit 记录由查看器按同名规则归一。

## 一、目录布局

| 路径                                          | 内容                 |
| --------------------------------------------- | -------------------- |
| `sessions/<session_id>/<plugin>-<hook>.jsonl` | 会话流水，一行一决策 |
| `errors.jsonl`                                | hook 引擎异常留痕    |
| `state/guardian-<session_id>.json`            | 守卫会话状态         |
| `state/catchup.json`                          | 跨会话接续摘要       |
| `state/file-changes.jsonl`                    | 跨会话文件改动流     |
| `state/ainmm-memory-fresh.json`               | 记忆保鲜检查结果     |

目录 700、文件 600；单文件超过 5MB 轮转为 `.1`；SessionStart 清理超过 14 天的会话流水与超过 24 小时的状态。

## 二、公共字段

| 字段         | 含义                                                         |
| ------------ | ------------------------------------------------------------ |
| `timestamp`  | 带时区偏移的 ISO 8601 时间，例如 `2026-12-03T20:17:00+08:00` |
| `session_id` | 宿主会话标识                                                 |
| `plugin`     | 写日志的插件名                                               |
| `hook`       | 产生记录的 hook 名                                           |
| `event`      | 宿主事件名，例如 `PreToolUse`                                |
| `action`     | 动作码，按 hook 解释                                         |
| `summary`    | 一句中文摘要，直接读这一行即可                               |

命名规则：字段用全称 snake_case，不用 `ts` / `sid` / `sig` / `pct` 这类缩写；路径字段统一 `file_path`；数量字段带对象前缀，例如 `file_count` / `failure_count` / `context_tokens`。

## 三、guardian 事件

| hook              | action                      | 含义                               | 主要字段                                                                                 |
| ----------------- | --------------------------- | ---------------------------------- | ---------------------------------------------------------------------------------------- |
| `file-budget`     | `count`                     | 文件计数未超预算                   | `file_path` / `file_count` / `max_files`                                                 |
| `file-budget`     | `remind`                    | 超预算但配置为只提醒               | 同上                                                                                     |
| `file-budget`     | `deny`                      | 超预算拦截                         | 同上                                                                                     |
| `file-budget`     | `handoff-write`             | 写交接文件，豁免预算               | `file_path`                                                                              |
| `workspace-lease` | `lease-acquired`            | 取得工作空间租约                   | `workspace_key` / `lease_fence`                                                          |
| `workspace-lease` | `lease-renewed`             | 续租                               | 同上                                                                                     |
| `workspace-lease` | `lease-takeover`            | 接管过期租约                       | 同上                                                                                     |
| `workspace-lease` | `lease-conflict`            | 其他会话持有，提醒或拦截           | 同上                                                                                     |
| `loop-sentinel`   | `count`                     | 失败签名计数                       | `failure_command` / `failure_error` / `failure_count`                                    |
| `loop-sentinel`   | `warn`                      | 连败达到阈值，注入提醒             | 同上                                                                                     |
| `loop-sentinel`   | `clear`                     | 同命令成功，清零失败计数           | `cleared_signature_count`                                                                |
| `error-triage`    | `triage`                    | 首次失败的首因分类                 | `failure_cause` / `failure_count`                                                        |
| `file-changes`    | `add`                       | 记录会话改动文件                   | `added_file_count` / `total_changed_files`                                               |
| `guardian`        | `reset`                     | 用户发消息，重置失败计数与文件预算 | `failure_signature_count` / `budget_file_count`                                          |
| `adapter`         | `event-mismatch`            | 宿主事件与子命令不匹配，丢弃       | `received_event` / `expected_event` / `subcommand`                                       |
| `handoff-guard`   | `handoff-resume`            | 发现交接，本会话接手               | `handoff_file` / `handoff_generation` / `handoff_from_session_id`                        |
| `handoff-guard`   | `handoff-claimed-elsewhere` | 交接已被其他会话认领               | `claimed_by_session_id`                                                                  |
| `handoff-guard`   | `handoff-claim-takeover`    | 认领过期，本会话接管               | `handoff_file` / `handoff_generation`                                                    |
| `handoff-guard`   | `block`                     | 拦截自动压缩，要求先写交接         | 无附加字段                                                                               |
| `handoff-guard`   | `release-overflow`          | 水位过高，溢出恢复型压缩放行       | 无附加字段                                                                               |
| `context-meter`   | `observe`                   | 正常记录上下文水位                 | `context_tokens` / `context_window_tokens` / `context_window_source` / `context_percent` |
| `context-meter`   | `warn`                      | 达到提醒水位                       | `context_percent`                                                                        |
| `context-meter`   | `handoff`                   | 达到硬门且无交接                   | `context_percent`                                                                        |
| `context-meter`   | `handoff-hold`              | 达到硬门但已有交接，放行           | `context_percent`                                                                        |
| `context-meter`   | `no-usage`                  | transcript 读不到用量，跳过        | 无附加字段                                                                               |

`context_window_source` 取值：`config` / `model-map` / `model-table` / `model-marker` / `env-alias` / `auto-compact` / `default`。

## 四、host CLI 事件

| hook                      | action                               | 含义                                    |
| ------------------------- | ------------------------------------ | --------------------------------------- |
| `lint-post` / `lint-stop` | `pass`                               | 检查通过或只有建议                      |
| `lint-post` / `lint-stop` | `red`                                | 有必须修的问题，提醒                    |
| `lint-post` / `lint-stop` | `warn`                               | 只有警告                                |
| `lint-post` / `lint-stop` | `block`                              | 有必须修的问题，拦截                    |
| `lint-post` / `lint-stop` | `infra`                              | 规则引擎或环境异常                      |
| `commit-gate`             | `pass` / `remind` / `deny` / `infra` | 提交门通过 / 提醒 / 拦截 / 基础设施异常 |
| `test-signal`             | `signal`                             | 测试结果信号                            |

lint 记录字段：`stack` / `file_path` / `error_count` / `warning_count` / `rule_ids`。commit 记录字段：`command` / `reason` / `error_count` / `warning_count` / `rule_ids`。test-signal 字段：`test_runner` / `passed_test_count` / `failed_test_count` / `test_command`。

## 五、守卫状态

`state/guardian-<session_id>.json`：

| 字段                 | 含义                                                                                                                                      |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `updated_at`         | 最后写入时间，超过 24 小时视为过期                                                                                                        |
| `failure_signatures` | 失败签名表，键为归一化签名，值含 `failure_count` / `warned_count` / `display_text` / `last_seen_at`                                       |
| `budget_files`       | 本会话已计预算的项目内相对路径                                                                                                            |
| `changed_files`      | 本会话改动过的项目内相对路径                                                                                                              |
| `last_prompt`        | 最后一条用户指令的前 200 字符                                                                                                             |
| `context`            | 上下文水位，含 `context_percent` / `model` / `context_window_tokens` / `context_window_source` / `warned` / `handoff` / `compact_blocked` |

`state/catchup.json`：`updated_at` / `session_id` / `last_prompt` / `changed_files` / `budget_file_count`。

`state/file-changes.jsonl`：一行一次改动，字段 `timestamp` / `session_id` / `file_path` / `tool`。

`state/ainmm-memory-fresh.json`：`updated_at` / `issue_count`。

## 六、交接审计

`<项目根>/.claude/logs/handoff/<delivery|adhoc>/events.jsonl`，一行一事件。

| 字段                                                       | 含义                                                                                                                 |
| ---------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `timestamp`                                                | ISO 8601 时间                                                                                                        |
| `event`                                                    | `validate` / `spawn` / `release` / `blocked`                                                                         |
| `handoff_id`                                               | 交接 id                                                                                                              |
| `handoff_generation`                                       | 交接代数                                                                                                             |
| `handoff_status`                                           | `active` / `blocked` / `done`                                                                                        |
| `handoff_file`                                             | 交接文件名                                                                                                           |
| `reason`                                                   | 拦截原因：`invalid` / `not-active` / `max-generations` / `autospawn-off` / `no-progress` / `claimed` / `spawn-error` |
| `parent_session_id` / `child_session_id`                   | spawn 的父会话与子会话                                                                                               |
| `claimed_by_session_id`                                    | 持认领的会话                                                                                                         |
| `claim_status`                                             | `mine` / `other` / `takeover`                                                                                        |
| `validation_errors`                                        | 校验失败明细                                                                                                         |
| `claim_removed`                                            | release 是否真的移除了认领                                                                                           |
| `working_directory` / `permission_mode` / `max_budget_usd` | spawn 运行参数                                                                                                       |

## 七、旧记录兼容

查看器读旧记录时按下表映射，写入端只写全称。

| 旧字段                                  | 现字段                              |
| --------------------------------------- | ----------------------------------- |
| `ts`                                    | `timestamp`                         |
| `sid`                                   | `session_id`                        |
| `file`                                  | `file_path`                         |
| `sig`                                   | `failure_command` + `failure_error` |
| `count`（file-budget）                  | `file_count`                        |
| `count`（loop-sentinel / error-triage） | `failure_count`                     |
| `sigs`                                  | `failure_signature_count`           |
| `files`                                 | `budget_file_count`                 |
| `pct`                                   | `context_percent`                   |
| `tokens`                                | `context_tokens`                    |
| `window`                                | `context_window_tokens`             |
| `windowSource`                          | `context_window_source`             |
| `generation`                            | `handoff_generation`                |
| `handoffFrom`                           | `handoff_from_session_id`           |
| `parentSession`                         | `parent_session_id`                 |
| `claim`                                 | `claim_status`                      |
| `by`                                    | `claimed_by_session_id`             |
| `at`                                    | `claimed_at`                        |
| `red`                                   | `error_count`                       |
| `warn`                                  | `warning_count`                     |
| `rules`                                 | `rule_ids`                          |

## 八、查看

```bash
node "${CLAUDE_PLUGIN_ROOT}/scripts/log.mjs" --last 200
```

- `--session <id>` 指定会话；`--list` 列出全部会话。
- `--hook <name>` 只看某一类；`--json` 输出归一化 JSONL。
- 默认展示最近一次会话，按时间合并并翻译动作。
