# performance 插件

性能**量化验证**插件：把「性能达标」从口头结论变成可复现、可门禁、可比基线的测试资产。跨项目通用（规则真相源在本插件 skill，不读项目本地 rules）。

## 两个公共入口

两个入口都覆盖**前端 / 后端接口 / 语言运行时 / 数据库**四层；只点名一层时，其余层在报告里标「未覆盖 + 原因」。

| 入口 | 什么时候用 | 产出 |
| --- | --- | --- |
| `/performance:analyze` | 不知道慢在哪、要先定位瓶颈与热点 | 分层诊断报告 + 跨层链路 + 待验证测试清单 |
| `/performance:test` | 已知要测什么、要跑门禁或建基线 | 三要素报告 + 门禁/基线结论 |

分析只读取证、不改码、不跑负载压测；测试执行可判定层按目标或基线判定，基准与执行计划只出测量与证据。编码层「怎么写才快」仍归各栈性能 coding skill。

## 能力分布

本插件放**跨栈通用**的这几块；栈专项取证分布在对应栈插件，避免加载无关语言内容：

| 能力 | 位置 | 管什么 |
| --- | --- | --- |
| 性能分析入口 | 本插件 `commands/analyze.md` | 前端、接口、语言运行时、数据库分层诊断；派只读分析员取证，汇总瓶颈与待验证清单 |
| 性能测试入口 | 本插件 `commands/test.md` | 按层组测量矩阵：k6 负载与 Lighthouse/bundle 判达标；JMH/benchstat、EXPLAIN 只出测量与证据 |
| 分层分析执行 | 本插件 `performance-analyst` agent | 按层加载专项 skill，产出证据化发现、跨层链路与待验证清单；只读不写码 |
| 性能测试项目结构 | 本插件 `performance-testing` | 独立压测仓标准形态：目录职责、场景组织、基线与结果归档、CI 接入纪律 |
| 性能测试理论 | 本插件 `performance-testing` | 指标口径、开环/闭环负载模型、Little's Law、容量拐点、基线与 SLO |
| 接口/服务负载测试 | 本插件 `performance-testing` | 场景分层、环境与数据三要素、判定口径、基线对比、报告 |
| k6 实现与场景模式 | 本插件 `k6-performance-testing` | executor 选型、通用场景模式库、thresholds/自定义指标、生命周期、运行与 CI、常见陷阱 |
| 性能测试执行 | 本插件 `performance-tester` agent | 写场景、跑 smoke/load/stress/soak、建基线、出三要素报告 |
| Java 微基准 / JVM 取证 | `java:java-performance-profiling` | JMH、async-profiler、arthas、GC/线程 |
| Python profiling / 内存 | `python:python-performance-profiling` | cProfile、py-spy、tracemalloc、查询次数 |
| Go pprof / bench | `go:go-performance-profiling` | pprof、benchstat、trace、逃逸分析 |
| SQL 执行计划 / 索引 | `db:db-performance-profiling` | EXPLAIN、慢查询、索引命中 |

前端加载/运行时指标（Lighthouse CI、bundle 体积、Web Vitals、React Profiler / Vue DevTools）的方法论归 `web:web-performance-testing`，由 `/performance:analyze` 与 `/performance:test` 按层调用，不在本插件重复。

## 何时跑（专项）

- **发布前 / 里程碑**：`/performance:test` 对核心链路跑 load/soak，与基线对比，防止跨迭代退化。
- **热点变更**：spec 性能节标记为热点的链路发生变更时，先 `/performance:analyze` 定位，再 `/performance:test` 量化验证。
- **容量评估**：新业务或量级变化时 `/performance:test` 做 stress/spike，找容量拐点。
- **说不清慢在哪**：先 `/performance:analyze` 做前端、接口、语言运行时、数据库分层诊断，产出的待验证清单直接喂给 `/performance:test`。

输入依据来自需求 / 技术 spec 的性能目标节（目标 + 环境 + 数据量/并发 + 场景三要素）；交付说明里的「待专项验证」项是排队来源。

## 组成

