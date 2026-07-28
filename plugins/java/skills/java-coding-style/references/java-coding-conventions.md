# Java 编码细节约定（枚举设计 / 对象映射 / 工具类）

> java-coding-style skill 的编码细节 reference：业务枚举的数字 code 设计、MapStruct 对象映射、工具类选用——每个主题**正向设计 + 反向禁用合一**，自包含。
> 通用（去项目特化）：具体枚举 code 取值、项目 util 名单、MQ/部署细节不在本文件，agent 运行时 Grep 项目现状。
> 关联：命名/注释见 [java-code-style.md](java-code-style.md)；`@EnumValue` 校验用法见 java-validation skill；其他通用 Java 踩坑（javax→jakarta / saveOrUpdate / Snowflake 等）见 [java-pitfalls.md](java-pitfalls.md)。

## 一、业务枚举：数字 code 设计 + 边界转换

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
| web Vo 枚举字段 | `Integer` 出参 | Converter 显式 `getCode()`（见二、MapStruct，禁依赖默认 ordinal） |
| 代码内部（domain ↔ domain） | 枚举引用直传 | 不经转换 |

判定口诀：**进 DB / 出 API / 进断言都看 code，代码内部传枚举引用本身。** 任何把 `name()` 写进 DB 或返回给前端的，都是漏了边界转换。

## 二、MapStruct 对象映射：enum ↔ Integer 必须显式 expression

MapStruct 对 `enum → Integer` 字段映射**默认调 `ordinal()`**，不是自定义的 `getCode()`。若 code 取值不按声明顺序（或后续重排），映射结果错——**编译期不报错，运行时数据才错**（Vo 返回 ordinal、DB 存 code，前端展示错乱难排查）。

### enum → Integer（domain → Vo 出参）：必须显式

```java
@Mapping(target = "status",
         expression = "java(source.getStatus() != null ? source.getStatus().getCode() : null)")
```

- 不写 expression → MapStruct 静默用 `ordinal()`。
- null 守卫：source 字段可能 null，三元判空避免 NPE。

### Integer → enum（入参方向）

- MapStruct **不会自动调 `fromCode`**，需 default method 或 expression 手写。
- 入参方向多走 `@EnumValue` + Jackson 反序列化（见 java-validation），MapStruct 映射场景少。

### 验证生成代码（防默认 ordinal 静默生效）

改完映射后查一眼生成类：

```
target/.../generated-sources/.../XxxConverterImpl.java
```

应是 `xxx.getCode()` 而非 `xxx.ordinal()`。这一步是关键——**编译通过 ≠ 映射正确**。

### 何时无此坑

- **领域内**（domain model 间枚举字段）直接传引用不经 MapStruct，无此坑。
- 仅 **web Converter（domain → Vo）跨层映射**时有。
- 用 `name()` 的枚举（非数字 code）MapStruct 默认行为正确，不在此列。

## 三、工具类选用：优先成熟实现，非必要不自造

新增工具能力前，按优先级查现成的，找到就不自建：

**JDK → Spring → Apache Commons → 项目已有 util**

| 优先级 | 包 | 典型场景 |
| --- | --- | --- |
| 1 | JDK `java.util` / `java.time` / `java.util.stream` | 集合 / 时间 / 流操作 |
| 2 | Spring `org.springframework.util.*` | `CollectionUtils.isEmpty`、`StringUtils` 等 |
| 3 | Apache Commons（`commons-lang3` / `commons-collections4`） | `StringUtils`（更全）、集合工具 |
| 4 | 项目已有（base / util 包） | 项目聚合工具 |

### 为什么（正向）

- 社区库的边界 case、性能、线程安全经长期验证；自造易与社区库 1:1 重复，徒增维护面。
- 核心目的：**减少重复代码**、避免重复造轮子。

### 何时可自建

仅当是**项目特定业务模型 / 格式约定 / facade 聚合**才自建，例如：

- 业务格式约定（traceId 生成规则、标准日期格式常量）
- facade 聚合（封装第三方库如 EasyExcel / yauaa 的统一入口）
- 业务模型工具（项目特有的 JSONB / 扩展属性解析）

纯重复的（与社区库 1:1）迁移删除。

### 反向禁用

- ❌ 引入大而全的工具包（如 hutool）做字符串 / 集合判空——拉入 JWT / 加密 / HTTP 等无关能力，违背工具最小化
- ✅ 字符串判空 / trim 用 `org.apache.commons.lang3.StringUtils`（`isBlank` / `isNotBlank` / `trim`，null-safe）；集合判空用 `org.springframework.util.CollectionUtils.isEmpty`（零新增依赖——commons-lang3 只有数组版 `ArrayUtils`、无集合版）
- ❌ 跨服务 / 跨模块抄一份逐字相同的通用工具（签名一字不差的两份代码，维护面翻倍，公共包改了下游不跟）
- ✅ 通用工具先 Grep 公共包 / base 有无同名，有就用、别自建
- **为什么**：大而全工具包引入无关依赖；跨服务抄通用工具是重复造轮子，公共包演进时抄的版本不跟。

## Checklist

- [ ] 业务枚举带 `code` + `label` + `getCode` / `getLabel` / `fromCode`，未用 `name()` / `ordinal()` 持久化或传输。
- [ ] web 枚举 `Integer` 入参标 `@EnumValue`，Vo 枚举 `Integer` 出参经 Converter 显式 `getCode()`。
- [ ] MapStruct `enum → Integer` 映射显式 `@Mapping(expression=...)`，已验证生成代码是 `getCode()` 非 `ordinal()`。
- [ ] 工具类按 JDK → Spring → Commons → 项目顺序查过，未引大而全工具包做基础判空；跨服务 / 跨模块未抄同名通用工具。
