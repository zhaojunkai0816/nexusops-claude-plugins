---
name: performance-testing
description: 接口/服务负载测试与性能验证通用方法论：k6 场景脚本（脚本即代码进 git、thresholds 超阈值退出码 99 即门禁、Docker 零安装可跑）、场景分层（smoke/load/stress/spike/soak）、环境与数据三要素纪律、基线建立与退化对比、报告与产物组织。当用户要「压测、负载测试、并发测试、QPS/P95 验证、容量评估、找性能拐点、长时间稳定性测试、建性能基线、k6」时使用。不要用于：Java 微基准/JVM 取证（查 java:java-performance-testing）、Python profiling（查 python:python-performance-testing）、前端 Lighthouse/bundle（查 performance:web-performance-testing）、SQL 执行计划与索引取证（查 db:db-performance-testing）、编码层怎么写才快（查各栈性能 coding skill）、JVM 调优/架构扩容。
user-invocable: false
---

# performance-testing —— 接口/服务负载测试与通用判定

本 skill 管**负载测试怎么跑、什么算过、基线怎么留**。栈专项取证不在这里——按触达面加载对应 skill：

| 要测什么 | 用哪个 skill | 工具 |
| --- | --- | --- |
| 接口 / 服务负载、容量、稳定性 | **本 skill** | k6 |
| Java 热点方法微基准、JVM 运行时取证 | `java:java-performance-testing` | JMH / async-profiler / arthas |
| Python 函数/协程 profiling、内存 | `python:python-performance-testing` | cProfile / py-spy / tracemalloc |
| 前端加载与运行时指标 | `performance:web-performance-testing` | Lighthouse CI / bundle / Profiler |
| SQL 执行计划、索引命中、慢查询 | `db:db-performance-testing` | EXPLAIN / 慢查询日志 |

**一条硬前提**：任何性能结论必须带**环境 + 数据量 + 场景**三要素。缺一项的数字不可比，不能写进结论、也不能当基线。

## 一、场景分层（先定问什么）

| 场景 | 目的 | 形态 | 判据 | 何时跑 |
| --- | --- | --- | --- | --- |
| smoke | 证明脚本与断言正确 | 1–2 VU，几十秒 | 全绿、无异常状态码 | 每次写完/改完脚本 |
| load | 目标负载下是否达标 | 爬坡到目标 VU/QPS，稳态 3–10 分钟 | P95/P99 与错误率达标 | 性能敏感改动、发版前 |
| stress | 找容量拐点 | 阶梯加负载直到错误率突增或延迟非线性上升 | 记录拐点前一级为容量上限 | 容量评估、大促前 |
| spike | 瞬时突增是否扛住 | 数秒内拉到高峰再回落 | 限流/降级生效、恢复后无雪崩 | 流量型业务、秒杀类 |
| soak | 长时间是否泄漏 | 恒定负载 30 分钟–数小时 | 内存/连接/句柄无持续增长、延迟不漂移 | 发版前或周期性 |

顺序：**先 smoke 再 load**，脚本本身没跑通时压出来的数字没有意义。stress/spike/soak 只在上表场景触发时做，不每次改代码都跑。

## 二、k6 落地

### 目录形态（进仓库，跟代码一起评审）

```
performance/
├── scenarios/          # 一场景一文件，如 order-list.js
├── lib/                # 登录、数据准备、公共断言
├── baselines/          # 基线 summary JSON（一场景一文件，文件名带日期/版本）
├── results/            # 本次运行结果（gitignore，或只在 CI artifact）
└── README.md           # 环境、数据量、运行命令、目标值来源
```

### 场景模板

```js
import http from 'k6/http';
import { check, sleep } from 'k6';
import { login } from '../lib/auth.js';

export const options = {
  scenarios: {
    load: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '30s', target: 20 }, // 爬坡
        { duration: '3m', target: 20 },  // 稳态
        { duration: '30s', target: 0 },  // 收尾
      ],
      gracefulRampDown: '10s',
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],                 // 错误率 < 1%
    http_req_duration: ['p(95)<500', 'p(99)<1000'], // 与 spec 目标一致
  },
  summaryTrendStats: ['avg', 'min', 'med', 'max', 'p(90)', 'p(95)', 'p(99)'],
};

// 登录一次，所有 VU 共享 token；若服务端按 token 限流则改为 per-VU 登录
export function setup() {
  return { token: login(__ENV.BASE_URL, __ENV.PERF_USER, __ENV.PERF_PASS) };
}

export default function (data) {
  const res = http.get(`${__ENV.BASE_URL}/api/orders?page=1&size=20`, {
    headers: { Authorization: `Bearer ${data.token}` },
    tags: { name: 'order-list' },
  });
  check(res, {
    'status 200': (r) => r.status === 200,
    'business code ok': (r) => r.json('code') === 0,
    'has items': (r) => Array.isArray(r.json('data.items')),
  });
  sleep(1); // 模拟思考时间；压满吞吐时去掉
}
```

要点：

