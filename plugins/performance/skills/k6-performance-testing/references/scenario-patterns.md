# k6 通用场景模式库

> 场景模式跨项目通用：按被测接口的**读写性质**与**用户行为**套用，替换 URL、字段与断言即可。
> 通用方法论（场景分层、三要素、什么算过、报告）见 `performance:performance-testing`；本文件只讲 k6 怎么写。

所有示例约定：

- 地址与凭据从 `__ENV` 注入：`BASE_URL`、`PERF_USER`、`PERF_PASS`。
- 每个请求都带 `tags.name`（业务动作），便于报告聚合。
- `sleep()` 表示思考时间；压满吞吐的场景去掉。
- 阈值仅为示例，真实值来自性能目标或基线。

## 一、只读列表查询

适用：分页列表、搜索、feed 流；最常见的 load 场景。

```js
import http from 'k6/http';
import { check, sleep } from 'k6';
import { SharedArray } from 'k6/data';

const paramsPool = new SharedArray('list-params', () =>
  JSON.parse(open('../data/list-params.json'))
);

export const options = {
  scenarios: {
    load: {
      executor: 'constant-arrival-rate',
      rate: 100,
      timeUnit: '1s',
      duration: '5m',
      preAllocatedVUs: 50,
      maxVUs: 200,
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<500', 'p(99)<1000'],
  },
};

export default function () {
  const p = paramsPool[__ITER % paramsPool.length];
  const res = http.get(
    `${__ENV.BASE_URL}/api/orders?page=${p.page}&size=${p.size}&sort=${p.sort}`,
    { tags: { name: 'order-list' } }
  );
  check(res, {
    'status 200': (r) => r.status === 200,
    'business code ok': (r) => r.json('code') === 0,
    'has items': (r) => Array.isArray(r.json('data.items')),
  });
  sleep(1);
}
```

要点：

- 分页/排序/过滤参数从数据池取，避免所有 VU 压同一页（缓存全命中，结论虚高）。
- 列表返回大时考虑 `discardResponseBodies: true`，除非断言需要 body。
- 深分页单独成场景：浅分页与深分页的数据库代价不是一个量级。

## 二、详情查询

适用：按 ID 取详情；重点是 ID 分布与缓存命中。

```js
const ids = new SharedArray('ids', () => JSON.parse(open('../data/ids.json')));

export default function () {
  const id = ids[Math.floor(Math.random() * ids.length)];
  const res = http.get(`${__ENV.BASE_URL}/api/orders/${id}`, {
    tags: { name: 'order-detail' }, // 不要用带 ID 的 tag
  });
  check(res, {
    'status 200': (r) => r.status === 200,
    'id matches': (r) => String(r.json('data.id')) === String(id),
  });
  sleep(1);
}
```

要点：

- ID 池要混合「热点 ID」与「长尾 ID」，否则只压到缓存。
- 404/业务不存在要单独确认：断言失败率飙升可能是数据池过期。

## 三、登录鉴权

### 共享 token（setup 一次登录）

```js
export function setup() {
  const res = http.post(
    `${__ENV.BASE_URL}/api/auth/login`,
    JSON.stringify({ username: __ENV.PERF_USER, password: __ENV.PERF_PASS }),
    { headers: { 'Content-Type': 'application/json' }, tags: { name: 'login' } }
  );
  check(res, { 'login ok': (r) => r.status === 200 });
  return { token: res.json('token') };
}

export default function (data) {
  http.get(`${__ENV.BASE_URL}/api/me`, {
    headers: { Authorization: `Bearer ${data.token}` },
    tags: { name: 'me' },
  });
}
```

### 每 VU 独立 token

适用：服务端按用户限流、会话隔离、要压登录接口本身。

```js
let token; // 每个 VU 各自的模块级变量

export default function () {
  if (!token) {
    const res = http.post(/* 登录 */);
    token = res.json('token');
  }
  // 业务请求带 token
}
```

要点：

- 共享 token 会把鉴权/会话成本从压测里抹掉；要测登录链路就单独建登录场景。
- 登录接口本身通常有限流/风控，压之前先确认不会封测试账号。

## 四、写操作（创建/更新）

适用：下单、提交、写入类接口；必须解决**数据隔离与清理**。

```js
import { group } from 'k6';

export default function () {
  const key = `perf-${__ENV.RUN_ID}-${__VU}-${__ITER}`;

  group('create', () => {
    const res = http.post(
      `${__ENV.BASE_URL}/api/orders`,
      JSON.stringify({ bizKey: key, amount: 1 }),
      { headers: { 'Content-Type': 'application/json' }, tags: { name: 'order-create' } }
    );
    check(res, { 'created': (r) => r.status === 200 || r.status === 201 });
  });

  group('read-after-write', () => {
    const res = http.get(`${__ENV.BASE_URL}/api/orders/by-key/${key}`, {
      tags: { name: 'order-read-after-write' },
    });
    check(res, { 'visible': (r) => r.status === 200 });
  });
}
```

要点：

- **数据带独立前缀/租户**（如 `perf-<runId>-`），清理按前缀批量删，不手工找。
- k6 内做清理不可靠（VU 崩溃/中断），清理脚本独立于压测运行：压前准备、压后按前缀清理。
- 写放大、幂等、唯一约束冲突要提前确认；重复 key 会压出「业务报错」而非性能问题。
- 写操作不要混进只读场景的同一指标，用 `tags.name` 分开。

## 五、混合链路（读写比例）

