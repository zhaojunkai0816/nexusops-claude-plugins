---
name: pytest-api-test-case-design
description: 为后端 Controller 接口设计 pytest 用例（正向/负向/批量/边界）。当用户要「给接口写测试/覆盖所有校验场景/逆向后端校验链/测 XXXController 的 save/insert/full」，或点名某个 Controller 设计用例时使用。核心是八步推导法：从后端校验链路（项目后端校验链：jakarta validation + 业务异常 + 错误码，按项目实际）反推用例集，负向绕过 Service 直调 AO。脚手架查 pytest-ao-scaffold，建模详见 api-test-method 的 references/pytest-model.md，断言纪律详见 api-test-method 的 references/pytest-assertion.md。按接口类型（写操作/状态切换/查询/字段校验）的细化指引在 references/（若有）。
---

# pytest-api-test-case-design —— 接口用例设计

## 这个 skill 解决什么

从**后端校验链路**反推出一个接口该测哪些用例（正/负/批量/边界）。搭骨架（AO/Service/Factory/Model）不是本 skill → 用 `pytest-ao-scaffold`（同插件内）。

## 核心方法：八步推导用例集

### 1. 定位契约

在后端 Controller 抽 4 项：**端点**（`@PostMapping` 路径）、**参数类型**（`@RequestBody`/`@RequestParam`/`@PathVariable`/`List<Entity>` 批量）、**返回包裹**（项目响应包装类，如有 `ApiResult<T>`，成功 `code==0`，按项目实际）、**切面 / 注解**（`@Valid`、`@PreAuthorize("hasAuthority('xxx:add')")` 权限码、自定义校验）。

### 2. 扫校验注解（项目后端校验链：jakarta validation + 权限，按项目实际）

- jakarta（若有）：`@NotBlank`/`@NotEmpty`/`@NotNull`/`@Size(min,max)`/`@Pattern(regexp)`/`@Email`/`@Min`/`@Max`/`@Valid`（级联）/groups（分组）。
- 权限：`@PreAuthorize` 的权限码（如 `xxx:add`/`xxx:edit`）→ 权限契约用例（无权限应失败，错误码按项目约定，如有 `ACCESS_DENIED`(11005)，见项目全局异常处理器现状——agent 运行时 Grep `@RestControllerAdvice` / `ApiResult`，按项目既有模式）。
- 这些注解在 **Controller 入口 / Service 之前**生效，先于业务校验。

### 3. 追 Service 校验链

Controller → Service → 抛业务异常（如有 `BizException(CommonResultCode.X)`，按项目实际）。grep Service 里的 `throw new BizException(...)` / `Assert.xxx`，收集所有 `check*` / 校验点与对应 code + message。

### 4. 按确定性分类（决定能否硬断言）

| 类别 | 能否硬断言 message | 例子 |
| --- | --- | --- |
| **确定性** | ✅ 可硬等 / contains | 必填缺失、格式非法、长度越界 |
| **配置依赖** | ⚠️ 依赖字典/配置，跨环境不稳 | 枚举字典值、业务规则配置 |
| **状态依赖** | ⚠️ 依赖前置数据状态 | 已存在、已启用、被引用 |

- 确定性 → 硬断言或项目断言工具（如有 `check_msg_contains`）。
- 配置/状态依赖 → 只断失败（项目断言工具 `check_failed`，如有），不硬等 message。

### 5. 设计用例集

- **正向**：走 Service（隐式信任硬断言），验业务终态。
- **字段格式参数化**：`@pytest.mark.parametrize` 覆盖 `@Pattern`/`@Size`/`@Email` 各分支。
- **重复 / 已存在**：建一条再建同名，期望失败。
- **契约**：`List<Entity>` 批量取首元素？`id` 不存在？——测后端的实际契约。

### 6. 负向用例绕过 Service，直调 AO

> **关键**：Service 内部硬断言成功（项目断言工具，如有 `assert_api_result_success`）。负向用例若走 Service，会被它的成功硬断言先挡掉。**负向必须直调 AO**，拿到失败响应（项目响应包装类），用项目断言工具 `check_failed` + `check_msg_contains`（若有）。

