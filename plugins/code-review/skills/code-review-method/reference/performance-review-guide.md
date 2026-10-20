# 性能审查

信号导向：先扫信号命中，再对反例定位。阈值表判「多差算问题」；资源生命周期类（未清理的监听器 / 定时器 / 连接）的信号清单在 [common-bugs-checklist.md](common-bugs-checklist.md) 通用节。

## 阈值速查

| 指标 | 好 | 需改进 | 差 |
| --- | --- | --- | --- |
| LCP（最大内容绘制） | ≤ 2.5s | 2.5-4s | > 4s |
| INP（交互响应） | ≤ 200ms | 200-500ms | > 500ms |
| CLS（布局偏移） | ≤ 0.1 | 0.1-0.25 | > 0.25 |
| JS Bundle | < 200KB | 200-500KB | > 500KB |
| API 响应 | < 100ms | 100-500ms | > 500ms |
| 单条 DB 查询 | < 50ms | 50-200ms | > 200ms |

## 数据库

### N+1 查询

```python
# ❌ 1 + N 次：列表一次，循环体每个关联再查一次
users = User.objects.all()
for user in users:
    print(user.profile.bio)   # 每用户一次查询

# ✅ eager loading 共 2 次
users = User.objects.select_related('profile').all()
# 多对多用 prefetch_related('tags')
```

```typescript
// TypeORM 同款
// ❌
const users = await userRepository.find();
for (const user of users) {
  const posts = await user.posts;   // 循环内查询
}
// ✅
const users = await userRepository.find({ relations: ['posts'] });
```

### 循环内查询 → 批量

```python
# ❌ 循环内逐条查询
for id in user_ids:
    cursor.execute("SELECT * FROM users WHERE id = %s", (id,))

# ✅ 一次 IN
cursor.execute("SELECT * FROM users WHERE id IN %s", (tuple(user_ids),))
```

### 索引失效

```sql
-- ❌ 函数操作让索引失效
SELECT * FROM users WHERE YEAR(created_at) = 2024;
-- ✅ 范围查询走索引
SELECT * FROM users
WHERE created_at >= '2024-01-01' AND created_at < '2025-01-01';

-- ❌ 前缀通配符
SELECT * FROM products WHERE name LIKE '%phone%';
-- ✅ 前缀匹配
SELECT * FROM products WHERE name LIKE 'phone%';
```

- [ ] WHERE / JOIN 列有索引？复合索引列序匹配查询？
- [ ] `SELECT *`（该只取需要的列）？大表查询无 `LIMIT`？
- [ ] 拿不准时 `EXPLAIN` 看执行计划再报

## API

```javascript
// ❌ 列表全量返回
app.get('/users', async (req, res) => {
  const users = await User.findAll();   // 可能 10 万条
  res.json(users);
});

// ✅ 分页 + 上限封顶
app.get('/users', async (req, res) => {
  const page = parseInt(req.query.page) || 1;
  const limit = Math.min(parseInt(req.query.limit) || 20, 100);  // 最大 100
  ...
});
```

- [ ] 列表接口分页、每页上限封顶？
- [ ] 热点数据有缓存（Redis / HTTP `Cache-Control` + `ETag`）？
- [ ] 响应压缩（gzip/brotli）？只返回必要字段？
- [ ] 公共端点限流？

## 算法与数据结构

```javascript
// ❌ 循环内 includes——整体 O(n²)
function removeDuplicates(arr) {
  const result = [];
  for (const item of arr) {
    if (!result.includes(item)) result.push(item);  // includes 是 O(n)
  }
  return result;
}
// ✅ Set，O(n)
function removeDuplicates(arr) {
  return [...new Set(arr)];
}

// ❌ 热路径上 find 线性查找
function getUser(id) {
  return users.find(u => u.id === id);   // O(n)
}
// ✅ Map，O(1)
const userMap = new Map(users.map(u => [u.id, u]));
function getUser(id) {
  return userMap.get(id);
}
```

- [ ] 嵌套循环 / 循环内线性查找（`includes`、`find`、`indexOf`）→ Set / Map
- [ ] 深递归无界——栈溢出风险，改迭代
- [ ] 循环内构造大中间数组（链式 `.map().filter().map()` 各一遍）→ 单遍循环

## 低级效率反模式

**高信号密度区**——不涉架构，纯局部失误：

- [ ] 同一函数 / 查询在同一请求或渲染里被重复调用？
- [ ] **循环不变量（loop-invariant）在循环内反复执行**？

```typescript
// ❌ 循环内重复读 + 解析同一配置
for (const path of paths) {
  const config = JSON.parse(fs.readFileSync("config.json", "utf-8"));
  processFile(path, config);
}
// ✅ 提到循环外
const config = JSON.parse(fs.readFileSync("config.json", "utf-8"));
for (const path of paths) processFile(path, config);
```

- [ ] **独立的 async 操作顺序 `await`**？

```typescript
// ❌ 顺序等待两个互不依赖的请求
const a = await fetchA();
const b = await fetchB();
// ✅ 并发
const [a, b] = await Promise.all([fetchA(), fetchB()]);
// Python: asyncio.gather；Rust: tokio::join!
```

- [ ] **热路径膨胀**：模块级 / import 时代码执行重操作（文件 I/O、网络、大对象构造）？per-request 路径里有可延迟的初始化？
- [ ] **无界数据结构**：全局 dict / list / 缓存没有 max-size 或 TTL？累积型队列、metrics buffer 无上限？

```python
# ❌ 无界缓存——只进不出
_cache: dict[str, Any] = {}

# ✅ 有界 LRU
from functools import lru_cache

@lru_cache(maxsize=256)
def get_cached(key: str) -> Any:
    return expensive_computation(key)
```

## 前端

- [ ] **LCP 元素懒加载**（首屏大图 `loading="lazy"` 是反模式，该 `fetchpriority="high"`）
- [ ] 媒体无尺寸声明 → CLS（该 `width/height` 或 `aspect-ratio`）；动态插入内容未预留空间（`min-height`）
- [ ] 动画 `width` / `height` / `top` / `left`（触发 layout，该 `transform`）；`transition: all`
- [ ] 列表 >100 项未虚拟化（`react-window` 等）
- [ ] 整库导入（`import _ from 'lodash'`、`moment`）→ 按需导入（`lodash/debounce`、`date-fns`）
- [ ] 路由级代码分割缺失（全部打包进首屏）
- [ ] 字体无 `font-display: swap`

## 内存泄漏

（信号清单见 [common-bugs-checklist.md](common-bugs-checklist.md) 通用·资源生命周期，此处给代码模式。）

```javascript
// ❌ 监听器 / 定时器 / WebSocket 不清理——组件卸载后仍占用
useEffect(() => {
  window.addEventListener('resize', handleResize);
  const timer = setInterval(fetchData, 5000);
  const ws = new WebSocket('wss://...');
  return () => clearInterval(timer);   // 只清了一样
}, []);

// ✅ 每一种获取都要有对应清理
useEffect(() => {
  window.addEventListener('resize', handleResize);
  const timer = setInterval(fetchData, 5000);
  const ws = new WebSocket('wss://...');
  return () => {
    window.removeEventListener('resize', handleResize);
    clearInterval(timer);
    ws.close();
  };
}, []);
```

```javascript
// ❌ 闭包持有大对象——handler 活多久大数组就活多久
function createHandler() {
  const largeData = new Array(1000000).fill('x');
  return function handler() {
    console.log(largeData.length);
  };
}
// ✅ 只留需要的值
function createHandler() {
  const length = new Array(1000000).fill('x').length;
  return function handler() {
    console.log(length);
  };
}
```
