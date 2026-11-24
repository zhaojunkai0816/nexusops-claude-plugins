# ainmm —— AI Native 成熟度评估与提升

> **借鉴 AINMM 框架，来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g**
>
> 把"我们在用 AI、效率提升了一些"这种模糊感知，变成**可测量、可比较、可指导**的工程框架——评估当前 AI Native 成熟度到哪一级（ML1-ML5）、哪个维度最弱、下一步做什么。

## 解决什么问题

AI 的代码产出能力在快速增长，但团队端到端交付效率并未同步提升（Harness Gap）。大多数组织对自身的 AI 协作能力缺乏客观、可量化的评估手段。本插件用 AINMM（AI Native Maturity Model）模型把模糊感知变成可量化指标。

## 核心定位：帮项目建 AI Native 机制脚手架

ainmm 的作用是**帮项目建立这套 AI Native 机制**。机制两层：

1. **上下文骨架**：`AGENTS.md`（地图）+ `docs/`（手册容器）+ `MEMORY.md`（本地记忆索引，gitignore）+ `project.local.yaml(.example)`（机器私有信息收口）+ `PREREQUISITES.md`（环境预装清单：工具链/CLI/依赖服务/一键体检）——让 AI 认识项目。
2. **协作机制 rules + 陷阱三层**：`.claude/rules/` 下 `verification-gates`/`collaboration-contract`/`known-bad-patterns`（红线精选+索引，自动加载）——让 AI 行为可预测、产出可验证、契约清晰；完整陷阱清单下沉 `.claude/pitfalls/<stack>-pitfalls.md`（按需读，不占常驻上下文）。

`initialize` **探索代码库提取填实**这些（不是留空占位符），`update` 演进后增量同步漂移，`clean` 按载体半衰期清存量，`ainmm-guide` / `ainmm-norms` / `ainmm-self-improving` / `ainmm-knowledge` / `ainmm-versioning` / `ainmm-observation` 六个 skill 给评估/提升/规范/Self-Improving 学习闭环/知识库建设/版本管理/观测方法论。

## 七个入口 command + 六个 skill + 观测采集（hook + mod）

