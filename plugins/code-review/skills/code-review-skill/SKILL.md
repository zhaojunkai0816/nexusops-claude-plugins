---
name: code-review-skill
description: 代码审查横切清单库（vendor 自 awesome-skills/code-review-skill，已瘦身）：语言无关的逐项缺陷模式与专项审查指南——通用 bug 清单（逻辑/资源/异常 + TS/React/Vue/Python/Go 等高危模式）、通用质量反模式（TOCTOU/空操作更新/参数膨胀/复用审查）、性能 / 安全 / 架构专项审查。审查时按改动性质挑 1-2 份按需读。审查流程与纪律（何时审 / 怎么防误报 / 怎么写回）归 code-review-method。
---

# code-review-skill —— 横切审查清单库

vendor 自 [awesome-skills/code-review-skill](https://github.com/awesome-skills/code-review-skill)（MIT，见 LICENSE）。本仓库已瘦身：删掉 20 个语言教学清单（与 java / pytest / react 插件冗余）和人团队流程内容，只保留语言无关的横切审查清单。

分工：`code-review-method` 管**审查流程与纪律**（何时审、怎么防误报、怎么写回项目清单），本技能只管**逐项缺陷模式**。

## 按需加载（按改动性质挑 1-2 份，别一次全读）

| 审查场景 | 读哪份 |
| --- | --- |
| 通用缺陷速查：逻辑 / 资源泄漏 / 异常吞没 + TS / React 19 / Vue 3 / Python / Go 高危模式 | `reference/common-bugs-checklist.md` |
| 语言无关反模式：复用审查 / 参数膨胀 / TOCTOU / 空操作更新 / 冗余状态 / 抽象泄漏 | `reference/code-quality-universal.md` |
| 性能专项：Web Vitals / 数据库 N+1 / 内存泄漏 / API / 算法复杂度 | `reference/performance-review-guide.md` |
| 安全专项：OWASP——认证授权 / 注入 / XSS / JWT | `reference/security-review-guide.md` |
| 架构专项：SOLID 识别信号 / 耦合内聚 | `reference/architecture-review-guide.md` |

大 diff 可选用 `scripts/pr-analyzer.py` 统计改动分布、标记无测试改动，辅助 `code-review-method` 的风险打分排序。

发现的模式按 method 的证据四要素报告；**项目特有**的陷阱走 method 第九节的写回闭环沉淀进项目清单，不写进这里——这里只装语言无关的通用模式。
