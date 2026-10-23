---
name: state-toggle-guide
description: 状态切换接口（启用/禁用/发布/归档）的用例设计指引——selectByIds.get(0) 陷阱、幂等、前置状态依赖、状态断言选 API 还是 DB。pytest-api-dev 的 reference。
---

# 状态切换接口用例设计（启用 / 禁用 / 发布 / 归档）

> 适用：改变实体状态的接口（`updateStatus` / `enable` / `disable` / `publish` 等）。状态切换的坑集中在**批量语义、幂等、前置状态**三点。

## 用例集模式

- [ ] 正向切换：建数据 → 切换 → 验终态（status 变了）。
- [ ] 幂等：同一状态再切一次 → 测后端实际契约（成功 or 报「已处于该状态」）。
- [ ] 前置状态：从「不该能切的状态」发起切换 → 测后端是否拦截。
- [ ] 批量切换：多 id 的实际批量语义（见下「selectByIds.get(0) 陷阱」）。
- [ ] 不存在 id：切换不存在的 id → 按后端实际契约断言。

## 核心陷阱：`selectByIds.get(0)`（只处理首元素）

后端批量状态切换常见实现：

```java
// 后端 Service 疑似实现
entity = selectByIds(idList).get(0);   // ← 只取第一个
entity.setStatus(target);
updateById(entity);
```

**测试要做的**：传 2 个 id，断言**只有第一个被切换**（第二个 status 不变）。这是「测后端实际契约」而非「测理想行为」——如果团队判定这是 bug，用例先按实际行为断言并标 `@allure.issue` 关联缺陷；修复后再翻期望值。

```python
def test_disable_batch_only_first(self, user_service, user_ao, user_factory):
    with allure.step("建两个启用用户"):
        id_a = user_service.create()["id"]
        id_b = user_service.create()["id"]
    with allure.step("批量禁用两个 id"):
        user_ao.update_status([int(id_a), int(id_b)], 0)   # 直调 AO（契约验证不走 Service 假设）
    with allure.step("断言批量语义：只有首个被禁用"):
        check_field_equals(user_ao.get_by_id(id_a), "status", 0)
        check_field_equals(user_ao.get_by_id(id_b), "status", 1)   # 未被切换
```

> 先 grep 后端确认批量实现（`get(0)` / 循环 / 流式），按实际语义写期望值。

## 幂等（重复切换）

- 已禁用再禁用：后端可能①静默成功（幂等设计）②报「已禁用」业务错。两种都是合法契约——grep 后端有没有前置状态校验，按实际断言。
- 已禁用再启用再禁用：状态往返一轮，验终态正确（防「状态机单向」实现）。

## 前置状态依赖（按确定性分类处理）

「草稿才能发布」「启用才能归档」这类**前置状态校验**属于八步法第 4 步的**状态依赖**类：

- 断言只到「失败」（`check_failed`），**不硬等 message**——前置状态文案跨环境最不稳。
- 构造非法前置状态的方式：直接用 AO 绕过业务流把数据拧到非法状态（如直调删除接口制造「已删除再启用」），比凑业务路径快。

## 状态断言：选 API 还是 DB

| 场景 | 断言手段 |
| --- | --- |
| 详情/列表接口**返回** status | API 断言（`check_field_equals(path, "status", 0)`），首选 |
| 切换接口返回体**不含**新状态 | 切换后再查详情断终态（两步） |
| status 与软删/审计字段联动（禁用同时 `deleted=1`？） | DB 只读断言（见 [pytest-db-assertion.md](../../api-test-method/references/pytest-db-assertion.md)） |
| 怀疑「响应说成功但库里没改」 | DB 断言兜底验证（API 不可信场景） |

## 数据清理

状态切换用例会把数据拧到中间态——收尾 `finally` 里删除自建数据，别把「已禁用」残留给后续用例当前置（下个用例假设「新建即启用」会被污染）。

## ❌ 反例 / ✅ 正例

- ❌ 批量切换只传 1 个 id（永远测不出 get(0) 陷阱）。
  ✅ 多元素用例断言每个 id 的实际终态。
- ❌ 幂等用例硬等「已禁用」message（状态依赖文案，跨环境不稳）。
  ✅ `check_failed` 只断失败。
- ❌ 切换后只断响应 success 不验终态。
  ✅ 再查详情/DB 断 status 实际变了。
