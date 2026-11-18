# code-review 插件

代码审查方法论 skill（纯方法论，无 agent）。审查者 + 被审者双视角。

| Skill | 用途 |
| --- | --- |
| `code-review-method` | 单 skill 一体。**正文管审查流程与纪律**：审查时机 / 精确 diff / 按规模分诊深度（CRG 影响半径修正）/ 对抗性独立会话（先读项目 REVIEW.md）/ 深挖三步 + 能跑先跑 / 风险打分 / 证据四要素 / 按类报 / pre-existing 单列 / 重审 3 轮收敛 / 审查后写回 + 规则失效反向检测 / 接收反馈纪律。**`reference/` 管横切审查信号库**（7 份：通用缺陷速查含各栈高危模式 / 质量反模式 / 性能 / 安全 / 架构 / Python 后端专项——扫到可疑维度再按需读，开局不读；finding 状态与结论纪律（confirmed/suspected/refuted/shadow/needs-runtime/inconclusive + 覆盖不完整显式报无法下结论）——写报告时读） |

## 说明

- **方法论类 skill**：`user-invocable: false`（藏 `/` 菜单），Claude 审查相关场景自动加载；由 agile-dev 的 code-reviewer agent 引用加载。
- **自包含**：通用信号与清单进 skill 自己的 `reference/`，不硬编码项目名；项目特有陷阱靠 agent 运行时对照项目现状（known-bad-patterns / REVIEW.md 等，存在则读），审查后写回沉淀。
- **分工边界**：本插件管「怎么审」；spec 合规（漏做/多做/走样）归 agile-dev:product-spec-reviewer，测试怎么写归 tdd 插件，安全代码怎么写归 security 插件；系统级架构风险/技术债/质量属性展开归 architecture:risk-review（本插件只审 diff 层，含临时实现与 `DEBT-` 标记/台账行是否账实相符）。

## 来源

`reference/` 衍生自 [awesome-skills/code-review-skill](https://github.com/awesome-skills/code-review-skill)（MIT 出处声明保留，LICENSE 全文未随目录）。2026-10 收录时上游 1.7 万行 / 20+ 语言，瘦身为语言无关横切清单。

2026-10-20 并入 code-review-method 单 skill 并重构为中文审查信号库——删语言教学清单（与 java / autotest / react 插件冗余，教学向建议与「风格偏好不当缺陷」纪律冲突）、团队流程内容、优化教程、工具推荐；保留判别信号与 ❌/✅ 反例。

无 upstream.json、与上游断链，不走 `scripts/upstream.py` 同步；原随附 `scripts/pr-analyzer.py`（大 diff 统计）已删——`git diff --stat/--name-only` 原生可做。

## 安装

```text
/plugin install code-review@nexusops-plugins
```
