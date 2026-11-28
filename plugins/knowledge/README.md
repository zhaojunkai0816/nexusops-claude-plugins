# knowledge 插件

项目知识库的**建设、整理与保鲜**：把 `docs/` 收敛到规范结构，写进去的内容可被下一个会话直接消费，过时内容有确定性信号可查。跨项目通用，不绑定技术栈。

规则背后的机制与因果解释（为什么这样规定）收在 [RATIONALE.md](RATIONALE.md)，纯给人看，模型执行不加载。

## 解决什么问题

知识库常见三类病：目录自造成套、文档写成了代码现状的镜像、存量越堆越旧没人敢删。本插件把结构、内容、审计、技术债、检索拆成各自独立的方法论 skill，入口 `/knowledge:organize` 负责编排一次全库整理。

## 入口 command（手动触发）

| 入口 | 做什么 |
| --- | --- |
| `/knowledge:organize` | 一条命令把 `docs/` 整理到规范态：全库审计六维 → 一次确认 → 格式规范化 + 分组归位 + 按域补全 → 复核迭代 → 验收记分卡；支持只看诊断、按既有动作表执行、单文档 generate/modify/append/rewrite。 |
| `/knowledge:audit` | 只诊断不改：确定性检查 + 审计六维 + 分级动作表与验收记分卡，可选语义复核；产出报告供 `/knowledge:organize` 按表修复。 |
| `/knowledge:curate` | 文档生命周期治理（GC）：按载体半衰期治理 decisions/topics/backlog/requirements/debt/memory/todo——保留 / 归位 / 蒸馏 / 删除 / 归档，默认只出方案、删除前分批确认；归位优先于删除，删除必须有存活副本或事实不成立证据。 |

## 五个方法论 skill

| Skill | 管什么 |
| --- | --- |
| `knowledge:knowledge-layout` | 结构与落点：规范目录目标态、按需选组、既有布局偏差迁移、单仓/多工作区/monorepo 落位、AGENTS.md 目录段、`docs/README.md` 与目录 README 骨架；需求流目录落点（`requirements/` / `spec/` / `backlog/`） |
| `knowledge:knowledge-writing` | 内容写法：什么值得沉淀、载体分流、正文结构、知识地图、SOP 形成、回源与 AI 初稿标注 |
| `knowledge:knowledge-audit` | 保鲜与审计：漂移检测、深度契约、审计六维、验收记分卡 |
| `knowledge:knowledge-debt` | 技术债台账：准入判据、编号与代码标记、详情 + 索引、偿还闭环、复审 |
| `knowledge:knowledge-retrieval` | 检索协议：按意图定位目录、沿索引收敛、一跳读源 |

## 自动索引刷新（hook）

本插件带一个 PostToolUse hook（`hooks/hooks.json` → `docs-index-refresh.sh`）：会话内写 / 改 `docs/` 下 markdown 后自动跑 `nexusops-rules docs index` 幂等刷新 README 索引段，把「增删文档后记得跑 index」从纪律句变机制。

- 触发面：`Edit|Write` 且文件落在 `<项目>/docs/*.md`；其余路径立即退出，零开销。
- 失败一律静默 exit 0（hook 红线），CLI 缺失跳过。
- 盲区兜底：删除（`rm` 不触发本 hook）与人手改由消费项目 `scripts/commit-gate.sh` 的 `docs index --check` 在提交点拦截。
- 带 hook 插件须项目级启用（`.claude/settings.json` 的 `enabledPlugins`），禁用户级全局开。

## 与其他插件的分工

- `ainmm`：上下文演进（`/ainmm:update` 漂移对账与结构重组、`/ainmm:eval` harness 效果评估）与成熟度评估。它的 docs 骨架、知识漂移对账引用本插件的 skill；本插件不反向依赖 ainmm 的 skill。文档生命周期治理（保留/归位/蒸馏/删除/归档）由本插件 `/knowledge:curate` 负责；上下文冷启动归 `/project:new`。
- `agile-dev`：需求流文档（`requirements/` / `spec/` / `backlog/`）的目录落点在 `knowledge:knowledge-layout` 组二；文档内容规约（story/AC/字段约束/spec 内容/D 编号/文头）在 `product-design:product-design-method` 的 `requirements-lifecycle`；agent 写文档时按 `knowledge-writing` 的写法标准。
- `product-design`：需求流文档内容规约的唯一真相源；knowledge 只管目录落点与载体审计，不复制其内容规则。
- `architecture`：架构文档的产出与健康检查归 architecture；技术债条目与台账方法论归 `knowledge-debt`。
- `nexusops-rules` CLI：`docs check` / `docs index` / `docs drift` / `config` 提供确定性检查与索引生成。

## 配置

- 知识库索引 / 保鲜 / 审计 / 整理配置在项目 `project.yaml` 的 `nexusops.knowledge` 段（旧 `nexusops.ainmm` 分节兼容；schema 见项目根 `project.example.yaml`）。
- 命令与脚本失败如实报；配置缺失按内置默认，不阻塞。

## 脚本

| 脚本 | 用途 |
| --- | --- |
| `scripts/knowledge-audit.py` | 审计指标（结构 / 深度 / prose），给 `/knowledge:organize` 与验收用 |
| `scripts/clean-scan.py` | 文档生命周期确定性扫描（保留/复核/合并/蒸馏/删除/阻塞 + 证据），给 `/knowledge:curate` 用 |
| `scripts/doc-freshness.py` | 无协议文档与 memory 的对象轴新鲜度（与 ainmm 的 `update` 共用同一份实现） |
| `scripts/job-ledger.py` | 长作业可续跑账本（与 ainmm 的 `eval` 共用同一份实现） |

`doc-freshness.py` 与 `job-ledger.py` 是逐字同步件，canonical 在 ainmm 插件，`repo-plugin-script-sync` 机检。

## 依赖

- `nexusops-rules` CLI：`docs check` / `docs index` / `docs drift` / `config`。
- 可选 code-review-graph MCP：覆盖分析时优先查图谱，不可用回退 Grep/Glob 并显式告知。

## 产出物

- 审计与整理报告落 `.claude/reports/knowledge/`（整根 gitignore）。
- 知识文档本身落项目的 `docs/`，不落本插件仓库。

## 结构

```text
plugins/knowledge/
├── .claude-plugin/plugin.json
├── commands/
│   ├── organize.md
│   ├── audit.md
│   └── curate.md
├── skills/
│   ├── knowledge-layout/      # 结构 + 需求流落点
│   ├── knowledge-writing/
│   ├── knowledge-audit/
│   ├── knowledge-debt/
│   └── knowledge-retrieval/
├── hooks/                     # PostToolUse：docs 写入自动刷索引
└── scripts/
```

## 来源与致谢

知识库建设方法论融合两篇实践：京东零售海博团队《AI-Native 落地保障》库存知识库 https://mp.weixin.qq.com/s/8VbEoVKdBxatTUuvwgcq2A 、高德技术《「架构师 Agent」系统化落地》领域知识库 https://mp.weixin.qq.com/s/A4qgZ49KnrDAM8vikbDgMg 。目录与机制按单仓 / 多模块 / monorepo 形态裁剪改造，描述自写。
