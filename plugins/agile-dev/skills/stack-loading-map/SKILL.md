---
name: stack-loading-map
description: 节点×栈的 skill 加载清单：进入架构/实现/编码/测试节点时，Java、Python、Go、React、Vue 各栈分别加载哪些方法论 skill、哪些核心必载、哪些按批次条件按需加载，含栈判定与加载纪律。当进入编码或测试节点、需要确认该加载哪些栈 skill 时使用。不要用于：skill 内容本身的方法论（按清单加载对应 skill）、需求设计与产品流程。
user-invocable: false
---

# 节点 × 栈 skill 加载表

按节点、按栈加载，**不一次性全载**。核心必载未加载不开始写码；按需 skill 命中触发才加载。

## 一、栈判定（项目根特征）

| 栈 | 特征 |
| --- | --- |
| Java | `pom.xml` / `build.gradle(.kts)` |
| Python | `pyproject.toml` / `requirements*.txt` / `alembic.ini` |
| Go | `go.mod` / `go.work` |
| React | `package.json` dependencies 含 `react` |
| Vue | `package.json` dependencies 含 `vue` |

前后端同仓按改动面分别加载两套；改动不涉某栈则跳过该栈。栈内细节（UI 库/样式方案/ORM/分层/构建框架）由运行时 Grep 项目现状确认，不假设某套。

## 二、通用（任意节点）

- `code-review-graph:code-review-graph` —— 图谱查询使用手册。找定义/调用关系/影响面时加载；CRG MCP 工具是 deferred，先 ToolSearch 载入（`select:mcp__code-review-graph__<工具名>`）再调，显式传 `repo_root`。
- `tdd:tdd-method` —— 实现节点按批次加载：核心逻辑/修 bug 必 test-first（红-绿-重构）；胶水/CRUD/样式/纯展示可 code-first（事后补测试）。
- `code-quality:quality-metrics` + `nexusops-rules metrics gate` —— 交付前质量硬门（CRAP < 10 / 重复 < 0.8；`--mutation` 要求幸存 0）：先按 skill 生成 `.metrics/` 快照，再跑 gate；不过即返工，无证据豁免不算过（命令版本 ≥ 2.2.0）。

## 三、架构节点

目标：定改动落位、契约、数据模型；不产正式 spec。

- **Java**：`java:ddd-code-style`（分层落位与包结构，必载）；涉新增/改接口契约加载 `java:java-api-design`；涉表结构/迁移加载 `db:db-design-migration`（已收录，未装按项目既有迁移约定）。
- **Python**：`python:python-coding-method`（分层落位）；涉接口契约加载 `python:python-api-design`；涉表结构/迁移加载 `db:db-design-migration`。
- **Go**：`go:go-coding-method`（包边界与项目形态）；涉 HTTP 契约加载 `go:go-api-design`；涉 gRPC 加载 `go:go-grpc`；涉表结构/迁移加载 `db:db-design-migration`。
- **React**：`react:react-coding-method`（目录组织与组件边界）。
- **Vue**：`vue:vue-coding-method`（目录与组件边界）；涉状态设计加载 `vue:vue-state-management`。

## 四、实现节点（Java）

核心必载：
- `java:java-coding-style`
- `java:ddd-code-style`

按需（命中即载）：
- `java:java-validation` —— 写/改参数校验
- `java:java-logging` —— 写/改日志
- `java:java-error-handling` —— 新增/改错误码、抛业务异常、改全局异常处理器
- `java:java-api-design` —— 新增/改 Controller 接口
- `java:java-api-doc` —— 凡落接口层（Controller / Request / Vo）即载，不等用户提「文档/swagger」
- `java:mybatis` —— 数据库落地批次
- `java:java-performance-coding` —— 性能影响评估判定为「有」的批次必载
- `java:java-concurrency-guard` —— 涉并发/线程池/共享状态
- `java:java-sensitive-data` —— 涉敏感数据读写/输出
- `security:secure-coding-method` —— 认证/授权/输入处理/文件上传/外部调用
- `devops:docker` —— 写/改 Dockerfile、docker-compose、`.dockerignore`

## 四、实现节点（Python）

仅 FastAPI 栈；Django/Flask 如实标注不覆盖，按项目既有约定实现。

核心必载：
- `python:python-coding-method`
- `python:python-quality-gates`

按需（命中即载）：
- `python:python-api-design` —— 接口层批次
- `python:python-data-access` —— 数据库落地批次
- `python:python-async-runtime` —— 异步路径、外部 HTTP/缓存调用、并发/后台任务
- `python:python-observability` —— 日志/追踪/指标改动
- `python:python-testing` —— 写/改测试批次（与 `tdd:tdd-method` 配合）
- `security:secure-coding-method` —— 涉安全面
- `devops:docker` —— 涉容器资产

## 四、实现节点（Go）

核心必载：
- `go:go-coding-method`
- `go:go-quality-gates`

