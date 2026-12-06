---
description: 对存量子代理做优化手术的手动入口：基线机检 → 按手术清单逐项改 → 复验数字 → 下一步命令
argument-hint: <agent 文件或插件名，如：plugins/agile-dev/agents/code-reviewer.md>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, TodoWrite, AskUserQuestion, Skill
---

# agent 优化手术

对存量 agent 按手术清单逐项优化：定位与基线 → 范围确认 → 逐项手术 → 机检复验 → 下一步精确命令。清单在本命令「手术清单」节，写法判据在 `plugin-dev:agent-design`。

## 开工前

- TodoWrite 建四阶段任务（基线 → 范围 → 手术 → 复验），进入置 in_progress、完成置 completed。
- 向用户预告需要拍板的决策点：手术范围、是否连带相邻 agent 与 skill、删除类改动。
- 对象按 $ARGUMENTS 自由文本理解（agent 文件 / 插件名皆可）。
- 缺项用 AskUserQuestion 问一句：优化哪个 agent 或插件。
- 收录插件（有 upstream.json）如实报告禁改，只做只读评审。
- 新写 agent 不在本命令 → `/plugin-dev:agent-design`。
- 插件级批量手术开工前报 agent 数与单文件耗时，不搞突然袭击。

## 阶段一 · 定位与基线

- Read 目标 agent，记录 frontmatter、职责边界、工具面、输出契约与正文体量。
- 跑 agent-check 基线（脚本在本插件 `scripts/` 下；本仓开发用全路径，消费项目按插件安装目录解析）：

```bash
python3 <plugin-dir>/scripts/agent-check.py <对象>
```

- 记录每项 ERROR / WARN 数为基线，作为复验对照。
- 有真实派发记录或输出样本就一并收集，没有就向用户要一个典型任务。
- 症状归类：不触发、误触发、输出漂移、越权、返回过长、提示词膨胀。

## 阶段二 · 范围确认

- 按「手术清单」把问题逐条列出，按影响排序。
- AskUserQuestion 确认（单次 ≤4 题）：只修目标 agent，还是连带相邻 agent 与 skill；删除类改动逐项拍板。
- 能从清单与项目现状定死的直接执行，开工时报一句「我按 X 处理」。
- 需要写法判据时加载 `plugin-dev:agent-design` 第六、七节。

## 手术清单

### 顺序

1. 不触发：description 场景词缺失或过泛。
2. 误触发：description 有泛化能力词或否定句。
3. 输出漂移：输出契约没有字段化，状态码不可判定。
4. 越权：工具面过宽，或 memory 自动启用了写工具。
5. 返回过长：大块产物没有落盘，整段回流主会话。
6. 提示词膨胀：条件性知识堆在正文，或一个角色干多件事。
7. 表达工艺：判据缺四要素或完成判定、命中文字病校准表（`plugin-dev:content-craft`）。

### 内容手术

1. description 收窄到触发条件，删流程总结、否定边界、归属路由。
2. system prompt 补齐职责、输入、流程、输出契约、边界与失败五件。
3. 只读约束从提示词移到 `tools` 或 `disallowedTools`。
4. 插件忽略字段 `permissionMode`、`hooks`、`mcpServers`、`initialPrompt` 一律删除。
5. `memory` 与 `omitClaudeMd` 的副作用写进正文，取舍讲清。
6. 大块产物改为落盘，回复只带路径与摘要。
7. 条件性知识移进 skill，正文只留必读流程与判定标准。
8. 职责超过一句能说清的范围时拆角色，不靠加长提示词硬压。
9. 表达工艺：按 `plugin-dev:content-craft` 规范对照：四要素补齐、每个动作补完成判定、校准表命中即改，重写对照其语料。

### 红线

- 内容手术不改语义：措辞可压，职责、阈值、输出契约、工具面不可误改。
- 拿不准保守处理并在汇报里说明。
- 一次只改一类问题，保留其余行为，禁整篇重写。
- 收录插件整目录禁碰。
- 引用仓库内文件用可跳转相对链接。skill 引用用完整「插件名:skill名」。

## 阶段三 · 逐项手术

- 按上面「手术清单」逐项改，逐文件 Read 后 Edit，禁脚本批量替换。
- 职责、阈值、输出契约、工具面逐处人工判断，不因「精简」误删。
- 保守处理拿不准的内容：保留并在收尾列为待确认，不静默删除。
- 每完成一项更新 TodoWrite。

## 阶段四 · 机检复验

- 重跑 agent-check，对照基线报告数字。
- 有 ERROR 当场修到零；WARN 按「大改顺手收」处理。
- 重做双向试派与真实任务，核对输出契约与边界情形。
- 插件发版前跑 `claude plugin validate <插件目录>`。

## 收尾

报告第一句给结论（已优化 / 修后可过 / 还有 ERROR），随后给改动清单、机检前后数字与**下一步精确命令**（可直接粘贴 + 一行理由），如复评或发版命令。
