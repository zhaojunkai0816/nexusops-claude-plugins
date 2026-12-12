# Go Makefile 模板

> 只在初始化项目或改造构建入口时读。项目已有 `Makefile` 或 `Taskfile` 时跟随项目，不强行替换。

## 一、最小目标集

完整文件：[`assets/go/Makefile`](../../assets/go/Makefile)，含最小目标集、服务/CLI 构建与迁移生成目标。

## 二、服务与 CLI 构建

服务与 CLI 构建目标在同一 `Makefile` 的 `build-server` / `build-cli`。

- `-trimpath` 去掉本机路径，产物可复现。
- `-ldflags -X` 注入版本，不让代码硬编码。
- 交叉编译与多架构交给 CI 或 release 工具（如 GoReleaser），Makefile 只保本机构建。
- `CGO_ENABLED=0` 只用于确实不依赖 CGO 的产物，需要竞态检测或 cgo 依赖时不要全局设。

## 三、迁移与生成

迁移与生成目标在同一 `Makefile` 的 `migrate-up` / `migrate-down` / `sqlc` / `generate`。

- 迁移与代码生成命令以项目 runner 为准（goose、golang-migrate、atlas 或自研），别在模板里另起一套。
- `sqlc` 的版本 pin 在 Makefile 或 `tools.go`。
- `generate` 后 CI 用 `git diff --exit-code` 拦生成物漂移。

## 四、CI 调用

```yaml
- run: make fmt-check vet build test-race
- run: go mod tidy && git diff --exit-code go.mod go.sum
- run: go run golang.org/x/vuln/cmd/govulncheck@latest ./...
```

- CI 只调 Makefile 目标，命令不重复写在两处。
- `govulncheck` 的版本也可 pin，避免 `@latest` 漂移。
