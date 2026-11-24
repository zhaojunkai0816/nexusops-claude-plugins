---
name: python-coding-method
description: Python FastAPI 后端编码方法论：类型优先、边界模型化、FastAPI 项目分层落位（运行时 Grep 项目现状定）、分批编码 + 每批 Gate、Python 常见陷阱对照。当用户要「写 Python 后端、实现 FastAPI 接口、分层怎么放、FastAPI 项目结构、Python 代码怎么写、Python 陷阱、分批编码」，或提到 Python 服务端编码时使用。不要用于：Python 工程门禁与工具配置（查 python:python-quality-gates）、接口边界建模与错误结构（查 python:python-api-design）、数据库访问与迁移（查 python:python-data-access）、异步并发正确性（查 python:python-async-runtime）、测试写法（查 python:python-testing）、Django/Flask 等其他框架、Java/前端等非 Python 栈。
user-invocable: false
paths:
  - "**/*.py"
---

# python-coding-method —— Python 后端编码方法论

Python 的编码纪律不是「照 Java 分层抄」，而是用动态语言的自由度换开发速度，同时用**类型 + 边界 + 工具**把自由度关进笼子。本 skill 给编码时的判断与落位方法；工程门禁归 [`python:python-quality-gates`](../python-quality-gates/SKILL.md)，接口建模归 `python:python-api-design`，数据访问归 `python:python-data-access`。

## 一、四条编码原则

1. **类型先写**：函数签名、公开类属性、边界返回值先定类型再写实现。`mypy --strict` 是门禁，不是可选检查。
2. **边界模型化**：外部数据（HTTP body、query、环境变量、消息、第三方返回值）一律先过 pydantic 模型，再进业务层。**禁裸 dict 跨层**——dict 一旦进 service，字段名就没有任何保证。
3. **依赖方向单向**：api → service → repository → models。Python 没有包可见性，靠目录结构 + `import-linter` 强制（见 `python:python-quality-gates` 第七节）。
4. **显式优于隐式**：不用 `**kwargs` 透传业务参数、不用全局可变状态、不靠 import 副作用初始化。看不懂数据从哪来，就是设计问题。

## 二、先确认项目现状（FastAPI）

本插件规范面向 **FastAPI**。开工前先 Grep 确认项目形态（项目现状是唯一真相）：

```bash
grep -E "fastapi|uvicorn|starlette" pyproject.toml uv.lock poetry.lock 2>/dev/null
ls src app 2>/dev/null
test -f alembic.ini && echo "alembic"
```

- FastAPI / Starlette 同构项目 → 用 [`references/fastapi-layout.md`](references/fastapi-layout.md) 的落位口径。
- 项目已有明确分层（哪怕是另一种命名）→ **按项目现状**，不按本 skill 改结构。
- 非 FastAPI 项目（Django / Flask 等）→ 本插件规范不适用，按项目既有约定执行并如实标「当前栈不在 python 插件覆盖范围」，不硬套 FastAPI 模板。

## 三、分批编码 + 每批 Gate

按「可独立验证的最小批次」写，不要一次写完整个 story：

| 批次 | 典型内容 | 批次 Gate |
| --- | --- | --- |
| 边界层 | pydantic 请求/响应模型、路由签名、错误映射 | Gate1 + 契约自查 |
| 业务层 | service 函数、领域规则、状态流转 | Gate1 + Gate3（核心逻辑 test-first） |
| 数据层 | repository、模型、迁移 | Gate1 + 条件·迁移（`alembic check`） |
| 外部集成 | HTTP/缓存/消息客户端 | Gate1 + Gate3（respx 打桩） |
| 胶水 | 依赖注入装配、启动配置 | Gate1 |

每批跑完再进下一批；红了当场修，不攒到最后。核心业务逻辑按 `tdd:tdd-method` test-first（先失败测试 → 最小实现 → 重构），纯 CRUD/胶水可 code-first 但必须补测试证据。

### 性能影响评估（每批必做）

性能不是「热点才管」的可选项。每批改动都必须回答三问并留结论，不允许「没想过」：

1. **放大效应**：这段代码在请求路径 / 循环体内 / 每请求执行吗？调用频次 × 单次成本会被放大多少？
2. **规模效应**：处理的数据量（行数 / 条数 / 字节）会随业务增长吗？有无全量加载、无界集合、缺分页、缺索引？
3. **重复与远程成本**：有无循环内 IO / 远程调用、重复计算、重复序列化、可复用结果没复用、await 串行化本可并发？

结论三态写进本批输出：`性能影响：无（理由） / 有（已按 X 处理） / 待确认（原因 + 待测点）`。

- 判定为「有」→ 按面加载 `python:python-data-access`（N+1/分页/eager loading）/ `python:python-async-runtime`（同步阻塞/并发）对照处理。
- 批内无法定论 → 列入待确认点，交付时给出验证方式（接口负载压测见 `performance:performance-testing`，Python profiling / 内存取证见 `python:python-performance-testing`），不得默认无影响。
- **评估必做 ≠ 微优化必做**：判定不是热点的，不做过度优化（可读性优先）；但「不做」是评估后的结论，不是跳过评估的理由。