- **阈值来自需求/spec 的性能目标**，不自己拍数字。目标缺失时先建基线，把「不比基线退化 > 10%」当门。
- `tags.name` 让同名请求在报告里聚合，别让 URL 里的 ID 把指标拆碎。
- 写操作场景必须准备独立测试数据并清理，不能压坏共享环境。
- 需要外部数据文件用 `open()` / `SharedArray`，不在循环里读文件。

### 运行

```bash
# 本机已装 k6
k6 run performance/scenarios/order-list.js

# 未装 k6：用 Docker，零安装
docker run --rm -i -v "$PWD:/work" -w /work grafana/k6 run performance/scenarios/order-list.js

# 出 summary JSON 供归档/对比
k6 run --summary-export=performance/baselines/order-list-20261104.json performance/scenarios/order-list.js
```

- 环境变量：`-e BASE_URL=... -e PERF_USER=...`，密码从环境注入，不写进脚本。
- 退出码：`0` 通过；`99` 阈值失败（CI 直接判红）；其他为脚本/环境错误。
- `--summary-export` 的 JSON 就是基线文件；不要用控制台截图当证据。

### 基线对比（退化门）

脚本随本 skill 分发：

```bash
python3 <本 skill 目录>/scripts/compare_baseline.py \
  performance/baselines/order-list-20261001.json \
  performance/baselines/order-list-20261104.json \
  --max-regression 10
```

- 默认比较：`http_req_duration` 的 p(95)/p(99)（越低越好）、`http_req_failed` 的 rate（越低越好）、`http_reqs` 的 rate（越高越好）。
- 出参：逐指标 `baseline / current / change / verdict` 表。
- 退出码：`0` 无退化；`1` 有指标退化超过阈值；`2` 输入文件不可用或缺指标。

## 三、环境与数据纪律（结论可信的前提）

- **专用环境**：压测期间没有其他负载；共享环境先确认不会影响他人。
- **记录三要素**：环境规格（CPU/内存/网络/中间件版本）、数据量（行数/文件大小）、场景参数（VU/QPS/时长）。
- **数据量贴近生产**：至少同数量级；固定随机种子；测试数据带独立前缀/租户，可重复准备与清理。
- **预热单列**：JIT、连接池、缓存都需要预热，冷启动指标单独记录，不混进稳态数字。
- **同一场景同一参数才可比**：改环境、改数据量、改脚本 = 新基线。
- **不在生产压测**：除非明确授权 + 限流 + 低峰 + 可回滚，且提前通知相关方。

## 四、什么算过

| 情况 | 判定 |
| --- | --- |
| 有性能目标 | P95 ≤ 目标 且 错误率 < 1% 且 吞吐 ≥ 目标 |
| 无目标、有基线 | P95 / 错误率 / 吞吐不比基线退化 > 10% |
| 无目标、无基线 | 本次为「基线建立」，不宣告通过 |
| 环境/工具不可用 | 如实标「未做性能验证 + 原因 + 建议」，不伪造数据 |

接口可按重要性分档：核心链路（支付/登录/下单）、普通接口、后台任务，各自目标不同，不搞一刀切。

## 五、报告与产物

```markdown
# 性能测试报告：<场景>

## 目标
- 来源：spec / 需求文档（写明位置，不写“业务要求”）
- 目标：P95 ≤ 300ms，错误率 < 1%，QPS ≥ 200

## 环境与数据
- 环境：<规格/版本/部署形态>
- 数据量：<表行数/文件大小>
- 场景参数：<VU/时长/思考时间>

## 结果
| 指标 | 目标 | 基线 | 本次 | 结论 |
| --- | --- | --- | --- | --- |
| http_req_duration p(95) | ≤300ms | 280ms | 290ms | 通过 |
| http_req_failed rate | <1% | 0.2% | 0.3% | 通过 |

## 瓶颈与结论
- 拐点/瓶颈位置 + 证据（指标或火焰图）
- 是否阻塞发布；不阻塞的理由

## 待确认
- 无法覆盖的场景与原因
```

落点：

- 运行结果与报告（过程产物）→ `.claude/specs/<specId>/performance/`（工作空间，不进 docs）。
- 长期基线 `summary.json` → 项目 `performance/baselines/`（工程资产，随仓库走）。
- 稳定结论（容量上限、架构瓶颈）→ 项目架构/容量文档；一次性数据不进知识库。

报告里引用项目内文件一律**相对项目根**，禁绝对路径。

## 六、失败与不可测

- k6 未安装、环境起不来、测试数据造不出 → 如实标「未做性能验证」+ 原因 + 建议，**不拿本机空跑、mock 数据或估算值冒充压测结果**。
- 压出瓶颈 → 交编码层优化（各栈性能 coding skill）或架构决策；需要定位到具体方法/SQL/渲染点时，按上文路由表加载对应栈的专项 skill 取证。
- 压测影响了共享环境或他人 → 立即停止并说明，不隐瞒。

## 红线

- **禁**未授权压生产、压共享环境不打招呼。
- **禁**用空库/几百行数据的结果当容量结论。
- **禁**无目标、无基线就宣告「性能通过」。
- **禁**伪造压测数据或把估算写成实测。
- **禁**结论缺环境/数据量/场景三要素。
- **禁**把压测写成一次性命令——场景必须进仓库、可重复执行。
