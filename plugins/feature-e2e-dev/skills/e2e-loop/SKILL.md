---
name: e2e-loop
description: 端到端交付统计&Loop 飞轮分析。读 .claude/specs/.e2e-loop-scan.json（hook 自动扫的完整性数据）+ 分析 spec 文件夹的 session log 对话轮次异常、规则违反频次、物料缺陷，输出反哺物料优化的改进建议。当用户要「看端到端交付质量/扫 spec 完整性/分析 session log/找飞轮改进点/统计 Agent 生成率/复盘交付瓶颈」时使用。
---

# e2e-loop —— 统计&Loop 飞轮分析

对应端到端交付 2.0 的「统计&Loop 工程」——流水线的"质量改进部门"。不生产产品，但让整个流水线越跑越好：对 spec 文件夹、session log、执行记录做多维度检查，发现问题，反哺物料优化。

## 这个 skill 解决什么

feature-e2e-dev 引擎每跑一个需求，工程产物落盘到 `.claude/specs/<id>/`，需规与呈现详设落项目文档库（`docs/requirements/`、`docs/spec/`，读 `docs/ainmm-docs-contents.md` 决定落点）。e2e-loop hook 自动扫工作空间工程产物的完整性，本 skill 分析扫描结果 + session log，找规律、定位物料缺陷，输出改进建议反哺 rules/skill/物料。

## 4+1 检查体系（对应 2.0）

### 4 个问题检查维度

1. **工程产物完整性**（hook 自动扫）：`.claude/specs/<id>/` 下 plan.md / tasks.md / check_reports/ 三项是否齐全（需规 story 落项目文档库、不在此扫，spec.md 留作 fallback 标记不算 missing）。读 `.e2e-loop-scan.json` 看 complete/incomplete。
2. **session log 对话轮次异常**：某阶段（如数据模型设计）反复修改、对话轮次异常高 → 定位 plan 模板缺章节（如缺"枚举定义"），反哺模板。
3. **规则违反频次**：质检/自检报告里同类违规反复出现 → 该规则可能表述不清或判例缺失，反哺 rules/cases-e2e。
4. **物料缺陷定位**：agent 反复在某步卡住/pending_questions 集中在某主题 → 物料（skill/reference/rules）该部分有缺陷，反哺。

### +1 统计维度：Agent 生成判定

3 硬指标全满足（plan.md + tasks.md + check_reports/）才计入"Agent 端到端生成需求"（需规 story 进项目文档库不在此判定，是另一条资产线）。算生成率 = agent_generated_count / total。

## 执行流程

1. **读扫描数据**：读 `.claude/specs/.e2e-loop-scan.json`（hook 自动产）。若无，提示用户先跑 feature-e2e-dev 产生 spec 文件夹，或手动 `bash ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/e2e-scan.sh`。
2. **完整性分析**：列 incomplete 的 spec 文件夹及其 missing 项（plan/tasks/check_reports 三硬指标，spec.md 不算 missing——需规落项目文档库是预期）。这是"3 硬指标"未达标的需求。
3. **session log 分析**：挑几个 complete 的 spec 文件夹，读其 session/ 或对话记录（若有），看：
   - 哪个阶段对话轮次异常高（反复修改）
   - pending_questions 是否集中在某主题
   - 质检/自检报告里同类违规是否反复出现
4. **定位物料缺陷**：把上面的异常关联到具体物料：
   - 对话轮次高在某阶段 → 对应 agent 的 prompt 或 rules 的模板/判例有缺陷
   - 同类违规反复 → rules 该条表述不清或判例缺失
   - pending_questions 集中 → 该领域物料不足
5. **输出改进建议**：具体到"改哪个文件、加什么章节/判例、为什么"。例如"plan 模板缺枚举定义章节，建议在 plan.md 模板加'枚举定义'节——基于近 N 个需求在数据模型阶段反复修改的观察"。
6. **统计**：给 Agent 生成率（agent_generated_count/total）、incomplete 清单、最常见 missing 项。

## 输出格式

```markdown
# e2e-loop 飞轮分析报告

## 统计
- spec 文件夹总数：N
- Agent 端到端生成：M（生成率 M/N，3 硬指标 plan/tasks/check_reports 齐全）
- incomplete：K（缺 plan.md: x, tasks.md: y, check_reports/: z）

## 完整性缺口
| spec id | missing | 建议 |
| --- | --- | --- |
| ... | spec.md, check_reports/ | 补跑对应阶段 |

## 飞轮改进点（按反哺价值排序）
1. **[物料缺陷] plan 模板缺枚举定义章节**
   - 证据：近 N 个 complete 的 spec 在"数据模型设计"阶段对话轮次均值 X，高于其他阶段 2.3 倍
   - 反哺：在 architect agent prompt 或 plan 模板加"枚举定义"节
   - 预期：对话轮次下降 ~40%（2.0 案例 benchmark）
2. **[规则缺陷] known-bad-patterns 某条反复违反**
   - 证据：质检报告里"AC 是接口契约"出现 K 次
   - 反哺：cases-e2e 补该反例的正例+改法判例
   ...

## 下一步建议
- 优先补 [最高价值改进点]
- incomplete 清单里的 spec 补跑对应阶段
```

## 不要做

- 不自动改物料（只输出建议，用户确认后再改 rules/skill/物料）
- 不跑 feature-e2e-dev（只分析已落盘的产物）
- 不凭记忆判断（以 .e2e-loop-scan.json + session log 原文为准）

## 相关

- 引擎：`/feature-e2e-dev:start`（产 spec 文件夹）
- 扫描 hook：`hooks/scripts/e2e-scan.sh`（自动产 .e2e-loop-scan.json）
- 物料反哺目标：各原子插件的 skill/reference（`ainmm:project-rules` 的 known-bad-patterns/verification-gates、`product-design:product-design-method` 的 cases-e2e、`java:*`、`pytest:api-test-method` 等）——这些是 agent 执行的规则来源，飞轮反哺它们
