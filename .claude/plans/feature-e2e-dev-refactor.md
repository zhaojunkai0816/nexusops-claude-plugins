# 重构方案：feature-e2e-dev 引擎（code-modernization 形态）+ e2e-loop 飞轮

## 背景

现有 13 插件是"原子插件各带 agent + 引擎跨插件调度"，偏离官方实践。参考官方 feature-dev（3 agent 聚合）与 code-modernization（8 agent + 10 command + workflow 脚本聚合，workflow 驱动），结合阿里端到端交付 2.0 体系，重构为：**agent 聚合进引擎、workflow 驱动、去硬编码、命名空间化**。

用户的 nexusops 项目已有 4 条可跑的 workflow（product-design / product-design-full / product-to-code / product-to-test），是 2.0 五阶段（对齐→概设→详设/执行→检查）的 Claude Code 实现。本方案把这些 workflow 沉淀成公共插件。

## 总体架构

### feature-e2e-dev 插件（引擎，code-modernization 形态）

```
plugins/feature-e2e-dev/
├── .claude-plugin/plugin.json          # 极简：name+description+author（仿官方，不设 version）
├── README.md                           # 安装、用法、7 阶段说明
├── commands/
│   ├── feature-e2e-dev.md              # /feature-e2e-dev <需求> [--tier standard|simple|trivial] 跑全链路
│   ├── product-design.md               # 仅产品+质检（渐进式，可停）
│   ├── product-to-code.md              # 产品→质检→方案→编码
│   └── product-to-test.md              # 全链路到测试（= feature-e2e-dev 默认）
├── workflows/
│   ├── feature-e2e-dev.mjs             # 全链路 workflow（5+1 工位，含 code-reviewer 自检）
│   ├── product-design.mjs              # 2 工位
│   ├── product-to-code.mjs             # 4 工位
│   └── product-to-test.mjs             # 5 工位
└── agents/                             # 6 个 agent 聚合在引擎内
    ├── product-owner.md                # 需求对齐（spec.md）
    ├── business-analyst.md             # 需求质检（独立会话，门控）
    ├── tech-lead.md                    # 概设（plan.md）
    ├── backend-developer.md            # 详设+执行（tasks.md + 代码）
    ├── code-reviewer.md                # ← 新增：编码后自检（check_reports 多角色）
    └── qa-engineer.md                  # 测试覆盖核对
```

### 关键设计决策

1. **agent 聚合进引擎**，不再分散在 java-coding/react-coding/pytest 等原子插件。workflow 用 `agentType: 'feature-e2e-dev:product-owner'` 命名空间名调（仿 code-modernization:uplift-migrator）。自包含，无跨插件依赖。

2. **workflow 驱动**：command 用 `Workflow({ scriptPath: "${CLAUDE_PLUGIN_ROOT}/workflows/xxx.mjs", args })` 触发，无 Workflow 工具时 fallback 直接 spawn agent（仿 code-modernization command 的双模式）。

3. **去硬编码**：现有 workflow 里硬编码的 `epic-security-management`/`feature-current-user`/`story-view-current-user.md` 等具体业务引用全部改成：
   - 需求标识从 `$ARGUMENTS` 传入（args.specId）
   - agent prompt 只给方法论框架 + 读项目本地 rules + 读项目本地 spec 源文件（路径由 args 或主会话决定）
   - 不内置任何具体项目业务名

4. **编码后自检（code-reviewer）补进 workflow**：在 backend-developer 之后、qa-engineer 之前插入，产出多角色检查报告（产品/研发/SRE 视角）落 `check_reports/`，带 PASS/CONDITIONAL_PASS/FAIL 门控。对应 2.0 的"研发自检 Agent"。

5. **工作项分级 --tier**：
   - `standard`（>5 人日，有 PRD/技术方案需评审）：完整 spec 文件夹 + 全部检查报告
   - `simple`（≤5 人日，研发自测不评审）：spec + 概设 + 简化检查（单测为主）
   - `trivial`（零散技术任务）：无 spec 文件夹要求，跳过质检/自检
   workflow 脚本读 args.tier 决定跳过哪些阶段、检查报告多详细。

6. **产物落盘**：workflow return 内容 + landing 路径，主会话落盘到 `.claude/specs/<specId>/`（spec.md / check_reports/ / plan.md / tasks.md / test-coverage.md / review.md）。subagent 不碰文件（避权限坑），与现有 workflow 一致。

### plugin.json（极简，仿官方）

```json
{
  "name": "feature-e2e-dev",
  "description": "功能开发端到端引擎：workflow 编排需求→质检→方案→编码→自检→测试全链路，调度聚合的 6 个 agent。仿 code-modernization 形态，对应端到端交付 2.0 五阶段。",
  "author": { "name": "zhaojunkai" }
}
```

不设 version（开发期用 git SHA 自动更新，仿官方 feature-dev/code-modernization）。

### command 模板（feature-e2e-dev.md）