| 类型 | 入口 | 作用 |
| --- | --- | --- |
| 入口 command（手动触发） | `/ainmm:initialize` | 冷启动上下文骨架：AGENTS.md（地图）+ docs/ + MEMORY.md + `project.local.yaml` + PREREQUISITES.md + 填实机制 rules；版本/知识库/CRG 三个可选模块经用户确认才装，新项目可一并搭工程骨架。 |
| 入口 command（手动触发） | `/ainmm:reorg` | 老项目结构重组：扫全貌 → 出方案 → 用户确认后把散乱文档/上下文/memory/机制收敛到标准形态；只重组文档，不碰源码。 |
| 入口 command（手动触发） | `/ainmm:update` | 演进后增量同步：memory / rules / docs / AGENTS.md / 观测台账 / 插件 reference 的漂移对账，含跨载体重复去重；点名一类即聚焦，说「只看报告」不写盘。 |
| 入口 command（手动触发） | `/ainmm:clean` | 文档生命周期清理（GC）：按载体半衰期清理 decisions/topics/backlog/requirements/debt/memory/todo，默认只出方案、删除前分批确认；归位优先于删除。 |
| 入口 command（手动触发） | `/ainmm:knowledge` | 知识库整理到规范态：全库审计六维 → 一次确认 → 格式规范化/归位/按域补全 → 验收记分卡；确认态文档只给 diff。 |
| 入口 command（手动触发） | `/ainmm:autotest` | 覆盖率与缺口驱动的补测编排：按栈采集覆盖率 → 缺口分层归因 → 调 autotest skill 落码 → Gate 验收；只编排，方法论在 autotest 插件。 |
| 入口 command（手动触发） | `/ainmm:eval` | harness 效果评估：项目 skills 跑两臂真 Δ，rules/AGENTS.md 用成本×使用×陈旧×违反复发的代理信号，出保留/精简/下线建议；含 `scripts/harness-hygiene.py` 载体卫生扫描（常驻预算 / 逐字与近重复 / 概念簇 / 规则路径 / 加载过程复述 / 跨 skill 重复 / 指针孤儿 / 需求与 spec 资产重复 / 正文日期 / 巨型单元格 / 摘要重复）；只提议不自动改。 |
| skill | `ainmm:ainmm-guide` | 成熟度评估（五维打分 → ML1-ML5 + 短板）与逐级提升路径。 |
| skill | `ainmm:ainmm-norms` | 协作规范方法论：协作契约、memory 存放、Gate0-6、陷阱三层、代码探索、上下文分层与载体卫生；initialize 生成项目机制 rules 的骨架。 |
| skill | `ainmm:ainmm-self-improving` | Self-Improving 学习闭环：五类学习事件提取、落既有载体、稳定模式两型升维与效果回写。 |
| skill | `ainmm:ainmm-knowledge` | 知识库结构装配（规范目标态/按需选组/多模块落位）与内容方法论（分流/写法/知识地图/技术债/保鲜审计/检索）。 |
| skill | `ainmm:ainmm-versioning` | 版本管理方法论：提交规范、SemVer 与版本纪律、多模块同步、CHANGELOG、Gate0 版本门禁；非全员，需用户确认启用。 |
| skill | `ainmm:ainmm-observation` | 自进化观测：对全局台账出插件库维护视角报告（消费总览/死 skill/漏触发/过度触发），驱动 description 调优。 |
| hook | 观测采集·快照层 | 采集 skill/references/agent 消费 + 全工具操作 + prompt 意图 + 会话快照，写全局台账。 |
| hook | 全记录明细库 | 本地保存 prompt 明文、工具输入与响应摘录，按月分片，不进 git。 |
| hook | 模式提炼器 | Stop 时统计失败/重复操作/工具异常候选，只产候选不改规则。 |
| hook | 过期 `.gitkeep` 清理 | SessionStart 清理已有文档目录的残留占位。 |
| hook | 环境体检 | SessionStart 体检二进制、机器私有载体与 `.gitignore`，全绿静默。 |
| hook | 记忆保鲜 | SessionStart 检查 MEMORY 断链/孤儿/frontmatter/索引漂移，有漂移提示 update。 |
| hook | 指令加载遥测 | InstructionsLoaded 记录规则加载详情。 |
| hook | 会话结束遥测 | SessionEnd 记录结束原因与 head。 |
| hook | 知识沉淀提醒 | Stop 读当日候选，提示运行 self-improving。 |
| mod | 观测采集·进程内补采层 | skill 展开/agent 启动/token/任务台账；`/ainmm-report` 面板。 |
| mod | 会话要点引擎 F0 | 逐轮采集改动/测试/里程碑/用户拍板要点。 |
| mod | 会话资源仪表 F1 | 水位常亮、将满预警、任务预算线与水位详情面板。 |
| mod | 临终托管/收束卡/压缩随行 F2/F3/S8 | 85% 草稿确认入册、会话战绩卡、压缩随行保留。 |

> 观测与 context-lifeguard 的采集细节、开关与版本基线见 [references/observability.md](references/observability.md)。

**七个入口分工**：

- `initialize` 冷启动（空项目）；`reorg` 老项目重组（有散乱内容）；`update` 增量同步（已上车项目演进后漂移）。
- `clean` 生命周期清理（该不该留、该归谁，默认 dry-run）；`knowledge` 知识库整理（一条命令到规范态：审计 + 格式规范化 + 分组归位 + 深度补全）。
- `autotest` 测试补全（覆盖率与缺口驱动，独立于上下文生命周期，随时可跑）；`eval` harness 效果评估（update 姊妹：管挂载有没有用，两臂 Δ + 代理信号，建议 update 后跑）。
- 均为 command（仅 `/` 手动触发，Claude 不自动调）。`autotest` 只编排，方法论真相源在 autotest 插件 skill。
- 前三个的关系同 `code-review-graph:setup` ↔ `:update`：首次全量建、演进增量幂等补差。
- `update` ↔ `eval` 是保鲜对账 → 效果体检（update 免费高频直接回写，eval 昂贵低频只提议不落盘，不合并）；`knowledge` 与 `clean` 分工：knowledge 管内容质量与整理，clean 管生命周期去留。

