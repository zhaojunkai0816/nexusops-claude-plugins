---
name: ainmm-observation
description: AINMM 自进化观测——产出 skill 使用观测报告（使用频率/意图触发/落地率/绕过率/GAP 五指标）+ 反馈调优建议，驱动 skill 体系数据化演进。借鉴淘天天猫 AI 团队《AI Coding 工程化》方法论。当用户要「看 skill 用得怎么样/自进化观测/月度观测报告/skill 使用频率/落地率/绕过率/GAP/skill 没被触发/调 skill description/数据驱动优化 skill/AI Coding 工程化复盘」时使用。不要用于：成熟度评估打分（用 ainmm:ainmm-guide 评估分支）、上下文初始化（用 /ainmm:init）、需求开发、代码审查。
user-invocable: true
---

# ainmm-observation —— AINMM 自进化观测

产出 skill 使用观测报告，驱动 skill 体系数据化演进。这是 ainmm **PA5 自进化**的执行入口（方法论详见 [references/observation.md](references/observation.md)）。

## 何时用 / 何时不用

- **用**：周期性复盘（月度）、用户问「skill 用得怎么样 / 哪些 skill 没被触发 / 该调哪个 description」、数据驱动优化 skill 体系。
- **不用**：评估 AI Native 成熟度等级（那是 `ainmm:ainmm-guide` 评估分支）、初始化上下文（`/ainmm:init`）、需求开发/代码审查。

## 流程

1. **扫数据源**（不凭记忆）：
   - `git log`（commit 历史，落地率/绕过率/GAP 的比对基准）
   - `.claude/observation/logs/`（`/ainmm:init` 默认装的观测 hook：`skill-usage.log` / `prompts.log` / `edits.log` / `commit-snapshot.log`）
   - `skills/*/SKILL.md` + 已装插件 skill 清单（取 description + **锚定路径**）
   - `.claude/memory/` + 根 `MEMORY.md`（经验沉淀活跃度，GAP 的辅助证据）
   - 历史 `.claude/assess/*.md`（进化轨迹对比）

2. **算 5 个指标**：按 [references/observation.md](references/observation.md) §2 的指标定义与数据来源。**无 hook 日志的指标用近似并如实标注局限**，算不准的（意图触发/落地率/GAP）明确写「确认 `/ainmm:init` 观测脚手架是否已装（默认装）」。

3. **输出报告**：按 §4 模板 6 段 + 反馈建议（调哪个 description / 反模式分级怎么调 / 补哪个 hook / 新增合并 skill）。**敢于摊开数据**——不健康指标最有价值。

4. **落盘**：报告写到 `.claude/assess/skill-usage-report.md`（项目内，跟 repo 走）。用户未要求落盘则只输出。

## 红线

- **数据隐私**：只出聚合指标 + 文件路径，**不输出任何 prompt 明文 / 代码内容**；发现日志含敏感信息提示脱敏。
- **不归因个人**：只讲机制/指标，不点名谁绕过谁没落地；绕过率给原因假设（description 不主动 / 小改不值得）。
- **建议需用户确认才落盘调优**：报告给建议，改 description / 分级 / hook 前与用户确认，不自动改。
- **不凭记忆**：先读 observation.md 方法论再执行；分档/结论须有数据支撑，无数据标注局限。

## 与 ainmm 其他能力的衔接

- 观测报告 §6 反馈建议 → 用户确认 → 改 skill description（按两段式边界写法）/ 调反模式分级（P0/P1/P2）→ 再跑 `/ainmm:update` 同步漂移。
- 观测闭环（hook + 报告 + 反馈）是 **D5 自进化 12-16 分 / ML4 量化级** 的证据——装没装 hook、有没有报告，评估分支会据此打分。
