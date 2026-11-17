# 03 · Command 层：13 个手动入口 + 3 个运行时命令

> 对应源码：`commands/*.md`；运行时命令注册在 [hooks/register.ts:710](../docs/references/claude-plugins-official/plugins/code-modernization/hooks/register.ts#L710)

Command 是 Markdown 提示词，不是可执行程序。它的设计目标有三个：

1. **给模型一个确定的流程**（先做什么、何时停、产出什么）；
2. **把门控写死**（哪些点必须等人）；
3. **结束时永远给下一条精确命令**（不让人猜）。

---

## 0. 命令总览

| 命令 | 角色 | 输入 | 核心产物 | 是否有门 |
|---|---|---|---|---|
| `modernize` | 前门 | `[system] [--source path]` | `INTENT.md` | 问两轮后开始 |
| `modernize-preflight` | 环境与范围 | `<system> [target-stack] [--source]` | `PREFLIGHT.md` | **门：五个人工答案** |
| `modernize-assess` | 评估 | `<system> [--show-secrets]` 或 `--portfolio <dir>` | `ASSESSMENT.md` / `portfolio.html` | 无 |
| `modernize-map` | 结构 | `<system> [--graph file] [--no-describe]` | `topology.json` / `TOPOLOGY.html` / `*.mmd` | 描述 >40 节点时问 |
| `modernize-extract-rules` | 规则 | `<system> [module-pattern]` | `BUSINESS_RULES.md` / `DATA_OBJECTS.md` | >12 分片时问 |
| `modernize-review` | 规则复核 | `<system> [flagged\|p0\|all]` | `RULE_REVIEWS.json/.md` | **门：逐条规则裁决** |
| `modernize-brief` | 计划 | `<system> [target-stack]` | `MODERNIZATION_BRIEF.md` | **门：计划批准** |
| `modernize-transform` | 重写 | `<system> [module] [target-stack]` | `modernized/<system>/<module>/` | **门：计划确认** |
| `modernize-uplift` | 升级 | `<system> [src] [dst] [pattern]` | `DELTA_CATALOG` / `BASELINE` / `PLAYBOOK` / `-uplifted/` | **门：计划 + pilot 后批准 fan-out** |
| `modernize-reimagine` | 重建 | `<system> [vision...]` | `AI_NATIVE_SPEC` / `REIMAGINED_ARCHITECTURE` / `-reimagined/` | **两个检查点** |
| `modernize-verify` | 证明 | `<system> [module]` | `VERIFICATION.md/.json` | **门：差异接受 + 签收** |
| `modernize-harden` | 安全 | `<system> [--show-secrets]` | `SECURITY_FINDINGS` / 两个 patch | **门：应用补丁** |
| `modernize-status` | 查询 | `<system>` | 只读报告 | 无 |

运行时命令（由 mod 注册，不带插件命名空间）：

| 命令 | 作用 |
|---|---|
| `/modernize-panel [open\|close\|json]` | 显示/隐藏面板；json 打印面板读数 |
| `/modernize-review-pane [flagged\|p0\|all] [filter]` | 在面板里逐卡复核规则 |
| `/modernize-sign [name, role]` | 填 brief 审批块 |

---

## 1. `modernize`：前门

### 1.1 为什么需要前门

用户可能完全不懂现代化。直接让人选 `uplift` / `transform` / `reimagine` 是灾难。前门把选择翻译成业务语言：

- 「换成同一技术的新版本」→ uplift
- 「用另一种技术重写，旧系统继续跑」→ transform
- 「在新架构上重建」→ reimagine
- 「先理解它」→ 只做发现，不构建

### 1.2 流程

1. 定位系统（`analysis/` 和 `legacy/` 下唯一/多个/无）；
2. 若已有分析产物 → 等价于跑 status，五行内汇报并停（避免重复问）；
3. `AskUserQuestion` 两轮：
   - 想做什么 + 必须保持什么；
   - 目标技术栈（按发现结果定制选项）；
4. 写 `INTENT.md`，答案逐字；
5. 八行内展示路线图，点名六个人工决策点；
6. 给填好参数的 exact command，问「要我开始吗」；同意则读 preflight.md 执行。

### 1.3 失败模式

| 情况 | 行为 |
|---|---|
| `analysis/<system>` 已有文件 | 返回访问，不重复问 |
| 无弹窗（headless） | 选默认值并记录为开放项 |
| 代码不在 `legacy/<system>` | 问路径 / git URL；用户同意后 clone |
| `--source` 指向根目录或 home | preflight 会拒绝 |

---

## 2. `modernize-preflight`：最工程的一步

### 2.1 设计原则

> 现代化失败通常不是代码写不出来，而是环境没准备好。preflight 的价值在于**一次性把环境问题全部暴露**，而不是让后续命令一个个撞墙。

因此：

- **即使前面的检查失败，也要把全部检查跑完**；
- 报告是「逐命令 Ready / Ready-with-gaps / Not-ready」，不是单一结论；
- 目标栈要**实测**，不是看版本号。

### 2.2 检查矩阵

| 检查 | 检查什么 | 失败后果 |
|---|---|---|
| Check 0 | 五个人工答案 | 计划建立在猜测上 |
| Check 1 | 语言/框架/构建/部署/数据描述符 | 技术栈判断错误 |
| Check 2 | `scc`/`cloc`、Python 3.8+、`lizard` | 度量降级、脚本不能跑 |
| Check 3a | 读 CI/构建定义、pinned 版本、依赖来源 | 迁移中途发现私有 feed/代码生成 |
| Check 3b | Level 1 单文件语法编译；Level 2 一个小项目 restore+build | 等价性被迫降级为录制 |
| Check 3c | 目标栈用临时项目实测 | 计划批准后一小时才失败 |
| Check 4 | 缺失 include/copybook、部署配置、DDL、二进制产物 | 图缺边、入口判断错误 |
| Check 5 | APM/日志、git 历史 | 风险排序变粗 |
| Check 6 | 范围边界（outbound/inbound） | 静默漏依赖、in-place 改动破坏外部消费者 |
| Check 7 | 源码防改权限规则 | 约定无强制力 |

### 2.3 Check 6 的爆炸半径

这是最容易漏、后果最重的一项：

- **outbound**：`legacy/<system>` 内部引用了外部源码。map 和 delta 目录只看 `legacy/<system>`，会静默漏掉这些依赖。
- **inbound**：外部引用了 `legacy/<system>` 内部节点。原地迁移会破坏每个外部消费者。

报告必须逐个列出共享节点，并说明 `brief` 必须为每个节点做显式过渡决策：

1. 保持新旧消费者都能构建（多目标/双发布）；
2. 扩大范围把消费者纳入；
3. 计划断裂时间。

### 2.4 Check 7 的诚实边界

权限规则只覆盖 Claude 的文件工具和它识别的 shell 命令（`sed`、`tee`、`> file`），**覆盖不到脚本自己打开文件**。所以：

- ✅ 有 deny 规则；
- ⚠️ 没有规则 / 符号链接目标未覆盖；
- 硬保证只能靠只读挂载或沙箱。

---

## 3. `modernize-assess`：评估

### 3.1 单系统

三个子代理并行：

1. `legacy-analyst` 结构域（5–12 个功能域 + Mermaid）；
2. `legacy-analyst` 技术债 Top10（file:line）；
3. `security-auditor` CWE 扫描（file:line + 严重度 + 凭据掩码）。

合成后写 `ASSESSMENT.md`：

- Executive Summary；
- System Inventory；
- Architecture at a Glance；
- Production Runtime Profile（有 APM/日志才有）；
- Technical Debt（Top10）；
- Security Findings（CWE）；
- Documentation Gaps（Top5）；
- Relative Scale（COCOMO 指数，明确不是工期/成本）；
- Recommended Pattern（Rehost / Replatform / Refactor / Rearchitect / Rebuild / Replace + 路由命令）。

### 3.2 组合评估

`--portfolio <parent>`：

- 每个系统一个 survey agent；
- workflow 在代码里统一算 COCOMO，保证同公式；
- 输出 `analysis/portfolio.html` 热力图；
- 禁止渲染人月/工期。

### 3.3 凭据处理

`ASSESSMENT.md` 会被分享/提交，所以：

1. 先确保 `analysis/.gitignore` 覆盖 `SECRETS.local.md` 和 `*.local.patch`；
2. git 仓库用 `git check-ignore -q` 验证；
3. 非 git 仓库（检查 `.svn`/`.hg`/`CVS`）拒绝 `--show-secrets`，写到 `~/.modernize/<system>/`；
4. 所有章节掩码，只有隔离文件可含原值。

---

## 4. `modernize-map`：结构地图

### 4.1 先复用，再自建

优先级：

1. `--graph <file>`：已有依赖导出（编译器索引、MSBuild/Roslyn、NDepend、jdeps、JSON/CSV/DOT/GraphML）；
2. 生态工具：`jdeps`、Maven/Gradle 报告、.NET project graph、`madge`/`dependency-cruiser`、`pydeps`、`go list -deps`、`cargo metadata`；
3. 自己写一次性脚本。

### 4.2 三条跨栈原则

1. **边存在两处**：源码直接调用 + 派发调用（配置表、路由表、DI、动态派发）；变量要对着配置解析后才允许标 unresolvable。
2. **代码到存储的关联通常在外部配置**（JCL DD、CICS CSD、SQL、ORM mapping）。
3. **入口点通常在部署配置里**；没有它每个顶层模块都像不可达。

### 4.3 死代码判定

只有在所有入口和边类型都入图后，才能说「无入边 = 死代码」。可能被以下方式命中的，必须记录为 observation：

- 反射；
- 字符串拼接类名；
- 约定式 DI；
- 动态路由。

### 4.4 大项目分块与描述

- >2000 文件或 50 万行 → 按域/目录分块，可断点续跑；
- 叶子描述默认 55–90 词；>40 节点先问；每个名字/数字必须能在 150 行源码包里找到；否则不写。

---

## 5. `modernize-extract-rules`：规则抽取

### 5.1 两种方法

| 方法 | 条件 | 形态 |
|---|---|---|
| A | Workflow 工具可用 | 分片 + 裁判 + P0 双审 + 去重 + DTO |
| B | 无 Workflow | 三个镜头子代理并行，合并后逐条读引用验证 |

### 5.2 Method A 的完整流程

1. `make_shards.py` 生成分片（topology 模块优先，否则目录树）；
2. 估算 agent 数；>12 分片必须弹窗确认；
3. 调用 `extract-rules` workflow；
4. 保存 `rules_result.json`；
5. `render_rules.py` 渲染 `BUSINESS_RULES.md` / `DATA_OBJECTS.md`。

### 5.3 分片规则

- 有 topology：一个 map module 一个分片；同域小模块（<300 LOC）合并；单分片 ≤25 文件 / 5000 LOC；
- 无 topology：按目录切；
- 跳过 vendor/generated/tests（除非 `--all`）；
- 源文件 <30 提示镜头模式；
- 0 分片 → 退出 1，不写文件。

### 5.4 规则粒度

官方在 workflow 里写了一段 `GRANULARITY`：

> 一条规则 = 一个业务决策/计算，不是一个分支/字段/行。共享同一决策的 case 合并进 `edgeCases`。跳过 plumbing。通常每 40–80 行真实逻辑一条规则。P0 只给少数「错了会毁掉系统目的」的规则；如果超过 1/4 是 P0，重新评级。

这段是防「模型无限切细规则导致永不收敛」的关键。

---

## 6. `modernize-review`：人工复核

### 6.1 只写台账，不改规则文件

`BUSINESS_RULES.md` 是 agent 产物；人的结论写 `RULE_REVIEWS.json`。这样：

- 规则文件可重生成；
- 人的结论可合并；
- 面板和 command 双写不冲突。

### 6.2 选择范围

| scope | 含义 |
|---|---|
| `flagged`（默认） | P0 且有疑似缺陷 / SME 问题 / 置信度非 High，或 brief 开放问题点名 |
| `p0` | 全部 P0 |
| `all` | 全部 |

### 6.3 提问方式

`AskUserQuestion`，最多 4 条/次；每题：

- header = 规则 id；
- question = 标题 + 一句话 + Given/When/Then + 引用行 + 疑似缺陷/SME 问题；
- options = Right / Wrong or not wanted / Not sure；
- 可自由输入备注。

### 6.4 下游

- `wrong` 不作为 oracle；
- P0 `discuss` 阻塞构建；
- brief 把未决规则列为开放问题并阻塞对应阶段。

---

## 7. `modernize-brief`：计划

### 7.1 输入

| 输入 | 必需性 | 作用 |
|---|---|---|
| `ASSESSMENT.md` | 必需 | 规模/风险/推荐模式 |
| `topology.json` | 必需 | 模块与 flow |
| `BUSINESS_RULES.md` | transform/reimagine 必需；uplift 可省 | 行为契约 |
| `RULE_REVIEWS.json` | 可选 | 人的裁决 |
| `INTENT.md` | 可选但强烈建议 | 目标真相源 |
| `PREFLIGHT.md` | 可选但强烈建议 | 五问 + 范围边界 |
| `DELTA_CATALOG.md` | uplift 必需 | 阶段顺序的前提 |

### 7.2 阶段排序

- 跨栈重写：strangler fig（低风险/低依赖优先）；
- 同栈升级：build-graph leaf-first，但有三个覆盖：
  1. 测试框架不支持目标 → 测试迁移是 Phase 1；
  2. 所有消费者共享的依赖大版本 → 独立横切阶段；
  3. 外部消费者的共享节点 → 显式决策。

### 7.3 计划完整性

门②检查的是**计划完整性**，不是计划好坏：

- 范围内每个模块都有归属（某单元 / 显式 out-of-scope）；
- 单元文件集 ≤10 且不相交；
- 每条 P0 规则有落点；
- `OPTIMIZATION.md` 每条有处置；
- 契约以 spec 为准，不在 PLAN 另起一套。

---

## 8. `modernize-transform`：单模块重写

### 8.1 前置

| 条件 | 行为 |
|---|---|
| 目标栈运行时/包管理/测试框架不响应 | 停，给安装命令 |
| 旧栈不能编译 | 不阻塞；等价性降级为录制轨迹 |
| brief 存在 | 范围/入口/出口判据有约束力 |
| 入口判据未满足 | 先满足，不许绕 |
| 无 phase 覆盖该模块 | 停，问属于哪个阶段 |

### 8.2 五步

1. **刻画测试**：`test-engineer` 从源码推导每个可观察行为；测试名/注释带 `RULE-NNN`；展示测试并等确认。
2. **地道实现**：从规格写目标栈工程师会写的代码，不镜像旧结构。
3. **证明**：
   - 跑测试并展示；
   - 统计执行数，0 不算；
   - canary 改一行 → 必须有测试变红；
   - 旧系统能跑时，同输入对比，`compare.py` 判决。
4. **Notes**：映射表、故意偏差、未迁移内容、canary 结果、执行数、并排 diff。
5. **架构审查**：`architecture-critic`，HIGH 必修。

### 8.3 关键约束

- 只运行本模块测试；Step 4 前跑一次全量；
- 对比测试缺 oracle 必须 **fail，不是 skip**；
- 只能在本地/用户指定测试环境录制基线；
- 记录响应里的 token/password/cookie 必须替换成固定假值。

---

## 9. `modernize-uplift`：同栈升级

### 9.1 七个步骤

0. 工具链与版本钉死；
1. 工作副本与项目图；
2. 计划门；
3. Delta 目录；
4. 双目标测试架；
5. 迁移：pilot + fan-out；
6. 双跑对比；
7. `UPLIFT_NOTES.md`。

### 9.2 版本对与跳板

- 版本模糊（".NET" 无数字）→ 停，问；
- 跨多个大版本或同时升级 JDK + 框架 → 拆成可独立构建的跳板，每个跳板是一个 pilot。

### 9.3 工作副本

```bash
rsync -a --exclude .git legacy/<system>/ modernized/<system>-uplifted/
cd modernized/<system>-uplifted && git init && git add -A && git commit -m "..."
```

- 源仓库不动；
- 副本有自己的 git 历史，可 review diff；
- 凭据类文件（keystore、`*.pem`、`.env*`、`*prod*`）不进首个提交，列入 notes 由人决定。

### 9.4 Pilot 的硬要求

- 选**最高爆炸半径的中等复杂度单元**，不是最简单的；
- 必须产出两样：
  1. 把意外补进 delta 目录；
  2. 写 `PLAYBOOK.md`。
- **pilot 后停下来等批准**，再 fan-out。

### 9.5 Fan-out 的熔断

- 依赖感知批次（默认 4，逐批 ×2/×4，上限 16）；
- 每批构建成功率低于 2/3 → 停；
- 本批没有任何单元能跑构建 → 停（环境问题，不是 playbook 问题）；
- 返回 `remainingUnits` / `failedUnits` / `blockedUnits` 三个可重传列表。

### 9.6 何时不该用

如果 delta 目录显示目标版本迫使大部分代码改变（AngularJS→Angular、Python 2→3 带 C 扩展、WebForms），这是重写，不是升级。信号是 `totalTouchedSites` 相对代码库规模。

---

## 10. `modernize-reimagine`：重建

### 10.1 两处人工检查点

1. 规格摘要后：问哪些能力是 P0，哪些可以砍；
2. 架构设计 + critic 后：批准前不 scaffold。

### 10.2 Phase A 规格挖掘

复用已有产物，只对缺失输入派 agent：

- `business-rules-extractor`（若无规则）；
- `legacy-analyst` 外部接口清单；
- `legacy-analyst` 领域实体 + ER 图。

写 `AI_NATIVE_SPEC.md`：能力、领域模型、接口契约、非功能需求、行为契约。

### 10.3 Phase C 架构

- C4 Container；
- 服务边界 + 理由（哪些规则/实体住在哪）；
- 技术选型 + 一行理由；
- 数据迁移方案；
- `architecture-critic` 审过度设计/漏需求/扩展风险/更简方案。

### 10.4 Phase E scaffold

每个服务只写自己目录；每个行为契约规则有可执行验收测试，未实现标 expected-failure + 规则 ID。

---

## 11. `modernize-verify`：证明

### 11.1 核心原则

> 构建阶段留下的是声明；verify 重新做一遍。判决由脚本计算。

### 11.2 五个步骤

1. 确认哪些模块已建；
2. `trace_rules.py` 追规则到测试；
3. 从干净状态重跑测试 + canary；
4. 重新判决开发用例 + ≥10 个发明输入；
5. 写 `test-runs.json`，跑 `proof_pack.py`，展示判决。

### 11.3 重跑的细节

- 删除构建输出与 runner 缓存；
- 保留 JUnit XML 或原始日志；
- 只有 XML 能逐条列出测试，所以只有 XML 能证明规则真的跑了；
- canary 必须在 scratch 副本里做；
- uplift 另跑 `baseline_diff.py`。

### 11.4 发明输入

- ≥10 个；
- 边界（0、阈值两侧、最大）、空、巨大、异常顺序；
- 畸形记录只在 intent 明确要求「包括怪癖」时才试；
- 旧系统拒绝的输入列入 `leftOut`，不删；
- 每个输入要有非空输出，且不能与任何开发用例输出相同。

### 11.5 不能做的事

- 改旧代码；
- 手改被测代码/测试/输出/结果；
- 替人批准差异；
- 替人签收；
- 软化原因或改判决。

---

## 12. `modernize-harden`：安全

### 12.1 执行顺序

1. 凭据隔离（先验证 gitignore）；
2. 扫描（workflow 或子代理）；
3. 三元分类（发现 / 凭据 / 覆盖缺口）；
4. 修复杂 shareable patch + local patch；
5. 补丁复审（3 轮上限）；
6. 应用由人做。

### 12.2 覆盖缺口

- `deadFinders`：某类 finder 没返回，等于没人扫；
- `unverified`：发现没有被反驳者判过；
- 报告必须显式写「未扫描」/「未判定」，否则会被读成扫干净。

### 12.3 双补丁

- `security_remediation.patch`：可共享；凭据类只留注释占位；
- `security_remediation.local.patch`：gitignore；真正删凭据的 hunk。

原因：删除凭据的 diff 会在 `-` 行和上下文行里包含原始值。

---

## 13. `modernize-status`：查询

纯读，四个部分：

1. Inventory（每个 stage 的产物 + mtime）；
2. Stale（brief 比评估/拓扑/规则旧、topology.html 比 topology.json 旧等）；
3. Secrets hygiene（gitignore 覆盖、是否 tracked、是否进过历史）；
4. Verdict（Where / Stale / Next command）。

**未 verify 且未签署的模块永远不算完成**：verify 排在构建下一个模块之前。

---

## 14. Command 层的设计模式

| 模式 | 例子 |
|---|---|
| 前门只问一次 | `modernize` 写 INTENT，后续全部读它 |
| 每个命令结束给下一条 | 统一句式「The next step is ...」 |
| 门控写死 | brief 展示后停；transform 计划后停；uplift pilot 后停 |
| 输入缺失先停 | 缺规则/拓扑/评估就停，不猜 |
| 只读旧代码 | 每个命令开头声明；preflight 检查强制 |
| 证据落盘 | 每个命令都有明确输出路径 |
| 失败降级明说 | 旧系统不能跑 → 录制轨迹；Python 缺失 → 一行说明继续 |
| 不替人决定 | 六个人工点 |

---

## 15. 继续阅读

- Agent 角色怎么分工 → [04-agents.md](04-agents.md)
- 大规模并行怎么做 → [05-workflows.md](05-workflows.md)
- 判决怎么算 → [06-proof-system.md](06-proof-system.md)
- 运行时面板怎么观测 → [08-hooks-and-pane.md](08-hooks-and-pane.md)