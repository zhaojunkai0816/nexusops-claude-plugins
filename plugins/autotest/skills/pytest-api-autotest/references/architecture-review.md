# architecture-review —— AO 四层架构合规审查（审查形态）

审查代码是否符合 AO 四层架构。只给**可勾选的清单**（signal → 验证 → 失败症状），模板照 [dev-workflow.md](dev-workflow.md) 抄，规则红线详见 [structure-rules.md](./structure-rules.md)「一」。

## 分级约定（对齐仓库 P0/P1/P2 哲学）

- **P0（必须改）**：跨层红线——依赖成环、层纯度被破（AO 写业务/Service 直连客户端等）。不拆会污染整条链路。
- **P1（提醒改）**：约定偏离——没用项目基类/工具、命名不符、序列化方式错。项目采用前提下的团队约定。
- **P2（建议）**：可读性/完备性——docstring、title 细节。review 建议不强拦。

## 审查流程（4 步）

1. **定位层**：先判断被审文件属于 Model / AO / Factory / Service / Fixture 哪一层（看目录）。
2. **逐项过清单**：按下表逐条验证，记录命中的级别。
3. **查反模式**：逐条对照 [structure-rules.md](./structure-rules.md)「一」的跨层红线表（本 skill 不复制该表）。
4. **跨层一致性**：依赖方向、命名、Allure 标签是否贯通。

## Model 层审查

| 级 | 信号 | 验证 | 失败症状 |
| --- | --- | --- | --- |
| P1 | 类继承 | 继承项目 Model 基类（若有，如 JavaBaseModel），非裸 pydantic | 序列化不带 alias/extra |
| P0 | Request/Response 分离 | `XxxRequest`/`XxxResponse` 后缀，未一类两用 | 一个类既当请求又当响应 |
| P1 | 不照搬实体表 | 只含链路读取字段，docstring 注明省略原因 | 字段一堆后端自动填充/只写项 |
| P1 | 标量 data | 标量用项目响应包装类泛型（若有，如 `ApiResult[T]`），无空 `XxxResponse` | 为 bool/int 造空响应类 |
| P1 | Field 约定 | 必填 `Field(...)` / 可选 `Field(None)` | 裸 `x: str` 无 description |
| P2 | 分组校验 | 项目后端校验链分组（若有，如 jakarta groups）→ 私有基类 + 分组子类 | 一个 Request 混多组必填 |

## AO 层审查

| 级 | 信号 | 验证 | 失败症状 |
| --- | --- | --- | --- |
| P1 | 继承项目 AO 基类 | 类签名 `(api_client, endpoints)`（若有，如 BaseAO） | 自建 HTTP 客户端 |
| P0 | 纯通信 | 无 `if response.code` / 无 `context.` / 无 factory | AO 里写业务逻辑 |
| P0 | 序列化 | 用项目 Model 序列化方法（若有，如 `to_payload()`），无裸 `model_dump()` | 后端收到 snake_case / None 脏字段 |
| P1 | 一 Controller 一 AO | 端点常量都属同一 Controller | 一个 AO 混多个 Controller |
| P1 | 端点常量 | 用项目端点常量（若有，如 `Endpoints.X`），无魔法字符串 | 路径散落字符串 |
| P0 | 无反向依赖 | 不 import Service | AO 依赖 Service（成环） |

## Factory 层审查

| 级 | 信号 | 验证 | 失败症状 |
| --- | --- | --- | --- |
| P1 | 继承项目 Factory 基类 | 构造 `(fake)`，存 `self._fake`（若有，如 BaseFactory） | 自建数据生成 |
| P1 | 注入项目 Fake 工具 | 无 `from faker import Faker`（用项目 Fake，若有） | 绕过唯一性封装 |
| P0 | 纯函数 | 无网络 / 无 `context` 参数 / 无副作用 | Factory 发请求或改全局 |
| P1 | 命名 | 方法 `build_*`，返回 `*Request` | `get_*`/`make_*` 命名 |
| P2 | 必填显式 | 必填参数显式列出，可选走 `**overrides` | 全 `**kwargs` 无类型 |

## Service 层审查

| 级 | 信号 | 验证 | 失败症状 |
| --- | --- | --- | --- |
| P0 | 注入 AO+Factory | 构造 `(xxx_ao, xxx_factory)`，**无 `api_client`** | Service 直连客户端 |
| P0 | 不持项目 Fake | 无 `self._fake` | Service 持有数据生成器 |
| P1 | context 取参 | 项目测试上下文取参（若有，如 `test_context.get_or_raise(CtxKeys.X)`） | 魔法字符串 key |
| P0 | 用 Factory | `self.user_factory.build_*`，无手搓 Request | `XxxRequest(...)` 直构 |
| P0 | 硬断言 | 项目断言工具硬断言（若有，如 `assert_api_result_success` / `require_success`，无 `check_*`） | Service 里用软断言 |
| P1 | 返回业务数据 | 返回 dict / model，非项目响应包装类 | 把响应包装类抛给上层 |
| P1 | 写回 context | 结果写回项目测试上下文（若有）供后续步骤 | 跨步骤靠返回值传 |

## Fixture 装配审查

| 级 | 信号 | 验证 | 失败症状 |
| --- | --- | --- | --- |
| P1 | scope | session 级（ao/factory/service） | function 级导致每用例重建 |
| P1 | AO 依赖 | 依赖项目登录 fixture（如有 `session_auth`）+ 对应 `*_client` | AO 没鉴权 / 绑错后端 |
| P1 | Factory 依赖 | 依赖项目 Fake fixture（如有 `fake`） | Factory 拿不到项目 Fake |
| P1 | 懒导入 | fixture 内 import（避免循环） | 模块顶部 import 成环 |
| P1 | 位置 | ao/factory/service fixture 在项目测试 conftest | 放错 conftest 注入不到 |

