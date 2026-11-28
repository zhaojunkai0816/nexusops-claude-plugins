---
name: agent-development
description: "Claude Code 子代理（agent）开发方法论：frontmatter 字段（description 触发/model/tools）、system prompt 设计、创建流程（手动与 AI 辅助生成）、校验与触发测试。当用户要「写 agent、建子代理、agent description 怎么写、agent 用什么模型、限工具面、agent 不被调度」或提到 subagent、agent frontmatter、系统提示词设计时使用。"
user-invocable: false
---

# agent-development —— 子代理开发方法论

本 skill 给「写好一个子代理（`agents/*.md`）」的通用方法论。agent 在交付链里的分工与派工编排查入口 command（编排层承载路由），本 skill 只管单个 agent 怎么写。

## 场景路由（按需跳读）

| 场景 | 读哪节 |
| --- | --- |
| 从零写一个 agent | 一 → 二 → 三顺序读 |
| description 不触发 / 误触发 | 二 |
| 限工具面 / 选模型 | 二 |
| 用 AI 生成 agent 草稿 | 四 |
| agent 行为不达标 | 五 |

## 一、agent 是什么、何时用

agent 是独立上下文的自主子进程：主会话（或编排 command）经 Agent 工具派工，agent 按自己的 system prompt 独立干完活、返回结果。

- **入口编排用 agent**：多阶段交付里可并行的执行角色（审查者、实现者、设计者）。
- **入口编排不用静态 workflow**：按复杂度动态调度、门控失败当场返工的编排由主会话/command 承担。
- agent 只做单个执行者：干完活、返回结果，不做门控与调度。
- 返回内容给主会话统一处置（落盘、门控、合并）。
- 需要直接改文件的执行型 agent 才给写工具，审查/质检类 agent 收掉写工具（工具层硬约束，不靠自觉）。

## 二、frontmatter 字段

```yaml
---
name: code-reviewer
description: 代码审查执行者。当用户要「审查这段代码、过一遍变更、合并前把关」或提到 code review、变更审查时使用。Use AFTER 实现完成、测试通过的阶段。
model: inherit
color: blue
tools: ["Read", "Grep", "Glob"]
disallowedTools: ["Write", "Edit"]
---
```

| 字段 | 语义 | 口径 |
| --- | --- | --- |
| `name` | 标识，小写字母数字连字符，3-50 字符 | 描述角色不描述泛称；跨插件同名靠命名空间共存 |
| `description` | 调度依据，注册即常驻上下文 | 见下方写法纪律 |
| `model` | `inherit` / `sonnet` / `opus` / `haiku` | 缺省 `inherit`；确需特定能力才指定 |
| `color` | UI 标识色 | 同插件内各 agent 错开；分析评审蓝青、校验黄、安全红 |
| `tools` | 允许工具数组 | 缺省全量；按最小权限收窄（只读分析 `Read/Grep/Glob`） |
| `disallowedTools` | 显式禁用工具 | 审查质检类禁写工具用这层硬约束，不靠提示词自觉 |

**description 写法纪律**（最高杠杆，调度全靠它）：

- 触发条件前置：写「当用户要…/或提到…」的自然说法，覆盖主动（模型按上下文自派）与被动（用户点名）两类触发。
- 2-4 个典型场景写进描述。
- 更细的场景描述放正文「何时调度」节。
- 只写正向触发：不写「不要用于」否定边界（语义匹配里否定不构成过滤器），不写「归 X 管」归属路由（路由在编排层）。
- 顺序前置用 `Use AFTER …` 表达。
- 第三人称一句话说能力，不堆几十个触发词。
- 不写工作流总结（写了 agent 会照 description 走捷径跳过正文）。

## 三、system prompt 设计

正文即 system prompt，第二人称对 agent 写（「你是…」「你要…」），目标 500-3000 字符、上限 1 万：

```markdown
你是 <角色>，专注 <领域>。

职责：
1. <首要职责>
2. <次要职责>

流程：
1. <步骤一>
2. <步骤二>

质量标准：
- <标准>

输出格式：
<返回结构，字段级说明>

边界情形：
- <情形>：<处置>
```

要点：

- 职责、流程、输出格式三件必须齐。
- 输出格式给字段级契约（主会话要程序化消费返回值）。
- 评审枚举翻成人话：`approve` / `block` 这类枚举只留技术结论字段，对人话表述在正文定稿（第一句结论、第二句下一步）。
- 项目专属信息不写死：项目需求源让 agent 运行时 Grep/Read 现状。
- 方法论引用完整 `插件名:skill名`，不裸名。
- 只写模型不知道的程序性知识：领域判据、团队裁定、真实坑。
- 教科书内容删。

## 四、创建流程

手动七步：

1. 定职责与触发场景（先想清楚谁在什么时候派它）。
2. 起名（角色化、3-50 字符）。
3. 写 description（触发条件 + 场景）。
4. 定 model（默认 inherit）与 color。
5. 定 tools / disallowedTools（最小权限）。
6. 写 system prompt（第三节的骨架）。
7. 存 `agents/<name>.md`，README 登记。

AI 辅助生成：把上面七步当检查单交给模型起草，给一句需求描述，要求返回 name / description / systemPrompt 三件，再人工按第二、三节口径校对（触发写法、工具面、输出契约），不整段照抄草稿。

## 五、校验与测试

- 标识校验：小写字母数字连字符、3-50 字符、字母数字开头结尾。
- 禁下划线与空格。
- description 长度：10-5000 字符，最佳 200-1000。
- system prompt：20-10000 字符。
- 职责/流程/输出格式结构齐。
- 触发测试：用与 description 场景相近的说法试派，确认被调度。
- 再用不相干说法试误触发，不过就修 description（评测驱动，不预写否定目录）。
- 行为测试：给典型任务跑通，对照流程步骤、输出契约、边界情形逐项验。
