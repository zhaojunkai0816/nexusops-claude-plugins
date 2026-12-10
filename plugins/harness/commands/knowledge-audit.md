---
description: "知识库只读体检入口（手动触发）：确定性检查 + 六维审计 + 分级动作表与验收记分卡，只诊断不改"
argument-hint: "<体检范围，如：全库 / docs/domain>"
allowed-tools: Agent, Skill, Read, Write, Glob, Grep, Bash, AskUserQuestion, TodoWrite, ToolSearch, mcp__code-review-graph
---

# /harness:knowledge-audit —— 知识库体检（只诊断）

> Windows 提示：文中 `python3` 命令在 Windows 上按 `python3 → python → py` 择一执行。

## 一、开工

- 用 TodoWrite 按阶段建清单：preflight → deterministic → semantic → report，进入置 in_progress、完成置 completed。
- 开跑先预告决策点：体检范围、要不要开语义复核；语义复核开跑前报预估文档数。
- 理解 `$ARGUMENTS`：点名目录或文档（如 `docs/domain`）就只审计该范围，未指定按全库；明说要做语义复核时才开阶段 3，默认关闭。

## 二、不做（转交）

只诊断不改：要把问题改掉走 `/harness:knowledge-organize`，纯增量漂移走 `/harness:update`；文档去留只标 `delete-candidate`，交人工处置。

## 三、阶段 0 · 预检

- 读配置：`nexusops-plugins config knowledge --format json`（旧 CLI 与旧项目回退 `config ainmm`）；缺失按内置默认，不阻塞。
- 方法论加载 `harness:harness-knowledge`：结构判定读其 `references/structure.md`，写法判定读其 `references/content.md`，六维判定读其 `references/audit.md`；Skill 工具不可用时直接 Read `${CLAUDE_PLUGIN_ROOT}/skills/harness-knowledge/references/`，reference 也读不到才标「未加载方法论，按通用方法执行」，不静默冒充。
- CRG 可用则先 `get_minimal_context_tool`（显式 `repo_root`）；不可用回退 Grep 与 Glob 并显式告知。
- 先确保 `.claude/reports/.gitignore` 存在（`*` 与 `!.gitignore`）。

## 四、阶段 1 · 确定性检查（只读）

```bash
nexusops-knowledge docs check -f json   # 结构 / 文头 / 链接 / 墓碑
nexusops-knowledge docs drift -f json   # 保鲜
nexusops-knowledge audit --root <项目根> --format json
```

nexusops-knowledge 不可用时先装 `npm i -g @nexusops/plugins-knowledge`（Node 24+，需 ≥ 0.1.0，含 `docs` 与 `audit` 命令）；装不上则确定性检查标未验，六维审计照做并在报告标注。脚本 `--exclude` 由命令从 `nexusops.knowledge.audit.exclude` 与 `freshness.exclude` 读取后传入，配置解析交 CLI。

## 五、阶段 2 · 六维审计

审计六维（结构、覆盖、深度、格式、保鲜、过程泄漏）按 `harness:harness-knowledge` 的 `references/audit.md`「审计六维」逐项核，判定标准与证据表以该 reference 为准，不在此复制。

- 覆盖分析用 CRG 取模块与链路清单，对照 `docs/services/` 与 `docs/flows/`；端点、字段、列字典、模块树以代码、OpenAPI、迁移脚本、CRG 为准，不算文档缺口。CRG 不可用则扫 Controller、Facade、migration、路由、deploy、compose、MQ 与定时任务等代码信号。
- 深度契约按 `references/audit.md`「知识文档深度契约」逐文档类型核。

## 六、阶段 3 · 语义复核（可选，默认关）

用户要求或变更面大时提议，跑前报预估文档数。开启时用只读内置 `Explore` 子代理按每批 3 到 5 篇并行核查，避免正文淹没主会话上下文；逐篇读正文加一跳引用，只报矛盾、过期、双真相源、越界四类，每条返回 `path:line`、类别、证据与建议动作，`confirmed` 文档只读不写。单批失败重派一次，仍失败把那批标未验，不硬凑。

## 七、阶段 4 · 报告

产出 `.claude/reports/harness/knowledge/audit-<YYYYMMDD>/`：

- `audit.md`：先 3 到 5 行人话摘要（结论、最高风险、下一步），再六维表、逐项 `file:line` 证据、验收记分卡与残留项。
- `actions.json`：分级动作表，schema 与 `/harness:knowledge-organize` 的「动作表 schema」节共用，便于后续按上次报告执行。

## 八、收尾

- 对用户先给结论（知识库当前状态、最该处理的三件事），再给报告路径与下一步精确命令；用户可见文本不出现脚本名与内部枚举。
- 下一步精确命令：按报告修复走 `/harness:knowledge-organize <范围>`；去留与删除由人工核对存活副本与证据后处置，本命令只标 `delete-candidate`。
- 本命令不改 docs、不删文件、不自动提交；确定性 CLI 缺失或语义复核失败的项如实标未验，不当通过。

## 九、红线

- 只读：不 Edit 或 Write `docs/`，报告只落 `.claude/reports/harness/knowledge/`。
- 有 `confirmed` 的文档只读不覆盖。
- 方法论加载失败如实降级标注，不静默假装。
- 业务 why 代码里没有的标 `unknown` 列入「待人工补充」，不编造。
