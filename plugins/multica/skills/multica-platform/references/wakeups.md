# 唤醒规则

wakeup 是持久规则，不是休眠进程。注册后结束当前 run，平台在条件满足或时间到达时启动新的普通 run。

## 一次性事件

```bash
multica issue wakeup create <issue> --agent-id <agent-id> --kind event \
  --event task.completed,task.failed,task.cancelled --task-id <run-id> \
  --instruction-file ./instruction.md
```

- 省略 `--agent-id` 时只以当前认证 agent 为目标。
- 指定 run 必须属于该 issue；run 已终态时注册会立即捕获匹配状态。
- 订阅后续同类事件用 `--mode continuous`；按 agent 过滤用 `--filter-agent-id`，不重放历史 run。
- 评论、issue、reaction、附件变更可用 `--filter-actor-type member|agent` 与 `--filter-actor-id` 过滤真实作者。

## 条件唤醒

条件规则让平台存下事实并自行检查，成立时才唤醒。只传一个 `--until-*`，不要同时传 `--event`、`--task-id` 或 actor / agent 过滤。

```bash
multica issue wakeup create <issue> --until-status in_review --instruction-file ./instruction.md
multica issue wakeup create <issue> --until-pr checks --expires-in 2h --on-timeout wake --instruction-file ./instruction.md
multica issue wakeup create <issue> --until-pr merged --instruction-file ./instruction.md
multica issue wakeup create <issue> --until-children-done --instruction-file ./instruction.md
multica issue wakeup create <issue> --until-issue <other-issue-id> --until-issue-state done --instruction-file ./instruction.md
```

| 条件 | 含义 |
| --- | --- |
| `--until-status KEY` | 本 issue 到达指定状态 |
| `--until-pr checks` | 关联 PR 当前 head 的检查结束（通过或失败） |
| `--until-pr merged` | 关联 PR 合并 |
| `--until-pr conflicts` | 关联 GitHub PR 出现冲突；配合 `--mode continuous` 可在冲突反复出现时重复唤醒 |
| `--until-children-done` | 全部子事项关闭；带 `--stage N` 时只看前 N 阶段 |
| `--until-issue ISSUE --until-issue-state` | 另一个 issue 到达 `done` / `ended` / `in_review` / `blocked` |

- 平台约每 30 秒检查一次；条件已成立时下一次检查触发。
- PR 条件只检查直接关联到本 issue 的 PR，不继承父 issue 的 PR。
- 检查与冲突依赖服务端 GitHub 快照；Forgejo / Gitea / GitLab 不支持冲突检测。
- 等 PR 用 `--until-pr`，不要用定时轮询。

## 定时与周期

```bash
multica issue wakeup create <issue> --kind at --after 10m --instruction-file ./instruction.md
multica issue wakeup create <issue> --kind every --every 1h --instruction-file ./instruction.md
multica issue wakeup create <issue> --kind cron --cron '0 * * * *' --timezone Asia/Shanghai --instruction-file ./instruction.md
```

- 定时检查没有发现值得回复的变化时，用 `wakeup checkin <issue> <wakeup-id> --note "..."` 结束；只有该规则启动的当前 run 能调用，run 随后结束且不发评论。
- 有变化、需要关注或检查完成时，发评论而不是 checkin。
- 周期检查要带结束时间：`--expires-in 72h` 或 `--expires-at <RFC3339>`。
- `--max-fires N` 限制重复规则的触发次数（1–1000）；达到上限后规则暂停，重新启用会清零计数。

## 管理

```bash
multica issue wakeup list <issue>
multica issue wakeup get <issue> <id>
multica issue wakeup runs <issue> <id>
multica issue wakeup trigger <issue> <id>
multica issue wakeup disable <issue> <id>
multica issue wakeup delete <issue> <id>
```

- `update` 会用传入字段替换整份配置，并显式重新启用；要传全所有需要的字段。
- `disable` 停止未来触发并撤回未开始的工作；issue 关闭、取消、完成会停用其 wakeup，重新打开不会恢复。
- `trigger` 只用于用户明确要求立即运行一次；规则关闭、暂停或 issue 已关闭时会被拒绝。
- 只有创建成功后才能承诺「已经安排了提醒」。

## 防环

- 自己写的评论与 issue 变更不会唤醒自己。
- 同一人已有等待中的 run 时，wakeup 会加入该 run，指令出现在 `[WAKEUP — joined this run]` 块。
- 事件规则的触发链第三次经过自身时暂停，原因 `loop`；一小时内已启动 12 次时暂停，原因 `rate`。暂停后需要人工重新启用。
- 不要构造互相触发的连续评论订阅；等某个人的回复时显式过滤该成员。
- 目标达成后关闭 continuous 规则。
