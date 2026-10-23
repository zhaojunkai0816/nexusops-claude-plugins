# 断言纪律（响应两层断言 · DB 只读断言）

> 入口统一走**项目断言工具**：响应断言（示例 `ResponseChecker`，`utils/assert_utils.py`）、DB 断言（示例 `DbChecker`，`utils/db_assert_utils.py`）——**禁止**再造散落的 `assert_*`；项目还没有断言工具时先收口建工具，用例只消费。
> **基建类名约定**：类名/函数族为项目基建示例名，按项目实际替换，agent 运行时 Grep 项目 `utils/` 现状确认。硬约束在此；怎么做查 `autotest:pytest-api-autotest` skill。

## 一、响应断言：两层纪律

| 类别 | 函数族（示例） | 行为 | 用在哪 |
| --- | --- | --- | --- |
| **硬断言** | `require_*`（新）/ `assert_api_result_*`（旧，等价） | 失败立即抛 `AssertionError`，**Fail-Fast** | Service 层前置条件、测试前置 |
| **软断言** | `check_*`（基于 pytest-check） | 失败收集到用例结束统一汇总，**不中断** | Testcase 多检查点 |

- 成功判定走项目响应包装类 `is_success`（业务码，示例默认 `0` / `SUCCESS_CODE`），非 HTTP 状态码。
- 软断言失败由 pytest-check 在用例末尾汇总抛出，**不是**通信异常类——故被 `--only-rerun=<通信异常类>` 排除，**业务断言失败不会触发重跑**（重跑只救通信/系统级异常）。

### 规则一：Service 层只用硬断言

- Service 成功后用项目硬断言（示例 `assert_api_result_success` / `require_success`，Fail-Fast）。
- **【红线】禁止 `check_*` 软断言进 Service**：前置条件若软断言失败仍继续流，脏数据会污染下游，且 Service 不知道自己在一个「可汇总」的用例上下文里。

### 规则二：Testcase 两种调用策略

1. **单接口测试** → 直接调 AO（完全掌控输入，正负向都直调 AO）。
2. **需要前置数据** → 调 Service（Service 已硬断言成功，**隐式信任**，不重复断言）。
   - 测试文件里的 `_create_*` / `_build_*` 前置辅助方法用 `require_*`（硬）。

### 规则三：require_* vs check_* 方法族（示例清单）

项目断言工具链式（每个方法返回 self），硬软两族对称：

| 硬（require_*） | 软（check_*） |
| --- | --- |
| `require_success(code=0)` | `check_success` |
| `require_code(code)` | `check_code` |
| `require_msg(msg)` | `check_msg` / `check_msg_contains(sub)` / `check_msg_matches(regex)` |
| — | `check_failed(code=None)`（负向） |
| — | `check_data_not_empty` / `check_data_type` |
| — | `check_field_exists(path)` / `check_field_equals(path, val)` / `check_list_length(path, n)` |

- 点分路径 `path` 支持 dict / list 混合（`records.0.id`、`data.user.code`）。
- 模块级便捷封装：`require_success(resp)` / `check_failed(resp, code)` / `check_msg_contains(resp, sub)` 等，返回 resp 便于传参。
- 项目工具族不必与本表逐一同名——**硬/软两族对称、命名前缀区分**是约定本体，具体方法名 Grep 项目断言工具现状。

### 规则四：负向用例

- 负向用例**直调 AO**（绕过 Service——Service 内部硬断言成功，负向会被它挡掉）。
- 用 `check_failed(expected_code=None)` + `check_msg_contains` / `check_msg_matches`。
- **禁止精确等 `message`**：后端消息常带动态片段（ID、时间），用 `contains` / 正则。

### 规则五：软断言不重跑

- pytest-check 汇总异常非通信异常类 → 被 `--only-rerun=<通信异常类>` 排除。
- 即：业务断言失败只跑一次，不会被 `--reruns` 反复重试（重试只针对超时/连接/5xx 这类通信异常）。

### 规则六：软断言写法约束

- 每个 `check_*` 内部用**独立** `with check:` 块包单条断言，互不干扰。
- 软断言**只读**：不发请求、不改测试上下文、无副作用。
- 单个用例 `check_*` 建议 ≤5-7 条，多了说明用例太杂，应拆。

## 二、DB 只读断言

> pytest 接入 PostgreSQL（示例库型，按项目实际）**只读**访问，验证接口落库真实状态。DB client 位于 **utils 层**，与 HTTP 客户端同级，**不属于 AO/Service/Factory/Model 四层**。用例直接调用，Service 不碰 DB。

### 核心原则：只读验证，不替代 API

- DB 断言是**只读验证手段**，验证「接口响应背后真实落库状态」，**不用于数据准备或清理**。
- 数据准备/清理仍走 API/Service（项目既有 fixture 已践行）。DB **不写**。

### 规则一：何时用 DB 断言（只在 API 不可信/不可见时）

| 场景 | 为什么 DB 断言 |
| --- | --- |
| **软删除** | API 返回成功，但 `deleted=1` 只在 DB 可见（API 不返回 deleted） |
| **审计字段** | `created_by`/`updated_at` 通常不返回或部分返回 |
| **状态字段** | 验证 `status` 真实落库（防响应与库不一致） |
| **关联表** | 成员/角色绑定等关系表的落地验证 |
| **计数** | 验证关联行数（如成员数、绑定数） |