适用：模拟真实流量构成，如 80% 浏览 + 20% 下单。

```js
export const options = {
  scenarios: {
    browse: {
      executor: 'constant-arrival-rate',
      exec: 'browse',
      rate: 80,
      timeUnit: '1s',
      duration: '5m',
      preAllocatedVUs: 50,
      maxVUs: 200,
    },
    write: {
      executor: 'constant-arrival-rate',
      exec: 'write',
      rate: 20,
      timeUnit: '1s',
      duration: '5m',
      preAllocatedVUs: 30,
      maxVUs: 100,
    },
  },
};

export function browse() { /* 浏览链路 */ }
export function write() { /* 写链路 */ }
```

要点：

- 用多个 scenario + `exec` 指定函数，比在单函数里随机分支更清晰，指标也天然分开。
- 比例来自真实流量占比，不拍脑袋；比例变化 = 新基线。
- 两条链路共享下游资源时，要看**整体**资源饱和度，不只单链路指标。

## 六、数据驱动（JSON / CSV）

### JSON + SharedArray（推荐）

```js
import { SharedArray } from 'k6/data';

const rows = new SharedArray('rows', () => JSON.parse(open('../data/rows.json')));

export default function () {
  const row = rows[Math.floor(Math.random() * rows.length)];
  http.post(`${__ENV.BASE_URL}/api/search`, JSON.stringify(row), {
    headers: { 'Content-Type': 'application/json' },
    tags: { name: 'search' },
  });
}
```

### CSV

```js
import papaparse from 'https://jslib.k6.io/papaparse/5.1.1/index.js';
import { SharedArray } from 'k6/data';

const rows = new SharedArray('csv', () =>
  papaparse.parse(open('../data/rows.csv'), { header: true }).data
);
```

要点：

- `SharedArray` 全 VU 共享一份；不要在每个 VU 的 init 里各自 `JSON.parse` 大文件。
- `open()` 路径相对**调用它的脚本文件**；`data/` 与 `lib/` 层级不同，注意 `../data/`。
- 远程模块（`https://jslib.k6.io/...`）需要网络；离线环境把依赖 vendored 到仓库并在 README 说明。
- 数据量、分布、随机种子要写进报告；同一份数据才能对比基线。

## 七、文件上传 / 下载

```js
// 上传：open 在 init 阶段
const fileBin = open('../data/sample.bin', 'b');

export default function () {
  const res = http.post(`${__ENV.BASE_URL}/api/files`, {
    file: http.file(fileBin, 'sample.bin', 'application/octet-stream'),
  }, { tags: { name: 'file-upload' } });
  check(res, { 'uploaded': (r) => r.status === 200 });
}
```

```js
// 下载：不需要 body 时丢弃，避免内存/GC 干扰
http.get(`${__ENV.BASE_URL}/api/files/${id}`, {
  responseType: 'binary',
  discardResponseBodies: true,
  tags: { name: 'file-download' },
});
```

要点：

- 大文件下载会显著占用 k6 内存；真实验证下载耗时用 `http.get` 但不解析 body。
- 上传文件大小、数量、并发要单独定义场景；不要混在普通接口的 load 里。

## 八、尖峰 / 限流验证

适用：秒杀、突发流量、验证限流降级是否生效。

```js
export const options = {
  scenarios: {
    spike: {
      executor: 'ramping-arrival-rate',
      startRate: 10,
      timeUnit: '1s',
      preAllocatedVUs: 200,
      maxVUs: 1000,
      stages: [
        { duration: '30s', target: 10 },   // 基线流量
        { duration: '10s', target: 500 },  // 瞬时拉升
        { duration: '60s', target: 500 },  // 高峰维持
        { duration: '30s', target: 10 },   // 回落
      ],
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.05'], // 尖峰下允许更高错误率，按目标定
  },
};
```

要点：

- 重点是**行为验证**：限流是否按预期拒绝、降级是否生效、回落后是否恢复；不是单纯看 P95。
- 错误率阈值要显式放宽并有依据，不能为了「全绿」随意调。
- 跑之前确认压测环境不会触发真实告警/风控；共享环境提前通知。

## 九、长稳（soak）

```js
export const options = {
  scenarios: {
    soak: {
      executor: 'constant-arrival-rate',
      rate: 50,
      timeUnit: '1s',
      duration: '2h',
      preAllocatedVUs: 50,
      maxVUs: 200,
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<500'],
  },
};
```

要点：

- 关注**趋势**而非单点：内存、连接数、句柄、线程数、延迟是否随时间漂移。
- 压测过程中定期采样服务端资源指标；只有 k6 summary 不足以判断泄漏。
- 时长、数据量、采样间隔写进报告；中途重启服务则本次作废。

## 十、批量请求（http.batch）

适用：一次迭代内并发打多个独立接口（如首页聚合）。

```js
const responses = http.batch([
  ['GET', `${__ENV.BASE_URL}/api/banners`, null, { tags: { name: 'banners' } }],
  ['GET', `${__ENV.BASE_URL}/api/recommend?size=10`, null, { tags: { name: 'recommend' } }],
  ['GET', `${__ENV.BASE_URL}/api/notices`, null, { tags: { name: 'notices' } }],
]);
```

要点：

- `batch` 内请求并发发出，不代表真实用户串行加载顺序；要模拟串行就去掉 `batch`。
- 每个子请求单独 `tags.name`，否则指标混在一起无法归因。
- 混合链路优先用多 scenario，`batch` 只用于「同一时刻必然一起发」的聚合页。
