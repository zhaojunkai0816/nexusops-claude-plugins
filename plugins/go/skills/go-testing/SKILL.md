---
name: go-testing
description: Go 测试写法：标准库 testing、表驱动 + t.Run、t.Parallel、httptest、testutil fixtures、DB 测试事务回滚与隔离库、共享库并行断言口径、fake 优先、golden 文件、-race/-count=1、benchmark 与 fuzz、集成 build tag、覆盖率。当用户要「写 Go 测试、Go 表驱动、httptest、handler 怎么测、Go DB 测试、Go fixture、Go fake、golden 测试、go test -race、Go benchmark、Go fuzz、Go 集成测试 tag、Go 覆盖率」或提到 Go 测试写法时使用。不要用于：工程门禁与覆盖率 ratchet 配置（查 go:go-quality-gates）、测试设计与 AC 覆盖（查 autotest:test-design）、接口自动化体系（查 autotest:pytest-api-autotest）、通用编码规范（查 go:go-coding-method）。
user-invocable: false
paths:
  - "**/*_test.go"
---

# go-testing —— Go 测试写法

Go 测试的默认工具是标准库 `testing`：表驱动、`t.Run`、`httptest`、内置基准与模糊测试。本 skill 定测试结构与数据准备纪律；测试设计与 AC 覆盖归 `autotest:test-design`，工程门禁归 `go:go-quality-gates`。

## 一、基本结构

```go
func TestParseLimit(t *testing.T) {
    t.Parallel()

    tests := []struct {
        name    string
        input   string
        want    int
        wantErr bool
    }{
        {name: "default", input: "", want: 20},
        {name: "explicit", input: "50", want: 50},
        {name: "too large clamps", input: "500", want: 100},
        {name: "invalid", input: "abc", wantErr: true},
    }

    for _, tt := range tests {
        tt := tt
        t.Run(tt.name, func(t *testing.T) {
            t.Parallel()
            got, err := parseLimit(tt.input)
            if (err != nil) != tt.wantErr {
                t.Fatalf("parseLimit(%q) error = %v, wantErr %v", tt.input, err, tt.wantErr)
            }
            if got != tt.want {
                t.Fatalf("parseLimit(%q) = %d, want %d", tt.input, got, tt.want)
            }
        })
    }
}
```

- **表驱动**是默认形态；用例名说明场景，不写 `test1`。
- `t.Run` 子测试便于 `-run` 定位；`t.Parallel` 只对无共享状态的用例加。
- 失败信息带输入、实际值、期望值；不写「assertion failed」。
- **不强制 testify**：项目已用则跟随；新项目标准库足够。

## 二、HTTP handler

- 用 `httptest.NewRequest` + `httptest.NewRecorder` 直接调 handler；需要路由参数时把 Chi route context 注入。
- 项目有 `internal/testutil` 这类 helper（`Call(h, req).Want(status).JSON(&out)`）时优先复用，不在每个测试里重写。
- 覆盖：成功、参数缺失、类型错误、未知字段、越权、下游错误、边界值、分页边界。
- **畸形 JSON / 超大 body** 要单独测；不要只测 happy path。
- 响应断言用解码后的结构体，不比较原始字符串（字段顺序会变）。

## 三、数据层与 DB 测试

- **优先 fake/内存实现**：store 接口的 fake 能覆盖大多数 service 测试；只有 SQL 语义本身需要真库时才用 DB。
- **DB 测试用项目 fixture**：复用 `internal/testutil` 的建表/插入/清理 helper；不手写一套。
- **每例隔离**：
  - 事务回滚：测试开始 `Begin`，结束后 `Rollback`；
  - 或独立数据库/schema（项目 `isolated_db` 之类 helper）。
- **共享库并行**：多包共用一个库并行跑时，断言只对自己的 fixture 行（ID 前缀/唯一值），**不要断言全表计数或列表长度**——别的包会干扰。
- **不依赖执行顺序**：每个测试自己造数据；不靠前一个测试留下的状态。
- **迁移先跑**：DB 测试前置项目迁移，保证 schema 与代码一致。

## 四、fake 与接口

- **接口由消费方定义**：service 依赖 `IssueStore` 小接口，测试给 fake；不要为测试给实现方造大接口。
- fake 放 `internal/testutil` 或测试文件内；只实现用到的方法。
- **不要 mock 标准库/第三方库**：包一层接口再 fake，比 monkey patch 可靠。
- fake 要能模拟错误路径（返回 sentinel error），不只 happy path。

## 五、golden / fixture

- 复杂输出（JSON、SQL、模板）用 golden 文件：`testdata/<name>.golden`。
- 提供 `-update` flag 显式更新（如 `var update = flag.Bool("update", false, "")`），不自动覆盖。
- golden 文件入库；diff 失败时输出可读差异。
- 时间、随机 ID、map 顺序要先规范化再比。

## 六、race / 缓存 / 集成 tag

```bash
go test -race ./...                         # 涉及并发的包
go test -count=1 ./pkg/...                  # 关缓存，返工验证
go test -tags integration ./...             # 集成测试
go test -run 'TestIssue' ./internal/handler # 受影响用例
```

- 集成测试文件头 `//go:build integration`，默认 `go test ./...` 不跑。
- 集成测试依赖真实外部服务时，用环境变量开关（如 `TEST_DATABASE_URL`），缺失即 `t.Skip` 并说明原因。
- `t.Skip` 只用于环境不具备，不用于「还没写」。

## 七、基准与模糊测试

```go
func BenchmarkParseIssue(b *testing.B) {
    b.ReportAllocs()
    for i := 0; i < b.N; i++ {
        _, _ = parseIssue(input)
    }
}

func FuzzParseLimit(f *testing.F) {
    f.Add("20")
    f.Fuzz(func(t *testing.T, s string) {
        got, err := parseLimit(s)
        if err == nil && (got <= 0 || got > 100) {
            t.Fatalf("parseLimit(%q) = %d out of range", s, got)
        }
    })
}
```

- 基准用 `-bench` + `benchstat` 对比，不靠单次数字。
- 模糊测试适合解析器/协议/输入校验；发现 crash 的用例进种子语料。

## 八、覆盖率

```bash
go test -coverprofile=coverage.out ./...
go tool cover -func=coverage.out
```

- 覆盖率看关键路径，不追 100%；无断言的执行也算覆盖。
- 新增代码单独看 diff 覆盖更有约束力。
- 覆盖率 ratchet 配置归 `go:go-quality-gates`。

> 更多模板（testutil 断言、DB fixture、golden、fuzz 语料）见 [`references/patterns.md`](references/patterns.md)——搭建测试基础设施时读。

## 九、产出前自查

- [ ] 核心逻辑有测试，覆盖成功/失败/边界/错误路径。
- [ ] 表驱动 + `t.Run`，用例名说明场景。
- [ ] HTTP handler 覆盖参数错误、越权、下游错误。
- [ ] DB 测试每例隔离，共享库时只断言自己的行。
- [ ] fake 能模拟错误路径，不为测试造大接口。
- [ ] golden 有显式更新开关，输出已规范化。
- [ ] 涉及并发的包跑过 `-race`；返工用 `-count=1`。
- [ ] 集成测试有 build tag 与环境开关。
