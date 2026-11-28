# k6 API、配置与常见陷阱

> 本文件是 k6 使用细节参考：executor 参数、options 优先级、HTTP 参数、指标与阈值、生命周期语义、调试与陷阱。
> 场景模式见 [scenario-patterns.md](scenario-patterns.md)。通用性能方法论见 `performance:performance-testing`。

## 一、options 与优先级

`options` 可来自（后者覆盖前者）：

1. 脚本里的 `export const options`
2. `--config` 指定的配置文件
3. 命令行参数（`--vus`、`--duration`、`-e` 环境变量等）

要点：

- 场景参数用 `__ENV` 时，注意它只在脚本运行时可用。
  - `options` 里可以用 `__ENV` 读环境变量。
- `duration` 与 `stages` 不能同时设。
- executor 的 `duration` 与 `maxDuration` 语义不同（前者是场景结束，后者是硬上限）。
- `discardResponseBodies: true` 是全局选项，能显著降内存。
  - 需要断言 body 的场景单独覆盖。

## 二、executor 参数细节

### 闭环类

| executor | 必填 | 说明 |
| --- | --- | --- |
| `per-vu-iterations` | `vus` `iterations` | 每 VU 跑固定迭代数；`maxDuration` 兜底 |
| `shared-iterations` | `vus` `iterations` | 总迭代数由所有 VU 抢着跑完 |
| `constant-vus` | `vus` `duration` | 恒定 VU；VU 之间独立 |
| `ramping-vus` | `stages` | `stages[].target` 是 VU 数；`gracefulRampDown` 收尾 |

### 开环类

| executor | 必填 | 说明 |
| --- | --- | --- |
| `constant-arrival-rate` | `rate` `timeUnit` `duration` `preAllocatedVUs` | 固定到达率；VU 不够会 `dropped_iterations` |
| `ramping-arrival-rate` | `startRate` `stages` `preAllocatedVUs` | `stages[].target` 是到达率 |
| `externally-controlled` | `maxVUs` `duration` | 运行中通过 REST API 调 VU 数 |

关键参数：

- `preAllocatedVUs`：预分配的 VU，运行前就建好，太低会把「工具跟不上」误判成服务瓶颈。
- `maxVUs`：运行时最多扩到多少，扩容有开销，别设得和 `preAllocatedVUs` 差太多。
- `gracefulStop`：场景到点后给在途迭代的收尾时间（默认 30s）。
  - 太短会丢结果，太长拖住后续场景。
- `startTime`：多场景错开启动。
- `exec`：指定该场景调用的导出函数。

## 三、HTTP 参数

常用 `http.get/post/put/del/head/options/patch` 的 `params`：

| 参数 | 作用 | 注意 |
| --- | --- | --- |
| `headers` | 请求头 | 认证、Content-Type 常在此 |
| `tags` | 指标标签 | `name` 用于聚合；避免高基数值 |
| `timeout` | 单请求超时 | 默认 60s；压测应显式设短，避免长时间挂起 |
| `redirects` | 跟随重定向 | 默认跟随；要测原始响应设 0 |
| `responseType` | `text`/`binary` | 二进制下载必须 `binary` |
| `discardResponseBodies` | 丢弃响应体 | 大响应/不解析时开，省内存 |
| `cookies` | 请求级 cookie | 每 VU 有独立 cookie jar |

其他 API：

- `http.batch([...])`：一次发多个请求（并发），每个子请求单独 tags。
- `http.file(data, filename, contentType)`：上传文件，`data` 必须是 init 阶段 `open(..., 'b')` 的二进制。
- `http.asyncRequest`：低层异步，通常用不到，优先 `batch`。
- `http.url` 模板标签：`http.url\`${base}/api/users/${id}\`` 可把 ID 从 tag 里剥离，比手写 `tags.name` 更彻底。

## 四、指标与阈值

### 内置指标（报告最常看）

| 指标 | 类型 | 含义 |
| --- | --- | --- |
| `http_reqs` | Counter | 总请求数；`rate` 即 RPS |
| `http_req_duration` | Trend | 请求总耗时（ms） |
| `http_req_failed` | Rate | 失败率（HTTP 层） |
| `http_req_waiting` | Trend | 首字节时间（TTFB） |
| `http_req_connecting` | Trend | 建连耗时 |
| `iteration_duration` | Trend | 迭代总耗时（含 sleep） |
| `dropped_iterations` | Counter | 到达率场景里没跑成的迭代数 |
| `vus` / `vus_max` | Gauge | 当前/最大 VU |

### 自定义指标

```js
import { Trend, Counter, Rate, Gauge } from 'k6/metrics';

const bizDuration = new Trend('biz_duration', true); // true = 只关心时间单位
const bizErrors = new Counter('biz_errors');
const cacheHit = new Rate('cache_hit');
const queueDepth = new Gauge('queue_depth');
```

- `Trend.add(value, tags)`、`Counter.add(n)`、`Rate.add(bool)`、`Gauge.add(v)`。
- 自定义指标默认不进 summary，需显式配置 `summaryTrendStats` 或用 `handleSummary`。

### thresholds 表达式

