---
description: 多角度并行代码审查入口（手动触发）。主会话当审查编排：定精确 diff 范围 → 按规模/栈别/影响半径分诊角度集（正确性/安全/性能/架构兼容/可维护性/测试，条件加挂 Python/Go 后端专项）→ 每角度并行派 code-review:angle-reviewer 独立深审 → 合并去重、按严重度分级出报告（落 .claude/reports/code-review/）。当用户要「审查代码、review diff、合并前把关、多角度审查、出审查报告」时使用。不要用于：交付链批次门控审查（走 agile-dev 流程）、安全专项深审（用 /security:audit）、系统级架构评审（architecture:risk-review）。
argument-hint: "<审查目标，如：dev 分支未合并的改动；可省略，默认未提交改动>"
allowed-tools: Agent, Skill, Read, Write, Glob, Grep, Bash, TodoWrite, AskUserQuestion, ToolSearch, mcp__code-review-graph
---

# /code-review:review —— 多角度并行代码审查

你是审查编排，不是审查员：方法论、信号清单、结论纪律全在 `code-review:code-review-method`——本命令只做定范围、分诊角度、派发、合并，**不复制清单内容**（真相源唯一）。全程**只读**：不改代码、不修问题，修复在审查结束后另行进行。

**进度跟踪**：开工用 TodoWrite 按五步建任务清单（定范围 → 分诊 → 派发 → 合并 → 报告）——进入置 in_progress、完成置 completed，全程可见。

**交互约定**：范围说不清先问一次再跑；开工报角度数与并行审查的预估量；收尾给「下一步精确命令」。

## 第 1 步：定精确范围

1. 解析 `$ARGUMENTS`（自由文本）：给了分支名 / commit 区间 / 路径就按它构造。
2. 省略时的默认：`git status --porcelain` 有未提交改动 → 审未提交（HEAD vs 工作区）；工作区干净 → 审当前分支 vs 主分支（`git merge-base <主分支> HEAD` 起）；主分支取 `origin/HEAD`，取不到依次试 `master` / `main`。
3. 存在多种合理范围（如「最近的改动」是上一提交还是未提交说不清）→ AskUserQuestion 问一次，不猜。
4. 统计规模：`git diff --stat` 排除锁文件（`*lock*`）、生成物（`dist/` `build/` `generated/`）、静态资源后计行数——这是分诊输入，也写进报告的覆盖声明。

## 第 2 步：分诊角度集

先取影响面（可选增强）：项目接了 code-review-graph MCP 就跑 `detect_changes` / `get_impact_radius`（ToolSearch 载入、显式传 `repo_root`）；没接用文件路径与改动量人工判，降级不阻塞。

| 角度 | 任务书配的清单（前缀 `${CLAUDE_PLUGIN_ROOT}/skills/code-review-method/`） | 派发条件 |
| --- | --- | --- |
| 正确性与缺陷 | `reference/common-bugs-checklist.md`（按栈只读对应节） | 常驻 |
| 安全 | `reference/security-review-guide.md` | 常驻 |
| 性能 | `reference/performance-review-guide.md` | 常驻 |
| 架构与兼容 | `reference/architecture-review-guide.md` | 常驻 |
| 可维护性 | `reference/code-quality-universal.md` | 常驻 |
| 测试充分性 | CRG `tests_for` 找覆盖缺口；`tdd:tdd-method` 已装则载 | 含逻辑/行为改动时 |
| Python 后端专项 | `reference/python-backend-review.md` | diff 触达 Python 后端时加挂 |
| Go 后端专项 | `reference/go-backend-review.md` | diff 触达 Go 后端时加挂 |

按规模定档：

- **< 200 行**：派 4 路（正确性 + 安全 + 测试 + 可维护性——工程卫生是模式匹配级扫描，小 diff 不省这一路）；纯文案/样式改动再减，报一句减了什么。
- **200 – 1000 行**：常驻角度全派（六路并行）。
- **> 1000 行**：角度不减、按模块分批派（每批文件集不相交，防注意力稀释），并建议用户拆成多个改动分批深审——不逐行硬审。
- **影响半径修正**：改动小但落在公共模块/核心模块 → 升一档（微改也六路）；全是外围文案/配置 → 降一档。

开工报一句：审什么范围、派几个角度、每角度一个并行审查 agent。

## 第 3 步：派发单角度审查

