# RATIONALE —— 机制与原由

> 本文件解释各 skill 规则背后的机制与因果，纯给人看：方便理解与排查。模型执行不加载本文件；skill 正文只留规则与踩坑标签。

# python:python-data-access

## 为什么 async SQLAlchemy 要 expire_on_commit=False

commit 后实例默认全部过期，下次访问属性触发一次隐式 refresh 查询；async 下这种隐式 IO 会直接抛错（MissingGreenlet 一类）。工厂统一设 False，把过期策略交给显式 refresh。

# project:project-scaffold（工具链纪律）

## 为什么每个闸只有一个真相源、本地与 CI 跑同一条命令

配置散落、本地绿 CI 红、工具互相打架是 Python 项目质量失控的头号原因；单一真相源加同一条命令让三类失败同时消失，任何一处多真相源都会在版本漂移时重新裂开。

## 为什么慢检查（mypy/pytest）不进 pre-commit

pre-commit 每次提交都跑，慢检查让提交等待显著变长，开发者开始 --no-verify 绕钩子，闸门整体失效；快门留本地、全量门放 CI 是不牺牲合规率的唯一切分。

## 为什么分层要靠 import-linter 强制

Python 没有包可见性，语言层面拦不住 repository import service；没有契约工具时反向依赖数月内悄悄累积无人发现，重构时才爆雷。

## 为什么 coverage 只当下限不当目标

无断言的执行路径同样计入覆盖率，高数字不等于有验证；ratchet 防倒退加断言质量检查才构成行为证据。

# python:python-testing

## 为什么 httpx.ASGITransport 不执行 FastAPI 的 lifespan

ASGITransport 把请求直接喂给 ASGI app，不走 lifespan 事件协议；starlette TestClient 会在上下文块里跑 lifespan，行为差异出在这里。依赖 lifespan 建连接池/初始化 client 的应用，测试里拿到未初始化的 app，表现为首次请求 500 或连接池为空；修复是 asgi-lifespan 的 LifespanManager 显式跑一遍。

## 为什么 session 级 async fixture 要显式 loop_scope

pytest-asyncio 0.24 起默认每个测试用 function 级事件循环；session 级 fixture 在自己的循环里建 engine/连接，用例跑在另一循环，同一连接被两个循环使用即报 attached to a different loop。显式声明让 fixture 与用例同循环。

# python:python-performance-testing

## 为什么 cProfile 不适合看 IO 等待、也不适合线上采集

cProfile 挂解释器级调用钩子，每次函数调用都介入，放大 CPU 热点、压缩 IO 等待占比；统计口径是调用耗时，外部 IO 等待不以函数执行形式呈现，CPU 不高但慢的场景用它得不出结论。线上用 py-spy（采样不介入解释器）。

## 为什么容器里 py-spy 装不上、用不了

py-spy 依赖 ptrace 读目标进程栈，容器默认 seccomp/capabilities 不给 SYS_PTRACE，attach 直接失败；降级路径是把同场景流量拿到离线环境用 cProfile/pyinstrument 复现，结论注明环境差异。
