---
name: query-guide
description: 查询接口（分页/列表/详情/标量）的用例设计指引——断结构不断 code、total≥1/==0、分页边界、过滤条件参数化、标量 ApiResult[T]、空结果契约。pytest-api-dev 的 reference。
---

# 查询接口用例设计（分页 / 列表 / 详情 / 标量）

> 适用：只读接口。查询接口没有「负向业务校验」主战场，重心在**结构契约、边界、空结果**。

## 用例集模式

- [ ] 有数据正向：预置 ≥1 条匹配数据，断结构 + total。
- [ ] 无匹配：断空结果契约（`total == 0` + 空 records，**不是报错**）。
- [ ] 过滤条件参数化：每个过滤字段「命中 / 不命中」两组。
- [ ] 分页边界：page 语义、超界、pageSize 边界。
- [ ] 详情不存在 id：404 语义 / 空对象 / 报错——测实际契约。
- [ ] 标量接口：`ApiResult[T]` 直接断值。

## 核心纪律：断结构，不断只断 code

查询用例的主断言是**响应结构契约**，不是「接口返回成功」：

```python
def test_page_default(self, user_service, user_ao):
    user_service.create()   # 前置建一条（走 Service 隐式信任硬断言）
    result = user_ao.page(PageRequest(page_num=1, page_size=10))
    check_success(result)
    check_field_exists(result, "data.records")        # 结构存在
    check_list_length(result, "data.records", None, at_least=1)   # 有数据
    check_field_type(result, "data.total", int)       # 类型契约
    check_field_exists(result, "data.records.0.userCode")   # 元素字段契约
```

> ❌ 只 `check_success` 的查询用例 = 没测任何东西（接口删掉 records 字段它照样绿）。

## total 语义

- 预置数据 + 命中过滤 → `total ≥ 1`（**用 ≥ 不用 ==**——并行/残留数据下 == 会 flaky）。
- 无匹配 → `total == 0` 且 `records == []`（断「空列表」而非「null」，两者契约不同，测后端实际返回）。
- total 是「过滤后总数」还是「当前页条数」——分页翻页用例验证（page=1 和 page=2 的 total 应一致）。

## 分页边界

| 输入 | 期望（按后端实际契约校准） |
| --- | --- |
| `page=1, size=10`（默认页） | 正常返回 |
| `page=0` | 后端当第 1 页 or 报参数错——grep 校验注解确认 |
| 超界页（数据 2 条，`page=999`） | 空 records + total 不变，**不报错** |
| `size=0` / 负数 | 后端 `@Min(1)` 拦 or 框架默认值——按实际 |
| 超大 `size=100000` | 后端有 `@Max` 上限则测越界；无上限的记契约风险 |
| 数据 > size | 翻页：page=2 返回剩余，无重复无遗漏（全量 id 对比） |

## 过滤条件参数化

- 每个过滤字段独立参数化：「命中值」（预置数据能查到）+「不命中值」（查不到但合法）。
- 组合过滤：抽 1~2 个高频组合（非全笛卡尔积）。
- 模糊匹配（LIKE）：前缀 / 中缀 / 特殊字符（`%`、`_`）——特殊字符测后端是否转义（未转义是 bug，如实记录）。

```python
@pytest.mark.parametrize(
    ("desc", "keyword", "expect_hit"),
    [("命中用户名前缀", "autotest_u", True), ("不命中", "no_such_prefix_zzz", False)],
)
@allure.title("按关键字模糊查用户：{desc}")
def test_filter_keyword(self, user_ao, desc, keyword, expect_hit):
    result = user_ao.page(PageRequest(keyword=keyword))
    if expect_hit:
        check_field_min(result, "data.total", 1)
    else:
        check_field_equals(result, "data.total", 0)
```

## 详情接口

- 存在 id：断全字段契约（建时传入什么，查回应是什么——**双向断言**）。
- 不存在 id：后端可能①`data=null` + 成功码 ②业务错「不存在」③404——grep 后端实现，按实际契约断言，别按 REST 教科书猜。
- 越权 id（别人的数据）：若接口有归属校验 → 期望查不到；无校验 → 记 IDOR 契约风险（越权矩阵归 pytest 编排，不放查询用例）。

## 标量接口（`data` 是 bool / int / str）

- 直接用项目响应包装类泛型 `ApiResult[T]`（如 `ApiResult[bool]`），**禁**为标量造空 `XxxResponse`（见 [pytest-model.md](../../api-test-method/references/pytest-model.md) 规则三）。
- 断言直接断值：`check_field_equals(result, "data", True)`。

## 数据预置策略

- 查询用例的前置数据**自建自清**（`service.create()` + `finally` 删），不依赖库里恰好有的存量数据（环境漂移会 flaky）。
- 「无匹配」用例用**确定不存在的关键字**（带时间戳/随机后缀），防与并行数据撞车。