## 上手：任务台账与 token 视图（1.11.0+）

重启 Claude Code 生效后**全自动采集，零配置零手敲**：

- 任务登记：`/agile-dev:director`（技术链）起跑/收尾各登记一次（taskId=specId）；没走交付链、直接派 agent 的会话自动落 `auto-<会话id>` 兜底任务
- turn 归账：每轮 token 记到活跃任务名下（无活跃任务归「未关联」，不猜）
- 会话要点与资源仪表（F0/F1/F2/F3/S8）：要点自动记、水位常亮与将满预警、临终草稿需 [入册] 才写入、压缩随行只进摘要；细节与开关见 [references/observability.md](references/observability.md)。

**看花了多少**（台账 SQLite：`~/.claude/observation/observation.db`）：

```bash
# 按项目（今天）：谁烧得最多一目了然
sqlite3 ~/.claude/observation/observation.db \
  "SELECT cwd, COUNT(*) turns, SUM(tok_in+tok_out) tokens FROM events
   WHERE etype='turn' AND ts>=DATE('now') GROUP BY cwd ORDER BY tokens DESC"

# 按任务：turn 行 task= 归账键（auto-* = 兜底任务）
sqlite3 ~/.claude/observation/observation.db \
  "SELECT cwd, ts, parts FROM events WHERE etype='turn' AND parts LIKE '%task=%' ORDER BY id DESC"

# 按 agent：turn 行 agent= 字段即子代理类型（主循环为 -）
```

完整报告（任务清单四态 + 项目×任务×agent 三维透视）：

```bash
python3 plugins/ainmm/scripts/obs-report.py --project <项目路径前缀>   # Windows 无 python3 时用 python/py
```

> **已知缝隙**：装了 nexusops-obs 的机器，capture 走 SQLite、文本台账停更——`--project` 回退读文本台账，只含装 CLI 前的旧数据。装 CLI 机器上项目/任务视图以上面 SQL 为准，CLI schema 同步后排期收敛（已列队）；1.48.0 的全记录明细库与月分片轮转同样只在回退路径生效，待 CLI 侧同步。

**全局 30 天概览**：`/ainmm-report`（侧栏面板，跨项目聚合，既有能力，不受上述缝隙影响）。

**索引派生化（本仓库维护者）**：`nexusops-rules docs index` 生成 docs 目录索引（机制在独立 CLI）。

- ≥ 0.14.0 生成目录索引；≥ 5.2.0 起同机制接管带标记对的 `docs/<组>/README.md`（如 `decisions/README.md`）；≥ 5.3.0 起 `index.root_mode: directories` 让根索引只列目录、文件清单归各目录 README。
- `--check` 提交前查漂移；手维护索引的漏登记由 `docs check` 的 `docs-debt-index`（ERROR）/ `docs-index-completeness`（WARN）兜底（≥ 5.2.0）。
- 项目专属文案配 `project.yaml` 的 `nexusops.ainmm`。

## AINMM 模型速览

**五大过程域**（对应 Harness 五层）：
- PA1 上下文工程 —— AI 能否"认识"项目？
- PA2 能力封装 —— AI 有没有"可控的手脚"？
- PA3 验证回路 —— AI 的产出"可信任"吗？
- PA4 协作契约 —— 人和 AI 边界清晰吗？
- PA5 自进化 —— 系统越用越好吗？

**五级成熟度**：
| 等级 | 名称 | 一句话 |
| --- | --- | --- |
| ML1 | 已感知级 Aware | 上下文就位，AI 认识项目，仓库即真相源 |
| ML2 | 已管理级 Managed | Skill 封装 + 基础门禁，AI 行为可预测可复制 |
| ML3 | 已定义级 Defined | 契约式协作 + 置信度路由，组织级标准流程形成 |
| ML4 | 已量化级 Quantitatively Managed | 数据驱动，自进化受控运行，Critic 审查 |
| ML5 | 持续优化级 Optimizing | 进化可遗传，组织级持续创新，AI Native 成为组织资产 |

