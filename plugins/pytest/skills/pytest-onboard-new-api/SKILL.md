---
name: pytest-onboard-new-api
description: 从零把一个后端 Controller 接口接入测试的端到端工作流（决策地图）。当用户要「测一个新接口/新 Controller/新模块」「从 Controller 到用例全流程」「接入 XXX 接口」「给这个接口加测试」，或点名某个 Controller 要端到端接入时使用。串联 pytest-ao-scaffold + pytest-api-test-case-design + 同插件 api-test-method 的 reference（pytest-model/pytest-allure/pytest-assertion）+ 项目登录 fixture（若有）。单接口用例设计查 pytest-api-test-case-design（同插件内），业务多步流程（项目流程测试目录，若有）另议。
---

# pytest-onboard-new-api —— 新接口端到端接入

## 这个 skill 解决什么

把**一个新 Controller 接口**从零接入测试的**端到端工作流**（决策地图）。每一步指向最准确的工具 / skill / rule，本 skill 不重复模板。

## 快速定位：你属于哪一类？

| 你要做的 | 入口 |
| --- | --- |
| 从 Controller 到用例全流程（本 skill） | 继续往下读 |
| 只搭四层骨架（AO/Service/Factory/Model） | `pytest-ao-scaffold`（同插件内） |
| 只设计用例（正/负/批量/边界） | `pytest-api-test-case-design`（同插件内） |
| 只调 Allure 报告 | `pytest-allure-report`（同插件内） |
| 审查代码是否合规 | `pytest-ao-architecture-reviewer`（同插件内） |
| 给 utils 写单测 | 项目单测 skill（若有） |

## 端到端工作流（8 步）

### 0. 先冒烟（确认接口能通）

- 确认项目测试 conftest 的项目登录 fixture（如有 `session_auth`）能登录（对应后端 `BASE_URL` 起、`.env` 配好登录凭据，按项目实际）。
- 手写一条最小冒烟：直调 AO，项目断言工具硬断言成功（如有 `assert_api_result_success(response)`），确认成功 code（按项目约定，如 `code == 0`）。

### 1. 读后端 Controller，抽 4 个契约

在后端（项目后端仓库，按项目实际）定位 Controller，抽：

1. **端点**：`@PostMapping("/xxx")` 的路径（填进项目端点配置，如有 `settings.yaml` 的 `endpoints` 树，按项目实际）。
2. **参数类型**：`@RequestBody XxxRequest` / `@RequestParam` / `@PathVariable` / `List<Entity>`（批量契约）。
3. **返回包裹**：项目响应包装类（如有 `ApiResult<T>`，成功 code 按项目约定，如 `code==0`）——参照项目全局异常处理器现状（agent 运行时 Grep @RestControllerAdvice / ApiResult，按项目既有模式）的 HTTP 状态码 / 响应体 code 分层。
4. **校验注解 / 切面**：`@Valid`、项目后端校验链（如有 jakarta validation：`@NotBlank`/`@Size`/`@Pattern`/groups）、`@PreAuthorize`（权限码）、自定义校验。

### 2. 建 Model（→ api-test-method 的 references/pytest-model.md）

- `models/<name>.py` 加 `XxxRequest` / `XxxResponse`，继承项目 Model 基类（如有 `JavaBaseModel`）。
- 只建模链路真正读取的字段；必填 `Field(...)` / 可选 `Field(None)`。
- 项目后端校验链分组（如有 jakarta groups）→ 私有基类 + 分组子类。

### 3. 加 Endpoints 常量

- 项目端点配置（如有 `config/settings.yaml`）：在 `endpoints.<backend>.<module>` 下加路径（**全路径**，无前缀，按项目约定）。
- 项目端点常量（如有 `constants/endpoints.py`）：加 `Endpoints.XXX = "<backend>.<module>.<action>"` 点分 key（按项目实际）。
- 端点 fixture（项目根 conftest，若有）会自动扁平化。

