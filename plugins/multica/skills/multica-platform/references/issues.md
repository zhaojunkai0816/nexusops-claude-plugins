# Issue 契约

## 读取

```bash
multica issue list --output json --limit 100
multica issue list --status in_progress --assignee <name> --output json
multica issue list --property "Impact=High" --output json
multica issue get <issue-id> --output json --resolve-properties
multica issue children <issue-id> --output json
multica issue runs <issue-id> --output json
multica issue timeline <issue-id> --action status_changed
multica issue pull-requests <issue-id> --output json
```

- `issue get` 是当前快照的权威来源；`timeline` 解释状态怎么变过来的，状态变更不会写评论。
- `issue list` 单页最多 100 条；按实际返回数推进 `--offset`。
- 要读保存的视图，用 `multica view issues "<view>"`，不要用 `issue list` 重建筛选条件。

## 创建

```bash
multica issue create --title "<title>" --project <project-id> \
  --description-file ./issue.md --assignee <agent-or-member> \
  --status todo --priority <value> --property "任务类型=重构"
```

关键 flag：

| flag | 作用 |
| --- | --- |
| `--description-file` / `--description-stdin` | 多行正文；优先用文件，避免 shell 转义 |
| `--parent` | 建子事项 |
| `--stage N` | 阶段序号，N ≥ 1，同一父事项下按阶段做屏障 |
| `--status` | 创建时状态；非 backlog 状态会立即启动 agent |
| `--assignee` / `--assignee-id` | 按名字模糊匹配，或用 UUID 精确指定 |
| `--property "Name=Value"` | 创建时原子写入自定义属性 |
| `--attachment` | 上传附件并追加 Markdown 引用；可重复 |
| `--pr-auto-complete on\|off` | 控制关联 PR 合并后是否自动完成 issue |

- 附件路径默认必须在当前工作目录内；跨目录需要 `--allow-external-file`。
- 默认拒绝创建与活跃 issue 同标题的重复项；确需创建用 `--allow-duplicate`。
- 更新正文附件用 `issue update <id> --attachment <path>`；替换图片时同时用 `--description-file` 去掉旧引用。

## 状态与副作用

内置 key：`backlog`、`todo`、`in_progress`、`in_review`、`blocked`、`done`、`cancelled`。

| 状态 | 服务端行为 |
| --- | --- |
| `backlog` | 保留 assignee，但不触发；离开 backlog 时启动 |
| `todo` | 未开始；从 backlog 移入会启动 assignee |
| `in_progress` / `in_review` | agent 显式写入；不是 run 开始/结束的自动结果 |
| `blocked` | 受阻；失败 run 且无重试时，内置 `in_progress` 会回退 `todo` |
| `done` | 成功终态；子事项 done 可在阶段屏障关闭时唤醒父 assignee |
| `cancelled` | 取消终态；不会停止已在运行的 run，要停 run 用 `issue cancel-task` |

```bash
multica issue status <id> in_review
multica issue status <id> todo --no-start    # 只改状态，不启动 run
```

- 自定义状态只有生命周期分类，不继承内置行为。
- 项目使用 workflow 时，只接受 workflow 里的状态；其他状态写入报 `status_not_in_workflow`。
- 手工改状态前，先用 `issue runs <id> --active` 确认没有运行中的 run；有则先 `issue cancel-task`，避免 run 结束后覆盖。
- 因重复取消用 `issue status <id> cancelled --duplicate-of <original>`，这样两侧会建立链接；只写评论不会建立关系。

## 属性

- 属性定义由 workspace owner/admin 维护；agent 不能创建定义，缺失时在评论里提议。
- 读取目录用 `property list`；读取某个 issue 的值用 `issue property list <id>`。
- 写入按属性名与选项名：

```bash
multica issue property set <id> --name Environment --value staging
multica issue property set <id> --name Platforms --value "iOS,Android"
multica issue property set <id> --name Topic --value '["Smith, John","[draft]"]'
multica issue property unset <id> --name Environment
```

- 多值文本或 URL 中如果条目含逗号，用 JSON 数组形式；逗号分隔形式会切错。
- `issue get/list --resolve-properties` 返回 name、type、value 与 display；单值读 `display`，多值读 `display_values`。
- 筛选同一属性多个值之间是 OR，不同属性之间是 AND；`__none__` 匹配未设置。
- 持久、可筛选的状态放属性；当前做到哪一步放状态；本次 run 做了什么放评论。

## 子事项与阶段

默认一个 issue 一个 agent、一个 PR。只有满足全部条件才拆：

- 能独立合并、独立验证。
- 代码集不冲突，或属于另一个仓库。
- 需要不同负责人，例如人工步骤、另一个 agent、另一个团队。

```bash
# 立即启动的并行子事项
multica issue create --title "..." --parent <id> --assignee <agent> --status todo

# 串行链：先停车，前一阶段完成后再放行
multica issue create --title "..." --parent <id> --assignee <agent> --stage 2 --status backlog
multica issue status <child-id> todo
```

- `todo` 创建即启动；`backlog` 只设 assignee 不启动。串行链全部用 `todo` 会同时触发。
- `--stage N` 形成屏障：该阶段全部子事项进入终态后，父 assignee 被唤醒；全部子事项关闭时再唤醒一次。
- 父事项在 `backlog` 时不唤醒，离开 backlog 后补发。
- `issue children --output json` 按阶段给出 done 计数；判断终态看 `status_category`，不要只看具体 key。
- 阶段推进由 agent 完成：服务端只检测屏障并唤醒，不会自动把下一阶段从 `backlog` 提升到 `todo`。

## PR 关联

PR 的标题或分支名包含 issue key（如 `MUL-123`），或正文在关闭关键词后紧跟 key，才会自动关联：

```text
MUL-123: fix login redirect          # 标题含 key → 关联
agent/dana/mul-123-fix-login         # 分支含 key → 关联
Closes MUL-123                       # 关键词后紧跟 key → 关联
Related to MUL-123                   # 正文普通提及 → 不关联
```

- 关联状态以 `issue pull-requests --output json` 为准，不要从分支名、GitHub 搜索或旧评论推断。
- `state` 是单值：`merged` / `closed` / `draft` / `open`；`merged_at` 非空可二次确认。
- CI 粗粒度状态读 `checks_conclusion`：`passed` / `failed` / `pending` / `null`。
- 一个 issue 分多个 PR 交付时，在第一次合并前设 `--pr-auto-complete off`；最后一个 PR 前恢复。
- 列表为空时先检查 key 语法，再检查集成侧：应用是否装在仓库、是否绑定 workspace、自动关联是否关闭、事件是否到达平台。

## 运行记录

```bash
multica issue runs <issue-id> --active --output json
multica issue runs <issue-id> --siblings --output json
multica issue run-messages <task-id> --output json
multica issue usage <issue-id> --output json
```

- `--active` 只看排队、派发、运行、等目录的 run。
- `--siblings` 扩大到父子兄弟，用于在改动同一片代码或开第二个 PR 前确认别人是否在跑；结果最多 20 条，截断时 stderr 会告警。
- 这些读取是咨询性质，不做占用或串行化；协调仍通过 issue 评论。
- `timeline` 可回答「在某个状态停了多久」「什么时候进的 in_review」。

## Metadata

- 每 issue 一组 JSONB KV，key 匹配 `^[a-zA-Z_][a-zA-Z0-9_.-]{0,63}$`，最多 50 个，总量 ≤ 8KB。
- value 只支持 string、number、boolean；数组与对象不允许。
- 适合放机器可读的少量状态，例如批次号、提交哈希、外部系统 id；正文与证据放仓库文档。
