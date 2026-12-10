# component-craft

组件（skill、command、agent）的设计、评审评分与优化一体插件。designer 在隔离上下文里写，reviewer 在隔离上下文里评，design 与 optimize 两个入口做编排。插件里的组件和项目 `.claude/` 下的自建组件用同一套规范与口径。

## 安装

```text
/plugin install component-craft@nexusops-plugins
```

本插件没有 hook，可以用户级启用，这样在任何项目里都能审项目级组件。前置只有 Python 3，机检脚本零依赖。插件工程（manifest、hook、目录结构）不在本插件，结构参考官方 plugin-dev 插件，与本仓规则冲突时以本仓规则为准。

## 它是什么

| 组件 | 一句话 |
| --- | --- |
| `component-craft:component-design` | 组件设计规范：形态、description、内容取舍、结构与引用 |
| `component-craft:component-review` | 组件评审规范：证据规则、硬门、评分口径 |
| `component-craft:writing-style` | 组件正文的写作风格，写与评共用 |
| `/component-craft:design` | 从零设计并编写一个组件 |
| `/component-craft:optimize` | 评审存量组件，确认后优化 |
| `component-craft:designer` | 写组件的执行者，不打分 |
| `component-craft:reviewer` | 评审组件的评审员，只写报告 |

三个 skill 都是方法论，设了 `user-invocable: false`，由模型按语义自动加载，designer 与 reviewer 通过 `skills:` 预载。

## 怎么用

- 新建或大改一个组件：跑 `/component-craft:design`，说清要做什么。命令澄清后出设计简报，派 designer 写，派 reviewer 评，返工最多两轮。
- 优化存量组件：跑 `/component-craft:optimize`，给组件文件、插件名或项目根。先出基线报告，逐项确认后才动刀，改完复评。
- 只要一个分数或一份体检：直接派 `component-craft:reviewer`，给目标路径。给项目根、范围与报告路径时，它审项目里全部自建组件并把报告落盘。
- 只改句子表达：主会话直接说需求，模型会加载 `component-craft:writing-style`。

## 在项目里用

项目自建的 `.claude/skills`、`.claude/commands`、`.claude/agents` 与插件里的组件同一套判据。机检按路径判类型，只统计落在目标目录下的命中。项目规则与插件规范冲突时，以项目规则为准，评审会在报告里注明。

## 评分

分三层，口径在 `component-review` 正文。

1. 硬门：frontmatter 与结构合法、目标范围内机检零 ERROR、引用可解析、改动未越界。不过硬门不谈分。
2. 静态分：触发写法 20、内容知识增量 30、结构与引用 25、表达与可执行性 25。reviewer 按锚点选档，落 A、B、C、D 四级。
3. 行为验证：触发实测与真实用例，单列不进静态分，没做就标未验证。

等级是主结论，数字是辅助。静态分不替代行为验证，两者冲突时以行为验证为准。

## 机检脚本

Python 3 标准库实现，零依赖。判据与阈值是脚本内置的团队口径。退出码统一 0（无 ERROR）与 1（有 ERROR），WARN 只报不计败。

日常只记一个入口：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" <SKILL.md、command.md、agent.md 或目录>
```

它按路径判类型，调用下面五个脚本，只统计目标范围内的命中。加 `--json` 输出结构化结果。

| 脚本 | 管什么 |
| --- | --- |
| `prose-style-check.py` | SKILL.md 与 references 的排版 |
| `skill-dup-check.py` | SKILL.md 与 references 的重复 |
| `skill-vocab-check.py` | description 硬门与讨论语汇 |
| `command-check.py` | command 的 frontmatter 与正文 |
| `agent-check.py` | agent 的 frontmatter 与正文 |

各脚本的 ERROR 与 WARN 判据见脚本头部 docstring。不传参数时在本仓全量扫自研插件，收录插件跳过。存量按新写或大改顺手收，不要求一次清零。

## 出处与维护

- 上游出处（Apache-2.0）：Anthropic 官方 claude-plugins-official 的 plugin-dev 与 skill-creator；skill 设计另借鉴 obra/superpowers 的 writing-skills。
- `writing-style` 的官方语料一节是官方两个插件 skill 的原文节选和译文，Apache-2.0。
- 整合方式是 fork 加重写，不是收录。以本仓规范为骨架，冲突处按本仓口径，上游 LICENSE 随仓库声明保留。
- 不做自动同步。发版季以上游仓库为基准人工 diff 一遍 plugin-dev 与 skill-creator 的增量，值得吸收的按批次搬入。

## 结构

```text
plugins/component-craft/
├── .claude-plugin/plugin.json
├── README.md
├── agents/
│   ├── designer.md
│   └── reviewer.md
├── commands/
│   ├── design.md
│   └── optimize.md
├── scripts/                  # check.py 总入口 + 五个机检 + 回归测试
└── skills/
    ├── component-design/     # references：skill / command / agent / platform / orchestration / surgery
    ├── component-review/     # references：project-sweep / evaluation
    └── writing-style/
```
