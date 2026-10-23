---
name: field-validation-guide
description: 字段校验用例设计指引——基线+篡改+双向断言、校验注解→用例映射、后端无校验 skip 策略、动态 message 用 contains。pytest-api-dev 的 reference。
---

# 字段校验用例设计（必填 / 格式 / 长度 / 枚举 / 金额日期）

> 适用：以「验证字段约束」为主体的接口（八步法第 2 步扫出的校验注解密集时）。核心方法：**基线 + 篡改 + 双向断言**。

## 核心方法：基线 + 篡改 + 双向断言

1. **基线**：走 Service 建一条全合法数据（隐式信任其硬断言）——证明「合法输入能通过」。
2. **篡改**：每次**只改一个字段**为非法值，其余保持合法（直调 AO 发请求）——隔离变量，失败归因唯一。
3. **双向断言**：既断**失败 code**（`check_failed(code=...)`）又断 **message 语义**（`check_msg_contains`）——只断 code 不断 message 时后端把「用户名必填」错报成「手机号必填」测不出来。

```python
@pytest.mark.parametrize(
    ("desc", "field", "value", "code_hint"),
    [
        ("手机号格式非法", "phone", "123", "手机号"),
        ("邮箱格式非法", "email", "not-an-email", "邮箱"),
        ("性别越界", "gender", 99, "性别"),
    ],
    ids=["phone", "email", "gender"],
)
@allure.title("创建用户：{desc}")
def test_create_field_invalid(self, user_ao, user_factory, desc, field, value, code_hint):
    request = user_factory.build_create_request()   # 基线：Factory 出全合法值
    setattr(request, field, value)                 # 只篡改一个字段
    result = user_ao.create(request)               # 直调 AO
    check_failed(result)
    check_msg_contains(result, code_hint)          # 双向：code + message 语义
```

> Factory 的 `build_*` 未传参数自动生成合法值——基线天然成立，篡改用 `setattr` 或 `build_<field>=value` 传入。

## 校验注解 → 用例映射

| jakarta 注解 | 用例组 | 断言要点 |
| --- | --- | --- |
| `@NotBlank` | `""` / `"   "` / 缺字段 | 失败 + 字段名进 message |
| `@NotNull` | `null`（字段置 None 且序列化带出） | 失败 |
| `@Size(min,max)` | min-1 / min / max / max+1 | 越界失败，边界过（双侧） |
| `@Pattern` | 合法样本 / 非法样本 / 边界字符 | 非法失败 |
| `@Email` | 缺 @ / 双 @ / 中文 / 合法 | 非法失败 |
| `@Min` / `@Max` / `@DecimalMin` | 边界 / 边界±最小步长 | 越界失败 |
| `@Past` / `@Future` | 过去 / 未来各一 | 方向错失败 |
| 枚举字典（`@Range` 或业务校验） | 合法值 / 非法值（如 -1、999） | 非法失败（**配置依赖类**：只断失败不硬等 message） |
| 金额（`@DecimalMin("0.00")`） | 0 / 0.01 / 负数 / 超精度（0.001） | 负数失败；超精度测后端舍入契约 |

> 字段名进 message 的断言用字段中文名 `contains`（后端 message 常是「手机号不能为空」），别等整句。

## 后端无校验的字段：skip 策略

八步法扫完校验链后，**没有校验注解、业务代码也不 check 的字段**：

- ❌ 别写「传非法值期望失败」用例——后端不拦，用例必红；就算今天碰巧失败也是脆弱用例（随实现漂移）。
- ✅ 显式记录契约现状：

```python
@pytest.mark.skip(reason="后端 nickname 无格式校验（UserController.create 无 @Pattern），非法值可写入——契约风险已记录")
def test_create_nickname_invalid(self): ...
```

- skip 的 `reason` 写清「后端现状 + 风险」——它就是活的契约清单，review 时一眼看出哪些字段裸奔。
- 若团队决定补校验：修复后去掉 skip 翻转期望，用例资产不丢。

## 动态 message：contains / 正则，禁精确等

- 失败 message 常带动态片段（插入的值、时间戳、字段长度）——`check_msg_contains(result, "不能为空")` 而非 `check_msg(result, "用户名不能为空")`。
- 需要更强匹配用 `check_msg_matches`（正则）：`r"用户名.*长度.*2.*20"`。
- **确定性分类**（八步法第 4 步）在此落地：确定性 message 可 contains；配置/状态依赖（字典文案、环境变量拼接）只断 `check_failed`。

## jakarta groups（分组校验）

后端同一 Request 多组必填（新增组 / 修改组）时：

- 测试侧 Model 按「私有基类 + 分组子类」建模（见 [pytest-model.md](../../api-test-method/references/pytest-model.md) 规则六）。
- 用例按组分类：每组一套必填缺失参数化（只测**该组声明**的必填字段，别跨组）。

## ❌ 反例 / ✅ 正例

- ❌ 一次篡改多个字段（失败归因不明，不知道哪个校验拦的）。
  ✅ 单字段篡改 + 参数化隔离。
- ❌ 只断失败不断 message（错误码张冠李戴测不出）。
  ✅ `check_failed` + `check_msg_contains` 双向。
- ❌ 给无校验字段硬写失败期望（脆弱用例）。
  ✅ `skip(reason=契约现状)` 显式记录。
- ❌ `check_msg` 精确等整句（文案一改全红）。
  ✅ contains 关键词 / 正则。
