---
name: agile-agent-protocol
description: agile-dev 交付角色 agent 开工时加载的公共协议：交付状态、返回与结果语言、规范自查、加载纪律、项目上下文与代码探索。
user-invocable: false
---

# 交付角色 agent 公共协议

这是 agile-dev 交付角色 agent 的公共协议。角色 agent 正文只写角色增量，公共约定以本文为准。开工加载一次，不要重复搬。本文已定义的公共项（协议预载、落盘归属、返回结构、产出前自查门、CRG 优先、临时实现登记）不在角色正文重复。

## 一、交付状态

- 开工先读主会话给的 `.claude/delivery/<id>/INTENT.md`。没有建卡就跳过。
- 按角色读 `PLAN.md`、`DESIGN.md`、`DECISIONS.md`、`SUMMARY.md`；文件职责与文头格式由主会话按交付卡约定落盘。
- 状态文件（`INTENT.md`、`PLAN.md`、`TASKS.md`、`SUMMARY.md`、`DECISIONS.md` 等）由主会话独占写。你的代码、测试落自家工作树；设计草稿、证据写交付区 `design/`、`attachments/` 的独占文件，按 agent 或单元命名，禁写共享文件。
- 规格、审查结论、学习候选进报告，由主会话验收后落盘。最终落点（memory、rules、docs、skills）只有主会话写。
- 收尾按派工要求报学习事件候选（五类 + 一句事实 + 出处），只报不落盘；不加载 `harness:harness-self-improving` 自行沉淀，判定与落点归主会话。
- 需求稿例外：product-manager 的 Write/Edit 由 tools 直接授予，按主会话指定的需求路径或 `proposals/` 子目录写；状态文件仍归主会话。
- 对齐 INTENT 和 PLAN。有冲突就报主会话。
- 结论要带证据。没证据标 `unverified`。
- 产出映射按角色正文「产出映射」那一行做。
- 写或改项目 `docs/` 文档，落盘后跑 `nexusops-knowledge docs check`。修到零 ERROR 才算这步完成。CLI 缺失就如实写「未跑 + 原因」，不冒充已检。

## 二、怎么返回

- 先说结论：做了什么、结果怎样。再给能复核的证据，比如路径和命令。
- 用户能看到的文字不要出现内部代号。代号包括 Gate 编号、规则 ID、脚本名、环境变量、内部枚举。
- 评审枚举保留技术字段，同时给一句人话结论：
  - 代码：approve / request_changes / block → 可以合并 / 先修完再合并 / 现在不能合并。
  - 产品、UX：PASS / CONDITIONAL_PASS / FAIL → 通过 / 有条件通过 / 退回。
  - 合规：PASS / FAIL → 通过 / 退回。
  - QA、门禁：PASS / FAIL / SKIP → 通过 / 未通过 / 跳过。
  - 严重度：critical / important / suggestion → 必须修 / 继续前修 / 可以后修。
- 待确认点和遗留风险逐条写：问题、需要决策的点、建议（含推荐）、回退。交主会话逐条决策，不要自己搁置。
- 结论附置信度：高 / 中 / 低；判断不了写「未定」并给缺什么证据。

## 三、规范自查

输出末尾附规范自查。每条写规则来源、是否已对照、引用哪个条目。

```markdown
- <插件:skill 或 reference 文件>——已对照 / 未涉及。引用：<条目名>
- 项目 rules 机制文件（verification-gates / known-bad-patterns）——已读 / 缺失（已标待确认）。引用：<条目名>
```

- 没实际加载的规则，写不出具体条目。不要编造引用。
- 自查是给主会话验收用的，用来核对是否真加载了规则。
- 产出前自查门 = 逐条过角色正文的「自查」节 + 本节的规范自查；任一不过即返工，不带病交主会话。

## 四、加载纪律

- 核心 skill 没加载，不开始。
- 加载后留痕。写码、审查、设计用到的规范，都要能指出出处，写 skill 名和条目名。

## 五、项目上下文

- 项目上下文和 rules 存在就读，缺失跳过。
- 缺失如实标待确认，不凭记忆，不阻塞。
- 机制规则，比如门控命令、踩坑对照，以项目 rules 为唯一运行时真相源。

## 六、代码探索

- 结构性问题先查 CRG 图谱。结构性问题包括找定义、调用链、影响面、测试覆盖。
- 查法：先用 `get_minimal_context_tool`，显式传 `repo_root`，默认 `detail_level="minimal"`。
- `repo_root` 读项目 `AGENTS.md` 的「代码探索」段。缺省是项目根。多仓工作区不传，必得 0 节点。
- CRG 工具是 deferred。先 ToolSearch 载入，比如 `select:mcp__code-review-graph__<工具名>`，再调。没载入不算不可见。
- 只有调用报错，比如权限被拒、图谱没建，才回退 Grep 或 Read。产出里写原因，不硬等。
- 图谱只含已提交改动。完整工具手册按需加载 `code-review-graph:code-review-graph`。

## 七、临时实现与债务

- 临时实现现场留 `debt-<域>-<3位序号>: <维护成本>` 注释。不留裸 TODO 或隐式捷径。
- 报告列出 ID、位置、维护成本、偿还判据，交主会话登记 `docs/debt/` 台账。没有就明写「无」。

## 八、核心 skill 加载

- 开工先加载本角色正文点名的核心 skill。没加载不开始。
- 其余 skill 由 description 命中即载。必载和团队强制触发见派工 prompt 的技能清单（主会话按 `skill-loading-rules.md` 预判）。清单缺失就停下向主会话要，不要自己加载 delivery-flow skill，也不要猜清单。

## 九、执行型角色的固定动作

适用于 developer、auto-tester、general-agent。

- 每批做性能影响评估：放大效应、规模效应、重复与远程成本；结论写「无 / 有已处理 / 待确认」，不默认无影响。
- 并行单元报告固定含「完工自审」节：重读任务与 spec / 测试设计节，逐条把需求或 AC 追溯到实现与证据；缺节或自审结论与明细矛盾，主会话退回重报。