**两种表示法**：阶段式（整体 ML 等级，取最低满足级）+ 雷达图式（五维度独立 0-20 分，总分 0-100）。等级由雷达图评分推导——五维度都达某级阈值 + 该级过程域全达成，才算该级。

## 成熟度评估与协作规范参考

详细定义见 [skills/ainmm-guide/references/](skills/ainmm-guide/references/)（评估 + 提升）：
- [process-areas.md](skills/ainmm-guide/references/process-areas.md) —— PA1-PA5 五大过程域
- [ml-definitions.md](skills/ainmm-guide/references/ml-definitions.md) —— ML1-ML5 等级定义
- [scoring-rubric.md](skills/ainmm-guide/references/scoring-rubric.md) —— D1-D5 五维度评分细则
- [level-thresholds.md](skills/ainmm-guide/references/level-thresholds.md) —— 等级↔雷达图阈值映射
- [paths.md](skills/ainmm-guide/references/paths.md) —— ML1→ML5 逐级提升路径

协作规范全文见 [skills/ainmm-norms/references/](skills/ainmm-norms/references/)（`ainmm:ainmm-norms` skill，全员，Claude 相关时自动加载）：
- [collaboration-contract.md](skills/ainmm-norms/references/collaboration-contract.md) —— 协作契约全文
- [context-layering.md](skills/ainmm-norms/references/context-layering.md) —— 上下文分层与载体卫生（加载域判重、投影声明、条件加载、验收四测）
- [verification-gates.md](skills/ainmm-norms/references/verification-gates.md) —— Gate0-6 方法论（项目侧命令一律走 `scripts/` 脚本入口；各栈命令形态在对应栈插件的 gates reference：`java:java-coding-style` 的 `references/java-gates.md`、`react:react-coding-method` 的 `references/react-gates.md`）
- [general.md](skills/ainmm-norms/references/general.md) —— commit / 协作 / workflow 通用陷阱（留 ainmm）

Self-Improving 学习闭环方法论见 [skills/ainmm-self-improving/SKILL.md](skills/ainmm-self-improving/SKILL.md)（`ainmm:ainmm-self-improving` skill，全员，单文件自包含）——学习事件类型学五类 / 沉淀判据（必沉淀·值得·不沉淀 + 五问自检 + 操作型三条）/ 元数据纪律（有来源有边界有版本）/ 落点路由（零新知识载体）/ 两型升维（知识进 rules · 操作固化 skill/hook + 通用性路由）/ 注入匹配 / 效果回写三态 + 固化效果对账 / 反模式正反成对。
- [pitfalls-layout.md](skills/ainmm-norms/references/pitfalls-layout.md) —— 陷阱三层结构约定（rules/ 红线索引 + `.claude/pitfalls/` 全集 + P0/P1/P2 分级）
- [retired-contracts.md](skills/ainmm-norms/references/retired-contracts.md) —— 退役契约登记表（旧政策/机制 → 现行口径与检测签名；上下文增量同步对账与 repo-lint 共读）
- [scripts/check-ai-signature.sh](skills/ainmm-norms/references/scripts/check-ai-signature.sh) —— 署名校验 + 溯源注入（commit-msg：原生 AI 署名放行、只提醒编造身份、注入 Provenance-Session；`--post-commit` 形态写溯源台账；与版本无关默认装）
- 陷阱清单按技术栈分到各栈插件（项目专属类/包名按实际替换）：
  - `java:java-coding-style` 的 `references/java-pitfalls.md` —— Java / Spring Boot / MyBatis-Plus 陷阱
  - `react:react-coding-method` 的 `references/react-pitfalls.md` —— React / antd / Tailwind 陷阱
  - `autotest:pytest-api-autotest` 的 `references/pytest-pitfalls.md` —— pytest 陷阱

## 知识库、版本与观测参考

