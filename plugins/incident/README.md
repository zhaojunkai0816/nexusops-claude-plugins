# incident

事故响应与复盘方法论 skill 插件。素材源自 CodeBuddy `incident-response` 三个 skill（runbook-templates / postmortem-writing / on-call-handoff-patterns）蒸馏改造，并做两处本仓衔接：根因排查挂接 `debug:debug-method`（流程与查法分工）、复盘行动项沉淀出口对接 ainmm 体系（rules / MEMORY / Gate）。

## 组件

- `skills/incident-response/`（`user-invocable: false`，事故响应/复盘任务时 Claude 自动加载）
  - **SKILL.md**：SEV1-4 分级 + 响应流程（先止血后根因、一个 IC、可逆动作优先）+ postmortem 骨架 + 沉淀闭环 + 验证清单
  - `references/runbook-template.md`：服务 9 段式应急手册模板（triage 症状速查 / 缓解四类型 / 验证与逆操作表 / 沟通三段式 / 升级矩阵）+ 维护纪律
  - `references/postmortem-template.md`：blameless 完整版 + SEV3 快速版 + 反模式表 + 沉淀出口
  - `references/oncall-handoff.md`：值班交接模板（在途事故/调查/已知 workaround 必交接）

## 边界

- 根因排查的技术方法（假设评分/分布式调试）→ debug:debug-method（本插件管响应与复盘流程）
- 部署/健康验证执行 → agile-dev:devops-engineer
- 规则沉淀的落点约定 → ainmm（init 产 rules/MEMORY 骨架）