**禁止**对 API 已可靠返回的字段做冗余 DB 断言（拖慢用例、无增量信息）。

### 规则二：只读红线

- DB 客户端**仅 SELECT**：查询族方法（示例 `fetch_one`/`fetch_all`/`fetch_scalar`/`count`/`exists`）全是只读。
- 裸 SQL 逃生口 `query()` 强校验 `SELECT`/`WITH` 开头，否则抛异常。
- 标识符（表名/列名）经驱动安全引用（示例 `psycopg.sql.Identifier`）；值参数化（`%s`），防注入。
- **禁止**用 DB 写能力准备前置数据或清理（绕过 API = 掩盖后端校验问题）。

### 规则三：两层纪律（同响应断言）

- 与「一」的两层纪律同构：前置条件用 `require_db_*`（硬，Fail-Fast，如「删除前 DB 行必须存在」），多检查点用 `check_db_*`（软，pytest-check 汇总）；软断言不重跑同「一」规则五。
- **Service 层不碰 DB**（DB 断言是用例层验证手段，不是业务编排）。
- 软断言用独立 `with check:` 块，互不干扰；只读，无副作用。

链式用法（`DbChecker` 构造时 fetch 一次，复用行）：

```python
DbChecker(db, "user_table", {"id": user_id}) \
    .require_row_exists() \
    .check_field_equals("status", 0) \
    .check_field_equals("deleted", 1) \
    .check_field_not_null("updated_at")
```

便捷用法（单次检查）：

```python
from utils.db_assert_utils import check_db_field_equals, check_db_row_count  # 示例，按项目实际
check_db_field_equals(db, "user_table", {"id": user_id}, "status", 0)
check_db_row_count(db, "user_table", {"status": 0, "deleted": 0}, expected=1)
```

### 规则四：ID 类型契约（Long 序列化为 string 的项目）

后端 Long 防前端 JS 精度丢失而序列化为 **string** 的项目（Grep 后端序列化配置确认）：

- API 返回的 `id` 是 string；DB 存 `BIGINT`，驱动转为 Python **int**。
- `where` 里的 id **必须 `int(api_id)` 转换**后再传，否则类型不一致匹配失败：

```python
created_id = int(created["id"])  # API string -> int
DbChecker(db, "user_table", {"id": created_id})  # ✅ int
# ❌ {"id": created["id"]}  string 与 BIGINT 不匹配
```

### 规则五：连接与 skip 机制

- 连接配置由项目统一管理（env/配置文件，按项目实际），不进 git；fixture 注入已连接的 client（示例 session 级 `platform_db`/`test_db`，命名按项目）。
- **连不上 DB 时 `pytest.skip`**（跳过 DB 断言用例，不影响纯接口测试）；不设 autouse，按需注入。
- 后端栈未起时，依赖登录 fixture 的用例会 error——DB 断言的价值在后端在跑时体现，这是预期。

### 规则六：表结构与字段约定（通用形态）

- 列名一律小写 snake_case（`user_code`/`created_at`/`deleted`）；DB 断言字段名用 snake_case。
- API 返回 camelCase（`userCode`）的项目，断言时注意转换：`created["userCode"]` 对比 DB `user_code`。
- 软删除形态：`deleted SMALLINT`（0 未删 / 1 已删）；唯一索引含 `deleted` 时，断言唯一性带 `AND deleted = 0`。
- CITEXT 等大小写不敏感字段：直接等值比较即可（有无此类字段 Grep 项目 DDL/migration 确认）。
- 审计字段 `created_by`/`updated_by` 通常是业务编码（如 user_code）而非数字 id——按项目 DDL 确认再断。
- 具体表名/库名是**项目事实**，不进本规范——Grep 项目 migration/DDL 现状获取。

### 反模式

- ❌ 用 DB 写准备前置数据 / 清理（绕过 API）。
- ❌ Service 层注入 DB 客户端（DB 是用例层验证，非业务编排）。
- ❌ `where` 里 id 传 string 不转 int（Long→string 项目，类型不匹配）。
- ❌ 对 API 已可靠返回的字段做冗余 DB 断言。
- ❌ 裸字符串拼 SQL（用安全引用 + 参数化）。
- ❌ 用 DB 断言替代接口断言（DB 断言是补充，接口断言仍要 `require_success`/`check_*`）。

## Checklist

- [ ] Service 层只用硬断言族，无 `check_*`；Service 不碰 DB。
- [ ] Testcase 单接口直调 AO；前置调 Service 不重复断言；负向直调 AO + `check_failed` + `check_msg_contains/matches`，不精确等 message。
- [ ] 软断言只读、独立 `with check:` 块、≤5-7 条。
- [ ] 成功判定用项目响应包装类 `is_success`（业务码）。
- [ ] DB 仅 SELECT；断言点选在 API 不可信/不可见场景（软删/审计/状态/关联表）。
- [ ] Long→string 项目 id 用 `int()` 转换；DB 字段名用 snake_case，与 API camelCase 区分。
- [ ] DB fixture 按需注入，不设 autouse；DB 断言是接口断言的补充。
