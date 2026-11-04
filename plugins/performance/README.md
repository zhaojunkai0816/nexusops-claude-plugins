# performance 插件

性能**量化验证**插件：把「性能达标」从口头结论变成可复现、可门禁、可比基线的测试资产。跨项目通用（规则真相源在本插件 skill，不读项目本地 rules）。

本插件只放**跨栈通用**的两块；栈专项取证分布在对应栈插件，避免加载无关语言内容：

| 能力 | 位置 | 管什么 |
| --- | --- | --- |
| 接口/服务负载测试 | 本插件 `performance-testing` | k6 场景、场景分层、环境与数据三要素、判定口径、基线对比 |
| 前端性能验证 | 本插件 `web-performance-testing` | Lighthouse CI、bundle 体积、Web Vitals、React Profiler / Vue DevTools |
| Java 微基准 / JVM 取证 | `java:java-performance-testing` | JMH、async-profiler、arthas、GC/线程 |
| Python profiling / 内存 | `python:python-performance-testing` | cProfile、py-spy、tracemalloc、查询次数 |
| SQL 执行计划 / 索引 | `db:db-performance-testing` | EXPLAIN、慢查询、索引命中 |

## 组成

- **skills/performance-testing**（hidden）：k6 负载测试与通用判定——场景分层、场景脚本模板、运行方式、环境与数据纪律、什么算过、报告与产物、失败处理。
- **skills/web-performance-testing**（hidden）：前端指标门——Lighthouse CI、bundle 体积、Core Web Vitals 实验室/真实用户分工、React/Vue 运行时取证。
- **skills/performance-testing/scripts/compare_baseline.py**：两次 k6 summary 对比，退化超阈值退出码 1，直接接 CI。

## 工具选型

| 层 | 工具 | 说明 |
| --- | --- | --- |
| 接口/服务负载 | **k6** | 脚本即代码进 git、thresholds 超阈值退出码 99、单二进制/一行 Docker 可跑 |
| 前端 | **Lighthouse CI** + bundle 体积 | LCP/CLS/TBT 与包体积进 CI |
| Java 微基准 | **JMH** | 预热、死码消除、黑盒消费 |
| Python profiling | **cProfile / py-spy / tracemalloc** | 函数耗时、在线采样、内存增长 |
| 数据库 | **EXPLAIN / 慢查询日志** | 执行计划与索引命中 |

**不用 JMeter**：`.jmx` 是 GUI 产出的 XML，评审 diff 不可读、维护靠 GUI 点选、CI 依赖重、知识留在个人手里。需要替代时优先 k6；团队明确偏好时可用 Gatling（Scala DSL）或 Locust（Python），并在项目 `performance/README.md` 写明理由。

## 落地形态（项目侧）

```
performance/
├── scenarios/     # 一场景一文件
├── lib/           # 登录、数据准备、公共断言
├── baselines/     # 基线 summary JSON
├── results/       # 本次结果（可 gitignore / CI artifact）
└── README.md      # 环境、数据量、运行命令、目标来源
```

- 运行：`k6 run performance/scenarios/<scene>.js`；未装 k6 用 `docker run --rm -i -v "$PWD:/work" -w /work grafana/k6 run ...`。
- 基线对比：`python3 <skill目录>/scripts/compare_baseline.py <baseline>.json <current>.json --max-regression 10`。
- 退出码：k6 `0` 通过 / `99` 阈值失败；对比脚本 `0` 无退化 / `1` 退化 / `2` 输入不可用。

## 分工

- 本插件管**接口负载**与**前端指标**的量化验证。
- 栈内取证（JMH/JVM、Python profiling、SQL 执行计划）在对应栈插件，按触达面加载。
- 编码层怎么写才快归各栈性能 coding skill：`java:java-performance-coding` / `vue:vue-performance` / `vercel-react-best-practices:react-best-practices` / `python:python-data-access`（N+1/分页）等。
- 浏览器底层调试归 `chrome-devtools-mcp`；JVM 调优/GC 参数与架构级扩容不归本插件。

## 依赖

- k6（`brew install k6` 或 Docker 镜像 `grafana/k6`）。
- Lighthouse CI：`npm i -D @lhci/cli`。
- 对比脚本：Python 3 标准库，无第三方依赖。
- 栈专项工具见对应插件 README。
