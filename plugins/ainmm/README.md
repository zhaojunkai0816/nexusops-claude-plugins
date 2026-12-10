# ainmm —— AI Native 成熟度模型

## 安装

```bash
/plugin install ainmm@nexusops-plugins
```

本插件只承载 AINMM（AI Native Maturity Model）模型本身：五维评分、ML1–ML5 定级、短板诊断与逐级提升路径。工程实现（项目 harness、工程骨架、知识库、协作规范、观测与学习闭环）由 `harness` 插件承载，本插件不绑定具体工具与工程设施。

## 解决什么问题

AI 的代码产出能力在快速增长，但团队端到端交付效率并未同步提升（Harness Gap）。大多数组织对自身的 AI 协作能力缺乏客观、可量化的评估手段。AINMM 把「我们在用 AI、效率提升了一些」这种模糊感知，变成可测量、可比较、可指导的工程框架：评估当前成熟度到哪一级（ML1–ML5）、哪个维度最弱、下一步做什么。

文章来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g

## 五层模型速览

五大过程域对应 Harness 五层：

| 过程域 | 回答的问题 |
| --- | --- |
| PA1 上下文工程 | AI 能否认识项目 |
| PA2 能力封装 | AI 有没有可控的手脚 |
| PA3 验证回路 | AI 的产出可不可信 |
| PA4 协作契约 | 人和 AI 边界清不清楚 |
| PA5 自进化 | 系统会不会越用越好 |

## 等级定义

| 等级 | 名称 | 一句话 |
| --- | --- | --- |
| ML1 | 已感知级 Aware | 上下文就位，AI 认识项目，仓库即真相源 |
| ML2 | 已管理级 Managed | Skill 封装加基础门禁，AI 行为可预测可复制 |
| ML3 | 已定义级 Defined | 契约式协作加置信度路由，组织级标准流程形成 |
| ML4 | 已量化级 Quantitatively Managed | 数据驱动，自进化受控运行，Critic 审查 |
| ML5 | 持续优化级 Optimizing | 进化可遗传，组织级持续创新，AI Native 成为组织资产 |

两种表示法：阶段式取整体 ML 等级（最低满足级）；雷达图式按五维度独立 0–20 分、总分 0–100。等级由雷达图评分推导：五维度都达某级阈值且该级过程域全达成，才算该级。

## 使用

- `/ainmm:ainmm-guide`：评估成熟度、打分定级、看短板、画雷达图；或从当前级提升到目标级、选 Sprint、定演进路径；也回答「AINMM 是什么、过程域与等级怎么定义」。用户提到 AINMM、ML1–ML5 时也会自动加载。
- 评估结果与提升计划落项目 `.claude/reports/ainmm/assess/`。

## 方法论参考

全部方法论收在 [skills/ainmm-guide/references/](skills/ainmm-guide/references/)：

- [foundations.md](skills/ainmm-guide/references/foundations.md)：设计哲学、与 CMMI 的关系、两种表示法、适用范围与模型价值。
- [process-areas.md](skills/ainmm-guide/references/process-areas.md)：PA1–PA5 的过程域定义、SG/SP 与度量。
- [ml-definitions.md](skills/ainmm-guide/references/ml-definitions.md)：ML1–ML5 等级定义、典型特征与关键过程域要求。
- [scoring-rubric.md](skills/ainmm-guide/references/scoring-rubric.md)：五维度评分细则与等级阈值映射。
- [assessment-method.md](skills/ainmm-guide/references/assessment-method.md)：AINA 评估口径、五维证据采集、报告模板与输出纪律。
- [paths.md](skills/ainmm-guide/references/paths.md)：ML1 → ML5 逐级提升路径。
- [sprints.md](skills/ainmm-guide/references/sprints.md)：各 Sprint 的执行步骤、预期耗时、常见障碍与关键里程碑。
- [case-insights.md](skills/ainmm-guide/references/case-insights.md)：存量生产系统的演进节奏与踩坑洞察。

## 来源与致谢

AINMM 模型借鉴 CMMI 五级递进思想并特化到 AI Native 研发范式，文章来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g 。各等级定义、过程域、评分细则与阈值表均来自该文章（ML4、ML5 阈值取文章第五章正文）。

AINMM 是通用参考框架，不是必须逐字照搬的标准答案。团队业务特点、技术债规模、人员情况各不相同，落地时结合改造 ROI 与团队现状裁剪适配。
