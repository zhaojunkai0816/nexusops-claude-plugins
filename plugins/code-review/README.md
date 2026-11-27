# code-review 插件

代码审查方法论 skill + 多角度并行审查入口（command + 单角度审查 agent）+ PR/MR 阶段独立审查 agent。审查者 + 被审者双视角。

| 组件 | 用途 |
| --- | --- |
| `/code-review:review`（command） | 多角度并行审查入口：定精确 diff 范围 → 按规模/栈别/影响半径分诊角度集 → 每角度派 `angle-reviewer` 并行深审 → 合并去重、按严重度分级出报告（落 `.claude/reports/code-review/`）。 |
| `angle-reviewer`（agent） | 单角度只读审查员：拿角度 + 范围任务书，按对应信号清单深审，返回带证据四要素与状态标签的分级发现，不落盘。 |
| `pr-reviewer`（agent） | PR/MR 阶段独立审查：审已提交的 `base...head`，审查依据从基线分支读、结论绑定 head SHA，重点核提交产物与自证改动。 |
| `code-review-method`（skill） | 审查流程与纪律正文 + 横切审查信号库（`reference/` 7 份，按可疑维度按需读）。 |

## 说明

- **审查形态分工**：小改动主会话直接按 skill 单会话深审（不派 agent）；写后即审的大改动 / 本地合并前把关走 `/code-review:review` 多角度并行；PR/MR 阶段（已推送、未合并）走 `pr-reviewer` 审已提交范围；交付链内批次门控审查由 `agile-dev:code-reviewer` 装配本 skill 执行。
- **方法论类 skill**：`user-invocable: false`（藏 `/` 菜单），Claude 审查相关场景自动加载。
- **自包含**：通用信号与清单进 skill 自己的 `reference/`，不硬编码项目名；项目特有陷阱靠 agent 运行时对照项目现状（known-bad-patterns / 项目 rules），审查后写回沉淀。
- **分工边界**：本插件管「怎么审」；spec 合规（漏做/多做/走样）归 agile-dev:spec-compliance-reviewer，测试怎么写归 tdd 插件，安全代码怎么写归 security 插件、安全专项深审归 `/security:audit`，系统级架构风险/技术债/质量属性展开归 architecture:risk-review（本插件只审 diff 层，含临时实现与 `debt-` 标记/台账行是否账实相符）。

## 来源

`reference/` 衍生自 [awesome-skills/code-review-skill](https://github.com/awesome-skills/code-review-skill)（MIT 出处声明保留，LICENSE 全文未随目录）。收录时上游 1.7 万行 / 20+ 语言，瘦身为语言无关横切清单。

重构为中文审查信号库——删语言教学清单（与 java / autotest / react 插件冗余，教学向建议与「风格偏好不当缺陷」纪律冲突）、团队流程内容、优化教程、工具推荐；保留判别信号与 ❌/✅ 反例。

无 upstream.json、与上游断链，不走 `scripts/upstream.py` 同步；原随附 `scripts/pr-analyzer.py`（大 diff 统计）已删——`git diff --stat/--name-only` 原生可做。

## 安装

```text
/plugin install code-review@nexusops-plugins
```
