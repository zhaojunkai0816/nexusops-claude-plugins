---
name: rules-design
description: "用户要「写 rules、.claude/rules、常驻规则、paths 条件加载、known-bad-patterns、机制约束、红线」时加载。Claude rules 的写法与边界：准入、frontmatter、一行一判定、行长与总量、与 pitfalls 和 ADR 的分工。"
user-invocable: false
---

# Claude rules 写法

rules 是每会话或命中文件时自动加载的硬约束。它只写必须遵守的判定、门禁、红线与安全约束，不写方法论、教程、长判例与决策缘由。

## 一、准入

- 决策性：写「必须怎么做 / 禁止怎么做」，不是现象解释或操作教程。
- 跨项目成立：换一个项目仍然成立，不依赖某个项目的目录、栈或业务。
- 非代码可推：读代码推不出来的团队裁定、红线或踩坑。
- 完整判例进 pitfalls，决策缘由进 ADR。rules 只留一句判定与一行指针。

拿不准时读 [rules-vs-pitfalls-vs-adr.md](references/rules-vs-pitfalls-vs-adr.md)，按三者的分工判。

## 二、frontmatter 与加载

| 写法 | 何时加载 | 放什么 |
| --- | --- | --- |
| 无 `paths` | 每会话 | 提交、凭据、发版、安全、评审门禁，以及脱离文件操作也要遵守的约定 |
| 有 `paths` | Read、Write、Edit 命中文件时 | 编写期或场景期约束，如脚本规范、插件编写、模块专属规则 |

- 加 `paths` 前自检：规则缺席时会不会导致错误动作？会，就不加。
- 条件规则在 `AGENTS.md` 索引留一行，保证可发现。
- 只在 Claude Code 生效的机制留 rules；需要在其他工具生效的约束进 AGENTS。
- `paths` 写法与常驻/条件判定细节读 [frontmatter.md](references/frontmatter.md)。

## 三、正文写法

- 一行一判定。同一条只出现一次，其他位置写指针。
- 单文件不超过 150 行。超出时把完整判例下沉 pitfalls。
- 用祈使句，动词开头。条件、例外与后果写在同一条。
- 不写决策缘由、机制解释、变更史。缘由进 ADR，机制细节进 docs 或脚本。
- Checklist 只放提交前验证或纪律收尾，不替正文判据。
- 视觉符号只做二元判定标记；判定词、状态、动作、后果必须用文字写全，不用装饰性 emoji。加粗只标扫描锚点，不整句加粗。
- 引用方向单向：rules 指向 pitfalls 取完整判例、指向 ADR 取缘由；下游不反向挂 rules 成环。共享判据只留一个 owner。

## 四、与 pitfalls、ADR、AGENTS 的分工

| 载体 | 装什么 | 不装什么 |
| --- | --- | --- |
| rules | 每会话或命中文件时生效的判定句、门禁、红线 | 完整判例、why、消费方用法 |
| pitfalls | 完整反例、正例、错因、边界 | 每会话必守的判定句 |
| ADR | 决策背景、被否备选、后果 | 现行规则正文 |
| AGENTS.md | 地图、稳定事实、规则索引 | 规则条文复述、长流程 |

判定句进 rules，完整判例进 pitfalls，缘由出进 ADR，地图进 AGENTS。四者各司其职，不互相复述。

## 五、自检

- [ ] 每条都过准入：决策性、跨项目成立、非代码可推。
- [ ] 一行一判定，同一条只出现一次。
- [ ] 单文件不超过 150 行，超出部分已下沉 pitfalls。
- [ ] 没有 why、机制解释、变更史与墓碑句。
- [ ] 常驻规则与 `paths` 规则分对；条件规则在 AGENTS 留索引。
- [ ] 与 pitfalls、ADR、AGENTS 没有同域复述。