知识库建设全文见 [skills/ainmm-knowledge/references/](skills/ainmm-knowledge/references/)（`ainmm:ainmm-knowledge` skill——**可自动加载：description 两段式收窄触发面，也可 `/` 显式调**，`/ainmm:initialize` 2.6 / `/ainmm:reorg` 用户确认需要知识库结构后 / `/ainmm:knowledge` 全库整理入口 command 可 Skill 加载或直接 Read 其 references）：
- [general-docs-layout.md](skills/ainmm-knowledge/references/general-docs-layout.md) —— 既有布局偏差盘点与迁移（wiki/散文档/独立文档仓/仓库即知识库）+ 规范结构装配 + 先例词表四组 + 单仓/工作区落位 + 创建动作
- [agile-docs-layout.md](skills/ainmm-knowledge/references/agile-docs-layout.md) —— 需求流组落点约定 + AGENTS.md 目录段补丁
- [knowledge-methodology.md](skills/ainmm-knowledge/references/knowledge-methodology.md) —— 写作主干：分流矩阵 / 沉淀三问 / 正文结构与写法 / 知识组织 / 知识地图 / 存量系统不反向生成 / 回源 / 配置对方法论的影响
- [knowledge-debt.md](skills/ainmm-knowledge/references/knowledge-debt.md) —— 技术债台账 `debt/`：准入判据 / 编号与代码标记 / 详情文件 + 索引 / 偿还闭环 / 复审
- [knowledge-audit.md](skills/ainmm-knowledge/references/knowledge-audit.md) —— 保鲜协议与漂移检测 / 深度契约 / 审计六维 / 整理动作
- [knowledge-retrieval.md](skills/ainmm-knowledge/references/knowledge-retrieval.md) —— 知识检索协议：意图分流 → 索引树收敛 → 声明式一跳 → 逐篇精排
- [debt-template.md](skills/ainmm-knowledge/references/debt-template.md) —— 技术债详情文件模板（`debt-YYYYMMDD-<域>-<3位序号>-<slug>.md` 命名 + 文头 + 固定小节正文 + 台账索引行 + 偿还/删除流程）

版本管理全文见 [skills/ainmm-versioning/references/](skills/ainmm-versioning/references/)（`ainmm:ainmm-versioning` skill——**非全员，禁自动加载，可 `/` 显式调**，`/ainmm:initialize` 2.6 / `/ainmm:reorg` 用户确认启用版本模块后入口 command 读其 references）：
- [versioning.md](skills/ainmm-versioning/references/versioning.md) —— SemVer + AI 时代版本纪律（构建身份≠发布版本 / Unreleased 累积 + 发布点统一发版 / major 只给下游可见契约 / CLI 只读推导版本与 CHANGELOG 原料、发版执行归项目脚本/CI / 按形态分档：产品库·持续部署服务·monorepo·存量手工）+ 多模块 ${revision} 布局 + 前端 release-please 单选 + Gate0 门禁（`version check --mode freeze|bump --pom-sync`，装不装是项目选择）
- [commit-convention.md](skills/ainmm-versioning/references/commit-convention.md) —— 提交规范（格式 / type→版本位→CHANGELOG 归类统一矩阵 / release 提交 / AI 纪律）
- [changelog.md](skills/ainmm-versioning/references/changelog.md) —— CHANGELOG 生成（分类 → 翻译成用户语言 → 噪音过滤 → 格式/变体）
- [scripts/version-gate.sh](skills/ainmm-versioning/references/scripts/version-gate.sh) —— 版本门禁薄入口（复制到项目 scripts/，按发版模式改 `MODE=freeze|bump`、Maven 置 `POM_SYNC=1`；规则实现在 `nexusops-rules version check`：`version-freeze` / `version-bump` / `version-pom-sync`，CLI 缺失放行；仅用户确认启用版本模块的项目装）

观测方法论（自进化闭环）见 [skills/ainmm-observation/SKILL.md](skills/ainmm-observation/SKILL.md)（单文件自包含）—— 插件库维护视角指标（消费总览/死 skill/漏触发候选/过度触发候选，样本底线 20）+ 插件级 hook 采集（三类消费形态 + 意图分桶 + 插件快照 → 全局台账）。

报告侧：确定性报告 `scripts/obs-report.py`（口径钉死可复现，模型只解释）+ 载体卫生扫描 `scripts/harness-hygiene.py`（常驻预算 / 逐字与近重复 / 概念簇 / 规则路径 / 加载过程复述 / 跨 skill 重复 / 指针孤儿 / 需求与 spec 资产重复 / 正文日期 / 巨型单元格 / 摘要重复）。

