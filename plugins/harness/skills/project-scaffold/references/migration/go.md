# 迁移：Go

基线见 [standards/go.md](../standards/go.md)。版本漂移按目标迁移，每项迁移单独提交，不与业务改动混在一起。

- Go 版本：`go.mod` 的 `go` / `toolchain`、CI 镜像、Dockerfile 构建镜像三处同步到目标版本。
  - `go mod tidy` 后提交 `go.mod` / `go.sum`。
- 目录骨架：缺 `cmd/` + `internal/` 分层 → 按 [standards/go.md](../standards/go.md) 的骨架逐步收敛。
  - 存量项目不一次性搬目录，按「改到即迁」处理。
- 门禁补齐：无 `gofmt -l` / `go vet` / `go build` / `go test -race` 入口时补齐。
  - 按 [standards/go.md](../standards/go.md) 落 Makefile 最小目标。
  - 项目启用 golangci-lint 时配置与 CI 版本 pin，未启用不硬装。
- 生成物：有 `sqlc.yaml` / proto 时，CI 加生成后 `git diff --exit-code` 漂移门。
- 容器：Dockerfile 非多阶段 / root / 无 pin → 按 [standards/go.md](../standards/go.md) 与 `devops:docker` 迁移。
- 冒烟：`gofmt -l .` 无输出 → `go vet ./...` → `go build ./...` → `go test -race ./...`。
