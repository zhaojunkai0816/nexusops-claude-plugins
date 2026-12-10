# Go Makefile 模板

> 只在初始化项目或改造构建入口时读。项目已有 `Makefile` 或 `Taskfile` 时跟随项目，不强行替换。

## 一、最小目标集

```make
GO ?= go
GOFLAGS ?=

.PHONY: fmt fmt-check vet build test test-race lint cover check

fmt:            ## 就地格式化
	gofmt -w .

fmt-check:      ## CI/Gate：有未格式化文件即失败
	@out=$$(gofmt -l .); \
	if [ -n "$$out" ]; then echo "$$out"; echo "gofmt needed"; exit 1; fi

vet:
	$(GO) vet ./...

build:
	$(GO) build ./...

test:
	$(GO) test ./...

test-race:
	$(GO) test -race ./...

lint:           ## 项目有 golangci-lint 才保留此目标
	golangci-lint run ./...

cover:
	$(GO) test -race -coverprofile=coverage.out -coverpkg=./internal/...,./pkg/... ./...
	$(GO) tool cover -func=coverage.out | tail -1

check: fmt-check vet build test-race
```

## 二、服务与 CLI 构建

```make
VERSION ?= $(shell git describe --tags --always --dirty 2>/dev/null || echo dev)
COMMIT  ?= $(shell git rev-parse --short HEAD 2>/dev/null || echo unknown)
LDFLAGS := -X main.version=$(VERSION) -X main.commit=$(COMMIT)

.PHONY: build-server build-cli
build-server:
	$(GO) build -trimpath -ldflags "$(LDFLAGS)" -o bin/server ./cmd/server

build-cli:
	$(GO) build -trimpath -ldflags "$(LDFLAGS)" -o bin/cli ./cmd/cli
```

- `-trimpath` 去掉本机路径，产物可复现。
- `-ldflags -X` 注入版本，不让代码硬编码。
- 交叉编译与多架构交给 CI 或 release 工具（如 GoReleaser），Makefile 只保本机构建。
- `CGO_ENABLED=0` 只用于确实不依赖 CGO 的产物，需要竞态检测或 cgo 依赖时不要全局设。

## 三、迁移与生成

```make
.PHONY: migrate-up migrate-down sqlc generate
migrate-up:
	$(GO) run ./cmd/migrate up

migrate-down:
	$(GO) run ./cmd/migrate down

sqlc:
	$(GO) run github.com/sqlc-dev/sqlc/cmd/sqlc@vX.Y.Z generate

generate:
	$(GO) generate ./...
```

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