- **commands/analyze**（`/performance:analyze`）：性能分析公共入口——盘点技术栈与性能依据、按层派只读分析员、汇总分层瓶颈与待验证清单、落诊断报告。
- **commands/test**（`/performance:test`）：性能测量与门禁执行公共入口——按层组测量矩阵、委派负载执行、主会话跑前端门禁与语言级测量、可判定层按目标/基线判定、取证层只落证据。
- **agents/performance-analyst**：性能分析员（只读）——按层加载前端、接口、语言运行时、数据库专项 skill，产出证据化发现、跨层链路与待验证清单。
- **skills/performance-testing**（hidden）：通用性能测试方法论——性能测试项目结构（独立压测仓标准形态）、性能测试理论（指标口径/负载模型/容量判定）、场景分层、环境与数据纪律、什么算过、报告与产物、失败处理。
- **skills/performance-testing/references/performance-theory.md**：理论参考——四个基本量与分位口径、开环/闭环与 coordinated omission、Little's Law 与容量推算、拐点识别与 USE 定位、基线实验方法、SLO、常见误区、数字自洽清单。
- **skills/k6-performance-testing**（hidden）：k6 实现专项——executor 选型（开环/闭环）、通用场景模式库（只读/登录/写操作/混合链路/数据驱动/上传下载/尖峰/长稳）、thresholds 与自定义指标、生命周期、运行与 CI、常见陷阱；`scripts/compare_baseline.py` 做两次 summary 的退化对比（无第三方依赖）。
- **skills/k6-performance-testing/references/scenario-patterns.md**：通用场景模式代码骨架与要点。
- **skills/k6-performance-testing/references/k6-api-and-pitfalls.md**：executor 参数、options 优先级、HTTP 参数、指标与阈值语法、调试、陷阱与修法。
- **agents/performance-tester**：性能测试执行者——由 `/performance:test` 委派，在压测仓写场景、跑压测、建基线、做退化对比、出报告。

## 工具选型

| 层 | 工具 | 说明 |
| --- | --- | --- |
| 接口/服务负载 | **k6** | 脚本即代码进 git、thresholds 超阈值退出码 99、单二进制/一行 Docker 可跑 |
| Java 微基准 | **JMH** | 预热、死码消除、黑盒消费 |
| Python profiling | **cProfile / py-spy / tracemalloc** | 函数耗时、在线采样、内存增长 |
| 数据库 | **EXPLAIN / 慢查询日志** | 执行计划与索引命中 |

**不用 JMeter**：`.jmx` 是 GUI 产出的 XML，评审 diff 不可读、维护靠 GUI 点选、CI 依赖重、知识留在个人手里。需要替代时优先 k6；团队明确偏好时可用 Gatling（Scala DSL）或 Locust（Python），并在项目 `performance/README.md` 写明理由。

## 项目结构标准（独立压测仓）

压测代码默认进**独立压测仓**（跨服务场景、独立 CI 节奏、权限与数据隔离）；被测服务就在本仓、要跟业务代码一起评审时，放服务仓 `performance/` 目录。两种形态目录一致。

```
<压测仓>/
├── scenarios/     # 一场景一文件，只放 options 与业务流程
├── lib/           # env 校验、登录、公共断言、共享数据
├── data/          # 可选：测试数据与准备/清理脚本
├── baselines/     # 基线 summary JSON（进 git）
├── results/       # 本次结果（gitignore / CI artifact）
├── scripts/       # 数据生成、报告转换、基线对比
├── .env.example   # 环境变量模板（真实凭据只进本地 .env）
├── Makefile       # smoke / load / baseline / compare / docker-*
└── README.md      # 目标来源、环境与数据量、运行命令、判定口径
```

- 运行：`make smoke` / `make load`；未装 k6 用 Docker（`make docker-smoke`）。
- 基线对比：`python3 scripts/compare_baseline.py <baseline>.json <current>.json --max-regression 10`。
- 退出码：k6 `0` 通过 / `99` 阈值失败；对比脚本 `0` 无退化 / `1` 退化 / `2` 输入不可用。
- 详细结构纪律见 `performance-testing`「性能测试项目结构（独立压测仓）」；理论推导见 `references/performance-theory.md`；k6 场景写法与模式库见 `k6-performance-testing`。

## 分工

- 本插件两个入口管**跨层诊断与量化验证**：`/performance:analyze` 定位前端、接口、语言运行时、数据库的瓶颈；`/performance:test` 执行对应层测量与门禁判定。k6 场景实现细节归 `k6-performance-testing`，通用判定与报告归 `performance-testing`。
- 前端指标（Lighthouse CI / bundle / Web Vitals / Profiler）的方法论归 `web:web-performance-testing`，由两个入口按层调用；判定口径与产物落点仍以 `performance:performance-testing` 为真相源。
- 栈内取证（JMH/JVM、Python profiling、Go pprof、SQL 执行计划）在对应栈插件，由两个入口按层加载。
- 编码层怎么写才快归各栈性能 coding skill：`java:java-coding-style`（性能编码纪律）/ `vue:vue-performance` / `vercel-react-best-practices:react-best-practices` / `python:python-data-access`（N+1/分页）等。
- 浏览器底层调试归 `chrome-devtools-mcp`；JVM 调优/GC 参数与架构级扩容不归本插件。

## 依赖

- 接口负载：k6（`brew install k6` 或 Docker 镜像 `grafana/k6`）。
- 前端指标：Node + 本机 Chrome；`@lhci/cli` / `size-limit` 装项目 devDeps。
- 语言运行时：JMH（项目依赖）、async-profiler / arthas、py-spy、Go pprof 内置。
- 数据库：只读账号 + 对应数据库客户端。
- 对比脚本：Python 3 标准库，无第三方依赖。
- 栈专项工具见对应插件 README；前端 Lighthouse CI / bundle 工具见 `web` 插件 README。
