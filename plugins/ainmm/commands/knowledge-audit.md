---
description: "知识库只读体检入口（手动触发）：确定性检查 + 六维审计 + 分级动作表与验收记分卡，只诊断不改"
argument-hint: "<体检范围，如：全库 / docs/domain>"
allowed-tools: Agent, Skill, Read, Write, Glob, Grep, Bash, AskUserQuestion, TodoWrite, ToolSearch, mcp__code-review-graph
---

# /ainmm:knowledge-audit —— 知识库体检（只诊断）

> Windows 提示：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行。

进度跟踪：开工先用 TodoWrite 按阶段建任务清单：preflight → deterministic → semantic → report，进入置 in_progress、完成置 completed。

## 输入解析（不设参数语法）

把 `$ARGUMENTS` 当自由文本理解，不解析开关：

- 范围：用户指定目录或文档（如 `docs/domain`）就只审计该范围；未指定按全库体检。
- 语义复核：用户明确要求时开启阶段 3；默认关闭。

## 不做（转交）

- 要把问题改掉 → `/ainmm:knowledge-organize`
- 纯增量漂移 → `/ainmm:harness-update`

## 阶段 0 · 预检

- 读配置：`nexusops-plugins config knowledge --format json`（旧 CLI / 旧项目回退 `config ainmm`）。缺失 = 内置默认，不阻塞。
- 方法论加载：先加载一次 `ainmm:ainmm-knowledge`；结构判定读其 `references/structure.md`，写法判定读其 `references/content.md`。Skill 工具不可用时直接 Read 对应 reference（`${CLAUDE_PLUGIN_ROOT}/skills/ainmm-knowledge/references/`）；reference 也读不到才如实标「未加载方法论，按通用方法执行」，不静默冒充。
- CRG 可用性：可用则先 `get_minimal_context_tool`（显式 `repo_root`）；不可用回退 Grep/Glob 并显式告知。
- 确保 `.claude/reports/.gitignore` 存在（`*` + `!.gitignore`）。

## 阶段 1 · 确定性检查（只读）

```bash
nexusops-knowledge docs check -f json   # 结构 / 文头 / 链接 / 墓碑
nexusops-knowledge docs drift -f json   # 保鲜
nexusops-knowledge audit --root <项目根> --format json
```

nexusops-knowledge 不可用时按团队 CLI 分发安装（需 ≥ 0.1.0，含 `docs` / `audit` 命令）；脚本 `--exclude` 由命令从 `nexusops.knowledge.audit.exclude` + `freshness.exclude` 读取后传入（配置解析交 CLI）。

## 阶段 2 · 六维审计

按 `ainmm:ainmm-knowledge` 的 `references/audit.md` 审计六维逐项核（结构 / 覆盖 / 深度 / 格式 / 保鲜 / 过程泄漏），判定标准与证据表以该 skill 为准，不在此复制。

- 覆盖分析：用 CRG 取模块/链路清单，对照 `docs/services/`、`docs/flows/`。
  - 端点/字段/列字典/模块树以代码/OpenAPI/迁移脚本/CRG 为准，不算文档缺口。
  - CRG 不可用则扫 Controller/Facade、migration、路由/页面、deploy/compose、MQ/定时任务等代码信号。
- 深度契约：按 `ainmm:ainmm-knowledge` 的 `references/content.md` 深度契约逐文档类型核。

## 阶段 3 · 语义复核（可选）

默认关。用户要求或变更面大时提议，跑前报预估文档数；通过只读内置 `Explore` 子代理按每批 3–5 篇并行核查（避免正文淹没主会话上下文），逐篇读正文 + 一跳引用，只报四类：矛盾、过期、双真相源、越界（每条返回 `path:line`、类别、证据与建议动作）；`confirmed` 文档只读不写。

## 阶段 4 · 报告

产出 `.claude/reports/ainmm/knowledge/audit-<YYYYMMDD>/`：

- `audit.md`：先 3–5 行人话摘要（结论 + 最高风险 + 下一步），再六维表、逐项证据（`file:line`）、验收记分卡与残留项。
- `actions.json`：分级动作表（action / target / severity / reason / evidence / verification）。
  - schema 与 `/ainmm:knowledge-organize` 共用，便于后续「按上次报告执行」。

## 阶段 5 · 收尾

对用户怎么说：先结论（知识库当前状态、最该处理的三件事），再给报告路径与下一步精确命令；用户可见文本不出现脚本名与内部枚举。

- 给可直接粘贴的下一步：`/ainmm:knowledge-organize <范围>`（按报告修复）；去留/删除由人工核对存活副本与证据后处置（本命令只标 `delete-candidate`）。
- 本命令不改 docs、不删文件、不自动提交。

## 红线

- 只读：不 Edit / Write `docs/`；报告只落 `.claude/reports/ainmm/knowledge/`。
- 有 `confirmed` 的文档只读不覆盖。
- 方法论加载失败如实降级标注，不静默假装。
- 业务 why 代码里没有 → 标 `unknown` 列入「待人工补充」，不编造。
