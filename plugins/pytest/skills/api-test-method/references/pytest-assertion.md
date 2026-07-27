---
name: pytest-assertion
description: 断言规范——两层断言纪律（require_* 硬 Fail-Fast + check_* 软收集）。Service 层只用硬断言；Testcase 单接口直调 AO、前置调 Service 隐式信任；负向用例用 check_failed + check_msg_contains 不精确等。
---

# 断言规范（两层断言纪律）

> 入口统一走 `ResponseChecker`（`utils/assert_utils.py`）。**禁止**再造散落的 `assert_*`。
> 硬约束在此；怎么做查 `ao-scaffold` / `api-test-case-design` skill。

## 核心原则：分层断言

| 类别 | 函数族 | 行为 | 用在哪 |
| --- | --- | --- | --- |
| **硬断言** | `require_*`（新）/ `assert_api_result_*`（旧，等价） | 失败立即抛 `AssertionError`，**Fail-Fast** | Service 层前置条件、测试前置 |
| **软断言** | `check_*`（基于 pytest-check） | 失败收集到用例结束统一汇总，**不中断** | Testcase 多检查点 |

- 成功码默认 `0`（`SUCCESS_CODE`），即 `response.is_success`。
- 软断言失败由 pytest-check 在用例末尾汇总抛出，**不是** `ApiClientException`，故被 `--only-rerun=ApiClientException` 排除——**业务断言失败不会触发重跑**（重跑只救通信/系统级异常）。

## 规则一：Service 层只用硬断言

- Service 成功后用 `assert_api_result_success` 或 `require_success`（硬，Fail-Fast）。
- **【红线】禁止 `check_*` 软断言进 Service**：前置条件若软断言失败仍继续流，脏数据会污染下游，且 Service 不知道自己在一个「可汇总」的用例上下文里。

## 规则二：Testcase 两种调用策略

1. **单接口测试** → 直接调 AO（完全掌控输入，正负向都直调 AO）。
2. **需要前置数据** → 调 Service（Service 已 `require_success`，**隐式信任**，不重复断言）。
   - 测试文件里的 `_create_*` / `_build_*` 前置辅助方法用 `require_*`（硬）。

## 规则三：require_* vs check_* 方法族

`ResponseChecker`（链式，每个方法返回 self）：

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

## 规则四：负向用例

- 负向用例**直调 AO**（绕过 Service——Service 内部硬断言成功，负向会被它挡掉）。
- 用 `check_failed(expected_code=None)` + `check_msg_contains` / `check_msg_matches`。
- **禁止精确等 `message`**：后端消息常带动态片段（ID、时间），用 `contains` / 正则。

## 规则五：软断言不重跑

- pytest-check 汇总异常非 `ApiClientException` → 被 `--only-rerun=ApiClientException` 排除。
- 即：业务断言失败只跑一次，不会被 `--reruns` 反复重试（重试只针对超时/连接/5xx 这类通信异常）。

## 规则六：软断言写法约束

- 每个 `check_*` 内部用**独立** `with check:` 块包单条断言，互不干扰。
- 软断言**只读**：不发请求、不改 `TestContext`、无副作用。
- 单个用例 `check_*` 建议 ≤5-7 条，多了说明用例太杂，应拆。

## Checklist

- [ ] Service 层只用 `require_*` / `assert_api_result_*`（硬），无 `check_*`。
- [ ] Testcase 单接口直调 AO；前置调 Service 不重复断言。
- [ ] 负向用例直调 AO + `check_failed` + `check_msg_contains/matches`，不精确等 message。
- [ ] 软断言只读、独立 `with check:` 块、≤5-7 条。
- [ ] 成功判定用 `is_success`（`code == 0`）。
