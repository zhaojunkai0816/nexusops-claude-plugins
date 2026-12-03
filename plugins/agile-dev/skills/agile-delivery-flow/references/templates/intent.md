# INTENT.md 模板

> `agile-delivery-flow` 交付工作空间模板。落点固定 `.claude/delivery/<YYYYMMDDHHmmss>-<slug>/`；`.claude/specs/` 只读旧兼容。入口建卡时复制本文件，填占位符，不增删固定节。状态语义见 [delivery-workspace.md](../delivery-workspace.md)。

```markdown
---
title: <交付标题>
status: active
epic: <epic-kebab>
feature: <feature-kebab>
risk: low
task: <specId / 任务标识>
refs:
  story: <需规路径>
  spec: <技术 spec 路径>
---

# 目标

<一句话目标。>

# 范围

- <做什么。>

# 非目标

- <明确不做什么。>

# 约束

- <约束。>

# 敏感路径

- <八类命中项，无则写「无」。>

# 决策权

- <主会话可自主决定的项。>
- <需用户拍板的项。>
```

- `status` 取值 `active` / `blocked` / `done`。
- `risk` 取值 `low` / `medium` / `high`。
- `refs` 定稿后补，正文只放指针，不复制需规正文。
