# Go 服务端工程标准

> 管「初始化用什么、钉什么版本、必配什么、工具链纪律」；编码方法论（How）归 go 插件的方法论 skill（如 `go:go-coding-style`），本文件单向引用不复制。完整模板查 [makefile-template.md](makefile-template.md) 与 [golangci-config.md](golangci-config.md)、`go:go-coding-style` 的 `references/service-layout.md`。

## 一、版本基线

| 类别 | 组件 | 版本基线 |
| --- | --- | --- |
| 语言 | Go | 1.26（`go.mod` 的 `go` 与 `toolchain` 同值） |
| Web | 标准库 `net/http` | Go 1.22+ 方法路由 |
| 路由（按需） | Chi | `github.com/go-chi/chi/v5` 最新稳定版 |
| 数据访问 | sqlc + pgx | sqlc `v1.31.x` / `pgx/v5` 最新稳定版 |
| 日志 | `log/slog` | 标准库；开发可配 tint |
| 指标 | Prometheus client | `github.com/prometheus/client_golang` 最新稳定版 |
| 测试 | 标准库 `testing` | 不强制 testify；项目已用则跟随 |
| 静态检查 | gofmt / go vet | 标准工具链 |
| 扩展 lint（按需） | staticcheck / golangci-lint | 项目启用才 pin 版本 |
| 漏洞扫描 | govulncheck | 最新稳定版，CI pin |

选型理由与「必须用/禁」：

- 必须用：`go.mod` + `go.sum`（入库）、`gofmt`、`go vet`、`go test -race`。
- 按需用：Chi、sqlc、Prometheus、OpenTelemetry、golangci-lint、govulncheck。
- 禁：为小工具引入大依赖（标准库能替代就替代）、`replace` 指向本地路径后提交（临时 replace 必须移除，或写明原因与期限）、手改 `go.sum`、硬编码版本到 Makefile/CI 而与 `go.mod` 不一致。
- 初始化或调整 lint 配置时读 [golangci-config.md](golangci-config.md)。

## 二、必配清单（硬要求）

### 2.1 模块与版本

- `go.mod` 声明 `module`、`go 1.26`、`toolchain go1.26.x`。
- `go.sum` 入库；CI 跑 `go mod verify`。
- 多模块仓用 `go.work`（可选，按项目现状）；`go.work` 不入库或按项目约定。

### 2.2 目录骨架

```text
server/
├── cmd/
│   ├── server/          # HTTP/gRPC 服务入口，只做装配
│   ├── cli/             # CLI 入口（有 CLI 时）
│   └── worker/          # 后台 worker/daemon（有 worker 时）
├── internal/
│   ├── config/          # 配置解析与校验
│   ├── handler/         # HTTP handler / gRPC server
│   ├── service/         # 业务规则与事务边界
│   ├── store/           # 数据访问（sqlc/pgx）
│   ├── middleware/      # 认证/日志/限流/CORS/恢复
│   └── testutil/        # 测试 fixture（仅测试引用）
├── pkg/                 # 真正对外复用的包（可选）
├── migrations/          # SQL 迁移
├── sqlc.yaml            # 有 sqlc 时
├── Makefile
├── Dockerfile
└── go.mod
```

初始化只落骨架、基础组件与 health 接口；业务 handler/service/store 保持空目录，不落示例业务代码。

### 2.3 工具配置

- `gofmt`：格式唯一标准，禁 gofumpt、goimports 与 gofmt 混用（项目已统一用某个时跟随项目）。
- `go vet`：零配置下限；项目有 build tag 时带 `-tags "<项目标签>"`。`go vet` 的 `-race` 只影响分析器，不替代测试的 `-race`。
- 构建与测试命令只在 Makefile 定义，CI 调 `make <target>`；项目没有 Makefile 时在 CI 直接写 `go` 命令，两处一致。
- 项目启用 golangci-lint 时 `.golangci.yml` 入库（初始化或调整配置读 [golangci-config.md](golangci-config.md)），版本与 CI pin；未启用不硬装（`go vet` 已覆盖主要确定性缺陷），禁在插件 hook 里用 grep 复刻 lint 规则。
- `Makefile` 最小目标：`fmt-check` / `vet` / `build` / `test-race` / `check`；模板见 [makefile-template.md](makefile-template.md)。
- 禁在 Makefile / CI 里另写一个 Go 版本。

### 2.4 配置与凭据

- 配置从环境变量读，显式解析与校验；缺失必填项启动即失败并报字段名。
- `.env.example` 入库（占位符），`.env` gitignore。
- 凭据只走环境变量 / 密钥管理，不落 `config.yaml`、不落 tracked 文件。
- 配置优先级：flag → 环境变量 → 配置文件 → 默认值（CLI 场景）。

### 2.5 测试

