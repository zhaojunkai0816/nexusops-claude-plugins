# skill-design

Agent Skill 设计方法论原子 skill。蒸馏自淘天集团实践文章《Agent Skill规范、构建与设计模式》（阿里云开发者公众号，2026-10），并交叉 agentskills.io 开放规范、Anthropic skill-creator、Superpowers writing-skills、Google ADK 设计模式。

## 它是什么

纯方法论 skill `skill-design-method`，回答「skill 怎么设计、怎么写、怎么验证」：

- **两层规范对照**：agentskills.io 开放规范（跨 Agent 基线）× Claude Code 扩展（调用控制/fork/动态注入）——**写作基线取交集**（name=目录名、description ≤1024），平台增强按需叠加且不承载核心行为；Claude Code 官方文档整篇快照随 skill 分发（references/）
- **渐进加载**：L1/L2/L3 三层成本与设计推论、Claude Code 描述列表预算与截断（关键用例前置）、压缩保留机制
- **description 写法**：只写触发条件不总结工作流（防 agent 走捷径跳正文）、触发词 +「不要用于」两段式边界、操作型 skill 触发率天然低别硬优化
- **构建三原则**：泛化而非过拟合 / 解释为什么而非堆砌必须 / 提取重复模式进 scripts/
- **TDD 式构建**：RED 基线（压力场景记录合理化借口）→ GREEN 最小 skill → REFACTOR 逐条堵借口；四类型 skill 测试策略（references/）
- **评测驱动迭代**：A/B with/without skill 对照、三角色评估链（Grader 自我批评 / Comparator 双盲 / Analyzer 归因）、六条局限与「何时别用重流程」判据（references/）
- **五种设计模式**：Tool Wrapper / Generator / Reviewer / Inversion / Pipeline 选型与组合（references/）
- **简洁纪律**：知识增量公式、防膨胀、自由度三档

`user-invocable: false`：从 `/` 菜单隐藏，Claude 写/改 skill 相关任务时自动加载。

## 不重复造轮子

本插件只管「skill 怎么设计与构建」。相邻能力各有归属：

- 自动化评测工具执行（A/B 跑批、触发率优化、打包）→ 官方 `skill-creator` / `skill-upper` 工具；本插件给的是**何时用、怎么读懂结果**的判据
- Claude Code 插件工程结构（plugin.json、marketplace 注册、hooks）→ 各仓库自己的工程约定，不是通用 skill 方法论
- 通用编码方法论（TDD 写代码、调试、审查）→ `tdd:tdd-method` / `debug:debug-method` / `code-review:code-review-method`——本 skill 是它们的「元层」，管的是造 skill 本身

## 结构

```
plugins/skill-design/
├── .claude-plugin/plugin.json
└── skills/
    └── skill-design-method/
        ├── SKILL.md                            # 核心认知 / 两层规范 / description 写法 / 构建三原则 / TDD 循环 / 选型速览
        └── references/
            ├── spec-and-loading.md             # 两层规范对照：基线字段取交集 + Claude Code 扩展字段、三层渐进加载与设计推论
            ├── claude-code-skills-official.md  # Claude Code 官方文档《使用 skills 扩展 Claude》整篇快照（真相源）
            ├── tdd-for-skills.md               # TDD 式构建：压力场景/借口-现实对照/四类型测试/Anthropic 最佳实践
            ├── eval-driven-build.md            # 评测驱动：六阶段/三角色评估链/数据管道/六条局限与适用判据
            └── design-patterns.md              # 五种设计模式：骨架示例/关键点/适用场景/选型与组合
```

## 来源

- 原文：《Agent Skill规范、构建与设计模式》（阿里云开发者公众号，淘天集团-淘宝平台事业部-客户运营部实践总结）
- 原文引用的上游：agentskills.io 开放规范、anthropics/skills（skill-creator）、obra/superpowers（writing-skills）、Google Cloud Tech（ADK Skill 设计模式）
- Claude Code 侧规范核实：官方文档《使用 skills 扩展 Claude》快照（`references/claude-code-skills-official.md`，自本仓库 `docs/references/claude/skills/skills.md` 复制）——文章的开放规范字段表与 Claude Code 实际 frontmatter 是两层规范，本插件按「基线取交集 + 扩展按需叠加」处理

自研蒸馏（非收录，无 upstream.json）：按仓库约定重组为中文方法论 skill，内容框架忠实原文，未逐字搬运。

## 安装

```
/plugin install skill-design@nexusops-plugins
```

改完重启 Claude Code 生效。
