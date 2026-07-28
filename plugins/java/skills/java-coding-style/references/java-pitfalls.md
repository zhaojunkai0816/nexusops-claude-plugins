# Java 后端通用踩坑（反模式清单）

> java-coding-style skill 的踩坑 reference：AI 写 Java 后端易踩的陷阱，每条 **❌ 错误 → ✅ 正确 → 为什么**。
> 通用（去项目特化）：项目专属类（如某 base 包的异常构造、特定权限注解、特定缓存类）不在本文件，agent 运行时 Grep 项目现状按既有模式写。
> 关联：枚举设计见 [enum-convention.md](enum-convention.md)；工具类选用见 [util-selection.md](util-selection.md)；对象映射见 `java:mapstruct` skill；命名 / 注释见 [java-code-style.md](java-code-style.md)；校验见 java-validation；日志（含 MQ 消费者禁抛）见 java-logging。

## Spring Boot 3 / jakarta

### javax → jakarta

- ❌ `import javax.validation.constraints.NotNull;` / `javax.servlet.*`
- ✅ `import jakarta.validation.constraints.NotNull;`
- **为什么**：Spring Boot 3 切到 jakarta 命名空间，`javax.*` 包不存在，编译直接报错。从 Spring Boot 2 迁移或抄旧代码时最易踩。

## 持久化（MyBatis-Plus）

### 禁用 saveOrUpdate

- ❌ `service.saveOrUpdate(entity)` 一个方法同时处理新增和更新
- ✅ create（`save()` / `insert()`）与 update（`updateById()`）在 domain / infra / biz / web **全层拆开**，权限码 `add` / `edit` 精确对应
- **为什么**：混用导致权限边界模糊（一个接口既能建又能改，权限粒度失控）、审计不清。标签 upsert 是唯一例外。

### 清空字段须 lambdaUpdate 显式 set null

- ❌ `entity.setField(null); service.updateById(entity);`（以为清空了字段，实际 NOT_NULL 策略跳过 null，字段原值保留）
- ✅ `lambdaUpdate().eq(归属字段).set(Po::getField, null).update();` 显式 `.set(字段, null)` 绕过 NOT_NULL 策略；DDL `NOT NULL` 列须同步放开 NULL 或置语义值（如 `0` / `ORIGINAL`），否则约束报错
- **为什么**：MyBatis-Plus 默认 `FieldStrategy.NOT_NULL`，`updateById` 跳过 null 字段 → 字段未被清空；即便不跳过，`NOT NULL` 列写 null 也触发约束。"断开引用清空字段"场景（如软删后清 originId）必踩。

## 序列化

### Snowflake ID 序列化 String

- ❌ Vo 用 `Long id` 直接 Jackson 序列化（输出 JSON number，前端丢精度）
- ✅ 全局 Long → String 序列化（`@JsonSerialize` 或 Jackson 全局模块）；前端 id 类型用 `string`，URL 参数 / 比较 / key 直接用 string
- **为什么**：19 位雪花 ID 超 JS `Number.MAX_SAFE_INTEGER`（2^53），前端 `Number` 截断后 id 不匹配。新增 id 类字段应一开始就 String 序列化，避免同款债。

## 分层 / 依赖

### 模块依赖单向，禁循环

- ❌ 底层模块（base / foundation）引用上层模块（common / business）的类
- ✅ 跨层调用迁调用方到上层侧，底层不依赖上层
- **为什么**：Maven 模块依赖单向（底层是被依赖方），反向引用会循环依赖、编译失败。底层要保持无业务语义。

### 业务代码不做数据清理

- ❌ 应用内 `@Scheduled` 清理过期数据 / purge 逻辑写进 Mapper / Service
- ✅ 业务代码只管业务；数据保留 / 清理 / purge 策略归 DBA，Mapper 保持空
- **为什么**：清理是运维决策（保留多久、是否归档），混入应用致职责不清、策略难统一调整。

## Spring Boot 自动装配

### optional 依赖不传递 + @ConditionalOnClass 不够

- ❌ 模块 A 依赖 B 标 `<optional>true</optional>`，而 A 的 `@Configuration` 构造注入 B 的 Bean → 下游经传递依赖拿不到 B 的 jar → 启动 `ClassNotFoundException`
- ❌ 装配 Bean 只标 `@ConditionalOnClass(X.class)` → 类路径有 X 的 jar 但容器无 X Bean（B 惰性装配）→ 注入失败启动崩
- ✅ ① **装配级硬依赖**（Config 构造注入 Bean）的模块依赖**不标 optional**（必传递）；仅"用几个类、缺了不崩"的才 optional。② 装配 Bean 时条件不只看类在不在，要看 Bean 在不在：`@ConditionalOnClass(X.class)` + `@ConditionalOnBean(X.class)` 叠加，类在且 Bean 在才装配
- **为什么**：`optional` 依赖不传递给下游；`@ConditionalOnClass` 只判断类在类路径（jar 在），不判断容器里有没有 Bean。两种坑都导致"类在 / Bean 不在"的装配失败。

## 编码细节

### path 变量常量名易记错

- ❌ `HandlerMapping.URI_TEMPLATE_ATTRIBUTES`（凭记忆写错）
- ✅ `HandlerMapping.URI_TEMPLATE_VARIABLES_ATTRIBUTE`（IDE 自动补全）
- **为什么**：常量名长易记错；`PathContainer` 在 `org.springframework.http.server`（非 `web.util.pattern`）。框架常量一律 IDE 补全，别凭记忆。

### 重载方法传 null 字面量歧义

- ❌ `obj.method(arg, null)` 当存在 `method(String, String)` 与 `method(String, Options)` 两重载时
- ✅ 强转类型 `method(arg, (Options) null)`；或用类型化变量传入
- **为什么**：null 字面量同时匹配多个引用类型重载，编译器报「引用不明确」。生产代码参数多为类型化变量（不歧义），测试或直接传 null 字面量时易踩。

## Checklist（编码中即时对照）

- [ ] `import` 全 `jakarta.*` 非 `javax.*`（Spring Boot 3）。
- [ ] 未用 `saveOrUpdate`，create / update 拆开。
- [ ] 清空字段用 `lambdaUpdate().set(字段, null)`，未靠 `updateById` + setField(null)。
- [ ] Long id 类字段 String 序列化，未直出 JSON number。
- [ ] 底层模块未引用上层模块（无循环依赖）。
- [ ] 数据清理 / purge 未写进业务代码。
- [ ] 装配级硬依赖未标 optional；惰性 Bean 装配叠了 @ConditionalOnBean。
- [ ] 框架常量 IDE 补全未凭记忆；传 null 字面量已强转类型。
