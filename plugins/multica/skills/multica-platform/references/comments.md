# 评论、mention 与插话

## 读取

先扫根评论，再展开需要的线程：

```bash
multica issue comment list <id> --roots-only --summary --compact --output json
multica issue comment list <id> --thread <thread-id> --tail 30 --compact --output json
```

- 触发原因、失败信息、用户指令通常在线程回复里，根扫描看不到。
- 不要一次性拉取忙 issue 的全部评论；宽读取既贵又淹没真正的回复。
- 当运行时 brief 给出 `--since` 增量读取时，那次读取就是有界扫描，直接执行。

## 写入

```bash
multica issue comment add <id> --content-file ./reply.md --parent <trigger-comment-id>
multica issue comment add <id> --content-file ./reply.md --attachment ./shot.png
```

- 评论触发型 run 必须回复在触发评论下：传 `--parent`。省略 `--parent` 发顶层评论会被拒绝。
- `--content-file` 保留多行原文；`--content` 会解码转义，正文复杂时优先用文件。
- 图片想显示在正文指定位置，在内容里写 `![shot](./shot.png)`，同一调用带 `--attachment ./shot.png`；CLI 会把链接改写成上传后的地址。
- 非图片文件（包括 HTML）显示为文件卡片；要内联图表，用 ` ```html ` 或 ` ```mermaid ` 代码块。
- HTML 图表用平台主题变量（`var(--background)`、`var(--chart-1)` 等）适配明暗模式。
- 评论是导航，不是正文：结论、证据指针、下一步；长报告落仓库文档，只附关键小证据。
- 不要上传原始日志、数据库导出、凭据或整目录证据。

## Mention 语法

后端只识别一种形态：

```markdown
[@Label](mention://<type>/<uuid>)
```

- `<type>` 只能是 `member`、`agent`、`squad`、`issue`，或 `all`。
- id 必须是真实 UUID（十六进制与短横线），不能是显示名。
- 标签必须有可见文本；纯文本 `@name` 不会触发。
- 代码块、行内代码、图片、引用式链接不算 mention。

## 四种目标

| 目标 | type | id 来源 | 效果 |
| --- | --- | --- | --- |
| 启动 agent | `agent` | `agent list` 的 `id` | 创建该 agent 的 run |
| 交给 squad | `squad` | `squad list` 的 `id` | 解析 leader 并启动 leader run |
| 链接成员 | `member` | `workspace member list` 的 `user_id` | 只渲染链接，不启动任何 run |
| 链接 issue | `issue` | `issue get` 的 `id` | 只渲染链接，永远安全 |

```bash
multica workspace member list --output json   # 找人：用 user_id
multica agent list --output json              # 找 agent：用 id
multica squad list --output json              # 找 squad：用 id
```

- 名字与 UUID 对不上时不要猜；在评论里说明找不到目标。
- 类型与 id 来源必须匹配，否则解析到错误对象或空对象。
- `project` 不在解析表里：`[项目](mention://project/<uuid>)` 只是可点击链接，不会启动任何 run。

## @all

```markdown
[@all](mention://all/all) heads up
```

- 通知除作者外的所有 workspace 成员，不启动特定 agent。
- 带 `@all` 的评论会抑制 assignee 的隐式触发；同一评论里显式 `@agent` / `@squad` 仍然生效，且优先于 `@all`。
- 用于公告，不要用于请求 assignee 做事。

## 触发结果

评论写入后读 `trigger_outcomes`，这是唯一能看到以下结果的地方：

- `blocked`：解析成功但被拒绝，例如权限不足、目标归档、runtime 离线；`reason_code` 给原因。
- `coalesced`：同一线程已有排队任务，指令合并。
- `deferred`：竞争条件下记录为后续 run 的输入。
- 完全没解析的 mention 是静默 no-op，不会出现在结果数组里。

看到 `invocation_not_allowed` 时先核对 UUID 是否来自当前 roster，再去查可见性或调用权限。这个错误故意把「UUID 写错」与「确实无权限」混在一起。

不要重复投递已经成功排队、合并或延迟的输入。

## 运行中插话

普通评论要等当前 run 结束才被读到。要把输入送进正在跑的 run：

```bash
multica issue runs <id> --active --output json
multica issue comment add <id> --parent <trigger-comment> --content-file ./note.md --steer <run-id>
multica issue comment add <id> --parent <trigger-comment> --content-file ./note.md --steer-active
```

- 能 steer 的前提与能 mention 启动它相同，按链条最上方的人类判断。
- 不能 steer 自己的 run。
- 每个 agent 对同一 run 最多 3 条，所有 agent 合计最多 10 条；超出后按普通触发处理。
- 只能 steer 正在运行且 `can_supplement: true` 的 run。
- steering 不能带附件。
- 输出 `Steered run ...` 表示已加入当前轮；如果该轮在读取前结束，会在后续 run 处理，不要重发。

## 编辑与删除

- 编辑或删除评论会取消包含该评论的活跃 run，并重新计算剩余输入。
- 删除只删该评论，不删回复；有回复的已删评论保留占位，回复的 `parent_id` 不变。
- 编辑评论会重新触发 mention；发送前可用 trigger preview 预览。
- agent 评论在 UI 里通常只能删除、不能编辑。

## 路由规则

不带 mention 的评论按上下文路由：

1. 回复 agent 的评论，交给该 agent。
2. 在 agent 参与过的线程内回复，保留该线程的 agent。
3. 顶层评论交给 issue 的 agent assignee；squad assignee 交给 leader。
4. 直接回复 member 不回落 assignee；需要 agent 参与时显式 mention。

显式 mention 其他目标时，assignee 回落规则失效。
