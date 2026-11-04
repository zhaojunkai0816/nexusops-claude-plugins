---
name: python-observability
description: Python 服务端可观测规范（FastAPI）：stdlib logging/structlog 统一门面、JSON 结构化日志、trace_id contextvars + 中间件、访问日志、错误日志与异常链、PII 脱敏、Prometheus 指标、OpenTelemetry 埋点边界。当用户要「Python 日志规范、logging 配置、structlog、结构化日志、trace_id、链路追踪、访问日志、指标、Prometheus、OpenTelemetry、日志脱敏、打日志」，或提到 Python 可观测时使用。不要用于：日志性能与级别选择以外的业务审查、前端埋点、Java 日志（查 java:java-logging）、测试写法（查 python:python-testing）。
user-invocable: false
paths:
  - "**/*.py"
---

# python-observability —— Python 服务端可观测

日志、指标、追踪三条线的目标是**线上问题能在分钟级定位**：知道哪个请求、哪次调用、哪个下游慢/错。Python 服务端统一用 stdlib `logging` 门面 + structlog 结构化输出，不各写各的。

## 一、日志门面

- 每个模块顶部 `logger = logging.getLogger(__name__)`，不用 root logger、不传字符串模块名。
- 业务代码只用 `logger.info/warning/error/exception`，**禁 `print`**（ruff `T20` 会拦）。
- 参数用惰性占位符：`logger.info("user created id=%s", user.id)`；**禁 f-string / `%` 预拼接**（级别关闭时也白算，且易被当成注入面）。
- 异常日志用 `logger.exception("...")`（自动带 traceback）或 `logger.error("...", exc_info=True)`；不要只打 `str(e)`。
- 一条日志一个事件，不把多个事件拼一行；也不要把整个对象 `repr()` 打出来。

## 二、配置收口

```python
import logging.config

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s %(levelname)s %(name)s trace_id=%(trace_id)s %(message)s",
        },
    },
    "filters": {"trace": {"()": "app.core.logging.TraceIdFilter"}},
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "default",
            "filters": ["trace"],
        },
    },
    "root": {"level": "INFO", "handlers": ["console"]},
}
```

- 配置在应用启动时执行一次；**禁止**在 import 时 `basicConfig()`（测试/多 worker 行为不可控）。
- 生产输出 JSON（structlog 或自定义 formatter），本地可读文本；同一份配置按环境切换。
- 第三方库日志级别单独压（`httpx` / `sqlalchemy.engine` 默认别开 DEBUG）。
- 日志级别：`DEBUG` 本地排查、`INFO` 关键业务事件、`WARNING` 可恢复异常、`ERROR` 需人工介入、`CRITICAL` 服务不可用。**不要什么都用 INFO**。

## 三、trace_id 贯穿

```python
import contextvars
import logging
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

trace_id_var: contextvars.ContextVar[str] = contextvars.ContextVar("trace_id", default="-")


class TraceIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.trace_id = trace_id_var.get()
        return True


class TraceIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        trace_id = request.headers.get("X-Trace-Id") or uuid.uuid4().hex
        token = trace_id_var.set(trace_id)
        request.state.trace_id = trace_id
        try:
            response = await call_next(request)
            response.headers["X-Trace-Id"] = trace_id
            return response
        finally:
            trace_id_var.reset(token)
```

- 优先级：上游传入的 `X-Trace-Id` → 新建；响应头回传，方便前后端对账。
- 用 `contextvars` 而不是把 trace_id 一路当参数传；异步任务/线程池里要显式复制 context（`contextvars.copy_context().run(...)`）。
- 日志 filter 从 contextvar 取值注入每条日志；错误响应里也带 trace_id（见 `python:python-api-design`）。
- 后台任务/队列消费要继承或新建 trace_id，并在日志里标明。

## 四、访问日志

- 记录：方法、路径（**不含 query 里的敏感参数**）、状态码、耗时、trace_id、客户端 IP（按需）。
- 不记录：请求体、响应体、Authorization、Cookie、密码、token。
- 5xx 单独告警；4xx 按错误码聚合看趋势，不要都当异常。
- 慢请求阈值（如 >1s）单独打 WARNING，便于定位性能问题。

## 五、错误日志

- 未捕获异常在全局 handler 里 `logger.exception`，带 trace_id + 路径 + 关键业务标识（如 user_id），**不带**请求体全文。
- 已知业务异常（`AppError`）按级别打：客户端错误 `INFO/WARNING`，服务端错误 `ERROR`。
- 同一异常不要既在 service 又在 handler 重复打——只在边界打一次，避免日志风暴。
- 异常链保留：`raise X from e`，日志里 `exc_info` 完整。

## 六、PII 与敏感数据

- 日志/指标/trace attribute 里禁止出现：密码、token、身份证、手机号全量、银行卡、密钥、完整请求体。
- 需要定位时打脱敏值：`phone=138****1234`、`user_id=<内部 id>`。
- pydantic 敏感字段用 `SecretStr`，序列化默认不输出；自定义 `__repr__` 不打印密钥。
- 日志脱敏用 filter/processor 统一做，不靠每个调用点自觉。

## 七、指标

- 用 `prometheus-fastapi-instrumentator` 暴露 `/metrics`（或项目既有方案），至少：请求数、延迟分布、错误率、依赖健康。
- 业务指标按需加：订单创建数、支付成功率；指标标签**低基数**（不要用 user_id / trace_id 当 label）。
- `/metrics` 端点不对外网暴露，走内网/鉴权。

## 八、追踪（可选）

- 已接入 OpenTelemetry 时，FastAPI / httpx / SQLAlchemy 用官方 instrumentation 自动埋点，不手写 span 满天飞。
- 自定义 span 只加在关键业务链路（跨服务调用、重任务），span attribute 同样遵守 PII 纪律。
- 未接入不强行引入；先把日志 + trace_id + 指标做扎实。

## 九、自查

- [ ] 无 `print`，模块级 logger 用 `__name__`。
- [ ] 日志用惰性占位符，无 f-string 预拼接。
- [ ] 异常用 `logger.exception` / `exc_info=True`，保留 traceback。
- [ ] trace_id 从入口贯穿到下游与响应头，日志自动注入。
- [ ] 访问日志不含请求体/敏感头，慢请求有单独信号。
- [ ] 敏感字段脱敏统一做，SecretStr 未泄漏。
- [ ] 指标标签低基数，`/metrics` 不暴露公网。
