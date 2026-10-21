---
name: mapstruct
description: MapStruct 对象映射规范：web 层 Converter（domain↔Vo）+ infra 层 Converter（Entity↔Po）两场景、enum↔Integer ordinal 陷阱、enum↔code default method、派生字段 expression、List 映射、名字不一致映射、componentModel="spring"、ecj 病桩污染排查（bean 找不到 → javap -v 查三标记 → clean compile）。当用户要「写 Converter/MapStruct 映射、domain 转 Vo、Entity 转 Po、enum 映射 Integer、@Mapping expression、MapStruct 编译报错、Converter bean 找不到、mapstruct-processor、generated-sources」，或提到 MapStruct、@Mapper、@Mapping、Converter、ordinal、ecj 病桩 时使用。 不要用于：JSON 序列化与敏感数据转换（查 java:java-sensitive-data）、PO/Mapper 持久层写法（查 java:mybatis）。
user-invocable: false
paths:
  - "**/*.java"
---

# mapstruct —— MapStruct 对象映射规范

> 项目用 MapStruct 做跨层对象转换：web 层 domain↔Vo、infra 层 Entity↔Po。本 skill 讲两场景的写法 + 反复踩的坑（enum ordinal / ecj 病桩）。
> 关联：DDD 四层见同插件 `java:ddd-code-style`（Converter 放哪层）；枚举 code 边界转换见 java-coding-style 的 references/enum-convention；infra 层 Po↔Entity 见 `java:ddd-code-style` 的 references/mybatis-plus。

## 一、两场景：web Converter vs infra Converter

| 场景 | Converter 位置 | 转换方向 | 典型 |
| --- | --- | --- | --- |
| **web 层** | `<module>-web/.../converter/` | domain Entity ↔ Vo（Request/Response） | `XxxVoEntityConverter`（Entity→Vo） |
| **infra 层** | `<module>-infrastructure/.../converter/` | domain Entity ↔ Po（持久化对象） | `XxxPoEntityConverter`（Entity↔Po） |

- Converter 是**跨层边界**的转换器，放边界所在层（web Converter 放 web，Po Converter 放 infra）。
- domain 内部（Entity↔Entity）直接传引用，**不经 MapStruct**——只有跨层才转换。
- `@Mapper(componentModel = "spring")` 注入 Spring 容器，用构造注入。

## 二、基础映射（同名字段自动）

```java
@Mapper(componentModel = "spring")
public interface XxxVoEntityConverter {

    XxxDetailVo toDetailVo(XxxEntity entity);   // 同名字段自动映射

    List<XxxListVo> toListVo(List<XxxEntity> entityList);  // List 自动映射（元素逐一调单条）
}
```

- 同名同类型字段自动映射，无需 `@Mapping`。
- `List<X> → List<Y>` 自动——MapStruct 生成逐元素调单条映射方法的代码，**别手写循环**。
- 一个 Converter 可含多个转换方法（toListVo / toDetailVo），按需加。

## 三、enum ↔ Integer：ordinal 陷阱（最高频踩坑）

MapStruct 对 `enum → Integer` 字段映射**默认调 `ordinal()`**（枚举声明顺序，从 0 起），不是自定义的 `getCode()`。若 code 取值不按声明顺序（或后续重排），映射结果错——**编译期不报错，运行时数据才错**（Vo 返回 ordinal、DB 存 code，前端展示错乱难排查）。

### enum → Integer（domain→Vo/Entity→Po 出参）：必须显式 expression

```java
@Mapping(target = "status",
         expression = "java(source.getStatus() != null ? source.getStatus().getCode() : null)")
```

- 不写 expression → MapStruct 静默用 `ordinal()`。
- null 守卫：source 字段可能 null，三元判空避免 NPE。

### Integer → enum（入参方向）

- MapStruct **不会自动调 `fromCode`**，需 default method 或 expression 手写。
- 推荐用 default method（见下），比 expression 可读。

### 验证生成代码（防默认 ordinal 静默生效）

改完映射后查生成类：`target/.../generated-sources/.../XxxConverterImpl.java` 里应是 `xxx.getCode()` 而非 `xxx.ordinal()`。**编译通过 ≠ 映射正确**——这一步是关键。

## 四、enum ↔ code：用 default method（推荐）

枚举与 DB/API 边界用数字 code 转换，用 default method 显式收口（比每个字段写 expression 清晰）：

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

- MapStruct 看到方法签名匹配（`Integer→枚举` / `枚举→Integer`）自动调 default method，不依赖默认 ordinal。
- default method 集中枚举↔code 转换逻辑，字段多时比逐个 expression 易维护。
- `fromCode` 的 null 语义由调用方定（查询入参 null→不过滤；DB 解析 null→兜底默认）。

## 五、派生字段 expression