反馈调优 + description 边界声明 + 反模式分级 + v0.13 指标验尸教训。采集脚本 [scripts/obs-capture.py](scripts/obs-capture.py)、意图分桶表 [scripts/obs-domains.json](scripts/obs-domains.json)。

## 设计取舍

- **可选模块经用户确认才装，不强装全家桶**：版本规范（versioning rule + Gate0 版本门禁）与知识库结构（需求流 requirements/spec/backlog + AGENTS.md 落点约定补丁；业务知识 domain/flows/services/decisions 等）是**可选模块**。
  - initialize/reorg **先盘既有布局与规范偏差**（wiki/散文档/独立文档仓/仓库即知识库；既有布局迁移，不沿用自造结构），按需选组（先例词表四组，组可裁剪、目录命名必须规范），**最终由用户确认**（见 initialize 2.5 收集 + 2.6 确认）；确认需要才读对应 skill 的 references 落地，未确认不装。
  - `ainmm-versioning` 因此 `disable-model-invocation: true` **禁自动加载**（不设 `user-invocable: false`，用户 `/` 可显式调）——不因用户随口提版本相关词被 Claude 自动加载进上下文，入口在确认后直接读其 references。
  - `ainmm-knowledge` 已放开模型调用（description 两段式收窄触发面，不设 `user-invocable: false`，用户 `/` 也可显式调），命令在确认后可 Skill 加载或直接 Read 其 references。
  - 形态不是一次定死——`/ainmm:update` 做形态漂移对账（项目开始发版/开始跑需求/长出新知识域 → 提示补装，用户确认后落地）。
  - 知识库装配**规范优先**：既有布局迁移进规范结构（不自造顶层目录、不改规范目录名），空确认仅 README 兜底；多模块形态（multi 工作区/monorepo）知识库集中根 docs/，模块（含 monorepo 模块级 AGENTS.md）不经确认不建。
- **initialize 探索填实，不复制空模板**：机制 rules 由 initialize 扫项目代码库提取真实技术栈/命令/陷阱填实（如检测 Spring Boot 3 → 写 javax→jakarta 陷阱；扫 pom.xml → 填真实 mvn 命令），扫不到才留 `<按项目实际填>` 占位符。不是留空模板让用户自己填。陷阱走三层：`.claude/rules/known-bad-patterns.md` 放红线精选+索引（~100 行，自动加载），`.claude/pitfalls/<stack>-pitfalls.md` 放完整清单（按需读）。
- **纯 skill 语义评估，不做 bash 评分脚本**：五维度打分是语义判断（D1 得 8 还是 16 取决于"信息分级是否清晰"），不是文件名 grep。skill 型评估让等效上下文文档（README 写了项目概览也算）照样计分。
- **插件 reference = 方法论骨架 + 常见技术栈范例**：`verification-gates`/陷阱清单（java/react/pytest/general 分文件）等含 Java/React/pytest 的常见范例，**用的时候结合项目技术栈取用/改造**，不硬绑。项目专属内容（具体类名/命令/版本）由 initialize 填实到项目 rules，不在插件 reference 里。
- **评分时不消费项目 rules 内容**：ainmm-guide 评估成熟度时，项目 rules 只作 D1 **证据扫描**（判断"有无"以反映上下文工程成熟度），**不把规则内容当知识吃**（保证评分客观）。项目 rules 内容是给后续执行 agent 消费的（拿项目特化 Gate 命令/陷阱/契约），不是给评估消费的。
- **观测插件级全局采集（自进化数据底座）**：观测对象是**插件库的 skill 体系**而非单个项目——采集两层（settings hook 快照 + mod 进程内补采，见上表），装到哪采到哪，数据聚合到 `~/.claude/observation/`（跨项目），`ainmm:ainmm-observation` 出维护视角报告（消费总览/死 skill/漏触发/过度触发 + token 成本，mod 事件优先快照兜底去重）。
  - 项目侧零产物（观测走插件级 hook；旧版 `.claude/observation/` 残留由 initialize/update 提示清理）。1.48.0 起两层记录：**聚合台账**（events.log，月分片归档，口径兼容历史报告）+ **全记录明细库**（detail-<YYYYMM>.jsonl，prompt 明文与完整工具输入——本地 700/600 不进任何 git，`AINMM_OBS_FULL=false` 退回纯聚合）；`AINMM_OBS_ENABLED=false` 可全局关。
  - 观测是 PA5 自进化/ML4 量化的基建——无数据无反馈，飞轮转不起来（借鉴淘天《AI Coding 工程化》，架构按「插件库是维护资产」改造：采集单元从项目换成插件；mod 补采层的选型评估见仓库 docs/topics/mod-opportunities.md §2②）。
