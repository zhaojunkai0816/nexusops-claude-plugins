---
name: go-coding-method
description: Go 编码方法论：简单优先、显式错误、context 贯穿、包边界与接口归属、服务/CLI/worker 形态确认、分批编码 + 每批 Gate、性能影响评估、注释与需求追踪、Go 陷阱对照。当用户要「写 Go 代码、Go 项目结构怎么放、Go 包怎么拆、Go 编码规范、Go 代码怎么写、Go 陷阱、分批编码 Go」或提到 Go 服务端 / CLI / worker 编码时使用。不要用于：Go 工程质量门禁与工具配置（查 go:go-quality-gates）、HTTP/gRPC 契约（查 go:go-api-design 或 go:go-grpc）、数据访问（查 go:go-data-access）、并发正确性（查 go:go-concurrency）、测试写法（查 go:go-testing）、Java/Python/前端等非 Go 栈。
user-invocable: false
paths:
  - "**/*.go"
  - "**/go.mod"
---

# go-coding-method —— Go 编码方法论

Go 的工程纪律不是把 Java 分层照搬进包，而是用**小接口、显式错误、context 一线贯穿**把复杂度压到可读、可测、可运维。本 skill 给编码时的判断与落位；质量门禁归 `go:go-quality-gates`，接口契约归 `go:go-api-design` / `go:go-grpc`，数据访问归 `go:go-data-access`。

## 一、六条编码原则

1. **简单优先**：先写能工作的直白代码，再按证据抽象。不要为「以后可能」预埋接口、泛型、插件层。
2. **错误是值**：失败显式返回 `error`；不 panic 表达业务失败、不忽略错误、不用 `nil` 兼表「不存在」和「失败」。
3. **context 一线贯穿**：入口创建，调用链逐层传递；DB、HTTP、RPC、队列全部接受 `ctx`。**禁**把 `context.Context` 存进结构体字段。
4. **包按职责切、接口由消费方定义**：包名短、职责单一；接口在**使用方**声明，不在实现方预铺大接口。
5. **并发有主**：每个 goroutine 都要有明确的退出条件与等待方式；无主的 goroutine 就是泄漏。
6. **显式优于隐式**：不用 `init()` 做有副作用的初始化，不用全局可变状态，不靠包级变量传依赖。

## 二、先确认项目形态

开工前先 Grep/Read 确认项目现状（项目现状是唯一真相）：

```bash
sed -n '1,20p' go.mod          # module、go 版本、toolchain
ls cmd internal pkg 2>/dev/null
test -f sqlc.yaml && echo sqlc
test -f Makefile && grep -nE '^(build|test|vet|lint):' Makefile
```

- **HTTP 服务**：`cmd/<service>/` + `internal/`（业务与适配器）+ `pkg/`（确实对外复用的包）。
- **gRPC 服务**：同 HTTP，额外 `api/proto/` 或项目既有 proto 目录、生成代码目录。
- **CLI**：`cmd/<cli>/` + cobra/pflag；子命令按动词分组。
- **worker / daemon**：`cmd/<worker>/` + `internal/<domain>/`；生命周期、重试、幂等单独设计。
- 项目已有目录约定（哪怕与上面不同）→ **按项目现状**，不借机重构。

布局细节与反例见 [`references/service-layout.md`](references/service-layout.md)——新建服务或调整目录时读，日常编码不预载。

## 三、分批编码 + 每批 Gate

按「可独立验证的最小批次」写，不要一次写完整个 story：

| 批次 | 典型内容 | 批次 Gate |
| --- | --- | --- |
| 契约/边界 | 请求/响应 DTO、proto、路由签名、错误映射 | Gate1 + 契约自查 |
| 业务逻辑 | service/domain 函数、状态流转、规则 | Gate1 + Gate3（核心逻辑 test-first） |
| 数据层 | sqlc 查询、repository、迁移 | Gate1 + 条件·迁移 |
| 外部集成 | HTTP/Redis/队列客户端 | Gate1 + Gate3（fake/stub） |
| 生命周期 | 启动、信号、优雅停机、后台任务 | Gate1 + 集成验证 |

每批跑完再进下一批；红了当场修，不攒到最后。核心业务逻辑按 `tdd:tdd-method` test-first：先写失败测试 → 最小实现 → 重构保持全绿。

### 性能影响评估（每批必做）

每批改动都必须回答三问并留结论，不允许「没想过」：

1. **放大效应**：这段代码在请求路径 / 循环体内 / 每请求执行吗？调用频次 × 单次成本会被放大多少？
2. **规模效应**：处理的数据量会随业务增长吗？有无全量加载、无界集合、缺分页、缺索引？
3. **重复与远程成本**：有无循环内 IO / RPC、重复计算、重复序列化、可复用结果没复用、本可并发的串行调用？