```js
thresholds: {
  'http_req_duration{name:order-list}': ['p(95)<500'], // 按 tag 限定
  'http_req_failed': ['rate<0.01'],
  'checks': ['rate>0.99'],
  'biz_duration': ['p(99)<1000'],
  'http_req_duration': [{ threshold: 'p(95)<500', abortOnFail: true, delayAbortEval: '30s' }],
}
```

- 阈值按指标名（可带 `{tag:value}`）匹配。tag 写错时阈值静默不生效，用 `k6 inspect` 或报告核对。
- `abortOnFail` 立即失败并终止。
- `delayAbortEval` 先跑一段时间再判，避免爬坡初期误杀。
- 阈值失败退出码 `99`，脚本异常/环境错误是其他非 0 码，CI 要区分。

## 五、生命周期精确语义

- init：模块顶层代码，每个 VU 各执行一次。
  - `open()` 只能在这里调用。
  - 不要在这里发请求。
- setup()：整个测试运行一次。
  - 返回值会被 JSON 序列化后分发给每个 VU。
  - 适合登录、探活、取 ID 列表。
- default()：每次迭代执行。
  - `open()` 不可用。
  - 模块级变量在该 VU 内跨迭代持久。
- teardown()：整个测试一次。
  - 适合清理、汇总。
  - 拿不到各 VU 的局部状态。
- handleSummary(data)：运行结束时执行一次，返回值是 `{ 文件名: 内容 }`。
  - 可产自定义 JSON/HTML。

状态建议：

- 共享只读大数据 → `SharedArray`（init 时建）。
- 每 VU 会话状态（token、游标）→ 模块级变量。
- 跨 VU 汇总 → 自定义 `Counter`/`Rate`，不要用全局对象。

## 六、数据与模块

- `open(path)`：只读文件，路径相对调用它的脚本文件。
  - 文本默认返回字符串，`'b'` 返回二进制。
- `SharedArray(name, fn)`：fn 只在 init 执行，数据全 VU 共享，省内存。
- 远程模块：`import x from 'https://...'`，离线环境必须 vendored，否则 CI 不稳定。
- 环境变量：`__ENV.KEY`，CI 里用平台变量/密钥注入，不写进脚本。
- 每个 VU 有独立 cookie jar 与 HTTP 连接池，需要共享会话就显式传 token。

## 七、调试

```bash
k6 inspect scenarios/<scene>.js          # 查看解析后的 options（确认 executor/阈值生效）
k6 run --http-debug=full scenarios/<scene>.js   # 打印请求/响应（仅调试，别用在正式跑）
k6 run --vus 1 --iterations 1 scenarios/<scene>.js   # 单次最小化复现
```

- 脚本报错先确认是 init 阶段还是 VU 阶段：init 错误一次就红，VU 错误会累加 `http_req_failed`/异常计数。
- `console.log` 在 init 阶段打印一次/VU，在 default 里每迭代打印。大量输出会拖慢压测，正式跑前删掉。

## 八、常见陷阱与修法

| 现象 | 根因 | 修法 |
| --- | --- | --- |
| 延迟很漂亮但线上扛不住 | 闭环 + 服务变慢导致发压变慢（coordinated omission） | 对外服务改开环 `*-arrival-rate` |
| `dropped_iterations` 持续增长 | `preAllocatedVUs`/`maxVUs` 不足或单迭代太慢 | 提高预分配 VU；检查单迭代耗时 |
| 阈值明明超了却退出 0 | 只写了 `check`、没写 `threshold` | 门禁用 `thresholds`；check 只做统计 |
| 阈值写了不生效 | tag 写错 / 指标名错 | `k6 inspect` + 报告核对指标名 |
| 内存持续上涨 | 大响应体全量保留 / 每 VU 各自解析大文件 | `discardResponseBodies`；`SharedArray` |
| 所有请求打同一页/同一 ID | 参数没随机化 | 数据池取值；混合热点与长尾 |
| 报告指标碎成一堆 | `tags.name` 带 ID / 高基数 tag | 固定业务名 tag；ID 放 URL 不进 tag |
| 压测机 CPU/网络先满 | 工具瓶颈 | 分布式压测或加机器；监控压测机自身 |
| 每 VU 登录导致鉴权接口被打爆 | 登录放进了 default | 共享 token 用 setup；要测登录就单独场景 |
| 数据库被压出脏数据 | 写操作无前缀、无清理 | 独立前缀 + 外部清理脚本 |
| CI 偶发失败 | 远程模块下载失败/环境不稳定 | vendored 依赖；阈值给噪声余量；固定镜像版本 |

## 九、CI 产物与判定

- 产物：`--summary-export=<file>.json`（基线/对比用）、`--out json=<file>`（逐请求明细，体积大）、`--out csv=<file>`（表格分析）。
- 判定：靠退出码（0/99/其他），不要解析控制台文本。
- 基线对比：`scripts/compare_baseline.py`，用法见 SKILL.md「基线对比（退化门）」节，退化超阈值退出 1。
- 工件保留：结果文件传 CI artifact，保留期按团队规范，基线 JSON 进 git。
