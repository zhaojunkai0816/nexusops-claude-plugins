---
name: go-grpc
description: Go gRPC / protobuf 接口契约：proto 包与版本、字段编号与向后兼容、buf/protoc 代码生成、服务端与客户端拦截器、codes/status 错误映射、deadline 与 metadata、流式 RPC、grpc-gateway。当用户要「写 Go gRPC、设计 proto、protobuf 字段兼容、buf 生成、gRPC 拦截器、gRPC 错误码、gRPC 超时、流式 RPC、grpc-gateway」或提到 Go 微服务 RPC 契约时使用。不要用于：HTTP/REST 契约（查 go:go-api-design）、数据访问（查 go:go-data-access）、通用编码规范（查 go:go-coding-method）、非 Go 语言 gRPC。
user-invocable: false
paths:
  - "**/*.proto"
  - "**/api/**"
  - "**/grpc/**"
---

# go-grpc —— Go gRPC / protobuf 契约

gRPC 的契约面是 `.proto`：字段编号、包名、服务方法一旦发布就不能随意改。本 skill 定 proto 演进纪律、生成流程、拦截器与错误映射；HTTP 契约归 `go:go-api-design`。

## 一、proto 契约

- **包名带版本**：`package issue.v1;` 配 `option go_package = ".../issue/v1;issuev1";`；版本目录 `proto/issue/v1/issue.proto`。
- **字段编号只增不改**：已发布字段的编号、类型、语义都不可改；删字段用 `reserved` 占住编号与名字。
- **向后兼容**：加字段安全；改类型（int32→int64 之外）、改枚举语义、复用编号都是破坏性变更。
- **枚举有 0 值**：`UNSPECIFIED = 0`，业务值从 1 开始；新增值客户端要能容忍未知。
- **可选/必填语义**：proto3 用 `optional` 表达「是否设置」；不要用零值兼表「未设置」和「空」。
- **时间与 ID**：时间用 `google.protobuf.Timestamp`，ID 用 string；不自定义裸 int64 时间戳。

## 二、代码生成

- **buf 优先**：`buf.yaml` + `buf.gen.yaml` 统一 lint、breaking change 检查与生成；`buf lint` / `buf breaking --against '.git#branch=main'` 进 CI。
- **protoc 直用**：项目已用 protoc 则跟随，生成命令写进 Makefile / `go generate`，版本 pin。
- **生成物禁手改**：生成目录（`gen/` / `api/gen/`）只由生成器写；CI 用 `git diff --exit-code` 拦漂移。
- **插件版本 pin**：`protoc-gen-go` / `protoc-gen-go-grpc` 版本与 `google.golang.org/grpc` 匹配，不写 `latest`。

## 三、服务端

- **实现生成接口**：`type issueServer struct { pb.UnimplementedIssueServiceServer }`；未实现方法返回 `Unimplemented`。
- **依赖注入**：service struct 持业务依赖，构造函数注入；不在 handler 里连库。
- **拦截器分层**：`grpc.ChainUnaryInterceptor(recovery, requestID, logging, auth, ratelimit)`；流式对应 `ChainStreamInterceptor`。
- **deadline 必传**：从 `ctx` 取 deadline 传给下游；下游调用带 `context.WithTimeout`。
- **metadata**：认证 token、request id 走 metadata；不把业务数据塞 metadata。

## 四、错误映射

- **用 `status` + `codes`**：`status.Error(codes.NotFound, "issue not found")`；不要返回裸 `errors.New`。
- **业务码附加**：需要稳定机器码时用 `errdetails.ErrorInfo`（`Reason` + `Domain` + metadata），不要塞进 message 字符串。
- **不要把内部错误透传**：SQL/下游错误映射为 `codes.Internal`，日志保留详情。
- **错误转换集中**：service 返回 typed error，server 层统一映射；不在每个方法里手写 switch。
- **客户端**：用 `status.Code(err)` / `status.Convert(err).Details()` 判定，不比较 message。

## 五、超时与流式

- **客户端 deadline**：每次调用 `context.WithTimeout`；默认超时由配置给，不无限等。
- **流式生命周期**：服务端流在 `ctx.Done()` 退出；客户端断开要停止生产。
- **背压**：流式发送无界会打爆内存；按消费速度生产，必要时限流。
- **双向流**：明确半关闭语义与错误传播；一个方向出错要取消整个流。

## 六、grpc-gateway（可选）

- 需要 REST 兼容入口时用 `grpc-gateway` 生成反向代理；HTTP 契约与 proto 同源，不手写两套 DTO。
- 网关层只做协议转换与鉴权透传，业务逻辑仍在 gRPC service。
- 生成物与 proto 一起版本化；改 proto 后重新生成并跑契约测试。

> 字段兼容、buf 配置与错误映射模板见 [`references/proto-contract.md`](references/proto-contract.md)——设计或评审 proto 时读。

## 七、产出前自查

- [ ] proto 包名带版本，`go_package` 明确。
- [ ] 字段编号只增不改，删除字段已 `reserved`。
- [ ] 枚举有 0 值，新增值兼容旧客户端。
- [ ] 生成物禁手改，CI 拦漂移；插件版本 pin。
- [ ] 服务端实现 Unimplemented 嵌入，依赖注入。
- [ ] 错误统一 `status` + `codes`，内部错误不外泄。
- [ ] 每次调用有 deadline，流式有退出与背压。
