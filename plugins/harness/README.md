# harness —— 项目 AI harness 工程化

## 安装

```bash
/plugin install harness@nexusops-plugins --scope project
```

本插件把 AINMM 五层模型落到工程：项目上下文骨架、工程骨架与版本基线、验证门禁、知识库治理、协作规范、观测与学习闭环。成熟度模型本身（评分、定级、提升路径）在 `ainmm` 插件，本插件只承载工程实现。

## 组件清单

### 入口 command

| 入口 | 作用 |
| --- | --- |
| `/harness:new-project` | 项目初始化：新项目落工程骨架并建上下文，已有项目只建上下文。 |
| `/harness:init` | 已有项目 harness 初始化：扫现状、按装配决策生成 AGENTS.md / docs / MEMORY / 机制 rules / project-workspace，装 Gate1 与 CRG。 |
| `/harness:update` | harness 增量同步：memory、rules、docs、AGENTS.md、项目 skills/commands/agents、运维脚本、观测台账的漂移对账。 |
| `/harness:optimize` | harness 优化：盘点全部资产，静态质量审查加成本与使用证据，出保留、修、精简、合并、下线分级方案。 |
| `/harness:migrate` | 存量项目工程标准对账与迁移：按 project-scaffold 标准扫现状、补缺、做版本漂移迁移、冒烟复验。 |
| `/harness:knowledge-organize` | 知识库整理到规范态：全库审计、一次确认、格式规范化、分组归位、按域补全、复核验收。 |
| `/harness:knowledge-audit` | 知识库只诊断体检：确定性检查、审计六维、分级动作表与验收记分卡。 |
| `/harness:knowledge-curate` | 文档生命周期治理：按载体半衰期做保留、归位、蒸馏、删除或归档，默认只出方案。 |

### skill

| skill | 作用 |
| --- | --- |
| `harness:project-harness` | 项目 harness 方法论：上下文分层、验证门禁、机制 rules 生成、陷阱、模板、同步与优化口径；由 init/update/optimize 加载。 |
| `harness:project-scaffold` | 项目骨架标准方法论：部件、栈与版本基线、落骨架、冒烟、质量度量、git 门禁、对账；各栈标准在 references/standards。 |
| `harness:version-management` | 版本管理方法论（选装，禁自动加载）：SemVer、提交规范、功能点变更记录、发版与 Gate1 版本门禁；开关在 `project.yaml` 的 `nexusops.version.enabled`。 |
| `harness:ainmm-knowledge` | 知识库建设与整理：结构与落点、内容写法、保鲜审计、todo 与 memory 载体；references 分结构、内容、审计三份。 |
| `harness:ainmm-norms` | 协作规范方法论：协作契约、置信度路由、memory 存放、Gate 验证门、陷阱三层、代码探索、上下文分层与载体卫生。 |
| `harness:ainmm-observation` | 自进化观测：对全局观测台账出维护视角报告（消费总览、死 skill、漏触发、过度触发、纠正密度），驱动 description 调优。 |
| `harness:ainmm-self-improving` | 学习闭环：五类学习事件提取、落既有载体、稳定模式两类沉淀与效果回写。 |

### agent

| agent | 作用 |
| --- | --- |
| `harness:scanner` | harness 资产盘点：扫常驻上下文、skills、commands、agents、docs 与集成面，产资产清单、成本榜与确定性检查 JSON。 |
| `harness:context-auditor` | 常驻上下文与配置面审查：查 AGENTS.md、rules、memory、hooks 与 settings 的重复、陈旧、路径噪音、墓碑句与断链。 |
| `harness:knowledge-auditor` | 知识库与文档面审查：查 docs 结构、入链可达、孤儿文档、死链、文头三键、墓碑句与保鲜。 |
| `harness:knowledge-author` | 知识文档只读起草与重写：按深度契约与域方法论取证，产出草稿、diff 或只列发现，交主会话落盘。 |
| `harness:gate-reviewer` | 高风险知识载体独立盲审：`omitClaudeMd: true` 且只读，按五道门核查知识该留项目还是进插件库。 |

### hook / mod

| 组件 | 作用 |
| --- | --- |
| 观测采集·快照层 | 经 `nexusops-observability capture` 采集 skill、references、agent 消费、全工具操作、prompt 意图与会话快照，写全局台账。 |
| 全记录明细库 | 全局台账本地保存 prompt 明文、工具输入与响应摘录，按月分片，不进 git。 |
| 模式提炼器 | Stop 时经 `nexusops-observability distill` 统计失败、重复操作与工具异常候选，只产候选不改规则。 |
| 过期 `.gitkeep` 清理 | SessionStart 清理已有文档目录的残留占位。 |
| 环境体检 | SessionStart 体检二进制、机器私有载体与 `.gitignore`，全绿静默。 |
| 记忆保鲜 | SessionStart 检查 MEMORY 断链、孤儿与 frontmatter，有漂移提示 update。 |
| 观测采集·进程内补采层 | skill 展开、agent 启动、token、任务台账，经 `nexusops-observability capture --append` 落全局台账。 |
| 会话水位监控 | 上下文水位常亮状态行（占用与窗口 tokens 加百分比），85% 将满预警，固定按 1M 窗口算。 |

### scripts

- `scripts/scaffold.py`：模板渲染 CLI（list / info / render / verify / diff / update），随 project-scaffold 分发。
- `scripts/git-gate.sh`：项目 git 门禁装配器（pre-push 同步检查 + 项目级 git config 三件套）。
- `scripts/pre-push`：push 前同步检查 canonical，`.githooks/pre-push` 为其逐字拷贝。
- `skills/project-harness/scripts/`：`scan.py` / `validate.py` / `templates.py` / `install-git-hooks.py`。

## 入口分工

- `harness:update` 管已初始化项目演进后的机械漂移，免费高频，直接回写。
- `harness:optimize` 管资产该不该留、有没有用，低频，只提议后确认；建议 update 之后跑。
- 冷启动初始化归 `harness:new-project`；知识库三入口在本插件；补测入口 `/autotest:gaps` 在 autotest 插件。
- 成熟度评估与提升走 `ainmm:ainmm-guide`，本插件不重复承载模型。

## 配置

- 观测开关在插件 `userConfig`：`AINMM_OBS_ENABLED` / `AINMM_OBS_FULL` / `AINMM_OBS_SEMANTIC` / `AINMM_OBS_TRACK_READS`；默认常开、失败静默，不阻塞会话。
- 项目配置统一读 `project.yaml` 的 `nexusops.*` 分节（规则豁免、knowledge、refactor、autotest_loop、version、code_review_graph 等），机器私有值放 `project.local.yaml`；schema 以项目根 `project.example.yaml` 为准。
- 报告落 `.claude/reports/harness/`；项目日志落 `.claude/logs/<来源>/`；观测台账在全局 `~/.nexusops/observation/`，不进 git。

## 依赖

- `nexusops-plugins`（规则引擎与配置解析，Node ≥24）
- `nexusops-knowledge`（docs new / check / drift / freshness / audit）
- `nexusops-observability`（capture / distill / report）
- `nexusops-insight`（harness 载体卫生扫描、环境体检）

## 版本基线

- mod 补采层与会话水位监控需 Claude Code v2.1.287+（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+）；旧版本忽略 `modules` 键静默降级。
- skill 来源字段需 v2.1.299+，旧版记 `-`；`onFailure` 兜底字段需 v2.1.295+。
- 其余组件（command、skill、settings hook）无版本基线要求；采集与报告依赖团队 CLI（Node），事件 hook 在 Windows 上需 Git Bash。
