# component-authoring

Claude 组件与载体规范插件。管 skill、command、agent md、hook、rules 的设计，以及内容该放哪个载体的准入、四者协同编排。项目级与插件级通用。

## 安装

```text
/plugin install component-authoring@nexusops-plugins
```

本插件没有 hook，可以用户级启用。前置只有 Python 3，机检脚本零依赖。

## 它是什么

| skill | 用途 |
| --- | --- |
| `carrier-placement` | 内容放哪：载体准入、加载域判重、投影 |
| `rules-design` | Claude rules 写法：frontmatter、一行一判定、与 pitfalls/ADR 分工 |
| `skill-design` | skill 写法：description、正文与 reference 边界、渐进加载、scripts/assets |
| `command-design` | command 写法：手动入口、参数、阶段、门控、编排执行契约、交互、收尾 |
| `agent-design` | agent 与 agent md 写法：角色、工具面、预载、输出契约、隔离 |
| `hook-design` | hook 写法：事件、matcher、失败静默、跨工具、脚本与测试 |
| `component-orchestration` | 四者协同与编排：加载层、组合关系、编排模式、交接契约 |

七个 skill 都是方法论，设了 `user-invocable: false`。写组件按类型加载对应设计 skill，不一次全载。

## 与 harness 的分工

- 本插件管设计与载体选择，产出组件本身。
- 项目组件评审归 `harness:project-harness-component` 与 `harness:component-reviewer`。`/design`、`/optimize` 与 `/rewrite` 在需要独立评审时派 harness 的 component-reviewer；harness 未安装时评审标 `SKIP(未验)`，不伪造结论。
- `writing-style` 管内容表达。组件正文的 AI 执行型文体由它提供。

## 怎么用

- 不知道内容放哪：加载 `carrier-placement`，按准入门判。
- 写 skill / command / agent / hook / rules：加载对应设计 skill。
- 设计多 agent 协作：加载 `component-orchestration`。
- 新建或大改一个组件：跑 `/component-authoring:design`。
- 按规范与写作风格整篇重写存量组件：跑 `/component-authoring:rewrite`，直接改写，不走逐项确认。
- 优化单个或小批量存量组件：跑 `/component-authoring:optimize`，先评审后动刀。
- 项目级多资产深度优化（含规则、hook、知识、冗余、文风、自动化缺口、触发链路）：跑 `/harness:component-optimize`。

## 组合与预载

- designer 按简报里的组件类型加载一个设计 skill，再按 `writing-style:operational-writing` 写正文；存量修改模式按设计 skill 的自查门列清单并逐项改。
- 批量修存量组件：主会话按组件分派 designer，一个子代理一个组件；designer 管结构、契约与内容取舍。
- 纯文体批次派 `writing-style:document-editor`，只改表达，不改结构；两段可串行，先结构后文体。
- 评审由 `harness:component-reviewer` 在独立上下文完成，不锚定写作者。
- skill 之间零引用；组合只在 agent 预载与 command 委派层发生。

## 机检

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" <SKILL.md、command.md、agent.md 或目录>
```

按路径判类型，调用各机检模块，只统计目标范围内的命中。只判结构事实（字段存在性与合法性、description 硬限、跨插件引用可解析、reference 孤儿与回指），不判语感、措辞与排版。加 `--json` 输出结构化结果。各脚本的 ERROR 与 WARN 判据见脚本头部 docstring。

## 结构

```text
plugins/component-authoring/
├── .claude-plugin/plugin.json
├── README.md
├── agents/
│   └── designer.md
├── commands/
│   ├── design.md
│   ├── optimize.md
│   └── rewrite.md
├── scripts/                  # check.py 总入口 + 机检模块 + 回归测试
└── skills/
    ├── carrier-placement/
    ├── rules-design/
    ├── skill-design/
    ├── command-design/
    ├── agent-design/
    ├── hook-design/
    └── component-orchestration/
```
