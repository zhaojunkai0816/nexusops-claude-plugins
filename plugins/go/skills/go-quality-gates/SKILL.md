---
name: go-quality-gates
description: Go 工程质量门禁：gofmt、go vet、go build、staticcheck、golangci-lint、go test -race、coverage ratchet、govulncheck、go mod tidy 漂移、Makefile 与 CI 同构、Gate 命令与排障。当用户要「Go 工程质量、配置 go vet、gofmt、staticcheck、golangci-lint、go test -race、Go 覆盖率、govulncheck、go mod tidy、Go Makefile、Go CI、Go Gate 怎么跑」或提到 Go 代码质量、Go 工程规范时使用。不要用于：具体业务编码方法论（查 go:go-coding-method）、HTTP/gRPC 契约（查 go:go-api-design 或 go:go-grpc）、数据访问（查 go:go-data-access）、测试用例设计（查 go:go-testing）、Java/Python/前端等非 Go 工程。
user-invocable: false
paths:
  - "**/go.mod"
  - "**/*.go"
  - "**/Makefile"
  - "**/.golangci*.yml"
  - "**/.golangci*.yaml"
---

# go-quality-gates —— Go 工程质量门禁

Go 有编译期，但编译通过不等于工程合格：格式、静态检查、竞态、依赖漏洞、模块漂移都要各自成闸。本 skill 管闸的配置纪律与 Gate 命令；业务写法归 `go:go-coding-method`。

> 核心原则：**每个闸只有一个真相源，本地与 CI 跑同一条命令**。工具散落、本地绿 CI 红、项目没装 lint 却硬加一层，是 Go 项目质量失控的头号原因。

## 一、闸门总表

| 闸 | 工具 | 管什么 | 不通过意味着 |
| --- | --- | --- | --- |
| 格式 | `gofmt` | 缩进、换行、import 分组 | 风格漂移，评审不进入 |
| 静态检查 | `go vet` | 可疑构造：printf 参数、锁拷贝、不可达代码、struct tag | 确定性缺陷 |
| 编译 | `go build ./...` | 类型、未使用变量/import、构建约束 | 代码不可构建 |
| 扩展静态检查 | `staticcheck` / `golangci-lint` | 未用返回值、简化写法、并发/错误模式 | 项目启用时按配置拦截 |
| 行为 | `go test -race` | 业务行为、回归、数据竞争 | 改动没有证据 |
| 覆盖 | `go test -coverprofile` + ratchet | 关键路径分支覆盖 | 覆盖率下降 |
| 依赖漏洞 | `govulncheck` | 已知 CVE 调用链 | 供应链风险 |
| 模块一致 | `go mod tidy` / `go mod verify` | 依赖声明漂移、被篡改 | 环境不可复现 |

## 二、单一真相源

- **版本**：`go.mod` 的 `go` 与 `toolchain` 是唯一语言版本真相；CI 与本地读同一个文件。**禁**在 Makefile / CI 里另写一个 Go 版本。
- **依赖**：`go.mod` + `go.sum` 入库；**禁**手改 `go.sum`，**禁** `go get` 后不提交 `go.mod`。
- **构建/测试命令**：项目有 `Makefile` / `Taskfile` 时，命令只在 Makefile 定义，CI 调 `make <target>`；没有时在 CI 里直接写 `go` 命令，两处一致。
- **lint 配置**：项目有 `.golangci.yml` 时只在该文件配；没有就只跑 `go vet`，**不**为插件引入半套配置。

## 三、gofmt 与 go vet

```bash
gofmt -l .            # 有输出即未格式化；CI 用 [ -z "$(gofmt -l .)" ]
go vet ./...
```

- `gofmt` 是格式唯一标准；**禁** gofumpt / goimports 与 gofmt 混用（项目已统一用某个时跟随项目）。
- `go vet` 是零配置下限；项目有 `-tags` 时 Gate 跑 `go vet -tags "<项目标签>" ./...`。
- `go vet` 的 `-race` 只影响分析器，不替代测试的 `-race`。

## 四、staticcheck / golangci-lint

- **项目已配置** `.golangci.yml` 或 CI 已跑 staticcheck → 跟随项目配置，Gate1 加跑，不另写规则。
- **项目未配置** → 不硬装。`go vet` 已覆盖主要确定性缺陷，额外工具属项目选择。
- 新项目建议用 golangci-lint（静态检查聚合），但必须与 CI 同版本 pin；配置模板见 [`references/golangci-config.md`](references/golangci-config.md)——初始化或调整 lint 时读。
- **禁**在插件 hook 里用 grep 复刻 lint 规则：工具已有、可自动修、可配基线。

## 五、构建与测试

```bash
go build ./...
go build -race ./...                 # 涉及并发的项目，CI 至少一次
go test -race ./...                  # 全量（交付基线/CI）
go test -race ./internal/handler/... # 受影响包（内环 Gate3）
go test -race ./pkg/agent -run 'TestX' -count=1
```

