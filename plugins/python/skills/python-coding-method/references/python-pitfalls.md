# Python 后端陷阱清单（完整版）

按「语言语义 / 数据结构 / 时间 / 异常 / 并发 / IO / 序列化 / 工程」分组。编码与自审时对照；P0 是必须拦截的，P1 是提醒，P2 是 review 建议。

## 语言语义

| 级 | ❌ 错误 | ✅ 正确 | 为什么 |
| --- | --- | --- | --- |
| P0 | `def f(items=[])` | `def f(items=None): items = items or []` | 默认值只求值一次，跨调用共享可变对象 |
| P0 | `except Exception: pass` | 收窄异常类型 + 日志 + 处理/重抛 | 吞异常后故障不可见 |
| P0 | `assert user.is_active` 做业务校验 | `if not user.is_active: raise ...` | `python -O` 移除 assert |
| P0 | `if x is 5` / `is "abc"` | `==` | `is` 比较身份，驻留行为不可依赖 |
| P1 | 函数参数超过 5 个 | pydantic 模型 / dataclass 聚合 | 位置参数错位运行时才发现 |
| P1 | `**kwargs` 透传业务参数 | 显式签名 | 拼错到运行时才发现，类型检查失效 |
| P1 | 模块级可变 list/dict 当缓存 | 显式缓存（Redis / `functools.lru_cache` 只读） | 多请求串数据 |
| P2 | 用 `type(x) == T` | `isinstance(x, T)` | 不支持子类 |

## 数据结构

| 级 | ❌ 错误 | ✅ 正确 | 为什么 |
| --- | --- | --- | --- |
| P1 | `for i in range(len(xs)): xs[i]` | `for x in xs` / `enumerate(xs)` | 可读性差、易越界 |
| P1 | 循环里 `list.append` 后再 `list(set(...))` 保序 | `dict.fromkeys(xs)` | 保序去重的标准写法 |
| P1 | 大列表全量 `sorted` 只为取前 N | `heapq.nlargest/nsmallest` | 内存与 CPU |
| P2 | 嵌套 dict 表示领域对象 | dataclass / pydantic 模型 | 字段无约束、无类型 |
| P2 | `dict.get(k) or default` 当默认值 | `dict.get(k, default)` | 显式假值会被误替换 |

## 时间与时区

| 级 | ❌ 错误 | ✅ 正确 | 为什么 |
| --- | --- | --- | --- |
| P0 | `datetime.now()` | `datetime.now(UTC)` | naive datetime 跨时区比较/存储出错 |
| P0 | `datetime.utcnow()`（3.12 已弃用） | `datetime.now(UTC)` | 返回 naive，语义错误 |
| P1 | `strptime` 不处理时区 | `datetime.fromisoformat` / 显式 tz | 解析结果依赖本地时区 |
| P1 | DB 存本地时间 | DB 存 UTC，展示层转时区 | 多地区/夏令时 |
| P2 | 手算月末/月初 | `calendar.monthrange` / `dateutil.relativedelta` | 边界错误 |

## 异常与错误处理

| 级 | ❌ 错误 | ✅ 正确 | 为什么 |
| --- | --- | --- | --- |
| P0 | 用 `None` / `False` 表示业务失败 | 抛带错误码的业务异常 | 调用方无法区分「没数据」和「失败」 |
| P1 | `raise ValueError("failed")` 给用户看 | 业务异常 + 用户可读信息 + 错误码 | 内部异常泄漏实现细节 |
| P1 | 捕获后 `raise` 丢失原始 traceback | `raise NewError(...) from e` | 保留异常链 |
| P1 | 在 `finally` 里 `return` | 清理逻辑不 return | 吞掉未处理异常 |
| P2 | 自定义异常层级过深 | 一个基类 + 少量语义子类 | 难以维护 |

## 并发与异步

| 级 | ❌ 错误 | ✅ 正确 | 为什么 |
| --- | --- | --- | --- |
| P0 | async 函数里 `requests.get` / 同步 DB / `time.sleep` | `httpx.AsyncClient` / async DB / `asyncio.sleep` | 阻塞整个事件循环 |
| P0 | 外部调用无 timeout | 每个 client 显式 timeout | 一个慢依赖拖死全服务 |
| P1 | `asyncio.gather` 不处理异常 | `return_exceptions=True` 或逐个处理 | 一个失败静默拖垮其余 |
| P1 | 在 async 里跑 CPU 密集 | `anyio.to_thread.run_sync` / 进程池 | GIL 下仍阻塞事件循环 |
| P1 | 共享可变状态跨协程 | 每请求独立状态 / 锁 | 协程交错导致数据竞争 |
| P2 | 无界 `create_task` | 有界并发（`Semaphore` / `TaskGroup`） | 任务爆炸 |

## IO 与资源

| 级 | ❌ 错误 | ✅ 正确 | 为什么 |
| --- | --- | --- | --- |
| P0 | 循环内逐条查库/发请求 | 批量查询 / `gather` 并发 | N+1 |
| P1 | `open()` 不 `with` | `with open(...) as f` | 异常路径泄漏句柄 |
| P1 | 一次读入大文件 | 流式/分块读 | 内存爆 |
| P1 | 在请求里做重 CPU/大文件处理 | 后台任务/队列 | 拖慢响应 |
| P2 | 拼接路径用字符串 | `pathlib.Path` | 跨平台与安全 |

## 序列化与数据边界

| 级 | ❌ 错误 | ✅ 正确 | 为什么 |
| --- | --- | --- | --- |
| P0 | 裸 dict 跨层传递 | pydantic 模型 | 字段名无保证、无法校验 |
| P0 | 响应直接返回 ORM 对象 | 响应模型 + 字段白名单 | 泄漏内部/敏感字段 |
| P1 | 手写 `json.dumps` 转模型 | pydantic `model_dump(mode="json")` | 时间/Decimal 等类型处理不一致 |
| P1 | 用 pickle 做缓存/消息序列化 | JSON / msgpack + 模型 | 反序列化 RCE 面 |
| P2 | 浮点存金额 | `Decimal` / 整数分 | 精度丢失 |

## 工程与依赖

| 级 | ❌ 错误 | ✅ 正确 | 为什么 |
| --- | --- | --- | --- |
| P0 | `print` 打日志 | `logging` / `structlog` | 无级别、无结构、无法采集 |
| P0 | 日志 f-string 拼敏感数据 | 惰性占位符 + 脱敏 | 性能与泄漏 |
| P1 | 散读 `os.environ` | pydantic-settings 统一配置 | 缺项到运行时才炸 |
| P1 | import 时建连接/起线程 | `lifespan` / 显式初始化 | 测试与多 worker 异常 |
| P1 | 循环 import 靠函数内 import 绕 | 调整依赖方向 | 掩盖分层问题 |
| P2 | 用 `sys.path.append` 改导入路径 | 正确打包/安装 | 环境相关、不可复现 |
