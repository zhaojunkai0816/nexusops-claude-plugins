---
description: "性能测量与门禁执行公共入口（手动触发，覆盖接口负载 / 前端指标 / 语言级基准 / 数据库查询）。主会话当执行负责人：确认目标与授权 → 预检工具与环境 → 按层组测量矩阵（k6 smoke/load/stress/spike/soak、Lighthouse/bundle、JMH/benchstat、EXPLAIN）→ 委派 performance-tester 跑负载、主会话跑前端门禁与语言级测量 → 可判定层按目标或基线判定，测量与取证层只出证据不宣告通过 → 出三要素报告。不许压生产、不伪造数据、不改业务代码。当用户要「跑性能测试、压测、负载测试、并发测试、QPS/P95 验证、容量评估、性能基线、前端 Lighthouse 门、bundle 体积门、JMH 基准、benchstat、性能回归」时使用。"
argument-hint: "<测试范围，如：订单接口 / 首页；可省略，默认按分析报告与 spec 热点>"
allowed-tools: Agent, Skill, Read, Write, Glob, Grep, Bash, TodoWrite, AskUserQuestion
---

# /performance:test —— 性能测试与测量

> 本命令跑在主会话：你当执行负责人，接口负载由 `performance:performance-tester` 在独立会话执行；你负责目标与授权、矩阵编排、前端门禁与语言级测量、判定与报告。只测不改业务代码。

**进度跟踪**：开工先用 TodoWrite 按下方各步建任务清单，进入某步置 in_progress、完成置 completed。

**交互约定**：开工先报预估量与耗时（负载场景、Lighthouse 次数、基准/剖析轮次）；目标或环境不确定先 AskUserQuestion；收尾必给「下一步精确命令」。

## 定位与边界

- 做：按层执行性能测量与门禁判定：接口负载与前端指标门可判达标；语言级基准与数据库执行计划只出测量与证据，不宣告通过。建基线、做退化对比、出三要素报告。
- 不做：只做诊断找瓶颈（归 `/performance:analyze`）；改业务代码优化（归各栈开发角色）；功能测试补全（归 `/autotest:gaps`）；未授权压生产。
- 公共入口：四层可按范围选测；用户只点名一层时明确其余层「本轮未测 + 原因」，不默认通过。

## 第 0 步：目标与授权

1. 解析 `$ARGUMENTS`：目标链路/页面/接口/服务；没说就优先取 `/performance:analyze` 报告的待验证清单，其次 spec 性能节与交付「待专项验证」。
2. 明确判定依据：有目标按目标；无目标有基线按退化 ≤10%；两者都无则本轮定位为「基线建立」，不宣告通过。
3. 确认环境：非生产；共享环境先确认不影响他人并告知相关方；压测窗口与数据隔离写清。
4. 读项目上下文与构建配置；`project.local.yaml` 的机器私有值用 `nexusops-plugins env` 取，不解析 YAML、不猜凭据。
5. 目标有歧义或多个候选场景 → AskUserQuestion 一次问清；用户说「都测」就按分层矩阵全跑。

## 第 1 步：加载方法论（MANDATORY）

用 Skill 工具加载：

- `performance:performance-testing`：场景分层、三要素、判定口径、报告模板。
- `performance:k6-performance-testing`：接口负载的 executor、阈值、运行与基线对比。

前端与语言级专项 skill 在执行对应层时加载，不提前堆。

## 第 2 步：预检（缺失如实报，不静默降级）

| 层 | 检查 | 缺失处理 |
| --- | --- | --- |
| 接口负载 | `command -v k6` 或 `docker run --rm grafana/k6 version` | 记 `SKIP(工具缺失)` + 安装方向（`brew install k6`） |
| 前端指标 | `node` + `npx @lhci/cli --version` 或项目 devDeps；本机 Chrome | 记 `SKIP`；不拿单次截图冒充 |
| Java 基准 | `java` / `mvn`；JMH 依赖 | 记 `SKIP` 或改用已有基准 |
| Python 基准 | `uv` / `python`；项目基准或 pytest-benchmark | 记 `SKIP` |
| Go 基准 | `go`；`go test -bench` 内置 | 记 `SKIP` |
| 数据库 | 只读账号 + 客户端 | 记 `SKIP`，不写库 |

工具不可用、环境起不来、数据造不出 → 该层标「未做性能验证 + 原因 + 建议」，不用空跑或估算替代。

## 第 3 步：组测量矩阵

