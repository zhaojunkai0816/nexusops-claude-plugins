# plugin-dev

Agent Skill 与插件工程一体插件：**skill 怎么设计与评**（skill-design / skill-judge / skill-refine）+ **插件怎么造**（plugin-structure / command-development / hook-development / agent-development）+ **造完怎么测**（scripts/skill-eval 评测工具链）+ 入口与校验（create-plugin / judge-skill / plugin-validator）。同一受众（skill 与插件作者），设计、评审、手术、工程结构、工具链一个真相源。

## 它是什么

| 组件 | 管什么 | 形态与可见性 |
| --- | --- | --- |
| `plugin-dev:skill-design` | skill 设计方法论：两层规范对照（agentskills.io 基线 × Claude Code 扩展）/ 三层渐进加载 / description 触发词与边界纪律（不写否定边界/归属路由） / TDD 式构建（RED 基线→最小 skill→堵合理化借口）/ 评测驱动迭代 / 五种设计模式选型 | 方法论，`user-invocable: false`，Claude 写/改 skill 时自动加载 |
| `plugin-dev:skill-judge` | skill 静态质量评审：触发元数据硬门（不过门=可能永远不会被触发，等级封顶）+ 8 维加权锚点评分；deep 多视角与 compare 两两对比 opt-in | 评审工具，`/plugin-dev:skill-judge` 可显式调，质检场景 Claude 也自动加载 |
| `plugin-dev:skill-refine` | 内容与格式双轨审查手术：E/A/R 三分类 + 八项手术（description 瘦身/API 禁列举/目录复述删除/解释纪律/复述收束/必读回正文/判例瘦身/机制解释删除）+ 机检闭环与验收数字 | 手术操作规范，`/plugin-dev:skill-refine` 可显式调 |
| `/plugin-dev:judge-skill` | 双轨验收打分编排：三机检基线 + skill-judge 单评（批量派子代理）+ 验收数字汇总，产等级与下一步 | 手动入口 command，`/plugin-dev:judge-skill <对象>` |
| `plugin-dev:plugin-structure` | 插件结构与 manifest：目录骨架与 auto-discovery / plugin.json 逐字段 / 组件组织与自定义路径 / ${CLAUDE_PLUGIN_ROOT} / MCP 取舍 | 方法论，`user-invocable: false` |
| `plugin-dev:command-development` | 斜杠 command 开发：frontmatter 字段 / 参数与交互纪律（一段描述、AskUserQuestion）/ 内联 bash 与 @file / 多阶段 TodoWrite / 集成与排障 | 方法论，`user-invocable: false` |
| `plugin-dev:hook-development` | hook 开发：事件面与 command/prompt 选型 / 配置格式与 matcher / stdin-stdout 协议与 exit 语义 / 失败静默纪律 / 跨工具与 Windows 兼容 / 调试 | 方法论，`user-invocable: false` |
| `plugin-dev:agent-development` | 子代理开发：frontmatter 字段与触发写法 / system prompt 设计 / 创建流程（手动 + AI 辅助）/ 校验与测试 | 方法论，`user-invocable: false` |
| `/plugin-dev:create-plugin` | 端到端创建引导：需求理解 → 形态与组件规划（判据表）→ 澄清 → 骨架 → 实现 → 校验 → 实测 | 手动入口 command |
| `plugin-dev:plugin-validator` | 插件校验执行者：manifest/结构/组件/安全全量检查，对齐 `claude plugin validate` 与仓库级机检 | agent |

## 三层评估体系中的位置

「skill 好不好」是三个不同的问题，各归各的工具，本插件答第一层并供第二层执行器：

1. **静态设计质量**（写得对不对：知识增量/结构/纪律）→ `skill-judge`（写时/改时/收录前）
2. **受控效果差分**（挂载是否真优于裸跑）→ `claude plugin eval` 两臂消融；触发率专项用 `scripts/skill-eval/run_eval.py`（发版时 + 模型代际升级时）
3. **现场真实使用**（用没用/死没死/贵不贵）→ 项目观测台账（持续）

