---
name: go-grpc
description: "Go gRPC / protobuf 契约纪律：proto 兼容演进、buf/protoc 生成、拦截器与 codes/status 错误映射。当用户要「写 Go gRPC、设计 proto、protobuf 字段兼容、buf 生成、gRPC 拦截器、gRPC 错误码、流式 RPC、grpc-gateway」或提到 Go 微服务 RPC 契约时使用。"
user-invocable: false
paths:
  - "**/*.proto"
  - "**/api/**"
  - "**/grpc/**"
---

# go-grpc —— Go gRPC / protobuf 契约

HTTP 契约归 `go:go-api-design`。

## 一、proto 契约

- 包名带版本：`package issue.v1;` 配 `option go_package = ".../issue/v1;issuev1";`。
- 版本目录 `proto/issue/v1/issue.proto`。
- 字段编号只增不改，已发布字段的编号、类型、语义都不可改。
- 删字段用 `reserved` 占住编号与名字。
- 加字段安全（向后兼容）。
- 改类型（int32→int64 之外）、改枚举语义、复用编号都是破坏性变更。
- 枚举首个值 `UNSPECIFIED = 0`，业务值从 1 开始。
- 新增枚举值时客户端要容忍未知值。
- 「是否设置」用 proto3 `optional` 表达，不用零值兼表「未设置」和「空」。
- 时间用 `google.protobuf.Timestamp`，ID 用 string。
- 不自定义裸 int64 时间戳。

## 二、代码生成

- buf 优先：`buf.yaml` + `buf.gen.yaml` 统一 lint、breaking change 检查与生成。
- `buf lint` / `buf breaking --against '.git#branch=main'` 进 CI。
- 项目已用 protoc 则跟随，生成命令写进 Makefile 或 `go generate`，版本 pin。
- 生成目录（`gen/` / `api/gen/`）禁手改，只由生成器写。
- CI 用 `git diff --exit-code` 拦漂移。
- `protoc-gen-go` / `protoc-gen-go-grpc` 版本与 `google.golang.org/grpc` 匹配，不写 `latest`。

## 三、服务端

- 服务端 struct 嵌入 `pb.UnimplementedIssueServiceServer`。
- 未实现的方法返回 `Unimplemented`。
- service struct 持业务依赖，构造函数注入。
- handler 里不连库。
- 拦截器链：`grpc.ChainUnaryInterceptor(recovery, requestID, logging, auth, ratelimit)`。
- 流式对应 `ChainStreamInterceptor`。
- deadline 必传：从 `ctx` 取出传给下游，下游调用带 `context.WithTimeout`。
- 认证 token、request id 走 metadata。
- 业务数据不塞 metadata。

## 四、错误映射

- 错误用 `status` + `codes` 返回：`status.Error(codes.NotFound, "issue not found")`。
- 不返回裸 `errors.New`。
- 稳定机器码用 `errdetails.ErrorInfo`（`Reason` + `Domain` + metadata）。
- 业务码不塞进 message 字符串。
- SQL/下游错误映射为 `codes.Internal`，详情只进日志，不透传客户端。
- 错误转换集中：service 返回 typed error，server 层统一映射。
- 不在每个方法里手写 switch。
- 客户端用 `status.Code(err)` / `status.Convert(err).Details()` 判定，不比较 message。

## 五、超时与流式

- 每次调用带 `context.WithTimeout`。
- 默认超时来自配置，不无限等。
- 服务端流在 `ctx.Done()` 退出。
- 客户端断开要停止生产。
- 流式发送无界会打爆内存，按消费速度生产，必要时限流。
- 双向流明确半关闭语义与错误传播。
- 一个方向出错取消整个流。

## 六、grpc-gateway（可选）

- REST 兼容入口用 `grpc-gateway` 生成反向代理。
- HTTP 契约与 proto 同源，不手写两套 DTO。
- 网关层只做协议转换与鉴权透传，业务逻辑仍在 gRPC service。
- 生成物与 proto 一起版本化，改 proto 后重新生成并跑契约测试。

> 字段兼容、buf 配置与错误映射模板见 [`references/proto-contract.md`](references/proto-contract.md)，设计或评审 proto 时读。

## 七、产出前自查

- [ ] proto 包名带版本，`go_package` 明确。
- [ ] 字段编号只增不改，删除字段已 `reserved`。
- [ ] 枚举有 0 值，新增值兼容旧客户端。
- [ ] 生成物禁手改，CI 拦漂移，插件版本 pin。
- [ ] 服务端实现 Unimplemented 嵌入，依赖注入。
- [ ] 错误统一 `status` + `codes`，内部错误不外泄。
- [ ] 每次调用有 deadline，流式有退出与背压。