- **Self-Improving 零新知识载体，操作固化走能力载体**：持续学习是独立 skill（`ainmm:ainmm-self-improving`，方法论）+ collaboration-contract 骨架 + AGENTS.md「记忆」段携带 SOP ② 注入 / ⑧ 提取钩子（项目侧零新 rules 文件），**知识**沉淀形态就是 memory 条目与 known-bad-patterns 反例条目——与 AgentLoop「经验实体」等价但零新基建。
  - 判据宁缺毋滥（防腐第一道在入口：进度进 todo、猜测不记、能查到的不记），元数据三件套（来源/边界/版本），稳定模式（同类 ≥3 次）才升维——知识型固化进 rules（update 提示、用户确认）。
  - **操作型固化项目 skill（语义流程）/ hook（确定性检查）**（平台既有能力载体，非项目自创文档类型；command/agent 是用户主动建的编排层不进升维路由），跨项目通用的提议进本插件库——项目环发现模式 → 插件库沉淀 → observation 台账验证，两环接成完整自循环。
  - 固化效果有对账：观测台账采集所有 Skill 触发（含项目级），固化后仍次次手写 → 修边界或降级。与 observation 飞轮分工：observation 观测插件库（维护视角），Self-Improving 沉淀项目业务知识（项目视角），两环并行不混。

## 与需求开发工作流的协作

要跑需求流的项目（initialize 2.5 收集到需求流信号、2.6 确认需要需求流目录）先 `/ainmm:initialize`（空项目）或 `/ainmm:reorg`（老项目有散乱内容）初始化上下文骨架 + 机制 rules，后续需求开发工作流跑需求时各 agent 会读这些文档恢复上下文（AINMM SOP ② 状态恢复），形成闭环；未确认需求流的项目不建需求骨架：

```
/ainmm:initialize 新项目，连骨架一起搭 → 先 project:new 搭骨架（栈/版本基线确认 + 冒烟 + 质量度量）→ 再建上下文（一步到位）
/ainmm:initialize → 已有代码项目：仅生成 AGENTS.md / docs/ / MEMORY.md + 填实机制 rules（ML1 起点骨架）
/ainmm:reorg → 老项目：扫全貌 → 方案确认 → 收敛散乱结构到标准形态（docs 分层 + 上下文收敛 + memory 归位 + 机制补建）
        ↓
/ainmm:ainmm-guide(评估)  → 扫这些文档给 D1 分 + ML 等级 + 短板
        ↓
/ainmm:ainmm-guide(提升)  → 给补短板路径
        ↓
需求开发工作流跑需求  → 各 agent 加载项目上下文与 rules + 各栈 skill 拿方法论
        ↓
/ainmm:autotest      → 覆盖率与缺口驱动补全自动化测试（三路缺口盘点 + 分层补测 + Gate 验收）
        ↓
/ainmm:update        → 演进后增量同步漂移的上下文 + rules + 插件 reference
```

**关键区分**：执行 agent 加载项目上下文与 rules（initialize 已填实），**项目版规则是唯一运行时真相源**。

**栈通用方法论**在 `java:*` / `autotest:*` 等各栈 skill 里（自包含不丢，agent 调 Skill 加载，不凭记忆）。

`ainmm:ainmm-norms` skill 本体的定位 = initialize 的生成模板 + 主会话协作规范（Claude 相关时自动加载）。两层各司其职。详见 known-bad-patterns 反模式一例外条款。

## 评估输出示例