静态分不替代 Δ：Δ 与静态判断冲突时以 eval 为准——裸跑基线随模型代际上移，静态知识差分会缩水。

## 出处与维护

- **上游出处**（Apache-2.0，尊重开源）：Anthropic 官方 [claude-plugins-official](https://github.com/anthropics/claude-plugins-official) 的 plugin-dev 与 skill-creator；skill-design/skill-judge 另借鉴 obra/superpowers（writing-skills）、百度 Geek说 skill 评估框架（详见 `docs/topics/20261122-skill-evaluator-borrowing.md`，本仓路径）。
- **整合方式**：fork + 重写（非收录）——以本仓插件规范为骨架重写吸收，与本仓规范冲突处按本仓口径；上游 LICENSE（Apache-2.0）随仓库声明保留。
- **上游对账**：不做自动同步；本地参考克隆（`docs/references/claude-plugins-official/`）作对账基准，发版季人工 diff 一遍上游 plugin-dev / skill-creator 的增量，有值得吸收的按批次手术搬入。

## 结构

```
plugins/plugin-dev/
├── .claude-plugin/plugin.json
├── README.md
├── agents/
│   └── plugin-validator.md         # 插件校验执行者
├── commands/
│   ├── create-plugin.md            # 端到端创建引导（手动入口）
│   └── judge-skill.md              # 双轨验收打分（手动入口）
├── scripts/
│   ├── prose-style-check.py        # SKILL.md 质量机检（随插件分发，消费项目可用）
│   ├── skill-dup-check.py
│   ├── skill-vocab-check.py
│   └── skill-eval/                 # 评测工具链（零第三方依赖，详见 build-and-eval.md）
│       ├── run_eval.py             # 触发评测
│       ├── run_loop.py             # 评测+改进闭环（train/test 防过拟合）
│       ├── improve_description.py  # description 单步改进
│       ├── aggregate_benchmark.py  # 两臂基准聚合
│       └── utils.py
└── skills/
    ├── skill-design/               # 设计方法论（含 references：规范对照/官方快照/TDD/评测/模式）
    ├── skill-judge/                # 静态评审（references：多视角/对比协议）
    ├── skill-refine/               # 双轨审查手术（内容八项手术 + 格式机检闭环）
    ├── plugin-structure/           # 结构与 manifest（references：manifest-fields.md）
    ├── command-development/        # command 开发
    ├── hook-development/           # hook 开发
    └── agent-development/          # agent 开发
```

## 机检脚本（三个入口）

Python 3 标准库实现，零依赖；判据与阈值以仓库 `.claude/rules/known-bad-patterns.md` 为真相源（本仓路径），消费项目以各自规则为准。退出码统一 0（无 ERROR）/ 1（有 ERROR），WARN 只报不计败。

| 脚本 | 管什么 | 调用 |
| --- | --- | --- |
| `prose-style-check.py` | md 排版四律：破折号焊接 = 0、粗体 ≤10/百正文行、列表项 ≤90 字、表格单格 ≤40 字（WARN） | `python3 prose-style-check.py [SKILL.md ...]` |
| `skill-dup-check.py` | SKILL.md ↔ references 连续 ≥3 行逐字重复（ERROR）、散点重复 ≥8 行（WARN） | `python3 skill-dup-check.py [SKILL.md 或目录 ...]` |
| `skill-vocab-check.py` | description 硬门（>1024 字符 / 否定边界词 / 归属路由 → ERROR；步骤字样 → WARN）+ 正文讨论语汇扫描 | `python3 skill-vocab-check.py [SKILL.md 或目录 ...]` |

不传参数时在本仓（存在 `plugins/` 目录）全量扫自研插件、收录插件跳过；消费项目传 SKILL.md 路径或 skill 目录（可传父目录递归）。存量按「新写/大改顺手收」口径执行，不要求一次清零。

## 评测工具链

四个脚本 + 角色链方法论见 `skill-design` 的 [build-and-eval.md](skills/skill-design/references/build-and-eval.md)「执行器」节（范式来源、六阶段生命周期、三角色评估链、成本局限判据都在那里，此处不重复）。前置：本机 `claude` CLI 已登录；评测消耗真实配额。