用 Agent 工具并行派 `code-review:angle-reviewer`（每角度一个，后台并行、收齐再合并）。任务书**自包含**，模板：

```text
角度：<角度名>（该角度最该盯的重点信号一两句）
范围：BASE <sha> .. HEAD <sha>，或「工作区未提交改动」；diff 与文件清单自取：git diff <range> -- <paths>
清单（Read）：
- ${CLAUDE_PLUGIN_ROOT}/skills/code-review-method/reference/<角度清单>.md
- ${CLAUDE_PLUGIN_ROOT}/skills/code-review-method/reference/findings-evidence-guide.md
栈节：<按 diff 栈别指定：前端读 common-bugs 的 React/Vue 节，后端读对应语言节>
证据轴（确定性收集，存在才读，缺失不阻塞）：
- convention：AGENTS.md、.claude/rules/、.claude/pitfalls/
- spec：docs/spec/、docs/requirements/ 中与改动模块相关的 story/基线（Glob 按模块名定位）
- module_knowledge：docs/ 与 .claude/memory/ 中该模块历史知识（Grep 模块关键词，≤3 篇）
```

纪律：

- 任务书不给会话历史——审查员只盯工作产物。
- 主会话不在任务书里复述清单内容，只指路。
- 证据轴只给存在性入口（确定性收集），读什么、信什么由审查员推理；每条 finding 的「为什么错」回带依据轴。
- 任一角度 agent 失败/超时 → 重派一次；仍失败则该角度在报告覆盖声明里记「未覆盖 + 原因」，不静默吞。

## 第 4 步：合并去重

先 Read `reference/findings-evidence-guide.md`（结论纪律），然后：

1. **归并**：同一位置或同一根因被多角度命中 → 合并一条，严重度取最高，标注命中角度；两角度结论冲突（一个 confirmed 一个 refuted）→ 主会话亲自复核该条再定。
2. **分级排序**：critical（立即修）→ important（继续前修）→ suggestion（记下后修）；pre-existing 单列不计入本次返工。
3. **整体结论**：任一角度 block → block；有 important 未修且无 block → request_changes；否则 approve。任一角度未覆盖 → 整体最多 request_changes，禁 approve（「没扫到」不是「没有」）。

## 第 5 步：报告落盘与汇总

落 `.claude/reports/code-review/review-<YYYYMMDD>-<slug>/REPORT.md`（slug 从分支或任务概括）；`.claude/reports/.gitignore` 不存在则建（内容 `*` 与 `!.gitignore`，报告默认不入库）。报告结构：

1. **人话摘要 3–5 行（首句禁裸枚举）**：第一句用结果语言回答「能不能合并、先修什么」（写法见 `reference/findings-evidence-guide.md` 五），再给最严重 3 条与建议下一步；approve / request_changes / block 只在第 5 项技术结论出现。
2. 范围与覆盖：审了什么（BASE..HEAD、角度集）、没审什么（显式承认）。
3. 计数行 + 分级发现：每条证据四要素（file:line / 违规原文 / 为什么错——带依据轴 / 怎么改）+ 状态标签 + 命中角度；同类合并报类。文件引用写成可跳转的 markdown 相对链接（目标相对报告文件）。
4. 需运行时验证项、覆盖缺口、附注（refuted / shadow / pre-existing）。
5. 结论（approve / request_changes / block）+ 置信度。

**对用户怎么说**：第一句必须用结果语言（能不能合并、先修什么），禁 `四仓都判 request_changes，没有 critical` 这类枚举句；多仓库 / 多模块逐个说哪个卡住。然后给报告路径与最严重几条（人话描述，不带内部代号），再说覆盖不到的地方，最后给下一步命令——修复后重跑 `/code-review:review <同范围>`（重审只核修复点与新增改动，不整轮重烧）；需要深挖安全面再指 `/security:audit`。

## 红线

- 只读：不改代码、不改配置、不跑破坏性命令；审查不是修复。
- 不复制信号清单进任务书或报告——指路 reference，真相源唯一。
- 角度审查员只返回内容不落盘；报告由主会话统一写。
- 静态迹象不冒充 confirmed；needs-runtime 不假装已验证。
- 覆盖不完整显式报「无法对整体下结论」；单角度证据缺失禁整体 approve。
- 千行 diff 不逐行硬审——按模块分批 + 建议拆分。
- pre-existing 不混入本次返工清单。