```markdown
---
description: 功能开发端到端引擎。把需求从产品对齐送到代码+自检+测试，workflow 编排聚合的 6 个 agent，分阶段门控、产物落盘。--tier standard|simple|trivial 控制流水线深度。
argument-hint: "<需求标识或简述> [--tier standard|simple|trivial]"
allowed-tools: Workflow, Read, Write, Bash, Grep, Glob, Agent
---

# /feature-e2e-dev —— 功能开发端到端引擎

把 `$ARGUMENTS` 指定的需求，按端到端 2.0 流水线编排聚合 agent。

## 触发 workflow

解析 `$ARGUMENTS` 得 specId 与 tier（默认 standard）。

**有 Workflow 工具时**：
Workflow({
  scriptPath: "${CLAUDE_PLUGIN_ROOT}/workflows/feature-e2e-dev.mjs",
  args: { specId, tier }
})

**无 Workflow 工具**：按 workflow 内阶段顺序，用 Agent 工具依次调 feature-e2e-dev:product-owner → :business-analyst → :tech-lead → :backend-developer → :code-reviewer → :qa-engineer，每阶段传上阶段产出。

## 阶段（对应 2.0 五阶段 + 自检）

1. 需求对齐（product-owner）→ spec.md
2. 需求质检（business-analyst，独立会话门控）→ check_reports/check.summary.md；FAIL 则止
3. 技术方案（tech-lead）→ plan.md
4. 详设+执行（backend-developer）→ tasks.md + 代码
5. 编码后自检（code-reviewer，独立会话）→ check_reports/ 多角色；block 则返工
6. 测试覆盖（qa-engineer）→ test-coverage.md

tier=simple 跳过 5 的多角色、6 简化；tier=trivial 仅 1+4。

## 落盘

主会话落盘到 `.claude/specs/<specId>/`。workflow return 各阶段内容 + landing 路径。
```

### workflow 脚本改造（feature-e2e-dev.mjs = product-to-test.mjs + code-reviewer）

基于 nexusops 现有 product-to-test.mjs 改造：
- 顶部 `export const meta` 改 whenToUse/description 为通用
- `agentType` 全部改 `'feature-e2e-dev:product-owner'` 等命名空间名
- agent prompt 里硬编码的 epic/story 名移除，改为"读项目本地 `.claude/rules/requirements-lifecycle.md` + 按 specId 读项目本地需求源（若用户提供路径）"
- 在 backend-developer 后插入 code-reviewer 阶段（schema: verdict + findings_by_severity + 多角色报告 content）
- 加 args.tier 分支控制阶段跳过/简化
- 保留 schema 强约束返回、门控逻辑、landing 返回

## e2e-loop 插件（统计&Loop 飞轮，新建）

对应 2.0 的"统计&Loop 工程"——扫描 spec 文件夹 + session log，找规律反哺物料。

```
plugins/e2e-loop/
├── .claude-plugin/plugin.json
├── README.md
├── skills/
│   └── e2e-loop/
│       └── SKILL.md            # 分析 spec 文件夹完整性 + session log 对话轮次异常，输出改进建议
└── hooks/
    ├── hooks.json              # PostToolUse 扫 .claude/specs/ 写入；Stop hook 触发 session 分析
    └── scripts/
        └── e2e-scan.sh         # 扫 spec 文件夹：spec/plan/tasks/check_reports 完整性 4 条硬指标
```

**4+1 检查**（对应 2.0）：
- spec 完整性（spec.md/plan.md/tasks.md/check_reports/ 是否齐全）—— hook 自动扫
- session log 对话轮次异常（某阶段反复修改）—— skill 分析
- 规则违反频次 —— skill 统计
- 物料缺陷定位 —— skill 输出改进建议
- +1 统计：Agent 生成判定（4 硬指标全满足才计入）

MVP 先做 hook（spec 完整性自动扫）+ skill（手动分析 session log）。复杂的统计平台后续。

## marketplace.json + README 更新

- feature-e2e-dev 条目 description 改为 workflow 驱动 + 聚合 agent
- 新增 e2e-loop 条目
- 删除原子的 agent 引用（java-coding/react-coding/pytest 的 agent 移走后，这些插件变纯 skill 插件）

## 原子插件改造（第二阶段，本方案先不动）

agent 移走后：
- java-coding：删 agents/，留 skills（java-coding-method/java-validation/java-logging + reference）
- react-coding：删 agents/，留 skills
- pytest：删 agents/，留 skills
- code-review：agent 移进 feature-e2e-dev 后，此插件可删或留 skill
- product-design：agent 移走，留 pm-* skills
- devops/playwright：agent 移走或保留独立（devops 偏独立交付，playwright 偏独立 UI 测试，可暂留）

本方案先完成 feature-e2e-dev + e2e-loop，原子插件改造验证引擎形态对了之后再推。

## 执行步骤

1. 建 feature-e2e-dev 新结构（plugin.json/README/commands/workflows/agents）
2. 从 nexusops 搬 4 条 workflow 进 workflows/，去硬编码 + 命名空间名 + 插 code-reviewer + 加 tier
3. 从各原子插件搬 6 个 agent 进 agents/，frontmatter 调整（name 保留，description 通用化，去掉"供 feature-e2e-dev 编排调用"等旧措辞）
4. 写 4 个 command（feature-e2e-dev/product-design/product-to-code/product-to-test），Workflow 触发 + fallback
5. 建 e2e-loop 插件（hook + skill）
6. 更新 marketplace.json + 根 README
7. `claude plugin validate` 全过
8. 验证：`claude --plugin-dir ./plugins/feature-e2e-dev` 加载，`/feature-e2e-dev` 能触发 workflow

## 风险与验证

- workflow 脚本里 `Date.now()`/`Math.random()` 不可用（harness 约束）—— 改造时注意
- agentType 命名空间名需确认 Claude Code 版本支持（code-modernization 用 `plugin-name:agent-name`，说明支持）
- 先用 `--plugin-dir` 本地加载测试，跑通再考虑安装
- agent 从各原子插件搬走后，原子插件的 agent 删除放在第二阶段，本方案先不删（避免一次性动太多）

## 不做的事

- 不一次性改 13 个插件（先 feature-e2e-dev + e2e-loop）
- 不删原子插件 agent（第二阶段）
- 不做项目级（开团）能力（奥卡姆剃刀，先单应用）
- 不做平台轨（纯本地 Claude Code）