### 7. Allure 装饰

模块级 `_EPIC`/`_FEATURE` + 方法级 `@allure.story`/`title`/`severity`（详见 api-test-method 的 references/pytest-allure.md）。字段校验一个维度一个类，title 用 `{desc}` 占位。

### 8. 本地冒烟（无需后端）

```bash
poetry run python -m py_compile <changed>.py      # 语法
poetry run pytest --collect-only -q                # 收集
```

## 经验捷径表（信号 → 决策）

| 后端信号 | 测试决策 |
| --- | --- |
| Service 内项目断言工具硬断言成功（如有 `assert_api_result_success`） | 负向**必须**绕过 Service 直调 AO |
| `@PreAuthorize("hasAuthority('x:add')")` | 权限契约用例：无权限期失败错误码（按项目约定，如有 `code==11005`(ACCESS_DENIED)） |
| 抛业务异常（如有 `BizException(CommonResultCode.X)`） | 用对应 code 断言；message 用 `contains` 不精确等 |
| `List<Entity>` 入参 | 批量契约用例：取首元素 / 整批 / 空列表 |
| `id` / `ver` 字段 | 不存在 / 脏数据（乐观锁 `ver`）用例 |
| 后端**无校验**的字段 | **`pytest.mark.skip(reason=...)`**，别写脆弱失败用例 |
| 失败 message 带动态片段（ID/时间） | 项目断言工具 `check_msg_contains`（如有）/ 正则，**禁精确等** |

## 项目错误响应分层（速查，按项目实际）

详见项目全局异常处理器现状（agent 运行时 Grep `@RestControllerAdvice` / `ApiResult`，按项目既有模式）：

- **HTTP 200 + 成功 code**：业务成功（成功码按项目约定，如 `code==0`）。
- **HTTP 200 + 失败 code**：业务失败（业务异常，如有 `BizException`）——负向用例的主战场。
- **HTTP 400**：参数校验（jakarta `@Valid`，若有）/ JSON 不可读。
- **HTTP 401**：令牌无效/过期/撤销（错误码按项目约定）。
- **HTTP 403**：权限不足（错误码按项目约定，如 11005）。
- **HTTP 404**：接口不存在（错误码按项目约定）。
- **HTTP 500**：系统错误——通常是后端 bug，标 `xfail`。

> 已知后端坑（按项目实际）：部分接口对异常输入返回 500 而非干净业务码，这类用 `xfail(strict=False)` 或项目断言工具只断失败 code（如有 `check_failed`）。

## 按接口类型的细化指引

| 接口类型 | 指引文件（若有） | 要点 |
| --- | --- | --- |
| 写操作（新增/修改/删除） | `references/write-ops-guide.md`（若有） | 正向 + 字段参数化 + 重复/不存在 + 批量契约；负向绕 Service |
| 状态切换（启用/禁用） | `references/state-toggle-guide.md`（若有） | `selectByIds.get(0)` 陷阱、幂等、前置状态 |
| 查询（分页/列表/详情/标量） | `references/query-guide.md`（若有） | 断**结构**不断 code、`total ≥1/==0`、标量用项目响应包装类泛型（如有 `ApiResult[T]`） |
| 字段校验（金额/日期/枚举/手机/必填） | `references/field-validation-guide.md`（若有） | 基线 + 篡改 + 双向断言、后端无校验则 skip |

> references/ 指引文件若已随同插件迁移则按上述路径读；若项目未提供，按本 skill 通用方法论落地即可。

## 与其它 skill / 规则的分工

- 搭骨架 → `pytest-ao-scaffold`（同插件内）；接入全流程 → `pytest-onboard-new-api`（同插件内）；建模 → api-test-method 的 references/pytest-model.md；
  断言纪律 → api-test-method 的 references/pytest-assertion.md；报告 → api-test-method 的 references/pytest-allure.md。

## 参考

- canonical 写操作 / 查询用例：项目内 canonical 用例文件（若有，按项目实际路径替换）。
