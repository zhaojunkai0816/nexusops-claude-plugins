---
name: k6-performance-testing
description: k6 性能测试专项方法论：executor 选型（开环 constant-arrival-rate / 闭环 ramping-vus）、通用场景模式库（只读列表/详情/登录鉴权/写操作数据准备与清理/混合链路/数据驱动/上传下载/尖峰限流/长稳）、thresholds 门禁与自定义指标、tags/groups 聚合、setup/teardown/handleSummary 生命周期、SharedArray 与 open() 数据、Docker 与 CI 运行、常见陷阱。当用户要「写 k6 压测脚本、k6 场景怎么写、k6 executor、k6 thresholds、k6 参数化/数据文件、k6 接 CI、k6 脚本调优、k6 常见坑」时使用。不要用于：性能测试理论/项目结构/判定口径/报告（查 performance:performance-testing）、前端 Lighthouse/bundle（查 performance:web-performance-testing）、Java/Python/SQL 栈内取证（查对应栈插件）、把性能测试结果当编码优化方案。
user-invocable: false
---

# k6-performance-testing —— k6 场景怎么写、怎么跑、怎么判

本 skill 是 **k6 实现专项**：executor 选型、场景模式、断言与门禁、数据与生命周期、运行与 CI、常见陷阱。

「测什么场景、什么算过、报告怎么写」归 `performance:performance-testing`（场景分层、三要素纪律、判定口径、报告模板）；前端指标归 `performance:web-performance-testing`。两者配合：先按通用方法论定问题与目标，再用本 skill 落 k6 脚本。

**一条硬前提**：k6 脚本进 git、可重复执行；阈值来自性能目标或基线，不拍脑袋。

## 一、场景组织

场景组织纪律（一场景一文件、场景名用业务名、独立压测仓结构、参数化不硬编码）归 `performance:performance-testing` §二，本 skill 不重复；k6 侧只补三点：

- `tags.name` 用「业务动作」（如 `order-list`），不用带 ID 的 URL——否则指标被拆碎。
- 同一文件需要同时施加不同负载形态（如 80% 读 + 20% 写）时用 `scenarios` 多键，不为每个比例复制文件。
- k6 侧参数化载体是 `__ENV` 或 `options`，不硬编码。

## 二、executor 选型（先决定开环还是闭环）

**写 executor 配置、调 thresholds 语法前必读** [references/k6-api-and-pitfalls.md](references/k6-api-and-pitfalls.md)（各 executor 必填参数、`preAllocatedVUs`/`gracefulStop` 等参数细节与阈值表达式全在 ref，本节只留选型结论）；只套用场景模式、不改 executor/阈值配置时**不要**加载它。

| executor | 模型 | 适用 |
| --- | --- | --- |
| `per-vu-iterations` | 闭环 | smoke、功能校验（固定迭代次数） |
| `shared-iterations` | 闭环 | 固定总迭代数分摊到 VU |
| `constant-vus` | 闭环 | 恒定并发、稳态验证 |
| `ramping-vus` | 闭环 | 爬坡/回落、load 场景 |
| `constant-arrival-rate` | 开环 | 对外服务的固定 RPS 验证 |
| `ramping-arrival-rate` | 开环 | 按到达率爬坡、stress/拐点 |
| `externally-controlled` | 开环 | 运行中通过 API 动态调速 |

选型规则：

- **对外提供服务 → 开环**（固定到达率），保证服务变慢时发压不萎缩，避免 coordinated omission 低估延迟。
- **模拟客户端串行等待/内部批处理 → 闭环**（固定 VU + 思考时间）。
- 到达率型 executor 必须给足 `preAllocatedVUs`/`maxVUs`：VU 不够时 k6 会丢迭代并报 `dropped_iterations`，此时压的不是目标是工具。
- 爬坡场景用 `stages`，不要用多个独立场景拼时间轴；`gracefulRampDown` 给收尾留时间。

## 三、通用场景模式库

场景模式是**跨项目通用**的，按被测接口的读写性质与用户行为套用。完整代码骨架与要点见 [references/scenario-patterns.md](references/scenario-patterns.md)：

| 模式 | 典型 executor | 关键点 |
| --- | --- | --- |
| 只读列表查询 | `ramping-vus` / `constant-arrival-rate` | 分页参数随机化；`tags.name` 聚合；断言业务码与列表结构 |
| 详情查询 | 同上 | URL 含 ID 但 tag 固定；ID 从数据池随机取 |
| 登录鉴权 | setup 或 per-VU | token 全 VU 共享 vs 每 VU 独立（服务端限流/会话隔离时用后者） |
| 写操作 | 闭环/开环均可 | 独立数据前缀；创建→校验→清理；写放大与幂等要确认 |
| 混合链路 | 多 scenario 或 `group` | 按业务比例分配权重；链路内传递上下文（如创建后查详情） |
| 数据驱动 | 任意 | `SharedArray` 共享数据；`open()` 只在 init 阶段；不在循环里读文件 |
| 文件上传/下载 | 任意 | `http.file()`；下载大文件开 `discardResponseBodies` 或流式处理 |
| 尖峰/限流验证 | `ramping-arrival-rate` | 秒级拉升再回落；看限流/降级是否生效、恢复是否雪崩 |
| 长稳（soak） | `constant-arrival-rate` | 恒定负载数小时；看内存/连接/句柄趋势与延迟漂移 |

## 四、断言与门禁

- **check 记录、threshold 判死**：`check()` 只统计通过率，不会让运行失败；门禁必须写 `thresholds`（失败退出码 99）。
- 阈值来源：性能目标（P95/P99、错误率、吞吐）或基线退化门；不写「看着还行」。
- 常用阈值：

