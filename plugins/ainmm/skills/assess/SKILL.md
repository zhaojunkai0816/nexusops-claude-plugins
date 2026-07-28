---
name: assess
description: AINMM AI Native 成熟度评估（借鉴 AINMM 框架，来源 https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g）。对当前项目做 AINA 评估：扫仓库现状（AGENTS.md/docs/SKILL.md/Gate 配置/MEMORY.md/known-bad-patterns），按五维度（上下文工程/能力封装/验证回路/协作契约/自进化）0-20 打分，输出 ML1-ML5 等级 + 雷达图 + 最弱维度短板 + 下一步建议。当用户要「评估 AI Native 成熟度/打分/定级/看短板/雷达图/AINMM 评估/成熟度在哪一级/项目 AI 协作能力怎么样」时使用。
argument-hint: "[--no-write] [--detail]"
allowed-tools: ["Read", "Glob", "Grep", "Bash", "Write"]
---

# assess —— AINMM 成熟度评估

对当前项目做 AINMM（AI Native Maturity Model）成熟度评估。借鉴 AINMM 框架（来源 https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g），用 AINA（AI Native Assessment，五维度评估法）给五维度打分、定级、找短板。

## 评估流程

### 1. 读评分细则（先加载，不凭记忆）

读以下 reference 原文，评分时逐条对照：
- [references/process-areas.md](references/process-areas.md) —— PA1-PA5 五大过程域定义（核心问题、SG/SP）
- [references/ml-definitions.md](references/ml-definitions.md) —— ML1-ML5 等级定义（一句话、特征、基准分、关键过程域要求、判定标准）
- [references/scoring-rubric.md](references/scoring-rubric.md) —— D1-D5 五维度 0-20 分细则（**评分主依据**）
- [references/level-thresholds.md](references/level-thresholds.md) —— 等级↔雷达图阈值映射 + 判定算法

### 2. 扫仓库现状（收集证据）

用 Glob/Grep/Read 扫以下证据源（语义判断，不硬匹配文件名）：

> `.claude/rules/`、`CLAUDE.md` 等仅作 D1 **证据扫描**——判断「有无」以反映上下文工程成熟度，**不消费其规则内容**（本插件不读项目本地 rules 取知识，符合公共插件自包含原则）。

- **D1 上下文工程**：`AGENTS.md` / `README.md` / `docs/` / `CLAUDE.md` / `.claude/rules/` / `MEMORY.md` / `.claude/memory/`。判断：有没有让 AI 认识项目的结构化上下文？信息分级清不清楚？业务领域知识进没进上下文？memory 机制在不在运行？
- **D2 能力封装**：`skills/*/SKILL.md` / 插件的 agent+skill / 协议桥或网关配置。判断：高频操作有没有 Skill 化？Skill 定义全不全（触发/步骤/验证/陷阱四件套）？AI 能不能触达生产系统？
- **D3 验证回路**：CI/CD 配置 / Makefile/Taskfile / maven 命令 / ArchUnit 或 code-review-graph 约束 / 测试配置 / known-bad-patterns 是否挂在 Gate。判断：Gate1-4 到了哪几道？报错信息质量？存量问题有没有基线？指标采不采集？
- **D4 协作契约**：协作契约文档 / AGENTS.md 或 CLAUDE.md 里的 SOP / 置信度路由规则 / 偏航检测信号。判断：契约式设计落地没？置信度路由部署没？8 阶段 SOP 标准化没？
- **D5 自进化**：MEMORY.md / known-bad-patterns 更新活跃度 / e2e-loop 等飞轮机制 / 指标监控 / 跨项目复用证据。判断：经验沉淀在不在？自进化与运行时解耦没？指标量化没？成果可复制不？

### 3. 五维度打分（每维度 0-20）

按 [scoring-rubric.md](references/scoring-rubric.md) 逐维度定档。每分档**必须有仓库证据**（见到的文件/配置/指标），无证据不加分。维度独立打分，不因某维强拔高其他维度。就高不就低，不取"半个档"。

### 4. 定级（两个条件 AND）

按 [level-thresholds.md](references/level-thresholds.md) 判定算法，从 ML5 往下逐级检查：
1. 各维度得分 ≥ 该等级阈值（"—"维度免判）。
2. 该等级要求的关键过程域 SG 全达成（查 [ml-definitions.md](references/ml-definitions.md)）。

两个条件都满足的最高等级即当前等级。分值达标但过程域未落地不算数，反之亦然。

### 5. 找短板 + 下一步

- 最弱维度 = 得分最低的 PA。并列时优先取「未达下一级阈值」的那个；若均已达标（如 ML5 全维度达顶）或均未达标，取编号最小的 PA 并在报告注明并列。
- 下一步 = 从当前级到下一级的提升方向（一句话指向 [evolve](../evolve/SKILL.md) skill 做详细路径）。

### 6. 落盘评估报告（默认）

把评估结果写到 `.claude/assess/ainmm-report.md`（项目内，跟 repo 走）。**`--no-write` 参数则只输出不落盘。** 落盘路径用 `Write` 工具（主会话有交互权限）。

## 输出格式

```markdown
# AINMM 成熟度评估报告

> 借鉴 AINMM 框架，来源 https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g
> 评估时间：（当前日期）

## 等级
**ML<等级> <等级中文名>**（总分 <D1+D2+D3+D4+D5>）

## 雷达图（五维度）
| 维度 | 得分 | 满分 | 评分档（0/4/8/12/16/20） | 证据 |
| --- | --- | --- | --- | --- |
| D1 上下文工程 | <分> | 20 | <档> | <见到的文件/配置> |
| D2 能力封装 | <分> | 20 | <档> | ... |
| D3 验证回路 | <分> | 20 | <档> | ... |
| D4 协作契约 | <分> | 20 | <档> | ... |
| D5 自进化 | <分> | 20 | <档> | ... |
| **总分** | **<总分>** | 100 | | |

（ASCII 雷达图：五维度分数可视化，可用条形或简易星形）

## 等级判定依据
- 满足 ML<等级>：五维度均达阈值（列具体）+ 过程域 SG 达成情况。
- 未达 ML<等级+1>：<哪个维度/过程域> 未达标（具体差多少）。

## 最弱维度（短板）
**PA<编号> <过程域名>**（<得分>/20）——<一句话为什么弱>

## 下一步（当前级 → 下一级）
<一句话指向提升方向>，详细路径用 `/ainmm:evolve <当前等级>`。
```

`--detail` 参数：每个维度的证据展开列具体文件/行，不省略。

## 红线

- **不凭记忆打分**——先读 reference 原文再评，分档必须有仓库证据。
- **不硬匹配文件名**——上下文文档非 AGENTS.md 命名但等效的照样计分（语义判断）。
- **不取半个档**——就高不就低，跨档特征部分满足取已达的最高完整档。
- **不省短板**——即使总分高，也要点出最弱维度，那是改进入口。
- 落盘失败不阻塞——`Write` 失败则在对话输出报告，提示用户手动保存。

## 何时读 reference

本 skill 给评估流程骨架。五维度细则、等级定义、阈值表全在 references/，评分时必读，不在此复制。