- **内环 Gate3 只跑受影响包**；全量只在交付基线、跨包公共契约、影响面不可判、CI 时跑，并在证据写触发条件。
- `-count=1` 关闭测试缓存：验证失败/竞态时必加，避免「缓存绿」掩盖问题。
- `-race` 只在支持 CGO 的平台生效；`CGO_ENABLED=0` 的交叉编译环境如需竞态检测，另设带 CGO 的 CI job。
- 集成测试用 build tag（`//go:build integration`），默认 `go test ./...` 不触发；CI 单独跑 `go test -tags integration ./...`。

## 六、覆盖率

```bash
go test -coverprofile=coverage.out ./...
go tool cover -func=coverage.out
go tool cover -html=coverage.out
```

- 只统计业务包：`go test -coverpkg=./internal/...,./pkg/... ./...`；排除 `cmd/` 胶水与生成代码。
- **ratchet 不下降**：CI 与基线比，低于基线即失败；基线只增不减。不追 100%，追「关键路径分支覆盖 + 不下降」。
- 覆盖率是下限不是目标：无断言的执行也计入；配合变异/断言质量看（`code-quality:quality-metrics` 支持 Go）。

## 七、模块与依赖门禁

| 检查 | 命令 | 何时跑 |
| --- | --- | --- |
| 依赖漂移 | `go mod tidy && git diff --exit-code go.mod go.sum` | 改 import / 依赖后，CI |
| 模块校验 | `go mod verify` | CI |
| 漏洞扫描 | `govulncheck ./...` | CI + 新增/升级依赖 |
| 过期依赖 | `go list -m -u all`（只读，不改） | 定期巡检，不在 Gate 硬拦 |
| 生成代码一致 | `go generate ./... && git diff --exit-code` | 有 sqlc/protoc 生成时 |

- **禁** `replace` 指向本地路径后提交；临时 replace 必须移除或写明原因与期限。
- **禁** 为一个小工具引入大依赖；标准库能替代就替代。
- 升级 Go 版本时同步 `go.mod` 的 `go` / `toolchain`、CI 镜像、Dockerfile 构建镜像，三处一致。

## 八、Makefile 与 CI 同构

新项目建议最小 Makefile：

```make
.PHONY: fmt vet build test lint check
fmt:   ; gofmt -l . | tee /dev/stderr | (! grep .)
vet:   ; go vet ./...
build: ; go build ./...
test:  ; go test -race ./...
check: fmt vet build test
```

完整模板（含 lint / coverage / generate 目标）见 [`references/makefile-template.md`](references/makefile-template.md)——初始化或改造 Makefile 时读。

CI 跑**全量**：`gofmt` → `go vet` → `go build` → `go test -race ./...` → `govulncheck`。本地内环 Gate3 只跑受影响包，交付前按全量触发条件跑一次。

## 九、Gate 命令

| Gate | 命令 | 通过标准 |
| --- | --- | --- |
| **Gate1 静态** | `gofmt -l .` 无输出；`go vet ./...`；`go build ./...`；项目有 lint 则加跑 | 零输出 / 零 error |
| **Gate2 风险** | CRG `detect_changes`（由调用方投喂 diff）或人工审 diff | 高风险改动已识别并重点审 |
| **Gate3 单测** | 受影响包：`go test -race ./<pkg>/...`（返工加 `-count=1`）；全量：`go test -race ./...` | 受影响测试全绿；核心逻辑有红-绿证据；全量须写触发条件 |
| **Gate4 集成** | 项目 `.claude/rules/verification-gates.md` 的真实命令 | 全绿；全量回归须写触发条件 |
| 条件·依赖 | `go mod tidy` 零漂移 + `govulncheck ./...` | 全绿 |
| 条件·生成 | `go generate ./...` 后 `git diff --exit-code` | 生成物零漂移 |
| 条件·迁移 | 项目迁移命令（如 `go test ./cmd/migrate ./internal/migrations`） | 全绿 |

> **测试作用域**：Gate3/Gate4 默认按受影响集跑（改动包对应测试 + 被改符号的调用方测试）；全量只在交付基线/公共契约/影响面不可判/CI 时跑，证据写触发条件。返工只重跑失败 + 受影响用例。

修复顺序：`gofmt -w` 自动修格式 → `go vet` 按报告修 → 项目 lint 自动修 → 剩下的手动；**不要手改 gofmt 管的格式**。

## 十、常见坑

1. **本地与 CI Go 版本不一致**——`go.mod` 的 toolchain 与 CI 镜像漂移，本地绿 CI 红。三处（go.mod / CI / Dockerfile）同源。
2. **只跑 `go build` 不跑 `go vet`**——vet 能抓的锁拷贝、printf 参数错，编译不报。
3. **测试不带 `-race`**——并发 bug 单测全绿，线上偶发 fatal；涉及并发的包必须 `-race`。
4. **用测试缓存掩盖失败**——返工验证不 `-count=1`，看到的是旧结果。
5. **`go mod tidy` 差异不拦**——import 删了依赖还在、`go.sum` 漂移，环境不可复现。
6. **为插件硬装 golangci-lint**——项目没配、规则没基线，一次全量扫描刷屏后团队整体关掉。
7. **覆盖率只追数字**——无断言代码也计入；配断言质量与变异看。
8. **把全量 `go test ./...` 塞进每批内环**——大仓一次几分钟，开发者开始跳过 Gate。