```js
thresholds: {
  http_req_failed: ['rate<0.01'],                  // 错误率 < 1%
  http_req_duration: ['p(95)<500', 'p(99)<1000'],  // 与目标一致
  checks: ['rate>0.99'],                           // 断言通过率
}
```

- 关键场景加 `abortOnFail`：阈值一旦失败立即停止，避免无效压测拖时长。
- 自定义指标按需建：`Trend`（耗时）、`Counter`（次数）、`Rate`（比例）、`Gauge`（瞬时值）；配合 `tags` 聚合。
- `summaryTrendStats` 明确要哪些分位（`p(90)`/`p(95)`/`p(99)`），默认集合可能不够。

## 五、数据与参数化

- **共享只读数据用 `SharedArray`**：全 VU 一份，不每 VU 复制；在 init 阶段加载。
- **`open()` 只能在 init 阶段调用**，路径相对「调用它的脚本文件」；不要在 `default` 循环里读文件。
- CSV 数据用 `papaparse`（k6 内置可导入）或自行 `split`；JSON 数据直接 `JSON.parse`。
- **写操作数据**：独立前缀/租户、固定随机种子、可重复准备与清理；数据准备脚本放 `data/` 或 `scripts/`，不手工造。
- 每 VU 需要独立数据时（如并发写同一资源）按 `__VU`/`__ITER` 分配，避免互相覆盖。
- 敏感信息（密码/token）只从 `__ENV` 注入，不写进脚本、不写进仓库。

## 六、生命周期与状态

| 阶段 | 执行次数 | 能做什么 | 不能做什么 |
| --- | --- | --- | --- |
| init | 每 VU 一次 | 定义 options、`open()` 读文件、建 `SharedArray` | 发 HTTP 请求、读 `__ENV` 之外的可变状态 |
| `setup()` | 全运行一次 | 登录、造数、探活，返回 JSON 可序列化数据 | 返回函数/连接对象 |
| `default()` | 每迭代 | 业务流程、check、sleep | 读文件（`open()` 不可用） |
| `teardown()` | 全运行一次 | 清理测试数据、汇总 | 依赖 VU 局部状态 |
| `handleSummary()` | 运行结束 | 自定义报告落盘（JSON/HTML） | 修改指标 |

- `setup()` 返回的数据会复制给每个 VU：只放小体积、可序列化的东西（token、ID 列表）。
- 需要跨阶段共享大对象用 `SharedArray`，不要塞进 setup 返回值。
- `sleep()` 是思考时间，不是限速器；压满吞吐时去掉，稳态模拟时按真实用户行为给值。

## 七、运行与 CI

```bash
# 本机（压测仓根）
k6 run -e BASE_URL=<url> -e PERF_USER=<user> scenarios/<scene>.js

# 未装 k6：Docker 零安装
docker run --rm -i --env-file .env -v "$PWD:/work" -w /work grafana/k6 run scenarios/<scene>.js

# 出 summary JSON 当基线
k6 run --summary-export=baselines/<scene>-<date>.json scenarios/<scene>.js
```

- 退出码：`0` 通过 / `99` 阈值失败 / 其他为脚本或环境错误；CI 按退出码判红。
- 调脚本先 `k6 inspect scenarios/<scene>.js` 看解析后的 options，接口问题用 `--http-debug=full` 看请求响应。
- 结果留档：`--summary-export` 的 JSON 或 `--out json=<file>`；不要用控制台截图当证据。
- 镜像/CLI 版本钉死，避免版本漂移导致指标不可比。

## 八、基线对比（退化门）

脚本随本 skill 分发（Windows 无 `python3` 常名时用 `python`/`py`）：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/k6-performance-testing/scripts/compare_baseline.py" <baseline>.json <current>.json --max-regression 10
```

`${CLAUDE_PLUGIN_ROOT}` 不可用时用 Glob 定位 `**/k6-performance-testing/scripts/compare_baseline.py`。

- 默认比较：`http_req_duration` 的 p(95)/p(99)（越低越好）、`http_req_failed` 的 rate（越低越好）、`http_reqs` 的 rate（越高越好）。
- 出参：逐指标 `baseline / current / change / verdict` 表。
- 退出码：`0` 无退化 / `1` 退化超阈值 / `2` 输入不可用或缺指标。

## 九、常见陷阱

**P0（结果直接不可信）**

- 闭环模型压对外服务，忽略 coordinated omission → 延迟被低估、容量被高估。
- `preAllocatedVUs` 不足导致 `dropped_iterations`，压的是 k6 不是服务。
- 在 `default()` 里 `open()` 或在循环里读文件 → 脚本报错或自己成为瓶颈。
- 只写 `check` 不写 `threshold` → 失败也退出 0，CI 全绿。

**P1（容易误判）**

- 压测机自身 CPU/网络/端口先打满，把工具瓶颈当服务瓶颈。
- 复用 HTTP 连接与 cookie 的行为没确认（每 VU 独立 cookie jar、连接池行为与真实客户端不同）。
- 下载大响应体不 `discardResponseBodies`，k6 内存与 GC 影响指标。
- 重定向、压缩、TLS 握手、DNS 缓存没对齐真实链路。
- `tags` 里塞高基数值（用户 ID、订单号）→ 指标爆炸、报告不可读。

**P2（报告质量）**

- 场景文件堆多个不相关业务，指标无法归因。
- 阈值写死在脚本里且没有目标来源注释，后人不知道为什么是这个数。
- 基线文件名不带日期/环境/版本，回头不知道和谁比。
