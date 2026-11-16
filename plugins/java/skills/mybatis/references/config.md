# MyBatis-Plus 全局装配

> `java:mybatis` skill 的装配 reference：依赖 + MybatisPlusConfig（插件链顺序、DbType 显式声明、MetaObjectHandler 注册）。

## 一、依赖

```xml
<dependency>
    <groupId>com.baomidou</groupId>
    <artifactId>mybatis-plus-spring-boot4-starter</artifactId>
</dependency>
<dependency>
    <groupId>com.baomidou</groupId>
    <artifactId>mybatis-plus-jsqlparser</artifactId>
</dependency>
```

- Spring Boot 4 用 `-spring-boot4-starter`；Boot 3 项目用 `-spring-boot3-starter`（两者不通用——boot3 starter 在 Boot 4 下不装配）。
- 3.5.17+ 的 `IService`/`ServiceImpl` 在 `com.baomidou.mybatisplus.spring.service(.impl)`，旧 `extension.service` import 无兼容类。
- **新版 MP 将 JSqlParser 拆包**——分页插件依赖 JSqlParser 做 SQL 改写，需单独引入 `mybatis-plus-jsqlparser`，否则分页/插件报找不到类。

## 二、MybatisPlusConfig

```java
@Configuration
public class MybatisPlusConfig {

    /** 审计字段自动填充处理器，MP 在 insert/update 时回调 */
    @Bean
    public MybatisPlusMetaObjectHandler mybatisPlusMetaObjectHandler() {
        return new MybatisPlusMetaObjectHandler();
    }

    /** 乐观锁 + 分页插件链：乐观锁在前、分页最后 */
    @Bean
    public MybatisPlusInterceptor mybatisPlusInterceptor() {
        MybatisPlusInterceptor interceptor = new MybatisPlusInterceptor();
        // 如果配置多个插件, 切记分页最后添加
        interceptor.addInnerInterceptor(new OptimisticLockerInnerInterceptor());
        interceptor.addInnerInterceptor(new PaginationInnerInterceptor(DbType.POSTGRE_SQL));
        return interceptor;
    }
}
```

### 插件链顺序（为什么分页必须最后）

分页拦截器会重写 SQL 加 LIMIT；若它先于乐观锁执行，乐观锁 UPDATE 的条件会被分页重写破坏 → 版本号校验失效。顺序：**乐观锁在前、分页最后**。

### DbType 显式声明（为什么）

`PaginationInnerInterceptor(DbType.POSTGRE_SQL)` 显式传方言。不传则 MP 默认按 MySQL 生成 COUNT SQL，PostgreSQL 上分页语义错乱。**项目用 PostgreSQL 时必须显式声明**。

### MetaObjectHandler 注册

审计填充器（见 [audit-and-lock.md](audit-and-lock.md)）注册为 Bean，MP 在 insert/update 时回调执行 strictInsertFill/strictUpdateFill。

## 三、装配即生效的前提

| 能力 | 前提 | 生效表现 |
| --- | --- | --- |
| 分页 | 分页插件 + `PaginationInnerInterceptor` | `IService.page(Page, Wrapper)` 自动改写 LIMIT + COUNT |
| 乐观锁 | `@Version` 字段 + `OptimisticLockerInnerInterceptor` | updateById/update 自动加 `AND record_ver = ?`，成功自增 |
| 审计填充 | PO `@TableField(fill=...)` + MetaObjectHandler 字段名一一对应 | insert/update 自动回填审计列 |

## Checklist

- [ ] `mybatis-plus-spring-boot4-starter`（Boot 4）/ `-boot3-starter`（Boot 3）+ `mybatis-plus-jsqlparser` 依赖齐全。
- [ ] MetaObjectHandler 注册为 Bean。
- [ ] 插件链乐观锁在前、分页最后；分页插件显式传 DbType（PostgreSQL）。
