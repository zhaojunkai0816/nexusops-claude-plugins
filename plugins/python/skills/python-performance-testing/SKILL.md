---
name: python-performance-testing
description: Python/FastAPI 性能量化取证：cProfile/pyinstrument 函数耗时、py-spy 在线采样与火焰图、tracemalloc 内存增长、asyncio 慢回调与任务堆积检测、SQLAlchemy 查询次数与 N+1 证据、事件循环阻塞定位。当用户要「Python 性能分析、cProfile、py-spy、火焰图、函数耗时、内存泄漏、tracemalloc、asyncio 慢、事件循环阻塞、查询次数、N+1 取证、FastAPI 接口慢」时使用。不要用于：接口/服务负载压测（查 performance:performance-testing，k6）、编码层怎么写才快（查 python:python-coding-method / python-data-access / python-async-runtime）、数据库执行计划与索引（查 db:db-performance-testing）、Java/JVM 性能。
user-invocable: false
---

# python-performance-testing —— Python 性能怎么取证

本 skill 管**函数 / 协程 / 内存 / 查询次数**级的证据。接口负载与容量用 k6（`performance:performance-testing`），编码层纪律用 `python:python-coding-method` 及其数据访问 / 异步 skill。

## 一、先分流：CPU、等待还是查询多

| 现象 | 先看 | 工具 |
| --- | --- | --- |
| CPU 高、接口慢 | 函数耗时分布 | cProfile / pyinstrument / py-spy |
| CPU 不高但慢 | 等 IO / 等锁 / 事件循环被阻塞 | py-spy、asyncio debug、日志时间戳 |
| 内存持续涨 | 对象增长 | tracemalloc、堆快照 |
| 接口慢但函数都快 | 查询次数多 / N+1 | SQL 日志计数、`echo=True` |
| 周期性卡顿 | 慢回调 / 同步阻塞跑在事件循环 | asyncio slow callback |

## 二、函数耗时：cProfile / pyinstrument

```bash
# 脚本/命令行入口（Windows 无 python3 常名时用 python/py）
python3 -m cProfile -o profile.out -m app.main
python3 -c "import pstats; pstats.Stats('profile.out').sort_stats('cumulative').print_stats(30)"
```

- 看 **cumulative** 找调用链成本，看 **tottime** 找自身热点；两者都高才是真热点。
- cProfile 开销较大，只用于离线/单次复现；它对 IO 等待的刻画也偏弱。
- pyinstrument 输出树状调用链，更适合看「时间花在哪一层」，适合 Web 请求：

```bash
pyinstrument -m uvicorn app.main:app --port 8000
pyinstrument -r html -o profile.html script.py
```

## 三、在线采样：py-spy

```bash
# 实时看当前栈（不侵入、不停服务）
py-spy top --pid <pid>

# 采样生成火焰图（30 秒）
py-spy record -o flame.svg --pid <pid> --duration 30
```

- 生产/容器内使用需确认权限（`--nonblocking` 减少停顿）；容器无 ptrace 权限装不上 py-spy 时，降级用 cProfile / pyinstrument 对同一场景离线复现取证（见第二节），结论注明取证环境与线上的差异。
- 火焰图看平台宽度，不看单个尖峰。
- `py-spy dump --pid <pid>` 连续抓几次，看线程是否卡在同一点。

## 四、异步与事件循环

```python
import asyncio

loop = asyncio.get_running_loop()
loop.set_debug(True)          # 慢回调告警（默认阈值 0.1s）
loop.slow_callback_duration = 0.05
```

- 慢回调告警 = 有同步代码/CPU 计算跑在事件循环里，对应 `python:python-async-runtime` 的「禁同步阻塞」。
- 关注任务数增长（`asyncio.all_tasks()` 数量）、未消费的异常、`gather` 是否变成串行。
- 同步库（requests / 阻塞 ORM / 文件 IO）在 async 路由里调用，用 py-spy 能看到栈停在 socket/read 上——别只看日志。

## 五、内存：tracemalloc

```python
import tracemalloc

tracemalloc.start(25)          # 保留 25 帧
snapshot = tracemalloc.take_snapshot()
for stat in snapshot.statistics("lineno")[:20]:
    print(stat)
```

- 在「稳定运行一段」与「怀疑泄漏点之后」各取一次快照，按 `compare_to` 看净增长。
- 常见来源：全局缓存无上限、闭包持有大对象、请求上下文未清理、连接/任务未关闭。

## 六、查询次数与 N+1 取证

```python
# 开发环境打开 SQL 日志
engine = create_async_engine(url, echo=True)

# 或按请求统计执行次数（示意）
from sqlalchemy import event
count = 0
@event.listens_for(engine.sync_engine, "before_cursor_execute")
def _count(conn, cursor, statement, parameters, context, executemany):
    global count
    count += 1
```

- 一次列表请求执行次数应接近常数；随返回条数线性增长就是 N+1。
- 结合 `python:python-data-access` 的 eager loading / 分页改法。
- 单条 SQL 的执行计划与索引 → `db:db-performance-testing`。

## 七、判定与产物

- 结论四要素：热点位置（函数/协程/查询）+ 调用次数 + 单次耗时 + 占比；缺一不成立。
- 优化前后用同一输入、同一数据量、同一环境对比；只报「感觉快了」不算。
- 结论落 `.claude/specs/<specId>/performance/`；稳定结论进项目架构/容量文档。
- 端到端负载与基线对比 → `performance:performance-testing` 的 k6 场景。

## 红线

- **禁**只看一次 profiling 就下结论——至少覆盖目标场景的一次完整请求。
- **禁**在事件循环里用阻塞库做性能修复（那是换了个慢法）。
- **禁**线上 py-spy 采样不打招呼、不限时长。
- **禁**拿不同数据量 / 不同环境的耗时直接比较。
