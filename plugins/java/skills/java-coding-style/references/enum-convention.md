# 业务枚举设计约定（数字 code + 边界转换）

> java-coding-style skill 的编码细节 reference：业务枚举的数字 code 设计 + 跨层边界转换——**正向设计 + 反向禁用合一**，自包含。

> 通用（去项目特化）：具体枚举 code 取值不在本文件，按项目实际。

> 关联：
> - 命名/注释见 [java-code-style.md](java-code-style.md)
> - `@EnumValue` 校验用法见 `java:java-validation` skill
> - 枚举经 MapStruct 映射的 ordinal 陷阱见 `java:mapstruct` skill
> - 其他通用 Java 踩坑见 [java-pitfalls.md](java-pitfalls.md)

## 业务枚举：数字 code 设计 + 边界转换

业务枚举（有持久化 / 跨层传输语义的，如状态 / 类型 / 级别）用**数字 code**，不用 `name()` / `ordinal()`。

### 结构

```java
public enum OrderStatus {
    PENDING(1, "待支付"), PAID(2, "已支付"), SHIPPED(3, "已发货"),
    COMPLETED(4, "已完成"), CANCELLED(5, "已取消");
    private final int code;
    private final String label;
    OrderStatus(int code, String label) { this.code = code; this.label = label; }
    public int getCode() { return code; }
    public String getLabel() { return label; }
    public static OrderStatus fromCode(Integer code) { /* null 语义由调用方定 */ }
}
```

- `code` + `label` 双字段 + `getCode()` / `getLabel()` + `fromCode(Integer)`（静态工厂）。
- `fromCode` 的 null 语义由调用方决定：查询入参 null → 不过滤（返回 null）；DB 解析 null → 兜底默认值。

### 为什么用数字 code（正向）

- **DB 列紧凑**（SMALLINT），索引 / 统计高效。
- **前端收发 number**（Badge / filter 用数字 key），不依赖大小写字面量。
- **重构枚举名不破坏持久化数据**：`PAID` → `DONE` 改名，code 不变，DB / 前端无感。
- **label 可读**：前端展示用 label，不把代码标识暴露给用户。

### 反向禁用（必须 code + label）

- ❌ `public enum Status { ACTIVE, INACTIVE }` 裸枚举，DB/JSON 存 `name()`
- ❌ 用 `ordinal()` 持久化或传输（依赖声明顺序，重排即错）
- ✅ 必须带 `code` + `label`，DB/JSON 用 code，前端展示用 label
- **为什么**：`name()` 耦合代码标识，重命名即灾难（DB 存的 `ACTIVE` 改名后对不上）；`ordinal()` 依赖声明顺序；code 稳定可演进、label 可读。

### 边界转换约定（核心）

| 边界 | 入 / 出 | 用什么 |
| --- | --- | --- |
| DB（PO 枚举列） | 存 `Integer` | Repository 存取走 `getCode()` / `fromCode()`，**禁 `.name()`** |
| web Request 枚举字段 | `Integer` 入参 | `Integer` + `@EnumValue(enumClass = X.class)`（反射读 `getCode()`，详见 java-validation skill） |
| web Vo 枚举字段 | `Integer` 出参 | Converter 显式 `getCode()`（见 `java:mapstruct` skill 的 enum↔Integer 段，禁依赖默认 ordinal） |
| 代码内部（domain ↔ domain） | 枚举引用直传 | 不经转换 |

判定口诀：**进 DB / 出 API / 进断言都看 code，代码内部传枚举引用本身。** 任何把 `name()` 写进 DB 或返回给前端的，都是漏了边界转换。

> 枚举经 MapStruct 跨层映射（domain↔Vo / Entity↔Po）的 ordinal 陷阱 + default method 写法，见 `java:mapstruct` skill。

## Checklist

- [ ] 业务枚举带 `code` + `label` + `getCode` / `getLabel` / `fromCode`，未用 `name()` / `ordinal()` 持久化或传输。
- [ ] web 枚举 `Integer` 入参标 `@EnumValue`，Vo 枚举 `Integer` 出参经 Converter 显式 `getCode()`。
- [ ] 边界转换走 getCode/fromCode，代码内部传枚举引用本身。