| 层 | 测量/门禁 | 工具 | 判定口径 |
| --- | --- | --- | --- |
| 接口/服务 | smoke → load →（按需）stress/spike/soak | k6 | thresholds + 基线退化 ≤10%（可判通过） |
| 前端 | Lighthouse ≥3 次取中位数、bundle 体积门 | `@lhci/cli` / size-limit | 目标或公开阈值 + 基线（可判通过） |
| 语言运行时 | JMH / benchstat 同环境前后对比 | 对应栈基准工具 | 差值与显著性；只出测量结论，不判通过 |
| 数据库 | EXPLAIN / 慢查询 | 数据库客户端 | 执行计划、索引命中、扫描行数；只出证据，不判通过 |
| 跨层 | 前端慢是否由接口/SQL 引起 | 各层证据对齐 | 有链路证据才归因，不臆测 |

- 先 smoke 再 load；脚本没跑通不进入负载。
- 同一矩阵内固定环境、数据量、版本；任一变化 = 新基线。
- 负载测试与前端/基准测试避免同时跑，防止互相抢资源。
- pprof / cProfile / 火焰图这类热点取证不在本命令判定范围；需要定位瓶颈转 `/performance:analyze`。

## 第 4 步：执行

- 接口负载：用 Agent 工具调 `performance:performance-tester`。任务书含压测仓/场景、目标与阈值、环境与数据三要素、场景类型与时长、期望产出（summary JSON 路径 + k6 退出码 + 三要素）。它只改压测仓，不改业务代码。
- 前端指标：主会话加载 `web:web-performance-testing`，按项目实际框架补 `vue:vue-performance` 或 `vercel-react-best-practices:react-best-practices`；跑 Lighthouse 3 次取中位数、bundle 体积，记录构建版本、设备/网络档位。
- 语言运行时：主会话加载 `java:java-performance-profiling` / `python:python-performance-profiling` / `go:go-performance-profiling`，只跑基准对比；需要热点定位转 `/performance:analyze`。优先跑项目已有基准；需要新增基准时只写测试作用域（Java `src/test/java`、Python `benchmarks/`、Go `*_test.go` + build tag），不碰业务代码。
- 数据库：主会话加载 `db:db-performance-profiling`；用代表性数据跑 EXPLAIN/慢查询，只读账号，只出执行计划证据。
- 其他语言：按该语言标准 profiler/benchmark 取证；无专项 skill 时标明工具与限制。

每层执行后立刻记三要素与原始产物路径，不事后补。

## 第 5 步：判定

- 可判定层：接口按 P95/P99、错误率、吞吐达标；前端按 Lighthouse/bundle 指标门。
- 测量与取证层：语言级基准只报同环境前后差值与显著性；SQL 只报执行计划与扫描量。两者都不进入「通过/不通过」，需要热点定位转 `/performance:analyze`。
- 无目标有基线：退化 ≤10% 为通过；超过即退化，给证据。
- 无目标无基线：本轮只建基线，写「基线建立」，不宣告通过。
- 环境不可比、工具不可用：不做横向结论，如实标原因。
- 不把多场景 P95 再平均，不把前端单次结果当门禁，不把工具瓶颈当服务瓶颈。

## 第 6 步：报告与落点

先写 3–5 行人话摘要：可判定层能不能过、测量层看到了什么、下一步；再写目标与依据 → 环境与数据 → 分层结果表 → 瓶颈与证据 → 覆盖缺口。用户可见文本不出现内部代号。

落盘：

- 报告 `.claude/reports/performance/test-<YYYYMMDD>-<slug>/REPORT.md`；原始证据放同目录 `evidence/`。
- 首次落盘补 `.claude/reports/.gitignore`（`*` + `!.gitignore`），报告默认不入库。
- 长期基线 summary JSON 进压测仓 `baselines/`（随仓库走）；本次运行结果进 `results/`（不进 git）。
- 一次性的压测数据不进知识库；稳定容量结论交项目架构/容量文档。

## 收尾

给「下一步精确命令」，可直接粘贴：

- 有瓶颈需定位 → `/performance:analyze <范围>`。
- 需改代码 → `superteam:java-developer` / `superteam:python-developer` / `superteam:go-developer` / `superteam:react-developer` / `superteam:vue-developer`。
- 需定容量或架构 → `superteam:architect`。
- 复跑本场景 → `/performance:test <范围>`。

## 红线

- 禁未授权压生产、压共享环境不打招呼。
- 禁伪造数据、拿估算或空跑冒充实测。
- 禁结论缺环境、数据量、场景三要素。
- 禁无目标无基线就宣告「性能通过」。
- 禁把基准、profiling 或执行计划当门禁结论宣告通过。
- 禁只测一层就代表整体通过。
- 禁为跑测试改业务代码。
