---
name: go-coding-method
description: "Go 编码方法论：项目结构、包边界与编码纪律的团队约定。当用户要「写 Go 代码、Go 项目结构怎么放、Go 包怎么拆、Go 编码规范、Go 代码怎么写、分批编码 Go、Go 代码分层」或提到 Go 服务端 / CLI / worker 编码时使用。"
user-invocable: false
paths:
  - "**/*.go"
  - "**/go.mod"
---

# go-coding-method —— Go 编码方法论

## 一、先探项目形态

开工前先 Grep/Read 确认项目现状，项目现状是唯一真相。先跑探测：

```bash
sed -n '1,20p' go.mod
ls cmd internal pkg api migrations 2>/dev/null
test -f sqlc.yaml && echo sqlc
test -f .golangci.yml && echo golangci-lint
test -f staticcheck.conf && echo staticcheck
grep -nE '^(build|test|vet|lint):' Makefile 2>/dev/null
```

按形状落位：

- HTTP 服务：`cmd/<service>/` + `internal/`（业务与适配器）+ `pkg/`（确实对外复用的包）。
- gRPC 服务：同 HTTP，额外 `api/proto/` 或项目既有 proto 目录、生成代码目录。
- CLI：`cmd/<cli>/` + cobra/pflag，子命令按动词分组。
- worker / daemon：`cmd/<worker>/` + `internal/<domain>/`，生命周期、重试、幂等单独设计。
- 项目已有目录约定，哪怕与上面不同，按项目现状执行，不借机重构。

新建服务或调整目录时读 [`references/service-layout.md`](references/service-layout.md)，日常编码不预载。

## 二、分批编码与每批 Gate

按可独立验证的最小批次写，不一次写完整个 story：

| 批次 | 典型内容 | 批次 Gate |
| --- | --- | --- |
| 契约/边界 | 请求/响应 DTO、proto、路由签名、错误映射 | Gate1 + Gate2 + 契约自查 |
| 业务逻辑 | service/domain 函数、状态流转、规则 | Gate1 + Gate2 + Gate3 |
| 数据层 | sqlc 查询、repository、迁移 | Gate1 + Gate2 + 条件·迁移 |
| 外部集成 | HTTP/Redis/队列客户端 | Gate1 + Gate3（fake/stub） |
| 生命周期 | 启动、信号、优雅停机、后台任务 | Gate1 + Gate2 + 集成验证 |

核心业务逻辑按 `tdd:tdd-method` test-first：先写失败测试、再最小实现、重构保持全绿。每批跑完再进下一批，红了当场修，不攒到最后。

### Gate1 静态门

```bash
gofmt -l .          # 无输出才过
go vet ./...
go build ./...
```

- 项目配了 staticcheck / golangci-lint 时，追加跑项目既有命令，不另造参数。
- 任一条红了当场修，不带红进下一批。

### Gate2 变更审查门

- 接了 CRG 图谱时用 `detect_changes` 取变更上下文，再人工读 diff。
- 没接 CRG 时 `git diff` 人工审，重点看跨包依赖方向与错误处理。

### Gate3 测试门

```bash
go test -race ./<改动包>/...
go test -race -count=1 ./<改动包>/...   # 返工后禁用结果缓存
```

- 只测改动包，内环不跑全量 `go test ./...`，全量留 CI。
- 并发相关包必带 `-race`。
- 纯配置或文案批次可跳过 Gate3，并在本批结论注明「该批无测试意义」。

## 三、性能影响评估（每批必做）

每批改动都必须回答三问并留结论，不允许「没想过」：

1. 放大效应：在请求路径、循环体内还是每请求执行？调用频次乘单次成本会放大多少？
2. 规模效应：数据量会随业务增长吗？有无全量加载、无界集合、缺分页、缺索引？
3. 重复与远程成本：有无循环内 IO、RPC、重复计算、重复序列化、本可并发的串行调用？

结论三态写进本批输出：`性能影响：无（理由） / 有（已按 X 处理） / 待确认（原因 + 待测点）`。

- 判定为「有」按面加载对应 skill：
  - 数据面 `go:go-data-access`（N+1、分页）
  - 并发面 `go:go-concurrency`（并发、背压）
  - API 面 `go:go-api-design`（超时、连接复用）
- 批内无法定论则列入待确认点并给验证方式：
  - pprof 见 `go:go-performance-testing`
  - 负载压测见 `performance:performance-testing`
- 评估必做不等于微优化必做：判定不是热点的，不做过度优化，但「不做」是评估后的结论。

## 四、Go 特有后果裁定

六条只说 Go 里做错的后果，通用「写干净代码」不占篇幅：