## 四、业务层的写法

- **service 收业务规则**，不直接碰 HTTP 对象（`Request` / `Response` 不进 service）。
- **repository 收 SQL/ORM**，不返回 ORM 会话外的惰性对象（避免 `DetachedInstanceError`）；返回 pydantic 模型或明确的领域对象。
- **函数短、参数少**：超过 5 个参数用 pydantic 模型或 dataclass 聚合，别用位置参数硬堆。
- **异常有语义**：业务失败抛项目自定义异常（带错误码），不返回 `None` / 裸 `False` 表达失败。错误结构见 `python:python-api-design`。
- **纯函数优先**：能写成纯函数的逻辑不要挂到类上；需要状态才用类。
- **不吞异常**：`except Exception: pass` 是红线；捕获后要么处理、要么加日志再抛、要么收窄到具体异常类型。

## 五、注释与文档字符串（含需求追踪）

- **公开函数 / 类写 docstring（机器强制）**：ruff `D` 随 `ruff check` 跑——模块 / 类 / 公开函数与方法必须有 docstring，一句话说明「做什么 + 边界」；实现细节不写。中文兼容配置见 `python:python-quality-gates` 第三节。
- **需求追踪号**：非显然业务规则 / 取舍处，注释或 docstring 写「内容 + 完整需求 ID」尾注（如 `"""未读不可删：先读后删，未读副本删除拒绝（NOTIF-INV11）。"""`）；ID 写全（域前缀，不写裸 `AC5` / `§4.1`），不写 URL / 链接，禁「二轮 / 拍板 / 待确认」过程语言。
- **测试文件同样适用**：用例 docstring / 模块 docstring 写清对应 AC；写法见 `python:python-testing`。

## 六、常见陷阱（Top 10，完整清单见 reference）

1. **可变默认参数**：`def f(items: list = [])` → 用 `None` + 函数内初始化——默认值只在定义时求值一次，跨调用共享同一个 list。
2. **裸 `except` / `except Exception` 吞掉**：至少收窄类型，保留 `exc_info`——吞异常后故障不可见。
3. **naive datetime**：`datetime.now()` 无时区 → 统一 `datetime.now(UTC)`，存储用 UTC——跨时区比较/存储出错。
4. **循环内 IO / N+1 查询**：批量查询、`selectinload`、`gather` 并发——查询/往返次数随行数线性放大。
5. **async 函数里同步阻塞**：`requests`、同步 DB、`time.sleep`、大文件读写 → 见 `python:python-async-runtime`——一个阻塞调用卡住整个事件循环。
6. **可变对象共享**：模块级可变 list/dict 当缓存，多请求串数据。
7. **f-string 当日志模板**：日志级别关闭时仍会拼接 → 用 `logger.info("x=%s", x)` 或 structlog 惰性参数。
8. **`assert` 做业务校验**：`python -O` 下 assert 被移除 → 业务校验用显式 `if ... raise`。
9. **`is` 比较值**：小整数/字符串驻留造成「本地对线上错」→ 值比较用 `==`。
10. **宽泛的 `**kwargs` 透传**：参数拼错到运行时才发现 → 显式签名。

完整 30+ 条（含 `datetime`、`pathlib`、`contextmanager`、序列化、并发、异常链）见 [`references/python-pitfalls.md`](references/python-pitfalls.md)——写完一批自审时按对应分组对照必读，编码过程中不预载。

## 七、与项目约定的关系

- 项目有 AGENTS.md / `.claude/rules/` 时按项目实例化约定执行（Gate 真实命令、分层目录名、既有异常基类；缺失按本方法论执行，不凭记忆、不阻塞）。
- 项目已有模式优先：新增代码跟随现有目录与命名，不借机重构；确需偏离先在方案里说明。
- 结构性问题先查 code-review-graph 图谱（显式传 `repo_root`），配置/依赖类事实 Grep/Read。

## 八、产出前自查

- [ ] 框架与目录按项目现状 Grep 确认，未套用假设的模板。
- [ ] 所有入口/出口/配置有 pydantic 模型，无裸 dict 跨层。
- [ ] 公开函数与类属性有类型注解，`mypy --strict` 通过。
- [ ] 业务失败抛带错误码的异常，未用 `None`/`False` 表达。
- [ ] 无裸 `except`、无可变默认参数、无 naive datetime、无循环内 IO。
- [ ] 每批已做性能影响评估并留结论（无 / 有已处理 / 待确认）；判定为有的已按数据访问或异步规范处理。
- [ ] 核心逻辑有红-绿证据；每批 Gate1 证据齐全。
- [ ] 分层方向未被违反（`lint-imports` 通过）。
