# 数据库断言规范（只读 + 两层断言纪律）

> pytest 接入 PostgreSQL 只读访问，验证接口落库真实状态。本规则是「必须 / 禁止」。
> 实现：`utils/db_client.py`（`DatabaseClient`）+ `utils/db_assert_utils.py`（`DbChecker` + `require_db_*`/`check_db_*`）。
> 与 [pytest-assertion.md](pytest-assertion.md)（响应断言）、[pytest-ao-layer.md](pytest-ao-layer.md)（四层边界）并列。

## 核心原则：只读验证，不替代 API

- DB 断言是**只读验证手段**，验证「接口响应背后真实落库状态」，**不用于数据准备或清理**。
- 数据准备/清理仍走 API/Service（`test_workspace`/`test_project` 等 fixture 已践行）。DB **不写**。
- DB client 位于 **utils 层**，与 `APIClient` 同级，**不属于 AO/Service/Factory/Model 四层**。用例直接调用，Service 不碰 DB。

## 规则一：何时用 DB 断言（只在 API 不可信/不可见时）

| 场景 | 为什么 DB 断言 |
| --- | --- |
| **软删除** | API 返回成功，但 `deleted=1` 只在 DB 可见（API 不返回 deleted） |
| **审计字段** | `created_by`/`updated_at` 通常不返回或部分返回 |
| **状态字段** | 验证 `status` 真实落库（防响应与库不一致） |
| **关联表** | 成员/角色绑定等关系表的落地验证 |
| **计数** | 验证关联行数（如成员数、绑定数） |

**禁止**对 API 已可靠返回的字段做冗余 DB 断言（拖慢用例、无增量信息）。

## 规则二：只读红线

- `DatabaseClient` **仅 SELECT**：`fetch_one`/`fetch_all`/`fetch_scalar`/`count`/`exists` 全是查询。
- 裸 SQL 逃生口 `query()` 强校验 `SELECT`/`WITH` 开头，否则抛 `RuntimeError`。
- 标识符（表名/列名）经 `psycopg.sql.Identifier` 引用；值参数化（`%s`），防注入。
- **禁止**用 DB 写能力准备前置数据或清理（绕过 API = 掩盖后端校验问题）。

## 规则三：两层断言纪律（对称 `assert_utils`）

| 类别 | 函数族 | 行为 | 用在哪 |
| --- | --- | --- | --- |
| **硬断言** | `require_db_*` / `DbChecker.require_*` | 失败立即 Fail-Fast | 前置条件（如「删除前 DB 行必须存在」） |
| **软断言** | `check_db_*` / `DbChecker.check_*` | 失败收集到用例结束汇总（pytest-check） | 多检查点 |

- **Service 层不碰 DB**（DB 断言是用例层验证手段，不是业务编排）。
- 软断言用独立 `with check:` 块，互不干扰；只读，无副作用。
- 软断言失败由 pytest-check 汇总，非 `ApiClientException`，**不触发重跑**（同 [pytest-assertion.md](pytest-assertion.md) 规则五）。

链式用法（`DbChecker` 构造时 fetch 一次，复用行）：

```python
DbChecker(platform_db, "iam_user", {"id": user_id}) \
    .require_row_exists() \
    .check_field_equals("status", 0) \
    .check_field_equals("deleted", 1) \
    .check_field_not_null("updated_at")
```

便捷用法（单次检查）：

```python
from utils.db_assert_utils import check_db_field_equals, check_db_row_count
check_db_field_equals(platform_db, "iam_user", {"id": user_id}, "status", 0)
check_db_row_count(platform_db, "iam_user", {"status": 0, "deleted": 0}, expected=1)
```

## 规则四：雪花 ID 处理

- API 返回的 `id` 是 **string**（后端 Long 序列化为 string，防 JS 精度丢失）。
- DB 存 `BIGINT`，psycopg 转为 Python **int**（无精度问题）。
- `where` 里的 id **必须用 `int(api_id)` 转换**后再传入，否则类型不一致匹配失败：

```python
created_id = int(created["id"])  # API string -> int
DbChecker(platform_db, "iam_user", {"id": created_id})  # ✅ int
# ❌ {"id": created["id"]}  string 与 BIGINT 不匹配
```

## 规则五：连接配置 + skip 机制

- 配置在 `config/.env`（`DB_HOST`/`DB_PORT`/`DB_USER`/`DB_PASSWORD`/`DB_NAME_PLATFORM`/`DB_NAME_TEST`），经 `get_db_config(backend)` 读取。
- 连本地 compose postgres（`deploy/docker-compose-dev.yml` 已暴露宿主 `5432:5432`，`postgres/postgres`）。
- Fixture：`platform_db` / `test_db`（session 级，已连接的 `DatabaseClient`）。
- **连不上 DB 时 `pytest.skip`**（跳过 DB 断言用例，不影响纯接口测试）；不设 autouse，按需注入。
- 后端栈未起时，依赖 `session_auth` 的用例会 error（登录连接失败），这是预期--DB 断言的价值在后端在跑时体现。

## 规则六：表名与字段约定（PostgreSQL）

- 列名一律小写 snake_case（`user_code`/`created_at`/`deleted`），DB 断言字段名用 snake_case。
- API 返回 camelCase（`userCode`/`createdAt`），DB 断言时注意转换：`created["userCode"]` 对比 DB `user_code`。
- 软删除：`deleted SMALLINT`（0 未删 / 1 已删）；唯一索引含 `deleted`，断言唯一性带 `AND deleted = 0`。
- CITEXT 字段（`user_code`/`username`/`email`）：大小写不敏感，直接等值比较即可。
- 审计字段：`created_by`/`updated_by` 是 VARCHAR(64)（通常是 user_code，非 user_id）。
- 主要表速查：
  - **platform**：`iam_user`/`iam_user_auth`/`iam_role`/`iam_user_role_rel`/`workspace`/`project`/`workspace_member`/`project_member`/`log_login`/`msg_notification`/`iam_favorite`/`tag`/`tag_rel`/`biz_config`/`biz_config_item`/`sys_module`/`iam_resource`
  - **test**：`ft_case`/`ft_case_step`/`ft_library`/`ft_folder`/`ft_library_member`/`ft_library_role`/`ft_library_member_role`/`ft_library_audit`

## 反模式

- ❌ 用 DB 写准备前置数据 / 清理（绕过 API）。
- ❌ Service 层注入 `DatabaseClient`（DB 是用例层验证，非业务编排）。
- ❌ `where` 里 id 传 string 不转 int（类型不匹配）。
- ❌ 对 API 已可靠返回的字段做冗余 DB 断言。
- ❌ 裸字符串拼 SQL（用 `Identifier` + `%s` 参数化）。
- ❌ 用 DB 断言替代接口断言（DB 断言是补充，接口断言仍要 `require_success`/`check_*`）。

## Checklist

- [ ] 仅 SELECT（`fetch_*`/`count`/`exists`/`query`），无写操作。
- [ ] DB 断言点选在 API 不可信/不可见场景（软删/审计/状态/关联表）。
- [ ] id 用 `int()` 转换；字段名用 snake_case，与 API camelCase 区分。
- [ ] 两层纪律：前置用 `require_db_*`（硬），多检查点用 `check_db_*`（软）。
- [ ] 用例同时保留接口断言（`require_success` 等），DB 断言是补充。
- [ ] fixture 按需注入（`platform_db`/`test_db`），不设 autouse。
