# 平台字段与加载机制

本文件放随平台变化的事实：字段对照、调用控制、描述列表预算、路径变量。平台升级后以官方文档为准，文档索引是 https://code.claude.com/docs/llms.txt 。

## 一、两层规范

skill 规范分两层，别混为一谈：

1. Agent Skills 开放规范，由 agentskills.io 发布，是跨 Agent 产品的可移植基线。
2. Claude Code 扩展，是 Claude Code 在开放规范之上加的调用控制、子代理执行、动态上下文注入。

处理原则是写作基线取交集，平台增强按需叠加。开放规范对未知字段是忽略不是报错，叠加扩展字段不破坏可移植性；但核心行为不能依赖扩展字段承载，换到不支持这些字段的工具上，行为会缺一角。

## 二、基线字段

| 字段 | 开放规范 | 写作基线 |
| --- | --- | --- |
| `name` | 必填，1 至 64 字符，小写字母数字连字符 | 等于目录名 |
| `description` | 必填，1 至 1024 字符 | 关键用例前置 |
| `license` | 可选，许可证名或文件 | 分发时写 |
| `compatibility` | 可选，不超过 500 字符的环境要求 | 跨工具分发时写 |
| `metadata` | 可选，自定义键值 | 按需 |
| `allowed-tools` | 可选，空格分隔 | 按 Claude Code 语义写 |

name 的正例是 `pdf-processing`、`data-analysis`。反例是带大写、连字符开头或连续连字符的写法。

description 的正例写清做什么、什么时候用：

```yaml
description: Extracts text and tables from PDF files, fills PDF forms, and merges multiple PDFs. Use when working with PDF documents or when the user mentions PDFs, forms, or document extraction.
```

反例只写「Helps with PDFs」，没有任何触发信息。

## 三、Claude Code 扩展字段

| 字段 | 作用 |
| --- | --- |
| `when_to_use` | 触发场景补充，与 description 共享截断 |
| `argument-hint` / `arguments` | 自动完成参数提示，或正文命名参数 |
| `disable-model-invocation: true` | 禁模型自动触发，描述也不进上下文 |
| `user-invocable: false` | 从 `/` 菜单隐藏，只剩模型自动加载 |
| `disallowed-tools` | 活动期间从工具池移除指定工具 |
| `model` / `effort` | 活动期间覆盖模型或推理力度 |
| `context: fork` 加 `agent` | 在分叉子代理里运行 |
| `hooks` / `paths` / `shell` | 生命周期 hook、激活范围、shell 选择 |

调用控制三档：

| 写法 | 用户可调 | 模型可调 | 描述进上下文 |
| --- | --- | --- | --- |
| 默认 | 是 | 是 | 始终在 |
| `disable-model-invocation: true` | 是 | 否 | 不进 |
| `user-invocable: false` | 否 | 是 | 始终在 |

`argument-hint` 只写「命令后跟一段什么描述」的人话示例，不写开关语法、字段枚举、模式列表。选项由模型分析现状后用 AskUserQuestion 问，单次最多 4 题。`arguments` 命名参数不使用。

skill 在 Claude Code 里的存放位置决定可见范围：企业托管设置、个人 `~/.claude/skills/`、项目 `.claude/skills/` 逐级生效。插件 skill 走 `插件名:skill名` 命名空间，不与其他级别冲突。

## 四、描述列表预算

description 的成本是全量常驻的，每轮会话所有 skill 的 name 与 description 都在上下文里。三层约束按顺序生效：

1. 单条：description 单独不超过 1024 字符。
2. 显示：description 与 `when_to_use` 合计截断到 1,536 字符。
3. 总量：默认只给上下文窗口的 1%，超出时保留名字，从调用最少的 skill 开始删描述。

设计侧的对策有三条：description 只写触发，关键用例前置；控制启用面，项目按栈启用插件，低频 skill 用 `skillOverrides` 的 `name-only` 只留名字；用数据验证，`/context` 看 Skills 占用，`/doctor` 看预算告警。`skillListingBudgetFraction` 按需调整，不默认调高。

长触发上下文拆进 `when_to_use`：description 保短保触发，长示例请求迁过去。它是 Claude Code 扩展，跨工具分发时 description 仍须独立成立。

## 五、文件引用与路径变量

- 引用资源用相对 skill 根目录的路径，比如 `references/REFERENCE.md`、`scripts/extract.py`。
- 引用捆绑脚本用路径变量，免受安装位置影响：`${CLAUDE_SKILL_DIR}` 是 skill 目录，`${CLAUDE_PROJECT_DIR}` 是项目根，`${CLAUDE_PLUGIN_ROOT}` 是插件安装目录。
- `${CLAUDE_PLUGIN_ROOT}` 在插件 skill、命令、agent 的内容里被替换。经 Read 读到的 reference 不替换，所以要给模型的命令行写在会被替换的位置。
- 每个版本有自己的缓存目录，插件更新后安装路径会变。不在安装目录里写状态。

## 六、加载行为

- 调用后正文作为单条消息留存整场会话，不重读文件。skill 要写常设指令，不写一次性步骤。
- 自动压缩后会重挂最近调用的 skill，每个保留前 5,000 tokens，合计 25,000 预算，最近优先。skill 过大时，较早的调用会被压缩裁掉。
- frontmatter 写错时静默降级：正文照常加载，元数据为空，用户 `/名字` 还能用，模型却没有 description 可匹配，永不自动触发。`--debug` 可见解析错误。
