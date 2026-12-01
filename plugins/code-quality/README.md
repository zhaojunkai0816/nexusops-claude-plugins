# code-quality —— 代码质量度量硬门

代码质量度量硬门插件：CRAP 风险分、变异测试、结构重复检测（Uncle Bob 三库 crapper / mutator / dryer 外置 CLI），给交付门禁、补测排队与代码审查提供度量信号。

## skill

| Skill | 管什么 |
| --- | --- |
| `quality-metrics`（hidden） | 三库安装布局（真相源）、调用速查、分数解读与行动映射；硬门阈值 CRAP < 10 / 重复 < 0.8 / 变异幸存 0；`.metrics/` 快照与 `nexusops-insight metrics gate` |

## 边界

- **覆盖率采集**：`jacoco:jacoco`（采集专项）；补测闭环 / ROI 排队：`autotest:autotest-loop` / `autotest:autotest-loop-cli`。
- **diff 审查方法论**：`code-review:code-review-method`；变异检查纪律：`tdd:tdd-method`。
- **交付门控编排**：`agile-dev`（本插件只提供度量方法与 gate 调用，不做流程调度）。

## 依赖

- 度量命令面由公共 CLI `nexusops-insight` 提供：`metrics doctor / install / gate`、`logs clean`（随团队分发，缺失见根 `PREREQUISITES.md`）。
- 三库机器级安装到 `~/.nexusops/tools`，mutator 必须与 crapper 同级；项目 `.gitignore` 加 `.metrics/`。

## 安装

```text
/plugin install code-quality@nexusops-plugins
```

## 结构

```text
code-quality/
├── .claude-plugin/plugin.json
└── skills/
    └── quality-metrics/
        └── SKILL.md
```
