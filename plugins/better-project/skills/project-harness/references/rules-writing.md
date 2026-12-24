# Rules 写法、Frontmatter 与载体分工

写 `.claude/rules/`、判断常驻与条件加载、划清 rules / references / AGENTS 分工时读本文件。规则准入、作用域与集合治理见 `rule-design-and-governance.md`；本文件补足写法与 frontmatter 细节。

## 准入

- 决策性：写「必须怎么做 / 禁止怎么做」，不是现象解释或操作教程。
- 跨项目成立：换一个项目仍然成立，不依赖某个项目的目录、栈或业务。
- 非代码可推：读代码推不出来的团队裁定、红线或踩坑。
- 完整反例进 references 或归 `superteam:project-knowledge`；rules 只留一句判定。

## frontmatter 与加载

| 写法 | 何时加载 | 放什么 |
| --- | --- | --- |
| 无 `paths` | 每会话 | 提交、凭据、发版、安全、评审门禁，以及脱离文件操作也要遵守的约定 |
| 有 `paths` | Read、Write、Edit 命中文件时 | 编写期或场景期约束，如脚本规范、插件编写、模块专属规则 |

`paths` 写法：

```yaml
---
paths:
  - "plugins/**"
  - ".claude/skills/**"
---
```

- `paths` 是路径 glob 数组，命中 Read、Write、Edit 时加载；启动时不加载，Bash 读命令命中路径也会触发。
- 加 `paths` 前自检：规则缺席时会不会导致错误动作？会，就不加。
- 条件规则在 `AGENTS.md` 索引留一行，保证可发现。
- 只在 Claude Code 生效的机制留 rules；需要在其他工具生效的约束进 AGENTS。
- 同一事实同时在常驻 rules 与条件 rules 出现时删一份。
- 常见错误：给提交门禁加 `paths`，改代码前不加载，提交时才想起；把项目目录、类名、接口清单写进常驻 rules，换个项目就失效；条件规则没有索引，模型不知道它存在；同一约束在 rules 与 AGENTS 各写一遍，冲突时模型任选一条。

## 正文写法

- 一行一判定。同一条只出现一次，其他位置写指针。
- 只留判定句与红线；完整反例、条件性细节下沉 references，不设行数上限。
- 用祈使句，动词开头。条件、例外与后果写在同一条。
- 不写决策缘由、机制解释、变更史。缘由与长知识归 `superteam:project-knowledge`，机制细节进脚本。
- Checklist 只放提交前验证或纪律收尾，不替正文判据。
- 判定词、状态、动作、后果用文字写全。
- 引用方向单向：rules 指向 references 取细节；下游不反向挂 rules 成环。共享判据只留一个 owner。

## 与 references、AGENTS 的分工

| 载体 | 装什么 | 不装什么 |
| --- | --- | --- |
| rules | 每会话或命中文件时生效的判定句、门禁、红线 | 完整反例、why、消费方用法 |
| references | 条件细节、平台字段表、长示例、完整反例 | 每会话必守的判定句 |
| AGENTS.md | 地图、稳定事实、规则索引 | 规则条文复述、长流程 |

判定句进 rules，细节进 references，地图进 AGENTS，三者不互相复述。知识库、ADR、memory、todo 的设计与落点归 `superteam:project-knowledge`。

正例：

rules：

```markdown
- 提交前跑凭据扫描；真实 token 不进 tracked 文件。
```

references：

```markdown
## 凭据进 git

反例：把 `.env` 的真实 token 复制进 README 示例。
错因：示例会被当模板复制，token 随仓库扩散。
正解：README 用 `<TOKEN>` 占位，真实值放 `project.local.yaml`。
边界：公开的测试密钥也要按真实凭据处理。
```

反例：

- rules 里写三段事故经过。完整反例应进 references，rules 只留判定。
- references 里再写一遍 rules 的判定句。判定只留 rules 一处。
- rules 里复制现行其他 rules 全文。共享判据只留一个 owner。

## 自检

- [ ] 每条都过准入：决策性、跨项目成立、非代码可推。
- [ ] 一行一判定，同一条只出现一次。
- [ ] 只留判定句；完整反例与条件性细节已下沉 references。
- [ ] 没有 why、机制解释、变更史与墓碑句。
- [ ] 常驻规则与 `paths` 规则分对；条件规则在 AGENTS 留索引。
- [ ] 与 references、AGENTS 没有同域复述。
