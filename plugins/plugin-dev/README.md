# plugin-dev

Agent Skill、Agent 与插件工程一体插件：同一受众（skill、agent、command 与插件作者），设计、手术、评审、工程结构一个真相源。

- skill 怎么设计：skill-design 方法论 + `design` 命令；存量优化用 `optimize` 命令
- agent 怎么设计：agent-design 方法论 + `design` 命令；存量优化用 `optimize` 命令
- command 手动入口怎么设计：command-design 方法论 + `design` 命令；存量优化用 `optimize` 命令
- 插件怎么造：plugin-structure
- 正文怎么写：plugin-writing-style
- 创建与校验入口：create-plugin 命令 / plugin-validator agent

## 它是什么

| 组件 | 一句话 | 形态与可见性 |
| --- | --- | --- |
| `plugin-dev:skill-design` | skill 设计方法论 | 方法论，`user-invocable: false`，Claude 写/改 skill 时自动加载 |
| `plugin-dev:agent-design` | 单 agent 设计方法论 | 方法论，`user-invocable: false`，Claude 写/改 agent 时自动加载 |
| `plugin-dev:command-design` | command 手动入口设计方法论 | 方法论，`user-invocable: false`，Claude 写/改 command 时自动加载 |
| `plugin-dev:plugin-structure` | 插件工程方法论 | 方法论，`user-invocable: false` |
| `plugin-dev:plugin-writing-style` | 插件正文写作风格 | 方法论，`user-invocable: false`，Claude 写/改插件内容时自动加载 |
| `/plugin-dev:design` | 从零设计并编写组件 | 手动入口 command，`/plugin-dev:design <组件与场景>` |
| `/plugin-dev:optimize` | 存量组件优化手术 | 手动入口 command，`/plugin-dev:optimize <组件文件或插件名>` |
| `/plugin-dev:create-plugin` | 端到端创建插件 | 手动入口 command |
| `plugin-dev:plugin-validator` | 插件结构、清单与组件校验 | agent |

各组件管什么：

- `skill-design`：两层规范对照（agentskills.io 基线 × Claude Code 扩展）、三层渐进加载、description 触发与边界纪律、拆分判据、TDD 式构建、评测驱动迭代、五种设计模式选型。
- `agent-design`：角色拆分判据、description 调度写法、system prompt 结构、插件 frontmatter 字段口径、输出契约与返回纪律、静态评审清单。
- `command-design`：command 与 skill 硬边界、frontmatter 字段口径、调用形态、交互三件套与 AskUserQuestion 纪律、步骤表与门控三态、输出契约、静态评审清单。
- `plugin-structure`：组件形态选型、目录骨架与发现、plugin.json 口径、command 与 agent 的工程侧结构约束、hook 协议与失败静默与跨平台兼容、校验排障、对标官方评估。
- `plugin-writing-style`：立场与标尺（删句测试、默认产物测试）、文字病校准、判据写法、结构与层级、机检硬口径、评审对照顺序。
- `/design`：判类型 → 定位取证 → 设计澄清 → 编写 → 机检与走查。
- `/optimize`：基线机检 → 分析报告 → 用户确认 → 逐项手术 → 复验。
- `/create-plugin`：需求理解 → 形态与组件规划 → 澄清 → 骨架 → 实现 → 校验 → 实测。
- `plugin-validator`：manifest、结构、组件、安全全量检查，对齐 `claude plugin validate` 与仓库级机检。

## 三层评估体系中的位置

「skill 好不好」是三个不同的问题，各归各的工具，本插件答第一层并供第二层写作口径：

1. **静态设计质量**（写得对不对：知识增量/结构/纪律）→ 三机检 + `/plugin-dev:optimize` 分析报告（写时/改时/收录前）
2. **受控效果差分**（挂载是否真优于裸跑）→ 官方 `claude plugin eval` 两臂消融与 eval suite（发版时 + 模型代际升级时）
3. **现场真实使用**（用没用/死没死/贵不贵）→ 项目观测台账（持续）

静态分不替代 Δ：Δ 与静态判断冲突时以 eval 为准——裸跑基线随模型代际上移，静态知识差分会缩水。重流程的成本、六条局限与适用判据见 `skill-design` 的 [build-and-eval.md](skills/skill-design/references/build-and-eval.md) 下半。

agent 不另设评分体系：设计、评审与优化口径在 `agent-design` 第六、七节，机检用 `agent-check.py`；受控效果差分同样走官方 `claude plugin eval`。

## 出处与维护

- **上游出处**（Apache-2.0，尊重开源）：Anthropic 官方 [claude-plugins-official](https://github.com/anthropics/claude-plugins-official) 的 plugin-dev 与 skill-creator；skill-design 另借鉴 obra/superpowers（writing-skills）。
- **外部参照段落**：`plugin-writing-style` 的 `references/examples.md` 第六节是官方 claude-plugins-official 里 plugin-dev（skill-development）与 champion-kit（faq、hackathon）两个插件 skill 的原文节选和译文，Apache-2.0。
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
│   ├── design.md                   # skill / command / agent 从零设计与编写（手动入口）
│   └── optimize.md                 # skill / command / agent 存量优化手术（手动入口）
├── scripts/
│   ├── prose-style-check.py        # SKILL.md 质量机检（随插件分发，消费项目可用）
│   ├── skill-dup-check.py
│   ├── skill-vocab-check.py
│   ├── agent-check.py              # agent frontmatter 与正文机检
│   └── command-check.py            # command frontmatter 与正文机检
└── skills/
    ├── skill-design/               # 设计方法论（references：规范对照/TDD 与评测/模式与编排）
    ├── agent-design/               # 单 agent 设计方法论
    ├── command-design/             # command 手动入口设计方法论
    ├── plugin-writing-style/     # 插件正文写作风格（references：参照段落与官方语料译文）
    └── plugin-structure/           # 插件工程：形态/结构/manifest/工程侧约束/hook/校验
```

## 机检脚本（五个入口）

Python 3 标准库实现，零依赖；判据与阈值是脚本内置的团队口径，消费项目以各自规则为准。退出码统一 0（无 ERROR）/ 1（有 ERROR），WARN 只报不计败。

| 脚本 | 一句话 | 调用 |
| --- | --- | --- |
| `prose-style-check.py` | SKILL.md 排版机检 | `python3 prose-style-check.py [SKILL.md ...]` |
| `skill-dup-check.py` | SKILL.md ↔ references 重复检测 | `python3 skill-dup-check.py [SKILL.md 或目录 ...]` |
| `skill-vocab-check.py` | description 硬门与讨论语汇 | `python3 skill-vocab-check.py [SKILL.md 或目录 ...]` |
| `agent-check.py` | agent frontmatter 与正文结构 | `python3 agent-check.py [agent.md 或目录 ...]` |
| `command-check.py` | command frontmatter 与正文 | `python3 command-check.py [command.md 或目录 ...]` |

各脚本的 ERROR / WARN 判据明细见脚本头部 docstring。

不传参数时在本仓（存在 `plugins/` 目录）全量扫自研插件、收录插件跳过；消费项目传 SKILL.md 路径、skill 目录或 agent 文件（可传父目录递归）。存量按「新写/大改顺手收」口径执行，不要求一次清零。