## Allure 报告审查

| 级 | 信号 | 验证 | 失败症状 |
| --- | --- | --- | --- |
| P0 | 分层 | API 用 Epic/Feature/Story，单测用 suite/sub_suite，未混 | API 测试用 suite/sub_suite |
| P1 | Epic/Feature | 模块级常量 + pytestmark 复用 | 每个类重写 |
| P1 | Title | 每方法有中文 title；参数化用 `{}`/`ids` | 裸 `test_xxx[0]` / title 含 `{...}` |
| P1 | Severity/id | 每方法标 severity + id | 无优先级 / id 缺失不稳定 |
| P2 | step | 多请求拆 step ≤5-7、命名业务化 | 「step1」无意义名 |
| P0 | attach | 走项目 allure 工具（若有），无手写 / 重复 attach | `allure.attach(json.dumps(...))` |

## 环境与配置审查（多环境项目）

| 级 | 信号 | 验证 | 失败症状 |
| --- | --- | --- | --- |
| P0 | 地址 / 账号 / 数据域单点 | 地址、账号、租户、DSN 全从 `env_config` 派生（单环境项目可退回 env 变量） | 写死地址 / 账号、切环境漏改 |
| P0 | 环境不回退 | 未知环境 / 受保护未授权 / 缺密钥 / 缺 `base_url` 时 exit 2 | 静默跑错环境或半套配置 |
| P0 | 能力门控 | 写操作用例挂 `requires("write_ops")`、DB 断言挂 `requires("db_assertions")`；无 `if env == ...` 分支 | 受保护环境误跑写操作 |
| P1 | 配置分层 | 环境无关进 `settings.yaml`、环境差异进 `environments.yaml`，同一值不两处维护 | 配置漂移、双真相源 |
| P1 | 凭据分离 | 凭据只在 `.env` / CI 密钥，YAML 无敏感值；`.env*` 已 gitignore | 凭据进 git |
| P1 | 数据隔离 | 造数带 `data.prefix`，租户 / 账号按环境，存量 ID 走 `data.baseline` | 跨环境数据 / 账号串扰 |
| P1 | 报告标识 | `environment.properties` 含 `TEST_ENV` / `API_BASE_URL` / `CAPABILITIES` | 报告无法归因环境 |
| P2 | 受保护环境配置 | 只读 DB、`write_ops: false`、`e2e: false`、专用只读账号 | 用高权账号跑只读冒烟 |

## 发现问题后怎么修（指向）

| 失败类别 | 修法参照 |
| --- | --- |
| 任何 P0 跨层红线 | 对照 [structure-rules.md](./structure-rules.md)「一」对应红线条目的「说明」列改 |
| Model 层不合规 | 按 [dev-workflow.md](dev-workflow.md)「步骤 2」模板重写（继承基类、Field 约定、docstring） |
| AO / Factory / Service 结构不对 | 按 [dev-workflow.md](dev-workflow.md)「步骤 4 / 步骤 5」模板重写 |
| fixture 装配不对 | 按 [dev-workflow.md](dev-workflow.md)「步骤 5」fixture 三件套补齐 |
| 断言纪律不对 | 对照 [assertion-rules.md](./assertion-rules.md) 规则一/规则四 |
| Allure 标签不对 | 按 [dev-workflow.md](dev-workflow.md)「三、Allure 装饰与报告」速查表补 |

## 输出格式建议

按级聚合输出：P0 逐条列（文件:行 + 失败症状 + 修法指向）；P1 汇总提醒；P2 review 建议一笔带过。P0 清零前不算通过。

## 用例集对账审查

用例集完整性（非单文件架构，放最后整体看）：

| 级 | 信号 | 验证 | 失败症状 |
| --- | --- | --- | --- |
| P1 | 校验注解对账矩阵 | Request DTO 带 jakarta 注解的接口能给出「注解 → 用例」对账（covered / n-a / skip 三态，见 [case-design.md](./case-design.md)「四」） | 用例几十条但字段校验用例个位数，多数注解静默无着落、无矩阵 |

## 一页纸总清单

- [ ] **层归属**：每文件落在正确层目录、命名后缀对。
- [ ] **依赖方向**：Service→AO+Factory，AO→项目 AO 基类+端点常量+Model，Factory→项目 Fake+Model，无环。
- [ ] **纯度（P0）**：AO 纯通信、Factory 纯函数、Service 不持 Fake 不碰 api_client 不手搓 Request。
- [ ] **Model**：项目 Model 基类（若有）、Request/Response 分离、项目序列化方法（若有）。
- [ ] **Fixture**：session 级、AO 依赖登录 fixture+正确 client、懒导入。
- [ ] **断言**：Service 硬断言、成功判项目响应包装类 `is_success`（若有）。
- [ ] **Allure**：分层正确、Title+Severity+id 齐全、attach 走工具（若有）。
- [ ] **环境（多环境项目）**：地址 / 账号 / 数据域从 `env_config` 派生、未知 / 受保护环境 fail fast、写操作与 DB 断言有 `requires` 门控、凭据不进 YAML；规则见 [environment-config.md](./environment-config.md)。
- [ ] **对账**：带校验注解的接口有「注解 → 用例」矩阵，无静默遗漏（P1，见「用例集对账审查」）。
