# plugin-dev

Agent Skill、Agent 与插件工程一体插件：同一受众（skill、agent、command 与插件作者），设计、手术、评审、工程结构一个真相源。

- skill 怎么设计与评：skill-design / skill-optimize / skill-judge 方法论与命令
- agent 怎么设计与优化：agent-design 方法论与设计 / 优化命令
- command 手动入口怎么设计与优化：command-design 方法论与设计 / 优化命令
- 插件怎么造：plugin-structure
- 创建与校验入口：create-plugin 命令 / plugin-validator agent

## 它是什么

| 组件 | 管什么 | 形态与可见性 |
| --- | --- | --- |
| `plugin-dev:skill-design` | skill 设计方法论：两层规范对照（agentskills.io 基线 × Claude Code 扩展）/ 三层渐进加载 / description 触发词与边界纪律（不写否定边界/归属路由） / 写作编排（操作手册体：祈使句、黑白名单、模板资产化、元内容与级联收敛）/ TDD 式构建（RED 基线→最小 skill→堵合理化借口）/ 评测驱动迭代 / 五种设计模式选型 | 方法论，`user-invocable: false`，Claude 写/改 skill 时自动加载 |
| `plugin-dev:skill-judge` | skill 静态质量评审：触发元数据硬门（不过门=可能永远不会被触发，等级封顶）+ 8 维加权锚点评分；deep 多视角与 compare 两两对比 opt-in；机检闭环与验收数字 | 评审方法论，`user-invocable: false`，质检场景 Claude 自动加载 |
| `plugin-dev:agent-design` | 单 agent 设计与优化方法论：角色拆分判据 / description 调度写法 / system prompt 结构 / 插件 frontmatter 字段口径 / 输出契约与返回纪律 / 静态评审清单 / 优化手术 | 方法论，`user-invocable: false`，Claude 写/改 agent 时自动加载 |
| `plugin-dev:command-design` | command 手动入口设计与优化方法论：command 与 skill 硬边界 / frontmatter 三字段口径 / 调用形态（命令 + 一段描述）/ 交互三件套与 AskUserQuestion 纪律 / 步骤表与门控三态 / 输出契约 / 静态评审清单 / 优化手术 | 方法论，`user-invocable: false`，Claude 写/改 command 时自动加载 |
| `plugin-dev:plugin-structure` | 插件工程方法论：组件形态选型 / 目录骨架与发现 / plugin.json 口径 / command 调用与交互纪律 / agent 结构与字段约束 / hook 协议、失败静默与跨平台兼容 / 校验排障 | 方法论，`user-invocable: false` |
| `/plugin-dev:skill-design` | 从零设计并编写 skill 的编排：定位取证 → 设计澄清 → 编写 SKILL.md 与 references → 三机检复验，产改动清单与下一步 | 手动入口 command，`/plugin-dev:skill-design <对象>` |
| `/plugin-dev:skill-optimize` | 存量 skill 优化手术编排：基线机检 → 按手术清单逐项改 → 复验数字，产改动清单与下一步 | 手动入口 command，`/plugin-dev:skill-optimize <对象>` |
| `/plugin-dev:skill-judge` | 双轨验收打分编排：三机检基线 + skill-judge 单评（批量派子代理）+ 验收数字汇总，产等级与下一步 | 手动入口 command，`/plugin-dev:skill-judge <对象>` |
| `/plugin-dev:agent-design` | 子代理从零设计与编写编排：形态判据 → 设计澄清 → 写 frontmatter 与 system prompt → 机检与试派，产改动清单与下一步 | 手动入口 command，`/plugin-dev:agent-design <对象>` |
| `/plugin-dev:agent-optimize` | 存量 agent 优化手术编排：基线机检 → 按手术清单逐项改 → 复验数字，产改动清单与下一步 | 手动入口 command，`/plugin-dev:agent-optimize <对象>` |
| `/plugin-dev:command-design` | command 手动入口从零设计编排：形态判据 → 设计澄清 → 写 frontmatter 与正文 → 机检与真实触发走查，产改动清单与下一步 | 手动入口 command，`/plugin-dev:command-design <对象>` |
| `/plugin-dev:command-optimize` | 存量 command 优化手术编排：基线机检 → 按手术清单逐项改 → 复验数字与走查，产改动清单与下一步 | 手动入口 command，`/plugin-dev:command-optimize <对象>` |
| `/plugin-dev:create-plugin` | 端到端创建引导：需求理解 → 形态与组件规划（判据表）→ 澄清 → 骨架 → 实现 → 校验 → 实测 | 手动入口 command |
| `plugin-dev:plugin-validator` | 插件校验执行者：manifest/结构/组件/安全全量检查，对齐 `claude plugin validate` 与仓库级机检 | agent |

## 三层评估体系中的位置

「skill 好不好」是三个不同的问题，各归各的工具，本插件答第一层并供第二层写作口径：

