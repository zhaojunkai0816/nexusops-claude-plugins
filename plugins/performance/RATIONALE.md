# RATIONALE —— 机制与原由

> 本文件解释各 skill 规则背后的机制与因果，纯给人看：方便理解与排查。模型执行不加载本文件；skill 正文只留规则与踩坑标签。

# performance:performance-testing

## 为什么均值会掩盖长尾延迟

延迟分布通常右偏（长尾），1% 的 5 秒请求可以把均值从 100ms 拉到 150ms，而绝大多数用户体感没变；反过来均值 100ms 也可能藏着 5% 用户 2 秒的等待。分位数按排序位置取值、不受长尾污染，所以报告一律用分位口径。

## 为什么对外服务压测选开环而不是闭环

闭环（固定 VU + 思考时间）在服务变慢时发压速率跟着下降，「变慢」这段最该被记录的延迟反而没被采样，于是系统性低估延迟、高估容量（coordinated omission）。开环（固定到达率）不随响应调速，服务降级时仍按目标速率发压，测出的延迟才是用户视角的真实排队结果；因此对外服务一律按到达率建模，闭环只留给模拟客户端串行等待与内部批处理。

# performance:k6-performance-testing

## 为什么到达率型 executor 必须预分配足够的 VU

constant-arrival-rate / ramping-arrival-rate 按固定速率投递迭代，VU 池容纳不了并发在途迭代时直接丢弃迭代并计入 dropped_iterations，而不是排队等待。此时吞吐与延迟描述的是 k6 的丢弃行为而非服务表现，容量结论整体失真；所以要按 rate × 单迭代耗时估算并给足 preAllocatedVUs/maxVUs，跑完核对 dropped_iterations 为零。