按需（命中即载）：
- `go:go-api-design` —— 写/改 HTTP handler、路由、中间件、错误响应、分页、WebSocket、优雅停机
- `go:go-grpc` —— 写/改 proto、gRPC service、拦截器、流式、grpc-gateway
- `go:go-data-access` —— 数据库落地批次（sqlc/pgx/事务/迁移）
- `go:go-concurrency` —— 新起 goroutine、worker pool、channel、共享状态、后台任务
- `go:go-error-handling` —— 新增/改错误体系、错误映射、panic/recover 边界
- `go:go-testing` —— 写/改 Go 测试批次（与 `tdd:tdd-method` 配合）
- `go:go-observability` —— 日志/指标/health/readiness 改动
- `go:go-cli-worker` —— 写/改 CLI、daemon、worker、cron、backfill
- `go:go-performance-testing` —— 性能影响评估判定为「有」且需 pprof/bench 取证
- `security:secure-coding-method` —— 认证/授权/输入处理/文件上传/外部调用
- `devops:docker` —— 写/改 Dockerfile、docker-compose、`.dockerignore`

## 四、实现节点（React）

核心必载：
- `react:react-coding-method`

按需（命中即载）：
- `vercel-composition-patterns:composition-patterns` —— 拆复杂组件（已收录；未装按既有模式写、不报错）
- `vercel-react-best-practices:react-best-practices` —— 性能影响评估判定为「有」的批次必载（已收录；未装按通用性能方法处理并如实标注）
- `antd:antd` —— Grep 确认项目用 antd
- `web:web-unit-test` —— 写组件/单元测试批次（组件逻辑、hooks、schema、覆盖率、分层判定）
- `autotest:playwright-ui-autotest` —— 写 UI 测试批次（场景设计 + 工程结构 + 落码）
- `chrome-devtools-mcp:chrome-devtools` —— 需真实浏览器取证（已装则调）
- `lucide-icons:lucide-icons` —— 需图标资产（已装则调）
- `security:frontend-anti-tamper` —— 涉反调试/反爬防护
- `devops:docker` —— 涉容器资产
- `frontend-design:frontend-design` 或 `ui-ux-pro-max:ui-ux-pro-max` —— 需新界面/视觉风格决策时（可选）

## 四、实现节点（Vue）

核心必载：
- `vue:vue-coding-method`

按需（命中即载）：
- `vue:vue-standards` —— 新建页面/组件搭结构、定命名/目录、拆路由、配 lint
- `vue:vue-state-management` —— 新建 store、改跨组件共享状态
- `vue:vue-performance` —— 性能影响评估判定为「有」的批次必载
- `vue:vue-test` —— 写 Vue 组件测试
- `web:web-unit-test` —— 写组件/单元测试批次（与 vue:vue-test 配合：通用纪律/覆盖率/分层判定）
- `autotest:playwright-ui-autotest` —— 写 UI 测试批次（场景设计 + 工程结构 + 落码）
- `security:frontend-anti-tamper` —— 涉反调试/反爬防护
- `lucide-icons:lucide-icons` —— 需图标资产（已装则调）
- `devops:docker` —— 涉容器资产

## 五、测试节点

- **测试作用域（先于命令）**：Gate3/Gate4 默认只跑**受影响集**（改动文件对应测试 + 被改符号的调用方测试）；全量只在交付基线/发版/CI、跨模块公共契约、影响面不可判、用户明确要求时跑并写触发条件。
  - 作用域判定、各栈受影响集命令与红线见 `agile-dev:agile-delivery-flow` 的 [references/affected-test-scope.md](../../skills/agile-delivery-flow/references/affected-test-scope.md)——不跑无触发条件的全量，不在每批/返工跑 `mvn verify` + `npm build` + 三栈全量。
- **单测写法**：`java:junit`（Java）/ `python:python-testing`（Python）/ `go:go-testing`（Go：表驱动、httptest、fixture、-race）/ `web:web-unit-test`（React/Vue/vanilla 通用：组件逻辑、hooks、schema、覆盖率、分层判定）/ `vue:vue-test`（Vue 组件写法细节）；React 测试栈按项目现状 Grep 确认后用对应写法。
- **TDD 纪律**：`tdd:tdd-method`（实现节点已载，测试节点沿用）。
- **测试设计与变异门**：`autotest:test-design`（TEST-DESIGN.md 六节结构、结果锚点证据映射、Gate6 样例值 + 结果变异与两个指标）。
- **接口/UI 自动化**：`autotest:pytest-api-autotest`（接口）/ `autotest:playwright-ui-autotest`（UI 场景设计 + 工程结构 + 落码）/ `autotest:autotest-loop`（覆盖率驱动补测闭环）。
- **字段契约对账**：`autotest:pytest-api-autotest` 的 `references/field-contract-consistency.md`（前端校验 × 后端注解 × DB 约束三方一致）。
- **可访问性**：`ui:a11y`（UI 改动需 WCAG 核查时，可选）。

## 六、加载纪律

1. 核心 skill 未加载不开始写码。
2. 加载即留痕——产出注明用到的 skill 名 + 条目名，Gate 证据写明对照过的规则。
3. skill 未装/加载被拒 → 如实标「未加载，按通用方法执行」并列为待确认点，不静默冒充已加载。
4. 按需加载，不一次性全载。
5. 机制规则（Gate 命令 / 踩坑对照）：项目有 AGENTS.md / `.claude/rules/` 时按项目实例化约定执行——`verification-gates.md` 拿真实 Gate 命令、`known-bad-patterns.md` 拿红线；缺失如实标待确认、不凭记忆、不阻塞。