1. **静态设计质量**（写得对不对：知识增量/结构/纪律）→ `skill-judge`（写时/改时/收录前）
2. **受控效果差分**（挂载是否真优于裸跑）→ 官方 `claude plugin eval` 两臂消融与 eval suite（发版时 + 模型代际升级时）
3. **现场真实使用**（用没用/死没死/贵不贵）→ 项目观测台账（持续）

静态分不替代 Δ：Δ 与静态判断冲突时以 eval 为准——裸跑基线随模型代际上移，静态知识差分会缩水。重流程的成本、六条局限与适用判据见 `skill-design` 的 [build-and-eval.md](skills/skill-design/references/build-and-eval.md) 下半。

agent 不另设评分体系：设计、评审与优化口径在 `agent-design` 第六、七节，机检用 `agent-check.py`；受控效果差分同样走官方 `claude plugin eval`。

## 出处与维护

- **上游出处**（Apache-2.0，尊重开源）：Anthropic 官方 [claude-plugins-official](https://github.com/anthropics/claude-plugins-official) 的 plugin-dev 与 skill-creator；skill-design/skill-judge 另借鉴 obra/superpowers（writing-skills）、百度 Geek说 skill 评估框架。
- **整合方式**：fork + 重写（非收录）——以本仓插件规范为骨架重写吸收，与本仓规范冲突处按本仓口径；上游 LICENSE（Apache-2.0）随仓库声明保留。
- **上游对账**：不做自动同步；发版季以上游仓库为基准人工 diff 一遍 plugin-dev / skill-creator 的增量，有值得吸收的按批次手术搬入。

## 结构

```
plugins/plugin-dev/
├── .claude-plugin/plugin.json
├── README.md
├── agents/
│   └── plugin-validator.md         # 插件校验执行者
├── commands/
│   ├── create-plugin.md            # 端到端创建引导（手动入口）
│   ├── skill-design.md             # skill 从零设计与编写（手动入口）
│   ├── skill-optimize.md           # 存量 skill 优化手术（手动入口）
│   ├── skill-judge.md              # 双轨验收打分（手动入口）
│   ├── agent-design.md             # agent 从零设计与编写（手动入口）
│   ├── agent-optimize.md           # 存量 agent 优化手术（手动入口）
│   ├── command-design.md           # command 从零设计与编写（手动入口）
│   └── command-optimize.md         # 存量 command 优化手术（手动入口）
├── scripts/
│   ├── prose-style-check.py        # SKILL.md 质量机检（随插件分发，消费项目可用）
│   ├── skill-dup-check.py
│   ├── skill-vocab-check.py
│   ├── agent-check.py              # agent frontmatter 与正文机检
│   └── command-check.py            # command frontmatter 与正文机检
└── skills/
    ├── skill-design/               # 设计方法论（references：规范对照/TDD 与评测/模式与编排/写作风格）
    ├── skill-judge/                # 静态评审 + 机检验收（references：多视角/对比协议）
    ├── agent-design/               # 单 agent 设计、评审与优化方法论
    ├── command-design/             # command 手动入口设计、评审与优化方法论
    └── plugin-structure/           # 插件工程：形态/结构/manifest/command/agent/hook/校验
```

## 机检脚本（五个入口）

Python 3 标准库实现，零依赖；判据与阈值是脚本内置的团队口径，消费项目以各自规则为准。退出码统一 0（无 ERROR）/ 1（有 ERROR），WARN 只报不计败。

| 脚本 | 管什么 | 调用 |
| --- | --- | --- |
| `prose-style-check.py` | SKILL.md 排版四律（只对新写/大改从严）：破折号焊接 = 0、粗体 ≤10/百正文行、列表项 ≤90 字、表格单格 ≤40 字（WARN） | `python3 prose-style-check.py [SKILL.md ...]` |
| `skill-dup-check.py` | SKILL.md ↔ references 连续 ≥3 行逐字重复（ERROR）、散点重复 ≥8 行（WARN） | `python3 skill-dup-check.py [SKILL.md 或目录 ...]` |
| `skill-vocab-check.py` | description 硬门（>1024 字符 / 否定边界词 / 归属路由 → ERROR；步骤字样 → WARN）+ 正文讨论语汇扫描 | `python3 skill-vocab-check.py [SKILL.md 或目录 ...]` |
| `agent-check.py` | agent frontmatter（命名/描述/忽略字段/工具重叠）与正文结构（职责/流程/输出/边界、体量、硬编码路径）：ERROR 见脚本头 | `python3 agent-check.py [agent.md 或目录 ...]` |
| `command-check.py` | command frontmatter（三字段口径/开关语法/无效 name 字段）与正文（排版四律、标题编号、语汇、编排件、体量）：ERROR 见脚本头 | `python3 command-check.py [command.md 或目录 ...]` |

不传参数时在本仓（存在 `plugins/` 目录）全量扫自研插件、收录插件跳过；消费项目传 SKILL.md 路径、skill 目录或 agent 文件（可传父目录递归）。存量按「新写/大改顺手收」口径执行，不要求一次清零。
