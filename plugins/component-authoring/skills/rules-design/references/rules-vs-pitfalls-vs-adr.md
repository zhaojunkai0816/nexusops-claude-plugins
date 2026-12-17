# rules、pitfalls、ADR 的分工

三者的读者、加载时机与内容都不同。混在一起会造成同域复述与漂移。

| 维度 | rules | pitfalls | ADR |
| --- | --- | --- | --- |
| 读者 | 每会话的模型 | 按需查判例的模型 | 人或模型按需读 |
| 加载 | 每会话或命中文件 | Read 时 | Read 时 |
| 内容 | 一句判定、门禁、红线 | 完整反例、正例、错因、边界 | 背景、被否备选、后果 |
| 篇幅 | 一行一判定，只留判定句，不设行数上限 | 不限，按栈或主题分文件 | 一篇一个决策 |
| 不装 | 判例正文、why、教程 | 每会话必守的判定句 | 现行规则正文 |

## 写法关系

- rules 写「必须怎么做」，完整判例在 pitfalls，rules 留一行指针。
- rules 写「现在怎么定」，缘由与被否备选在 ADR，rules 不写变更史。
- pitfalls 写「错在哪、怎么改、边界在哪」，不重复 rules 的判定句。
- ADR 写「当时依据什么这么定、否了什么」，不复制现行规则。

## 正例

rules：

```markdown
- 提交前跑凭据扫描；真实 token 不进 tracked 文件。
```

pitfalls：

```markdown
## 凭据进 git

反例：把 `.env` 的真实 token 复制进 README 示例。
错因：示例会被当模板复制，token 随仓库扩散。
正例：README 用 `<TOKEN>` 占位，真实值放 `project.local.yaml`。
边界：公开的测试密钥也要按真实凭据处理。
```

ADR：

```markdown
## 备选与否决

- 允许示例里放真实 token：否，示例会被复制，泄露面不可控。
```

## 反例

- rules 里写三段事故经过。判例应进 pitfalls，rules 只留判定。
- pitfalls 里再写一遍 rules 的判定句。判定只留 rules 一处。
- ADR 里复制现行 rules 全文。ADR 只记录决策与备选，现行规则以 rules 为准。
