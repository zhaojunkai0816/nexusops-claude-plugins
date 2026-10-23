---
name: write-ops-guide
description: 写操作接口（新增/修改/删除）的用例设计指引——字段参数化矩阵、重复/唯一性、不存在 id、批量契约、乐观锁 ver。pytest-api-dev 的 reference。
---

# 写操作接口用例设计（新增 / 修改 / 删除）

> 适用：`@PostMapping` / `@PutMapping` 写入类接口。八步法（见 pytest-api-dev「二」）推到这里后，按本指引细化。

## 用例集模式（一个写操作接口的完整清单）

- [ ] 正向：走 Service 建一条，验业务终态（能查回、字段对）。
- [ ] 字段参数化：每个校验注解一组参数（见下「参数化矩阵」）。
- [ ] 重复/唯一性：建一条再建同唯一键，期望失败。
- [ ] 不存在 id：改/删不存在的 id，测后端实际契约（报错 or 静默成功）。
- [ ] 批量契约：`List<Entity>` 入参的取首/整批/空列表。
- [ ] 乐观锁 `ver`（若实体带）：ver 不匹配期望失败。

## 字段参数化矩阵（校验注解 → 参数组）

| 后端注解 | 参数组 | 期望 |
| --- | --- | --- |
| `@NotBlank` | `""`、`"   "`（纯空格）、缺字段 | 失败 + 对应 code |
| `@NotEmpty` | `[]`、`null` | 失败 |
| `@NotNull` | `null` | 失败 |
| `@Size(min=2, max=20)` | 长度 1（min-1）、2（边界）、20（边界）、21（max+1） | 1/21 失败，2/20 通过 |
| `@Pattern(regexp=...)` | 一个合法样本 + 一个明显非法样本 + 一个边界字符样本 | 非法失败 |
| `@Email` | 合法、缺 `@`、多 `@`、含中文 | 非法失败 |
| `@Min/@Max` | 边界值、边界±1 | 越界失败 |
| `@Positive` | `0`、`-1` | 失败 |

> 参数组只测**注解声明过的边界**——后端没声明校验的字段进 skip 策略（见 [field-validation-guide.md](field-validation-guide.md)）。

```python
@pytest.mark.parametrize(
    ("desc", "username"),
    [("空字符串", ""), ("纯空格", "   ")],
    ids=["empty", "blank"],
)
@allure.title("创建用户：username 非空校验——{desc}")
def test_create_username_invalid(self, user_ao, user_factory, desc, username):
    request = user_factory.build_create_request(username=username)
    result = user_ao.create(request)          # 负向直调 AO
    check_failed(result)
    check_msg_contains(result, "用户名")
```

## 重复 / 唯一性

- 建一条 → 再建同唯一键（同 username / 同 code）→ 期望失败，断「已存在」语义 code。
- **陷阱：唯一索引含软删标志**。若后端唯一索引是 `(username, deleted)` 且删除是**物理删**，软删后同值可再建；若索引不含 `deleted` 而删除是软删（`deleted=1` 仍在表里），**同值重建会撞唯一索引返回 500**。先用 DB 断言或 Grep 后端 DDL 确认索引构成，再决定期望值——别凭感觉写「应该能重建」。
- 唯一性冲突的 message 常是数据库异常透传（不带业务 code），这类用 `xfail(strict=False)` 或只断失败。

## 不存在 id

- 修改/删除不存在的 id（如 `999999999`）：
  - 后端有校验 → 期望失败 + 「不存在」语义 code。
  - 后端无校验（update 影响 0 行也返回成功）→ **测实际契约**：断成功 + DB 断言确认没写进脏数据。写用例前 grep 后端 Service 确认走哪条路。

## 批量契约（`List<Entity>` 入参）

后端批量接口的实际行为三种可能，grep 实现确认后测**实际行为**：

| 后端实现 | 契约 | 用例 |
| --- | --- | --- |
| 循环逐条处理 | 整批生效 | 传 2 条验 2 条都生效 |
| `selectByIds(...).get(0)` / `list.get(0)` | **只处理首元素** | 传 2 个 id 验只有第一个被改（这是契约不是 bug 时记入用例注释） |
| 先校验再全删 | 原子性 | 传「1 个存在 + 1 个不存在」验整批失败（若后端如此） |

- 空列表 `[]`：期望失败（多数后端 `@NotEmpty` 拦）或静默成功——测实际契约。

## 乐观锁 `ver`（若实体带）

- 流程：查详情拿 `ver` → 携带正确 `ver` 修改 → 成功且 `ver+1`。
- 并发语义：旧 `ver` 再改一次 → 期望失败（「数据已被修改」类 code）。
- 缺 `ver` / `ver=-1`：测后端实际行为（有的框架当作无条件更新——这是**契约漏洞**，用例如实记录并标注）。

## 断言选择速查

- 正向 → Service（隐式硬断言）+ 终态查询断言。
- 负向 → 直调 AO + `check_failed(code)` + `check_msg_contains`（动态 message 禁精确等）。
- 落库终态（软删/审计字段）→ DB 只读断言（见 [pytest-db-assertion.md](../../api-test-method/references/pytest-db-assertion.md)）。

## ❌ 反例 / ✅ 正例

- ❌ 负向用例走 Service（被 Service 内硬断言挡掉，测不到负向契约）。
  ✅ 直调 AO 拿失败响应再软断言。
- ❌ 参数化只测非法值不测边界合法值（`@Size(min=2)` 只测 1）。
  ✅ min-1 失败 + min/max 通过双侧都测。
- ❌ 批量接口只传单元素（测不出取首/整批契约差异）。
  ✅ 至少一组多元素用例验证批量语义。
