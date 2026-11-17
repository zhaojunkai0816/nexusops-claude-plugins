# agent 上下文体量审计（2026-11-17）

> 缘起：借鉴外部《研发 Loop 的上下文优化与多 Agent 协作实践》（mp.weixin.qq.com/s/Y2DQ1NBJ4Fw2iBzMYtrzKQ）做的一轮 agile-dev 上下文成本盘点。审计是一次性快照，后续瘦身动作跟在本文件后面追记。

## 实测数据（2026-11-17，agile-dev）

### L1——会话常驻成本（agent/command description，每次会话都在）

| 文件 | description 长度 |
| --- | --- |
| commands/director.md | 670ch（最肥） |
| agents/qa.md（拆分前） | 609ch |
| commands/ui.md | 433ch |
| agents/python-developer.md | 432ch |
| 其余 | 127–457ch |

### L2——每次派发必带成本（正文体量）

| 文件 | 正文体量 | 处置 |
| --- | --- | --- |
| agents/qa.md | 26k chars ≈ 20k+ tokens | **本轮已拆** → qa-designer（只读守门）+ auto-tester（补测落码），拆分顺带去重 |
| agents/architect.md | 25k chars | 待办：职责/流程/输出/自查四节相互复述，可去重瘦身 |
| commands/director.md | 25k chars | 待办：主会话常驻固定成本最大头；瘦身须守「常驻部分能独立完成常见请求」前提，盲砍会变更多往返，单独立一轮做 |
| agents/code-reviewer.md | 18k chars | 待办：同 architect 去重 |
| agents/uiux-designer.md / uiux-reviewer.md | ~16k chars | 观察项 |

### 工具面（权限落工具层盘点）

- 审查型（architect / product-spec-reviewer / code-reviewer / uiux-reviewer）已有 `disallowedTools: Edit, Write, NotebookEdit`——在案设计已落地
- **qa 原三模式单 agent（只读靠纪律）是唯一真缺口 → 本轮拆分解决**：qa-designer 加 `disallowedTools`，auto-tester 含 Write（补测落码，与 developer 同待遇）
- 执行型（java/python/react/vue-developer、general-agent）继承全量工具是 README 记录的在案设计（新增 MCP 自动有权限），不改

## 本轮已落地（对应文章可借鉴点）

1. qa 三模式拆分落工具层权限（qa → qa-designer 只读 + auto-tester 补测落码）——ADR 见 `docs/decisions/adr-20261117-qa-split-tool-layer-permission.md`
2. 编排上下文纪律进 director.md：大块内容先落盘再传路径；自洽校验（结论与明细矛盾=违约）；人的位置=信息最不确定处
3. batch-splitting：单元粒度三判据（上限=上下文装得下验收标准）；评审投喂 diff 落盘 patch 零回流
4. quick：UI 验证大结果落盘引用、不反复抓取
5. repo-lint R14（W）：agent 自称只读但未声明工具面 → 提示未落工具层

## 待办（后续轮次）

- [ ] architect.md / code-reviewer.md 正文去重瘦身（25k / 18k → 目标 ≤15k），守「常驻能独立完成常见请求」前提
- [ ] director.md（25k）瘦身专项——主会话每轮固定成本最大头，需整轮重构而非删句
- [ ] 派发回报体量观察：连续几轮 director 链跑完看主会话增长，若仍逼近压缩阈值再评估下一批瘦身对象
