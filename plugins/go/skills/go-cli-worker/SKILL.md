---
name: go-cli-worker
description: Go CLI 与后台 worker / daemon 规范：cobra/pflag/flag 命令结构、配置优先级、退出码、信号处理、守护进程生命周期、优雅停机、重试/退避、幂等、at-least-once、outbox、cron 周期任务、backfill 命令、单实例锁、文件日志。当用户要「写 Go CLI、cobra 怎么用、Go 命令行工具、Go daemon、Go worker、后台任务、Go 定时任务、Go cron、Go 优雅退出、Go 重试退避、backfill 命令、Go 单实例锁」或提到 Go CLI / 后台服务时使用。不要用于：HTTP/gRPC 接口契约（查 go:go-api-design 或 go:go-grpc）、数据访问（查 go:go-data-access）、并发原语细节（查 go:go-concurrency）、通用编码规范（查 go:go-coding-method）。
user-invocable: false
paths:
  - "**/cmd/**"
  - "**/internal/cli/**"
  - "**/internal/daemon/**"
  - "**/internal/worker/**"
---

# go-cli-worker —— CLI 与后台 worker / daemon

CLI 和 worker 是 Go 最常见的第二形态：它们没有 HTTP 请求生命周期兜底，**退出码、信号、重试、幂等、单实例**都要自己定。本 skill 定结构与生命周期纪律；并发细节归 `go:go-concurrency`，数据访问归 `go:go-data-access`。

## 一、CLI 结构

- **库选型**：需要子命令/flag 分组用 `spf13/cobra` + `pflag`；简单工具用标准库 `flag`；不在一个 CLI 里混两套。
- **`main` 极薄**：`os.Exit(cli.Execute())`；业务与参数解析放 `internal/cli`。
- **命令树按动词**：`<cli> issue list` / `<cli> issue create`；全局 flag（`--config`、`--verbose`、`--json`）挂根命令。
- **RunE 返回 error**：由根命令统一转退出码并打印；不在每个命令里 `os.Exit`。
- **输出与日志分离**：结果写 stdout（支持 `--json`），日志写 stderr；脚本可安全管道 stdout。

## 二、配置优先级

从高到低：**命令行 flag → 环境变量 → 配置文件 → 默认值**。

- 用 `viper` 或自己写 `config.Load(flags, env)`；所有来源在一处合并，命令层只读最终结构。
- 配置文件路径可 `--config` 覆盖；默认路径按项目约定（`~/.config/<app>/config.yaml` 或仓库内）。
- **凭据不落配置文件**：token/密码走环境变量或系统密钥链；仓库内只放占位符。
- 配置加载失败要给出可操作错误（哪个文件、哪一行），不 panic。

## 三、退出码

- `0` 成功；`1` 一般失败；`2` 用法错误（参数/子命令错）。
- 业务可区分的失败用文档化的码（如 `3` 未找到、`4` 冲突），不随意扩张。
- 错误信息写 stderr，一次说清「什么失败 + 下一步」；不打印 stack（除非 `--debug`）。
- 被信号中断时按约定返回 130（SIGINT）/ 143（SIGTERM），或项目统一值。

## 四、信号与生命周期

```go
func Execute() int {
    ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
    defer stop()

    if err := rootCmd.ExecuteContext(ctx); err != nil {
        fmt.Fprintln(os.Stderr, err)
        return 1
    }
    return 0
}
```

- 所有命令接受 `ctx`；长任务在 `ctx.Done()` 时停止。
- 第二次信号强制退出：第一次优雅收尾，第二次直接 `os.Exit`。
- 子进程（daemon 拉起、执行外部命令）在退出时终止并等待，不留孤儿。

## 五、worker / daemon

- **入口 `run(ctx) error`**：解析配置 → 建依赖 → 启动子任务 → 等 ctx → 收尾。
- **生命周期显式**：`Init → Start → Wait → Stop`；每个阶段错误可区分。
- **单实例锁**：daemon 类进程用文件锁 / PID 文件 / 数据库 advisory lock，防止重复启动；锁要能处理陈旧 PID。
- **日志落文件**：后台进程 stderr 可能被丢弃；用 `lumberjack` 之类轮转，或由 supervisor 收集；前台模式仍写 stderr。
- **健康自检**：daemon 提供 `status` 子命令或本地 socket 探活；状态文件写 PID、启动时间、版本。
- **退出清理**：连接、临时文件、子进程、锁文件在 `defer`/Stop 中释放。

## 六、重试与退避

- **只重试可重试错误**：网络超时、429、5xx、死锁/序列化冲突；参数错误、404、权限错误不重试。
- **指数退避 + 抖动**：`base * 2^n` + random jitter；设最大次数与最大间隔。
- **尊重 ctx**：`select` 等退避或 ctx 取消；取消时立即返回。
- **重试预算**：整体有 deadline，避免无限重试拖住队列。
- 用 `cenkalti/backoff` 或自己封一个；不在每个调用点手写循环。

## 七、幂等与 at-least-once

- **消息/任务至少一次投递**：处理逻辑必须幂等，用业务唯一键或去重表。
- **outbox**：业务写库与发消息在同一事务写 outbox 表，后台轮询发布；避免「写库成功、发消息失败」。
- **消费确认**：处理成功后再 ack；失败按策略重试/进死信，不静默丢。
- **死信队列**：超过重试上限进 DLQ，保留原消息与错误原因，人工可重放。
- **重复执行安全**：`INSERT ... ON CONFLICT DO NOTHING`、状态机幂等转移、外部调用幂等键。

## 八、cron / 周期任务

- 用 `robfig/cron` 或项目调度器；时区显式（UTC 或项目约定），不依赖机器本地时区。
- 任务间避免重叠：上一次未结束时跳过或排队，按业务语义定。
- 分布式部署下用数据库锁 / leader election 保证同一时刻只有一个实例执行。
- 记录每次执行的开始/结束/耗时/结果；失败告警，不静默。

## 九、backfill / 一次性命令

- 单独 `cmd/<backfill>/`，带 `--dry-run`、`--from`/`--to`、`--batch-size`、`--limit`。
- **可重入**：中断后重跑不重复处理；用游标/水位记录进度。
- **限流**：批间 sleep、并发上限，避免拖垮数据库。
- **进度与对账**：日志输出已处理/剩余/失败；结束时给汇总并可抽样校验。
- 不把 backfill 逻辑塞进常驻 worker 的启动路径。

> CLI 骨架见 [`references/cli-template.md`](references/cli-template.md)；worker/daemon/outbox/retry 模板见 [`references/worker-patterns.md`](references/worker-patterns.md)——搭 CLI 或后台服务时读。

## 十、产出前自查

- [ ] `main` 只做 `Execute`，命令层用 `RunE` 返回 error。
- [ ] 配置优先级明确，凭据不落配置文件。
- [ ] 退出码稳定，错误写 stderr，结果写 stdout。
- [ ] 信号处理覆盖长任务，二次信号强制退出。
- [ ] daemon 有单实例锁、状态文件、日志落盘、退出清理。
- [ ] 重试只针对可重试错误，有退避、抖动、上限与 ctx。
- [ ] 消费/任务幂等，outbox 与 DLQ 按需。
- [ ] cron 时区显式，分布式下防重叠。
- [ ] backfill 可 dry-run、可重入、有限流与进度。
