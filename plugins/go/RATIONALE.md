# RATIONALE —— 机制与原由

> 本文件解释各 skill 规则背后的机制与因果，纯给人看：方便理解与排查。模型执行不加载本文件；skill 正文只留规则与踩坑标签。

# go:go-api-design

## 为什么接口契约要单独立规、漂移当破坏对待

接口契约是前后端/客户端唯一的耦合面：路由、请求、响应、错误、分页、幂等、版本任一处漂移，成本都转给调用方（客户端改造、联调返工）。所以契约形态用 skill 定死，不靠每次接口评审临时对齐。

## 为什么分页默认游标而不是 offset

offset 深分页要扫过并丢弃前 N 行，代价随页深线性增长，大表翻页拖垮数据库；游标用排序键定位，代价恒定。offset 只留给数据量小、确实要跳页的场景。

# go:go-cli-worker

## 为什么 Go CLI 与 worker 需要自己定退出码、信号与重试纪律

HTTP 有框架兜底生命周期，CLI/worker 没有，漏项即僵尸进程、重复消费、静默丢失。

## 为什么单实例锁要能处理陈旧 PID

崩溃进程不走清理路径但 flock 内核保证释放，PID 文件只作观测。

## 为什么 outbox 能消除「写库成功、发消息失败」

业务数据与消息意图同事务提交，发布循环独立轮询发布，两边不再共享一个脆弱的先后假设。

## 为什么 at-least-once 必须配幂等

重试机制天然重复投递，恰好一次跨系统代价过高；消费侧幂等是唯一便宜的兜法。

## 为什么后台进程日志要落文件

daemon 脱离终端后 stderr 可能被丢弃，不落文件等于没有日志。

# go:go-coding-method

（本 skill 全部因果都是一行踩坑标签，无超一句话机制推导，无收割条目。）

# go:go-data-access

## 为什么并发建索引失败会留下 INVALID 索引

CREATE INDEX CONCURRENTLY 不在事务里运行，中途失败不会回滚已建的部分，索引停在 INVALID 状态、规划器不使用它。重试前必须先 DROP INDEX IF EXISTS 清掉；`IF NOT EXISTS` 只防同名重复建，看到 INVALID 索引存在会直接跳过，导致重建永远不生效。

## 为什么 PG 11+ 加列带默认值是安全的

PG 11 起加列带常量默认值只改目录元数据、不重写全表，仅短暂持锁，大表也能秒级完成。改列默认值（涉及表达式重写）与改类型仍要全表重写或长锁，所以才要 expand-contract 分步走。

## 为什么软删除后唯一索引要包含删除维度

唯一约束作用于全表，旧行软删后其唯一键仍占位，同名新行插入即冲突。把 deleted_at 纳入唯一索引，或建 `WHERE deleted_at IS NULL` 部分索引，删除后的键位即释放，防重语义不破坏。

## 为什么事务开在 service 层而不是 store 层

一个业务用例是一个一致性边界，常要原子写多个 store 的表。store 层各自开事务会让跨 store 组合无法共享同一事务，只能靠「写完再补偿」糊；service 层开事务才能把多个 store 操作纳入同一次提交回滚。

# go:go-error-handling

## 为什么错误处理要按三层分工

不分工时同一故障出现三次伤害：中间层 log-and-return 让日志重复、边界没映射让 API 变裸 500、%v 断链让调用链丢原因。分层后基础设施带细节、业务定语义、边界一次记录并映射，日志与响应都可定位。

# go:go-grpc

## 为什么 protobuf 字段编号不能复用

wire format 按编号路由字段，旧客户端把复用编号的新字段按旧类型解码，得到的是静默的错误数据而不是报错。`reserved` 同时占住编号与字段名，堵住未来误用这两条路。

# go:go-observability

## 为什么日志字段要键值对而不是拼进 message

结构化字段让采集器按字段索引检索，拼接后只能全文匹配且丢类型；slog 键值对还避免注入问题。

## 为什么指标标签基数必须有界

Prometheus 每个标签值组合是一条独立时间序列，用户 ID、原始 URL 这类无界值让序列数爆炸，打爆内存与存储，属不可逆运维事故。

## 为什么 liveness 与 readiness 要分两个端点

liveness 回答「进程活着」失败触发重启，readiness 回答「能否接流量」失败摘流量；兼两义会让依赖抖动触发重启扩大故障。

## 为什么 heap 默认采样也能定位泄漏

Go heap profile 按 MemProfileRate 采样，大对象几乎必采，热点定位不受影响；精确差量用 -base 对比两次 profile。

# go:go-performance-testing

## 为什么先看 cum 再看 flat

flat 是函数自身耗时，cum 含下游；慢在下游时 flat 排不上榜，先 cum 定链路入口再下钻 flat，避免对着纯转发函数优化。

## 为什么泄漏看 inuse_space 而不是 alloc_space

inuse 是当前存活占用，泄漏表现为持续增长；alloc 是累计分配，短命对象也推高它，高 alloc 低 inuse 是分配热点不是泄漏。

## 为什么 benchmark 必须 -count=6 加 benchstat

benchmark 受调度、频率、环境噪声影响方差大，多次样本加显著性检验才能区分真实变化与噪声。

# project:project-scaffold（工具链纪律）

## 为什么每个闸只有一个真相源，本地与 CI 要跑同一条命令

工具散落、本地绿 CI 红、项目没装 lint 却硬加一层，是 Go 项目质量失控的头号原因。所以版本真相只放 go.mod 的 toolchain、命令只放 Makefile、lint 配置只放 .golangci.yml，CI 与本地读同一文件跑同一条命令；环境漂移和没人维护的第二套规则都从「多真相源」来。