- 标准库 `testing`；表驱动 + `t.Run`。
- 涉及并发的包 `go test -race`；`-race` 只在支持 CGO 的平台生效，`CGO_ENABLED=0` 的交叉编译环境要竞态检测时另设带 CGO 的 CI job。
- 集成测试用 build tag（如 `//go:build integration`），默认 `go test ./...` 不触发，CI 单独跑 `go test -tags integration ./...`。
- DB 测试用项目 fixture，每例隔离；共享库并行时只断言自己的行。
- 覆盖率：`go test -coverprofile` 只统计业务包（`-coverpkg=./internal/...,./pkg/...`，排除 `cmd/` 胶水与生成代码）；ratchet 不下降、基线只增不减，不追 100%，追「关键路径分支覆盖 + 不下降」；无断言的执行也计入，断言质量配合变异测试（`code-quality:quality-metrics`）。

### 2.6 CI 与 Gate

CI 全量：

```bash
gofmt -l .                      # 无输出
go vet ./...
go build ./...
go test -race ./...
go mod tidy && git diff --exit-code go.mod go.sum
go run golang.org/x/vuln/cmd/govulncheck@latest ./...   # 版本可 pin
go test -tags integration ./...                         # 有集成测试时单独跑
```

- 静态检查顺序先快后慢；lint 失败阻断。
- 有 sqlc/protoc 的项目：生成后 `git diff --exit-code` 拦漂移。
- 过期依赖 `go list -m -u all` 只读巡检，定期跑，不在 CI 硬拦。
- 缓存：CI 缓存 `GOMODCACHE` / `GOCACHE`，但 `-count=1` 验证失败/竞态。

### 2.7 Dockerfile 基线

```dockerfile
ARG REGISTRY=docker.io
FROM ${REGISTRY}/golang:1.26 AS builder
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
ARG VERSION=dev
ARG TARGETOS
ARG TARGETARCH
RUN CGO_ENABLED=0 GOOS=${TARGETOS:-linux} GOARCH=${TARGETARCH:-amd64} \
    go build -trimpath -ldflags "-s -w -X main.version=${VERSION}" -o /out/server ./cmd/server

ARG DISTROLESS_REGISTRY=gcr.io
FROM ${DISTROLESS_REGISTRY}/distroless/static-debian12:nonroot
WORKDIR /app
COPY --from=builder /out/server /app/server
USER 1001:1001
ENTRYPOINT ["/app/server"]
```

distroless 在 `gcr.io`（非 Docker Hub）：团队镜像源只代理 Docker Hub 时，运行阶段改用 scratch（拷 CA 证书）或 `${REGISTRY}/debian:bookworm-slim`；`DISTROLESS_REGISTRY` 单独配置，不并入 `REGISTRY`。详细规范与 scratch/健康检查见 `devops:docker` 的 `references/go/dockerfile.md`。

### 2.8 可观测

- `log/slog` 结构化日志，注入 logger；请求路径带 request id。
- `/healthz`（liveness）与 `/readyz`（readiness）分离。
- Prometheus RED 指标；`/metrics` 不暴露公网。

## 三、对账扫描面

- 读 `go.mod` 的 module / go / toolchain 与依赖、`go.sum`、`sqlc.yaml`、Makefile 目标。
- 另读 Dockerfile、`cmd/` / `internal/` 目录骨架与测试 build tag。

## 四、冒烟验证

`gofmt -l .` 无输出 → `go vet ./...` → `go build ./...` → `go test -race ./...` → 起服务探 `/healthz` → `docker build`。

## 五、新项目初始化顺序

1. AskUserQuestion 确认：服务形态（HTTP / gRPC / CLI / worker）、Go 版本、路由与数据访问是否按基线。
2. 落 `go.mod` + 目录骨架 + `Makefile` + `Dockerfile` + `.env.example`。
3. 落 health/readiness + slog + 基础配置。
4. 跑冒烟：`make check` + 起服务探 `/healthz` + `docker build`。
5. 指路：编码加载 `go:go-coding-style`（门禁命令以项目 rules 为准）；AI 上下文跑 `/harness:project-new`；交付走 `/agile-dev:director`。

## 六、对账 Checklist（存量项目）

- [ ] `go.mod` 的 `go` / `toolchain` 与 CI / Dockerfile 构建镜像一致。
- [ ] `go.sum` 入库，`go mod tidy` 零漂移。
- [ ] 目录有 `cmd/` + `internal/`，`cmd/` 只做装配。
- [ ] `gofmt` / `go vet` / `go build` / `go test -race` 均可跑。
- [ ] Makefile 或 CI 有统一入口，命令不两处漂移。
- [ ] 配置从环境变量读，凭据不落 tracked 文件。
- [ ] 测试有 `-race`，集成测试有 build tag。
- [ ] 有 Dockerfile 且多阶段、非 root、pin 版本、exec ENTRYPOINT。
- [ ] 有 health/readiness 与结构化日志。
- [ ] 生成代码（sqlc/proto）有漂移门。

## 七、专属红线

- 未启用 golangci-lint 不硬装，`go vet` 已覆盖主要确定性缺陷；启用时配置与 CI 版本 pin。
- 测试必须有 `-race`，集成测试用 build tag。
- 生成代码（sqlc / proto）必须有 `git diff --exit-code` 漂移门。