### 4. 建 AO + Factory（→ pytest-ao-scaffold，同插件内）

- `ao/<backend>/<name>_ao.py`：继承项目 AO 基类（如有 `BaseAO`），纯 HTTP，`self._post(KEY, json_data=request.to_payload())`（`to_payload` 为项目 Model 序列化方法，若有）。
- `data/factories/<backend>/<name>_factory.py`：继承项目 Factory 基类（如有 `BaseFactory`），注入项目 Fake 工具（如有），`build_*`。

> `<backend>` 按项目实际后端名替换（如 `platform`/`test`，按项目实际后端分目录）。

### 5. 加 3 个 fixture（→ pytest-ao-scaffold，同插件内）

项目测试 conftest 加 session 级 `xxx_ao`（依赖项目登录 fixture + 对应 `*_client`，如有 `session_auth`）/ `xxx_factory`（依赖项目 Fake fixture，如有 `fake`）/ `xxx_service`。

> AO 绑哪个客户端？按项目实际后端 → 对应 client（如 `platform` 模块 → `platform_client`；`test` 模块 → `test_client`，按项目实际）。多后端共享同一登录令牌（若项目约定）。

### 6. 复用会话令牌（无需自建数据体系）

- 项目若无预算/组织/审批流预置数据体系，用 `.env` 超管经项目登录 fixture（如有 `session_auth`）登录即可。
- 需要业务数据（如用户）→ 测试内用 `xxx_service.create()` 建并 `finally` 清理（参照项目 canonical CRUD 用例，若有）。
- 跨后端令牌共享由项目登录 fixture（如有 `session_auth`）自动注入各客户端。

### 7. 写用例（→ pytest-api-test-case-design，同插件内，核心）

- 八步推导法设计正/负/批量/边界用例。
- **正向走 Service**（隐式信任其硬断言）；**负向直调 AO**（绕过 Service 的成功硬断言）。
- Allure：模块级 `_EPIC`/`_FEATURE` + 方法级 `@allure.story`/`title`/`severity`（见 api-test-method 的 references/pytest-allure.md）。

### 8. 本地冒烟 → 真机 → 看报告

```bash
# 语法 + 收集检查（无需后端）
poetry run python -m py_compile ao/<backend>/<name>_ao.py services/<name>_service.py
poetry run pytest --collect-only -q

# 真机跑（需对应后端起）
poetry run pytest tests/<backend>/test_<name>.py -v   # 路径示例，按项目实际测试目录替换

# 看报告
allure serve allure-results
```

## Checklist

- [ ] Controller 4 契约已抽（端点 / 参数类型 / 返回包裹 / 校验注解）。
- [ ] Model 建（Request/Response 分离），项目端点配置 + 端点常量已加（如有）。
- [ ] AO + Factory 建，项目测试 conftest 加了 3 个 session fixture。
- [ ] AO 绑对客户端（按项目实际后端），依赖项目登录 fixture（如有）。
- [ ] 用例正/负/边界覆盖；负向直调 AO。
- [ ] Allure Epic/Feature/Story + title + severity 齐全。
- [ ] `py_compile` + `--collect-only` 通过；真机跑通；报告分层正确。

## 与其它 skill / 规则的分工

- 搭骨架 → `pytest-ao-scaffold`（同插件内）；用例设计 → `pytest-api-test-case-design`（同插件内）；建模 → api-test-method 的 references/pytest-model.md；
  断言 → api-test-method 的 references/pytest-assertion.md；报告 → `pytest-allure-report`（同插件内） / api-test-method 的 references/pytest-allure.md；审查 → `pytest-ao-architecture-reviewer`（同插件内）。

## 参考

- canonical 全链路产物：项目内 canonical 接入链路文件（如有 `models/<name>.py` → 端点常量 → `ao/<backend>/<name>_ao.py` → `data/factories/<backend>/<name>_factory.py` → `services/<name>_service.py` → 项目 conftest fixture → `tests/<backend>/test_<name>.py`，按项目实际路径替换）。
