---
name: mapstruct
description: "MapStruct 对象映射规范（web 层 domain↔Vo / infra 层 Entity↔Po 双场景 Converter，enum 映射与编译病桩排查）。当用户要「写 Converter/MapStruct 映射、domain 转 Vo、Entity 转 Po、enum 映射 Integer、@Mapping expression、MapStruct 编译报错、Converter bean 找不到、mapstruct-processor、generated-sources」，或提到 MapStruct、@Mapper、@Mapping、Converter、ordinal、ecj 病桩 时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# mapstruct —— MapStruct 对象映射规范

> 关联：
>
> - DDD 四层与 Converter 放哪层见 `java:ddd-code-style`
> - 枚举 code 边界转换见 `java:java-coding-style` 的 references/enum-convention
> - infra 层 Po↔Entity 见 `java:ddd-code-style` 的 references/mybatis-plus

## 一、两场景：web Converter vs infra Converter

| 场景 | Converter 位置 | 转换方向 | 典型 |
| --- | --- | --- | --- |
| web 层 | `<module>-web/.../converter/` | domain Entity ↔ Vo（Request / Response） | `XxxVoEntityConverter`（Entity→Vo） |
| infra 层 | `<module>-infrastructure/.../converter/` | domain Entity ↔ Po（持久化对象） | `XxxPoEntityConverter`（Entity↔Po） |

- Converter 放边界所在层（web Converter 放 web，Po Converter 放 infra）。
- domain 内部（Entity↔Entity）直接传引用，不经 MapStruct：只有跨层才转换。
- `@Mapper(componentModel = "spring")` 统一加，漏了拿不到 bean。

## 二、基础映射与手写场景

- 同名同类型字段自动映射，无需 `@Mapping`。
- `List<X> → List<Y>` 也自动，禁手写循环。
- 派生字段（target 在 source 无对应）：expression 手写，类名用全限定避免 import 歧义。
- 字段名不一致：`@Mapping(source=, target=)`，可叠多个。

## 三、enum ↔ Integer：ordinal 陷阱（最高频踩坑）

MapStruct 对 `enum → Integer` 默认调 `ordinal()`（声明顺序从 0 起），不是自定义的 `getCode()`；不写 expression 就静默用 ordinal，编译期不报错，运行时数据才错（Vo 返回 ordinal、DB 存 code，前端展示错乱难排查）。

- 出参方向（domain→Vo、Entity→Po）必须显式 expression，三元判空防 source 字段 null 时 NPE：

```java
@Mapping(target = "status",
         expression = "java(source.getStatus() != null ? source.getStatus().getCode() : null)")
```

- 入参方向（Integer → enum）MapStruct 不会自动调 `fromCode`，用 default method（见四）或 expression 手写。
- 编译通过不等于映射正确：查 `target/.../generated-sources/` 下的 `XxxConverterImpl.java`。
  - 里应是 `xxx.getCode()` 而非 `xxx.ordinal()`。

## 四、enum ↔ code：用 default method（推荐）

```java
@Mapper(componentModel = "spring")
public interface XxxPoEntityConverter {

    XxxPo entity2Po(XxxEntity entity);
    XxxEntity po2Entity(XxxPo po);

    /** DB 作用域 code → 枚举 */
    default XxxScope toScope(Integer code) {
        return code == null ? null : XxxScope.fromCode(code);
    }

    /** 枚举 → DB 作用域 code */
    default Integer toScopeCode(XxxScope scope) {
        return scope == null ? null : scope.getCode();
    }
}
```

- 方法签名匹配（`Integer→枚举` / `枚举→Integer`）自动调 default method，不依赖默认 ordinal。
- 字段多时比逐个 expression 易维护。
- `fromCode` 的 null 语义由调用方定（查询入参 null→不过滤，DB 解析 null→兜底默认）。

## 五、ecj 病桩排查（bean 找不到）

报 `required a bean of type 'XxxConverter' that could not be found` 且源码与生成的 `.java`、target 里的 `.class` 都看着正常：先查 ecj 病桩再怀疑 ComponentScan / MapperScan，诊断与修复命令见 `java:java-coding-style` 的 references/java-pitfalls「ecj 病桩」条（`javap -v` 查三标记，clean compile 重生成）。

MapStruct 语境增量：

- 病桩常落在 `XxxConverterImpl`（mapstruct-processor 生成的类被 ecj 抢先产出坏桩）。
- IDE jdt.ls 竞态：VSCode / Trae 的 Red Hat Java 扩展用 ecj 增量编译，clean 删 target 后立即写病桩 class。
- 反复坏桩时构建暂停 jdt.ls（`kill -STOP` 进程，build 完 `kill -CONT` 恢复）或纯命令行构建。

## Checklist

- [ ] Converter 放边界层（web 放 web，Po 放 infra）。
- [ ] domain 内不经 MapStruct，只跨层转换。
- [ ] `@Mapper(componentModel = "spring")`。
- [ ] `enum → Integer` 出参 expression 用 getCode，入参用 default method（fromCode）。
- [ ] 已查生成代码验证是 getCode 非 ordinal。
- [ ] `List<X> → List<Y>` 用自动映射，未手写循环。
- [ ] bean 找不到（源码正常）先查 ecj 病桩（javap 三标记），未直接怀疑 ComponentScan。
