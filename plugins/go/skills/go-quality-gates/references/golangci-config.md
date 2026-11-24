# golangci-lint 配置基线

> 只在项目决定启用 golangci-lint、或调整既有 lint 配置时读。项目已有 `.golangci.yml` 时以项目为准，不照抄本文件覆盖。

## 一、先确认版本与现状

```bash
golangci-lint version          # 确认 v1 还是 v2
golangci-lint config path      # 看当前生效配置
golangci-lint config verify    # 校验配置合法（v2）
```

- **v2 与 v1 配置格式不同**（v2 用 `version: "2"`、`linters.default`、独立的 `formatters` 段），不要跨版本照抄。
- 新项目先 `golangci-lint config init` 生成与版本匹配的默认配置，再按下面原则裁剪。
- 存量项目从 v1 升 v2 用官方 `golangci-lint migrate`，不手改键名。

## 二、启用原则

1. **默认集优先**：v2 的 `default: standard` 已含 `errcheck` / `govet` / `ineffassign` / `staticcheck` / `unused`，先跑默认，别一上来全开。
2. **只加能稳定抓真问题的 linter**：`bodyclose`（HTTP body 未关）、`sqlclosecheck`（rows 未关）、`rowserrcheck`（rows.Err）、`contextcheck`、`nilerr`、`errorlint`（`%v` 包装）。
3. **不追数量**：`stylecheck` / `gocritic` 全开会产生大量风格噪音，团队整体 ignore 等于没开。
4. **生成代码排除**：sqlc / protobuf 生成目录加 `exclusions`，否则全量报错。
5. **测试文件放宽**：`_test.go` 可放宽 `errcheck` 等与测试写法相关的规则，但不关 `bodyclose`。

## 三、最小可用配置（v2 形态示意）

```yaml
version: "2"

linters:
  default: standard
  enable:
    - bodyclose
    - sqlclosecheck
    - rowserrcheck
    - errorlint
    - nilerr
  exclusions:
    generated: lax
    paths:
      - "pkg/db/generated"
      - ".*\\.pb\\.go$"

formatters:
  enable:
    - gofmt

issues:
  max-issues-per-linter: 0
  max-same-issues: 0
```

> 键名随 golangci-lint 版本演进，落盘前用 `golangci-lint config verify` 验证；本文件只给取舍，不给跨版本保证。

## 四、接入 Gate 与 CI

```bash
golangci-lint run ./...              # 本地全量
golangci-lint run ./internal/...     # 受影响包
```

- **版本 pin**：CI 与本地用同一版本（工具版本写进 `Makefile` 或 CI action 的 `version`，不写 `latest`）。
- **首次接入存量项目**：先只报新问题（`--new-from-rev=origin/main` 或 basline），不要一次性把历史债全刷成红；基线逐步收紧。
- **与 `go vet` 的关系**：golangci-lint 内含 govet，但 `go vet ./...` 仍是零配置下限；两者都跑不冲突。
- **禁**在 hook 里用 grep 复刻 lint 规则；工具能自动修，grep 不能。