```
等级：ML2 已管理级（总分 44）
D1 上下文工程 16/20 ✓ ML2 阈值≥12
D2 能力封装 12/20 ✓ ML2 阈值≥8
D3 验证回路 8/20  ✓ ML2 阈值≥8
D4 协作契约 4/20  ✗ ML3 需≥10（短板，差 6）
D5 自进化 4/20   ✓ ML2 阈值≥4 / ✗ ML3 需≥8（差 4）
最弱维度：PA4 协作契约（4/20）—— 无文档化协作契约
下一步：补契约式设计 + 8 阶段 SOP，详细路径用 /ainmm:ainmm-guide（提升分支）ML2
```

> 每维度得分取离散档 0/4/8/12/16/20（见 [scoring-rubric.md](skills/ainmm-guide/references/scoring-rubric.md)），不取中间值。

## 版本基线

- 观测 mod 补采层（`hooks/register.ts`，v1.6.0 起）：Claude Code **v2.1.287+**（Desktop v2.1.286+ / VS Code 扩展 v2.1.299+）；skill 来源字段（src=/plugin=）需 v2.1.299+，旧版记 `-`。旧版本忽略 `modules` 键静默降级——快照采集与其余组件不受影响，报告自动回退快照口径。
- 会话要点引擎 mod（`hooks/lifeguard.ts`，v1.12.0 起；1.13.0 起同模块含会话资源仪表 + 临终托管/收束卡/压缩随行——水位状态行/toast/面板与收束卡需有 UI 的会话，headless 静默无呈现；入册脚本 `scripts/memory-candidate.py` 依赖 python 标准库）：同上 v2.1.287+ 基线（与观测 mod 同 `modules` 加载机制，旧版本静默降级不采集）。
- 其余组件（入口 command / skill / settings hook）：无版本基线要求；采集与报告依赖 python 标准库（无第三方包），解释器按 python3 → python → py 解析链定位（Windows 三者任一即可，事件 hook 需 Git for Windows 供 Git Bash）。`onFailure` 兜底字段需 Claude Code v2.1.295+（旧版忽略该字段；旧版 + 无 Git Bash 的 Windows 上 PreToolUse hook 失败仍可能阻断工具调用）。

## 来源与致谢

本插件的理论模型借鉴 **AINMM（AI Native Maturity Model）** 框架，文章来源：https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g 。模型借鉴 CMMI 五级递进思想，特化到 AI Native 研发范式。各等级定义、过程域、评分细则、阈值表均来自该文章（ML4/ML5 阈值取文章第五章正文）。

**观测方法论**（自进化观测飞轮：5 个 skill 使用指标 + Hook 采集 + 月度报告 + 反馈调优；description 边界声明；反模式分级 P0/P1/P2）借鉴淘天天猫 AI 助手团队《AI Coding 工程化》文章：https://mp.weixin.qq.com/s/fhcbG2_IyDq-QuH_dBHT-g 。

**Self-Improving 学习闭环**（学习事件类型学 / 经验生命周期：事实解析→稳定模式→质量 Gate→版本发布→任务匹配→效果回写 / 有来源-边界-版本元数据纪律 / 效果回写三态）借鉴 AgentLoop《AI Coding 的观测与科学降本：从一次 Trace 到自动调优闭环》：https://mp.weixin.qq.com/s/JGiZxD9U3vaPQZde8ofp6Q 。

**知识库建设**（业务知识目录体系 domain/flows/services/decisions/infrastructure/references / 知识地图按需查阅路径 / 元语消歧 / AI 初稿待人工确认 / 回源原则）融合两篇实践：

京东零售海博团队《AI-Native 落地保障》库存知识库 https://mp.weixin.qq.com/s/8VbEoVKdBxatTUuvwgcq2A 、高德技术《「架构师 Agent」系统化落地》领域知识库 https://mp.weixin.qq.com/s/A4qgZ49KnrDAM8vikbDgMg （目录与机制按 ainmm 单仓/多模块 multi 工作区/monorepo 形态裁剪改造，描述自写非原文收录）。

> 注：AINMM 是通用参考框架，非必须逐字照搬的标准答案。不同团队的业务特点、技术债规模、人员情况各不同，落地时结合改造 ROI 和团队现状裁剪适配。
