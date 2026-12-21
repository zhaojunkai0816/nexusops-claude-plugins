# writing-style

中英文内容表达规范插件。四个 skill 加一个文档编辑 agent：`operational-writing` 管 AI 执行型文档，`user-facing-writing` 管给人看的文本，`chinese-prose` 管中文句子歧义，`english-prose` 管英文去 AI 腔；`document-editor` 按这些规范逐篇评审或落改。组件（skill、command、agent）的载体与「写什么、不写什么」归 `component-authoring`，本插件只管语言表达。

## 它是什么

| skill | 用途 |
| --- | --- |
| `writing-style:operational-writing` | AI 执行型文档的通用文体：判据四要素、边界与完成态、后果句、标题列表表格与标点 |
| `writing-style:user-facing-writing` | 给人看的文本：结论先行、零内部代号、报告先摘要、术语翻成结果语言 |
| `writing-style:chinese-prose` | 中文表达审查：文体分诊、词性搭配、条件因果、术语歧义、最小改法 |
| `writing-style:english-prose` | 英文改写：按 26 个 AI 写作模式标记并重写 |
| `writing-style:document-editor` | 文档文体编辑 agent：`review` 出逐条清单，`edit` 按清单落改；只改表达，不改事实与命令 |

四个 skill 都设了 `user-invocable: false`，由模型按语义自动加载，也可以在对话里点名。`document-editor` 由主会话或编排命令派发，一个子代理处理一个文件或一个目录。

## 安装

```text
/plugin install writing-style@nexusops-plugins
```

## 与 component-authoring 的分工

- 本插件管内容表达：面向 AI 的操作手册、给人看的结论与报告、中文句子歧义、英文 AI 腔。
- `document-editor` 按本插件的表达规范逐篇评审或落改；先分读者，再选链接与排版写法。
- `component-authoring` 管组件载体、写什么、不写什么、判据怎么设、标题与列表怎么分层。组件结构、契约与内容取舍归它的 `designer`；纯文体批次交本插件 `document-editor`，两段可串行，先结构后文体。组合由 agent 预载与 command 委派完成，skill 之间不互相点名。

## 来源

- `operational-writing` 的官方语料参照是 Anthropic 官方插件 skill 的原文节选和译文，Apache-2.0，放在 `skills/operational-writing/references/examples.md`。
- `chinese-prose` 参考 ditingdapeng/ThinkingLearning 的 `chinese-pos-expression-audit` 与李笑来写作课六讲的概念，按本仓口径重新编写，未复制原文与课程转讲稿。
- `english-prose` 参考 blader/humanizer 的模式清单，按本仓口径重写；示例为本仓自写。

## 结构

```text
plugins/writing-style/
├── .claude-plugin/plugin.json
├── README.md
├── agents/
│   └── document-editor.md
└── skills/
    ├── operational-writing/
    │   ├── SKILL.md
    │   └── references/examples.md
    ├── user-facing-writing/
    │   ├── SKILL.md
    │   └── references/examples.md
    ├── chinese-prose/
    │   └── SKILL.md
    └── english-prose/
        ├── SKILL.md
        └── references/patterns.md
```