结论三态写进本批输出：`性能影响：无（理由） / 有（已按 X 处理） / 待确认（原因 + 待测点）`。

- 判定为「有」→ 按面加载 `go:go-data-access`（N+1/分页）、`go:go-concurrency`（并发/背压）或 `go:go-api-design`（超时/连接复用）。
- 批内无法定论 → 列入待确认点并给验证方式（pprof 见 `go:go-performance-testing`，负载压测见 `performance:performance-testing`）。
- **评估必做 ≠ 微优化必做**：判定不是热点的，不做过度优化；但「不做」是评估后的结论。

## 四、包与接口

- **包名 = 职责名**：`handler` / `service` / `store` / `repo` 优于 `utils` / `common` / `helpers`；包名不重复目录全路径。
- **依赖方向单向**：入口（cmd/http）→ 业务（internal/service）→ 数据（internal/store）。反向 import 即设计问题。
- **接口在消费方**：谁使用谁声明，接口只包含用到的方法；实现方返回具体类型，不用接口包装。
- **不导出不必要的符号**：默认小写，跨包才大写；`internal/` 已挡住外部 import，不需要再用接口隐藏。
- **依赖显式注入**：构造函数接收 `*pgxpool.Pool`、`*http.Client`、`*slog.Logger`；不读包级全局单例。

## 五、注释与文档

- **导出符号必须有 doc comment**：`// Foo does ...` 以符号名开头，说明做什么与边界；不写实现细节。
- **包注释写职责**：每个包一个 `doc.go` 或包内首个文件写包级说明；`internal/testutil/doc.go` 是正例。
- **注释解释「为什么」**：非显然的约束、兼容性、竞态原因才写；不复述代码。
- **需求追踪号**：非显然业务规则处写「内容 + 完整需求 ID」尾注（如 `// 未读不可删：先读后删（NOTIF-INV11）。`）；ID 写全，不写裸 `AC5`。
- **过程语言禁入代码**：不写「二轮 / 拍板 / 待确认」；临时实现留 `debt-<域>-<3位序号>: <维护成本>` 标记并登记台账。

## 六、常见陷阱（Top 10，完整清单见 reference）

1. **忽略错误**：`result, _ := f()`、`defer f.Close()` 不查 `Close` 错误——至少记录或返回。
2. **goroutine 泄漏**：起 goroutine 不设退出条件、不等待；用 `errgroup` / `WaitGroup` / `ctx.Done()` 收口。
3. **context 未传递**：下游用 `context.Background()` 替代调用方 `ctx`——取消失效、超时不传导。
4. **`%v` 包装错误**：`fmt.Errorf("load: %v", err)` 丢掉错误链；用 `%w`，`errors.Is/As` 才有效。
5. **HTTP client 无 timeout**：默认 client 无超时，挂死连接拖垮调用方；显式设 `Timeout` 或 per-request ctx。
6. **defer 写在循环里**：资源累积到函数结束才释放；循环体拆函数或显式关闭。
7. **map 并发写**：多 goroutine 写同一 map 直接 fatal；用 `sync.Map`、互斥锁或单写者。
8. **循环变量捕获**：Go < 1.22 的闭包捕获同一变量；升级或循环内 `v := v`。
9. **`time.Tick` 泄漏**：不可停止；用 `time.NewTicker` + `defer ticker.Stop()`。
10. **接口污染**：实现方预铺大接口、返回接口而非具体类型——调用方难替换、测试难造 fake。

完整 30+ 条（错误、并发、context、资源、切片、JSON、时间、SQL）见 [`references/go-pitfalls.md`](references/go-pitfalls.md)——写完一批自审时按分组对照，编码过程中不预载。

## 七、与项目约定的关系

- 项目有 AGENTS.md / `.claude/rules/` 时按项目实例化约定执行（真实 Gate 命令、目录名、既有错误基类、迁移 runner；缺失按本方法论执行，不凭记忆、不阻塞）。
- 项目已有模式优先：新增代码跟随现有目录与命名，不借机重构；确需偏离先在方案里说明。
- 结构性问题先查 code-review-graph 图谱（显式传 `repo_root`），配置/依赖类事实 Grep/Read。

## 八、产出前自查

- [ ] 项目形态与目录按现状确认，未套用假设的模板。
- [ ] 所有错误被处理：返回、包装或记录；无 `_` 吞错。
- [ ] `ctx` 从入口贯穿到 IO 边界，未存入结构体。
- [ ] 每个 goroutine 有退出条件与等待方式。
- [ ] 依赖显式注入，无包级可变全局状态。
- [ ] 导出符号有 doc comment；无过程语言与裸需求号。
- [ ] 每批已做性能影响评估并留结论。
- [ ] 核心逻辑有红-绿证据；每批 Gate1 证据齐全。
