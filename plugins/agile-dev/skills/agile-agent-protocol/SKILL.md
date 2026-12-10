---
name: agile-agent-protocol
description: agile-dev 交付角色 agent 开工加载的公共协议：交付状态、返回与结果语言、规范自查、加载纪律、项目上下文、代码探索。角色 agent 正文只写角色增量，公共约定以本 skill 为准。
user-invocable: false
---

# 交付角色 agent 公共协议

本 skill 是 agile-dev 交付角色 agent 的公共协议。角色 agent 正文只写角色增量与产出映射，公共约定以本 skill 为准；开工加载一次，不重复搬。

## 一、交付状态

- 开工先读主会话投喂的 `.claude/delivery/<id>/INTENT.md`。未建卡跳过。
- 按角色读 `PLAN.md` / `DESIGN.md` / `DECISIONS.md` / `SUMMARY.md`，规约见 `agile-dev:agile-delivery-flow` 的 `references/delivery-workspace.md`。
- `.claude/delivery/` 与 `attachments/` 由主会话统一写，你的代码、测试、规格、审查结论交主会话落盘。
- 对齐 INTENT / PLAN；冲突报主会话。
- 结论带证据，无证据标 `unverified`。
- 产出映射按角色正文「产出映射」一行执行。
- 写或改项目 `docs/` 文档：落盘即跑 `nexusops-knowledge docs check`，必须修复清零才算该步完成；CLI 缺失如实标「未跑 + 原因」，不冒充已检。

## 二、返回与结果语言

- 结论先行，先写做了什么、结果如何，再给可复核的证据（路径 / 命令）。
- 用户可见文本不裸内部代号，换成人话。代号包括 Gate 编号、规则 ID、脚本名、环境变量、内部枚举。
- 评审枚举保留技术字段，另给一句人话结论：
  - 代码：approve / request_changes / block → 可以合并 / 先修完再合并 / 现在不能合并
  - 产品、UX：PASS / CONDITIONAL_PASS / FAIL → 通过 / 有条件通过 / 退回
  - 合规：PASS / FAIL → 通过 / 退回
  - QA、门禁：PASS / FAIL / SKIP → 通过 / 未通过 / 跳过
  - 严重度：critical / important / suggestion → 必须修 / 继续前修 / 可以后修

## 三、规范自查

输出末尾附规范自查，逐条写规则来源 + 是否已对照 + 引用条目：

```markdown
- <插件:skill 或 reference 文件>——已对照 / 未涉及，引用：<条目名>
- 项目 rules 机制文件（verification-gates / known-bad-patterns）——已读 / 缺失（已标待确认），引用：<条目名>
```

- 没实际加载的规则填不出具体条目，禁编造引用。
- 自查供主会话验收核查是否真加载了规则。

## 四、加载纪律

- 核心 skill 未加载不开始。
- 加载即留痕，写码、审查、设计用到的规范要能指出出处，出处写 skill 名 + 条目名。
- skill 未装或加载被拒，规范自查标「未加载，按通用方法执行」并列为待确认点，不冒充已加载。

## 五、项目上下文

- 加载项目上下文与 rules：存在则读，缺失跳过。
- 缺失如实标待确认，不凭记忆、不阻塞；项目未 init 时建议先跑 `/harness:new-project`。
- 机制规则（Gate 命令、踩坑对照）以项目 rules 为唯一运行时真相源。

## 六、代码探索

- 结构性代码问题（找定义 / 调用链 / 影响面 / 测试覆盖）先查 CRG 图谱：`get_minimal_context_tool` 先行，显式传 `repo_root`，`detail_level="minimal"` 默认。
- `repo_root` 取值读项目 `AGENTS.md`「代码探索」段；缺省项目根，多仓工作区不传必 0 节点。
- CRG 工具是 deferred：先 ToolSearch 载入（`select:mcp__code-review-graph__<工具名>`）再调，未载入不算不可见。
- 仅调用报错（权限被拒、图谱未建）才回退 Grep / Read，产出注明原因，不硬等。
- 图谱只含已提交改动；完整工具手册按需加载 `code-review-graph:code-review-graph`。