- 简单优先：先直白可工作，按证据再抽象，预埋插件层的抽象很快变成要维护的死代码。
- 错误是值：显式返回 `error`，吞错或 panic 表业务失败，调用方拿不到可恢复的分支。
- context 贯穿：入口建、逐层传，不存结构体，存进去取消信号就随调用链脱钩。
- 接口由消费方定义：实现方返回具体类型，实现方自定接口会绑死消费方的使用方式。
- goroutine 有主：每个 goroutine 有退出条件与等待方式，起了不等就是泄漏。
- 不隐式初始化：不用 `init()` 做副作用，不靠包级变量传依赖，隐式执行顺序调用方控不住。

## 五、反模式与根因

前半是现象，后半是根因或后果。对照代码时按分组扫。

### 布局与职责

- `internal/common/`、`utils/`、`helpers/` 全家桶 → 职责不清、什么都能塞，根因是包按技术层切而非职责切。
- `pkg/` 当杂物间 → 过早对外承诺 API，只有确实被外部导入才放，否则留 `internal/`。
- `cmd/` 写业务分支 → 换入口就要复制逻辑，`cmd/` 只做装配与生命周期。
- handler 直接 `pgxpool.Query` → 事务边界失控、测试要造真库，查询应下沉 store。
- service 返回 `*http.Request` 或写 `http.ResponseWriter` → 业务绑死传输层，换协议要改业务。
- store 把 `pgx.Rows` 泄漏到上层 → 上层绑死驱动，关闭与事务责任被上移。
- 所有接口集中放 `internal/contract/` → 实现方反客为主，接口应由消费方就近声明。
- 循环 import 抽 shared 包解 → 耦合只是换了位置，应拆对职责或由消费方声明接口。

### 依赖与接口

- 包级全局单例传依赖 → 测试不可替换、并发难隔离，应构造函数显式注入。
- 实现方返回接口或给单实现预埋接口 → 消费方用不到具体方法，实现方应返回具体类型。
- 不导出也大写的符号 → 无谓扩大包的 API 面，默认小写、跨包才大写。

### 生命周期与错误

- `ctx` 存进结构体 → 取消信号随调用链脱钩，超时到不了底层。
- goroutine 起了不等 → 泄漏累积、退出丢结果，创建者负责退出与等待。
- `init()` 做副作用或包级可变状态 → 执行顺序隐性、测试互相污染。
- `_ = err` 吞错，或用 `nil` 兼表「不存在」与「失败」→ 调用方无法分支处理。
- 后台任务不用 `run(ctx)` 唯一入口、不和主服务统一退出 → 信号来了收不干净。
- 一次性 backfill 不可重入、没有 dry-run → 跑坏无法回滚、无法重放。

## 六、包与接口

- 包名用职责名：`handler`、`service`、`store`、`repo`，避免 `utils`、`common`、`helpers`。
- 包名不重复目录全路径。
- 依赖方向单向：入口（cmd/http）到业务（internal/service）到数据（internal/store）。
- 接口在消费方：谁使用谁声明，接口只含用到的方法。
- `internal/` 已挡住外部 import，不需要再用接口隐藏。

## 七、注释与文档

- 导出符号必须有 doc comment：以符号名开头，说明做什么与边界，不写实现细节。
- 包注释写职责：每个包一个 `doc.go` 或包内首个文件写包级说明，`internal/testutil/doc.go` 是正例。
- 注释写动机与约束：非显然的约束、兼容性、竞态动机才写，不复述代码。
- 需求追踪号：非显然业务规则处写「内容 + 完整需求 ID」尾注，ID 写全、不写裸 `AC5`。
- 尾注示例：`// 未读不可删：先读后删（NOTIF-INV11）。`
- 过程语言禁入代码：不写「二轮、拍板、待确认」，代码注释只留稳定结论，过程留在交付记录。
- 临时实现留 `debt-<域>-<3位序号>: <维护成本>` 标记并登记台账，否则下一个人无从判断能否删。

## 八、与项目约定的关系

- 按项目现状实例化：先 Grep/Read 确认目录名、既有错误基类、迁移 runner、真实 Gate 命令，按现状执行。确认不到再按本方法论，不凭记忆、不阻塞。
- 项目已有模式优先：新增代码跟随现有目录与命名，不借机重构。确需偏离先在方案里说明。
- 结构性问题先查 code-review-graph 图谱（显式传 `repo_root`），配置、依赖类事实 Grep/Read。

## 九、产物门

- [ ] 所有错误被处理：返回、包装或记录，无 `_` 吞错。
- [ ] `ctx` 从入口贯穿到 IO 边界，未存入结构体。
- [ ] 每个 goroutine 有退出条件与等待方式。
- [ ] 导出符号有 doc comment，无过程语言与裸需求号。
