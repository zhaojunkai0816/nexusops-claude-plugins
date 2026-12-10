# 派工任务书模板

> `agile-delivery-flow` 编排模板。入口派工前复制本文件，填占位符，再调角色 agent。上游产出只传路径与节定位，不搬全文。

```markdown
# 任务

<一句话说明要做什么。>

# 上游产出

- <路径>：<节定位>
- <路径>：<节定位>

# 技能加载

- 栈与节点：<Java / Python / Go / React / Vue；架构 / 实现 / 测试。>
- 核心必载：`<插件:skill>`、`<插件:skill>`。
- 团队强制触发：<按 `skill-loading-rules.md` 命中的强制项，逐条 skill 名 + 触发条目>。
- 其余按 description 命中即载；核心 skill 加载不到 = 对应插件未启用，停下给安装命令与 `/reload-plugins`。

# 期望产出

- <产物形态与落点。>

# 约束

- <范围边界。>
- <禁做项。>

# 交付卡

- `.claude/delivery/<id>/`（未建卡写「无」。）
```

## 落点填写

- `# 交付卡` 填当前卡路径；无卡写「无」。
- `# 技能加载` 由主会话写 PLAN 时按 `skill-loading-rules.md` 预判：填栈、节点、核心必载与强制触发项，developer 按清单加载不各自重判。
- `# 期望产出` 写具体落点：状态文件在卡根，设计草稿 `design/`，证据 `attachments/`，`TEST-DESIGN.md` 在卡根。
- 通用方法论 skill 不写死落点；由本任务书给。

## 并行单元附加节

并行派发时追加以下两节，串行派发不写。

```markdown
# 完工自审

编码与 Gate 完成后先自审再报。重读任务与引用的 spec / TEST-DESIGN 节，逐条把需求 / AC 追溯到实现与验证证据，覆盖边界、失败路径与负向要求。发现问题先修再报。报告固定含「完工自审」节：需求到证据逐条对照 + 已修项 + 未决项。

# worktree 纪律

只在自家 worktree 与自家分支干活。原生 `isolation: "worktree"`，从基线提交起，提交带 `Unit: <单元号>` trailer。不查看、不 diff 其他并行单元的分支或工作树。worktree 或分支布局与派工说明不符 → 停下报告，不静默换地方干活。
```