字段需计算（非直接映射）时用 `@Mapping` 的 `expression`：

```java
@Mapping(target = "locked",
        expression = "java(entity.getLockUntil() != null && entity.getLockUntil().isAfter(java.time.LocalDateTime.now()))")
XxxListVo toListVo(XxxEntity entity);
```

- target 字段在 source 无对应，靠 expression 从其他字段算出来。
- expression 里用全限定类名（`java.time.LocalDateTime.now()`），避免 import 歧义。

## 六、名字不一致映射

字段名 source/target 不同时用 `@Mapping(source=, target=)`：

```java
@Mapping(source = "userCode", target = "code")
@Mapping(source = "createTime", target = "createdAt")
XxxDetailVo toDetailVo(XxxEntity entity);
```

- 多字段不一致可叠多个 `@Mapping`。

## 七、ecj 病桩污染排查（bean 找不到，反复踩）

报 `required a bean of type 'XxxConverter' that could not be found`，源码 / 生成的 `.java` / `target/classes` 里 `.class` 看着都正常——根因常是 **ecj 病桩 class** 污染。

### 诊断：javap -v 查三标记

```bash
javap -v target/classes/.../XxxConverterImpl.class | grep -iE 'Unresolved|MissingTypes|InconsistentHierarchy|cannot be resolved'
```

三个标记（`Unresolved compilation problem` / `MissingTypes` / `InconsistentHierarchy`）任一命中 = 这个 class 是 **Eclipse 编译器(ecj) 编译失败时产出的占位病桩**（方法体是 `ldc "Unresolved compilation problem..."` 抛 Error、带 `@Component` 但类型层级断裂），`mvn package` 增量编译跳过它、把脏 class 打进 jar，Spring 注册时类型不匹配 → bean 找不到。

### 修复：clean compile 强制重生成

```bash
mvn clean compile -pl <模块> -am
```

`clean` 是关键——不 clean 增量编译跳过脏 class，mapstruct-processor 不会重新生成正常 impl。clean 后 javac + mapstruct-processor 重新生成，javap 验证无三标记。

### 防复发

- **构建镜像走部署脚本**（脚本在 package 前 clean），别用 IDE 直接 Build Image（IDE ecj 增量编译的脏 target/classes 打包）。
- **Maven reactor 竞态**：多模块并行编译偶发产坏桩（generated-sources 与主源码编译顺序不保证）——重试 `mvn clean package` 单模块链（`-pl <模块> -am`）通常一次过。
- **IDE jdt.ls 竞态**：VSCode/Trae 的 Red Hat Java 扩展 jdt.ls 用 ecj 增量编译，clean 删 target 后立即写病桩 class，mvn 增量跳过。若反复坏桩，构建时暂停 jdt.ls（`kill -STOP` 进程，build 完 `kill -CONT` 恢复），或纯命令行构建。

> 正常 javac 产物 vs ecj 病桩：javac 产物的 impl 有 `Code:` 属性、方法体真实逻辑、完整类型签名；ecj 病桩方法体是 `ldc` 抛 Error、签名缺包、带三标记常量。

## 八、反模式

- ❌ `enum → Integer` 不写 expression 依赖默认 → ✅ 显式 `@Mapping(expression=...)` 用 getCode，或用 default method。
- ❌ 手写 `List<X>→List<Y>` 循环 → ✅ MapStruct 自动映射 List，只声明方法签名。
- ❌ domain 内 Entity↔Entity 用 MapStruct → ✅ domain 内直接传引用，MapStruct 只跨层用。
- ❌ Converter 漏 `componentModel = "spring"`（拿不到 Spring bean）→ ✅ 统一加。
- ❌ bean 找不到就怀疑 ComponentScan/MapperScan 配置 → ✅ 先 `javap -v` 查 ecj 病桩，clean compile 重生成。
- ❌ 绕过部署脚本用 IDE Build Image → ✅ 走脚本（package 前 clean 防 ecj 病桩）。

## Checklist

- [ ] Converter 放边界层（web Converter 放 web，Po Converter 放 infra），`@Mapper(componentModel = "spring")`。
- [ ] `enum → Integer` 显式 expression 用 getCode（或 default method），已 `javap`/查生成代码验证是 getCode 非 ordinal。
- [ ] `Integer → enum` 用 default method（fromCode），未依赖默认。
- [ ] `List<X> → List<Y>` 用 MapStruct 自动映射，未手写循环。
- [ ] 派生字段用 expression（target 无对应 source），名字不一致用 `@Mapping(source=, target=)`。
- [ ] domain 内不经 MapStruct，只跨层转换。
- [ ] bean 找不到先 `javap -v` 查 ecj 病桩三标记，clean compile 重生成，未直接怀疑 ComponentScan。
