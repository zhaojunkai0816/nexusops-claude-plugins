---
name: ainmm-observation
description: AINMM 自进化观测——分析全局观测台账（~/.claude/observation/events.log，插件级 hook 跨项目采集），产出插件库维护视角的 skill 使用报告（使用频率/死 skill/绕过率/过度触发/意图触发缺口）+ 反馈调优建议，驱动 nexusops-plugins 的 skill 体系数据化演进。借鉴淘天天猫 AI 团队《AI Coding 工程化》方法论。当用户要「看 skill 用得怎么样/自进化观测/月度观测报告/skill 使用频率/绕过率/哪些 skill 没被触发/死 skill/调 skill description/数据驱动优化 skill/AI Coding 工程化复盘」时使用。不要用于：成熟度评估打分（用 ainmm:ainmm-guide 评估分支）、上下文初始化（用 /ainmm:init）、需求开发、代码审查。
user-invocable: true
---

# ainmm-observation —— AINMM 自进化观测

分析全局观测台账，产出**插件库维护视角**的 skill 使用报告，驱动 skill 体系数据化演进。这是 ainmm **PA5 自进化**的执行入口（方法论详见 [references/observation.md](references/observation.md)）。

## 架构（插件级采集 + 全局台账）

观测对象是**插件库的 skill 体系**（nexusops-plugins），不是某个项目：ainmm 插件自带 plugin 级 hook（`hooks/hooks.json` → `scripts/obs-capture.py`），装了 ainmm 的每个项目自动被采集，数据统一落 `~/.claude/observation/events.log`。**没有 per-project 脚手架**（旧版 ≤0.10 的 `.claude/observation/` 项目脚手架已废弃，/ainmm:init|update 负责清理）。

## 何时用 / 何时不用

- **用**：周期性复盘（月度）、用户问「skill 用得怎么样 / 哪些 skill 没被触发 / 哪些是死 skill / 该调哪个 description」、数据驱动优化插件库。
- **不用**：评估 AI Native 成熟度等级（那是 `ainmm:ainmm-guide` 评估分支）、初始化上下文（`/ainmm:init`）、需求开发/代码审查。

## 流程

1. **扫数据源**（不凭记忆）：
   - `~/.claude/observation/events.log`（+ 轮转的 `events.log.1`）——全局台账，**主数据源**。不存在或恒空 → 检查：ainmm 插件是否启用、插件版本 ≥0.11、`~/.claude/.env` 是否设了 `AINMM_OBS_ENABLED=false`（关闭则如实报告无法观测）。
   - `plugins/*/`（nexusops-plugins 仓库）——插件清单 + 各 SKILL.md description（频率/绕过/过度触发的比对基准）。
   - `~/.claude/observation/reports/`——历史报告（进化轨迹对比）。
   - 落地率/GAP 需要时：按台账 cwd 列定位各项目仓库，用各仓 `git log` 比对（次级指标，见下）。

2. **算 5 个指标**（维护视角，定义与口径见 [references/observation.md](references/observation.md) §2）：
   - **使用频率**：各 skill 触发次数排名（按 sid 去重近似会话数）。
   - **死 skill**：时间窗内零触发的 skill → 合并/下线候选。
   - **绕过率**：会话编辑了某类型文件（`*.java`/`*.tsx`/`*.py` 等）但无对应栈 skill 触发——按文件类型判定，不依赖项目锚定路径。
   - **过度触发**：skill 触发了但该会话无相关类型编辑 → description 边界太宽。
   - **意图触发缺口**：**受限指标**——prompt 只记 sha256 摘要（隐私红线），只能列「该类型工作会话零触发」清单，**看不到原因**（漏触发 vs 故意绕开），原因标注「需结合用户回忆判断」，如实写进局限声明。

3. **输出报告**：按 §4 模板 6 段 + 反馈建议（调哪个 description / 哪个 skill 合并下线 / 反模式分级怎么调）。**敢于摊开数据**——不健康指标最有价值。

4. **落盘**：报告写到 `~/.claude/observation/reports/skill-usage-<YYYY-MM>.md`（跟台账同处，不进任何 git）。用户未要求落盘则只输出。

## 红线

- **数据隐私**：只出聚合指标 + 文件路径，**不输出任何 prompt 明文 / 代码内容**；台账/报告都在 `~/.claude/` 下，不进任何 git。
- **不归因个人**：只讲机制/指标，不点名谁绕过谁没落地；绕过率给原因假设（description 不主动 / 小改不值得）。
- **建议需用户确认才落盘调优**：报告给建议，改 description / 分级前与用户确认，不自动改。
- **不凭记忆**：先读 observation.md 方法论再执行；分档/结论须有数据支撑，无数据标注局限。

## 与 ainmm 其他能力的衔接

- 观测报告 §6 反馈建议 → 用户确认 → 在 **nexusops-plugins 仓库**改 skill description（按两段式边界写法）/ 调反模式分级（P0/P1/P2）/ 合并下线死 skill → `plugin.json` + `marketplace.json` 版本同步 → push 后重启 Claude Code 生效。
- 观测闭环（插件 hook + 全局台账 + 报告 + 反馈）是 **D5 自进化 12-16 分 / ML4 量化级** 的证据——有没有台账数据、有没有报告，评估分支会据此打分。
