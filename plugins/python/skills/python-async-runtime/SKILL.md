---
name: python-async-runtime
description: Python 异步与并发正确性规范（FastAPI/async 服务）：async 里禁同步阻塞、外部调用强制 timeout、TaskGroup/gather 错误传播、取消与优雅关闭、后台任务边界、同步库桥接、GIL 与进程池、分布式锁与幂等防重。当用户要「async 怎么写、异步阻塞、事件循环、asyncio、TaskGroup、gather、超时、后台任务、并发、GIL、asyncio 里调同步库、FastAPI 并发、防重复提交」，或提到 Python 异步正确性时使用。不要用于：单测写法（查 python:python-testing）、数据库访问细节（查 python:python-data-access）、Java 并发（查 java:java-concurrency-guard）、前端并发。
user-invocable: false
paths:
  - "**/*.py"
---

# python-async-runtime —— Python 异步与并发正确性

FastAPI 的 async 路由跑在单一事件循环上：**一个同步阻塞调用会卡住整个 worker 的所有请求**。Python 异步的坑不在语法，而在「以为在并发，其实在排队」和「一个慢依赖拖死全服务」。

## 一、async 函数里禁同步阻塞

以下操作在 `async def` 里出现即红线：

| 阻塞操作 | 替代 |
| --- | --- |
| `requests.get/post` | `httpx.AsyncClient` |
| 同步 DB 驱动（psycopg2、同步 SQLAlchemy session） | async 引擎/驱动（asyncpg + `AsyncSession`） |
| `time.sleep()` | `asyncio.sleep()` |
| `open()` 大文件读写 | `anyio.to_thread.run_sync` / `aiofiles` |
| CPU 密集计算（图像、加密、大循环） | `anyio.to_thread.run_sync`（线程池）或进程池/任务队列 |
| 同步 SDK（无 async 版） | `anyio.to_thread.run_sync(client.call)` 包一层 |
| `subprocess.run()` | `asyncio.create_subprocess_exec()` |
| 同步锁 `threading.Lock` 跨协程 | `asyncio.Lock` |

判定方法：**这段代码会让线程等待吗**？会，就不能直接放在 async 路径里。

## 二、外部调用必须带 timeout

没有 timeout 的外部调用，是「一个依赖挂了，整个服务挂」的直接原因。

```python
import httpx

client = httpx.AsyncClient(
    base_url=settings.upstream_url,
    timeout=httpx.Timeout(connect=2.0, read=5.0, write=5.0, pool=2.0),
)
```

- 每个 client 显式 timeout；不同上游按 SLA 配，不用一个全局值糊弄。
- 重试用 `tenacity`，带指数退避 + jitter + 最大次数；**只对幂等操作重试**。
- 连接池复用 client，不要在请求里反复创建 `AsyncClient`（每次新建丢连接池）。
- 下游错误映射成项目业务异常，不把 httpx 异常透到 API 层。

## 三、并发编排

```python
import asyncio

# 多个独立调用并发
results = await asyncio.gather(a(), b(), c(), return_exceptions=True)

# 结构化并发（3.11+，推荐）
async with asyncio.TaskGroup() as tg:
    t1 = tg.create_task(fetch_a())
    t2 = tg.create_task(fetch_b())
# 任一失败，其余被取消，异常以 ExceptionGroup 抛出
```

纪律：

- `gather` 默认一个失败不会取消其余任务；需要「一个失败就整体失败」用 `TaskGroup`，需要「部分成功」用 `return_exceptions=True` 并逐条处理。
- Python < 3.11 没有 `TaskGroup`：`gather` 收集 task 引用，异常时手动 `cancel()` 其余任务，对齐「一个失败整体取消」语义；`requires-python` 升到 3.11+ 后换回 `TaskGroup`。
- 并发数要有界：大量任务用 `asyncio.Semaphore` 限流，不要无界 `create_task`。
- 不要在协程间共享可变状态；需要共享时用 `asyncio.Lock` 或改为消息传递。
- 避免「fire-and-forget」任务无人持有引用（可能被 GC 取消）——用 `TaskGroup` 或在应用级 `BackgroundTasks`/队列里管理。

## 四、取消与优雅关闭

- 捕获 `asyncio.CancelledError` 后**必须重新抛出**（除非在做清理）；吞掉取消会让关闭流程卡住。
- 清理逻辑放 `finally`，不要放 `except`。
- FastAPI 用 `lifespan` 管理启动/关闭：创建连接池、HTTP client，关闭时 `await client.aclose()`、`await engine.dispose()`。
- 长任务定期检查取消（`await asyncio.sleep(0)` 让出控制权），不要写不可中断的死循环。

## 五、后台任务边界

| 场景 | 用什么 |
| --- | --- |
| 请求内少量、可丢弃的收尾（发通知、写审计） | FastAPI `BackgroundTasks` |
| 耗时/需重试/需持久化 | 任务队列（arq / celery），**不要**用后台线程或内存队列 |
| 定时任务 | 调度器（APScheduler / 平台定时任务），不在 web 进程里起 sleep 循环 |

- `BackgroundTasks` 仍在 web 进程里跑，进程重启即丢；重要任务必须进队列。
- 队列任务必须幂等（至少一次投递，可能重复执行）。

## 六、同步/异步桥接

- 同步库没有 async 版：`await anyio.to_thread.run_sync(fn, *args)`，并注意线程池大小。无替代且桥接后仍顶不住（调用慢且高频）按降级链走：`run_sync` 桥接 → 设线程池上限 → 转任务队列削峰（见第五节），不在请求路径硬扛。
- 反之，在同步代码里调 async：用 `asyncio.run()`（仅限脚本/CLI 入口），**不要**在已运行的事件循环里调用（会报 `RuntimeError`）。
- 不要用 `nest_asyncio` 打补丁——它掩盖架构问题。

## 七、GIL 与进程模型

- GIL 下多线程只对 IO 有效；CPU 密集用 `ProcessPoolExecutor` 或独立 worker/任务队列。
- FastAPI 生产用 `gunicorn -k uvicorn.workers.UvicornWorker -w <N>` 或多个 uvicorn worker；`N` 按 CPU 核数与内存定，不是越大越好（每个 worker 独立连接池）。
- 同步路由（`def`）FastAPI 会丢线程池执行；**同步阻塞代码写成 `def` 路由**比写成 `async def` 里阻塞更安全，但不能因此滥用——I/O 密集仍应 async。

## 八、锁、幂等与防重

- 进程内锁只在单 worker 有效；多 worker/多实例必须用分布式锁（Redis `SET NX PX` + 唯一 token 释放，或 Redisson 等价方案）。
- 幂等优先于锁：业务唯一键 + 数据库唯一约束是最终防线，分布式锁只是减少并发。
- 短持有锁（防超卖）要续期 + 唯一 token 释放；长持有锁（防连点）设合理 TTL——两者不能互换。
- 缓存击穿防护用「互斥重建 + 逻辑过期」，不要简单给所有 key 加同一个长锁。

## 九、自查

- [ ] async 路径无 requests / time.sleep / 同步 DB / 大文件同步 IO / CPU 密集直跑。
- [ ] 每个外部调用有显式 timeout 与有限重试。
- [ ] 并发有界，失败传播方式明确（gather / TaskGroup）。
- [ ] CancelledError 未被吞，lifespan 正确释放资源。
- [ ] 重要后台任务进队列且幂等，未用内存队列冒充。
- [ ] 多实例场景的锁是分布式锁，幂等有数据库唯一约束兜底。
