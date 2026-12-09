---
name: java-sensitive-data
description: "Java 后端敏感数据三态隔离规范（脱敏 + 字段加密）。当用户要「字段脱敏、手机号打码、数据加密存储、SM4 国密、@Desensitize、@Encrypt、EncryptTypeHandler、盲索引与加密字段查询、导出原始数据、个人信息保护合规」，或 review 敏感数据处理时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# 敏感数据三态隔离：脱敏与字段加密

> 团队 base 库提供 `@Desensitize`、`DesensitizeType`、`DesensitizeContext`、`@Encrypt`、`EncryptTypeHandler`、`BlindIndexTypeHandler`、`KeyProvider` 等注解和类。其他项目按等价基建替换：agent 运行时先 Grep 项目现有的脱敏、加密基建，确认已经有哪些。项目没有等价基建时，按 [`references/sensitive-data-templates.md`](references/sensitive-data-templates.md) 的模板自建。

## 一、三态模型

敏感字段在三个位置有三种形态，各由一层负责，不要混用：

```text
      写入                          读取                      响应/日志
业务明文 ──@Encrypt TypeHandler──> DB 密文 ──TypeHandler 解密──> 内存明文 ──Jackson 序列化脱敏──> 138****5678
```

| 态 | 值 | 管辖层 | 实现载体 |
| --- | --- | --- | --- |
| 存储态 | 密文 | 持久化层 | `@Encrypt` 加 MyBatis TypeHandler，写库加密、读库解密、null 直通 |
| 内存态 | 明文 | 业务层 | 无需变换。必须是明文，业务逻辑、equals、计算才正常 |
| 输出态 | 掩码 | 序列化输出层 | `@Desensitize` 加 Jackson 序列化器拦截；响应和日志各一套 |

- 内存必须保持明文。脱敏不能改内存对象：把字段 set 成掩码再返回是典型反例，下游业务逻辑、缓存、equals、二次写库全被污染。脱敏只发生在序列化那一刻，原对象不动。
- 存储要密文。拖库或备份泄漏时，个人敏感字段不以明文外泄，这是合规底线。
- 加密管「存储泄漏」，脱敏管「展示泄漏」，两者互补不替代。敏感字段通常两个都上。

## 二、判断什么算敏感，按级别处理

典型敏感字段有手机号、身份证号、邮箱、真实姓名、银行卡号、详细地址。它们对应内置策略枚举 PHONE、ID_CARD、EMAIL、NAME、BANK_CARD、ADDRESS，特殊格式用 CUSTOM。

| 字段 | 存储 | 响应展示 | 日志 |
| --- | --- | --- | --- |
| 手机号、身份证、银行卡 | 加密（合规硬要求） | 掩码 | 掩码 |
| 邮箱、姓名 | 视合规要求加密 | 掩码 | 掩码 |
| 地址 | 视合规要求 | 部分掩码 | 视级别 |

- 内部流转的对象（Entity、Po、domain 对象）不标脱敏。内部要明文，只对出参的 Vo、DTO 字段标。
- 需要输出原始数据的场景（比如导出报表），用类级 `@DesensitizeIgnore` 显式声明。靠把注解去掉是不对的。

## 三、脱敏的用法

```java
public class UserDetailVo {
    @Desensitize(type = DesensitizeType.PHONE)
    private String phone;        // 序列化后前端拿 138****5678，内存字段仍是明文

    @Desensitize(type = DesensitizeType.EMAIL)
    private String email;        // z***@example.com
}
```

- 开关从粗到细分三档：全局 `enabled=false` 让整模块不装配；类级 `@DesensitizeIgnore` 用于导出原始数据；线程级 `DesensitizeContext.runWithoutDesensitize(...)` 让块内输出明文、块外恢复。
- 线程级开关必须走 API 封闭，禁手动 set / remove。`runWithout(Runnable/Supplier)` 内部用 try-finally 清理 ThreadLocal；异常路径泄漏 ThreadLocal 是这类开关最危险的坑。
- 实现在 Jackson 序列化层拦截，不改对象、不碰 getter。新加脱敏字段只加注解，业务代码不动。
- 脱敏是输出层能力，别拿它当访问控制。无权看手机号的接口，Vo 里就不该放这个字段，而不是返回一个掩码。

## 四、加密的用法

```java
@TableField(typeHandler = EncryptTypeHandler.class)
@Encrypt(algorithm = Algorithm.SM4_GCM)
private String phone;

// 需要精确匹配时另存盲索引列
@TableField(typeHandler = BlindIndexTypeHandler.class)
private String phoneBlindIndex;
```

- 对业务代码透明：全程明文，TypeHandler 写库前加密、读库后解密、null 直通。Service 和 Query 的写法与非加密字段完全一致，MP API 自动生效。
- 算法首选 SM4-GCM，国密合规加 AEAD 认证加密。密钥经 `KeyProvider` SPI 注入，默认从配置读，可以换 KMS。密钥不进日志、不进异常消息、不进降级日志。
- 多算法、多密钥字段要注意，`@TableField(typeHandler=X.class)` 只能传类名、带不了参数。需要不同算法或密钥时，继承 TypeHandler 覆盖 algorithm、keyId 字段，PO 指定子类。
- 解密失败时按策略降级，应对密钥配错或历史脏明文。`NULL`（默认）只告警日志列名和异常类型，不记明文、密文、密钥，返回 null 不阻断业务；`THROW` 在密钥轮换期临时启用，用来暴露脏数据。两种策略都不返回原始密文或脏明文，密文经脱敏层外泄、脏明文误导业务。

## 五、密文特性带来的三条约束

SM4-GCM 每次加密都用随机 IV（12 字节），同一明文每次密文不同。由此有三条硬约束：

1. 禁对加密列做唯一索引或等值比较。每次密文不同，比较必然不相等，唯一约束必然冲突。
2. 精确匹配改用盲索引：另存一列 HMAC 盲索引，用 `WHERE phone_blind_index = ?` 查询，查询参数经同一个 TypeHandler 转哈希。`equals` 和 `hashCode` 照常用内存明文，读出来已经是明文。
3. 模糊查询天然不支持，加密和哈希都无法分段匹配。确需模糊搜索的业务，另存非敏感的冗余字段（比如姓、区号）供检索。

## 六、XML 动态 SQL 红线

XML 手写 SQL 是最容易绕过加密的路径，因为注解只在 MP 实体路径生效。

```xml
<!-- 反例：不带 typeHandler，#{} 直接写明文，绕过 @TableField(typeHandler=...) -->
<if test="phone != null">AND phone = #{phone}</if>

<!-- 正例：显式声明 -->
<if test="phone != null">AND phone_blind_index = #{phone, typeHandler=...BlindIndexTypeHandler}</if>
```

- XML 动态 SQL 里的 `#{}` 必须显式带 `typeHandler`，否则绕过加密。
- 优先用 MP API（`LambdaQueryWrapper`、`LambdaUpdateWrapper`），TypeHandler 自动生效，没有旁路。
- 唯一约束改到盲索引列上，理由见第五节。

## 验证清单

处理敏感字段或 review 敏感数据代码前逐条勾：

- [ ] 字段敏感性已判定，手机、身份证、银行卡默认加密加掩码，处理矩阵过一遍。
- [ ] 内存态保持明文：脱敏只标对外 Vo / DTO 字段，实现不改对象值。
- [ ] 加密字段 `@TableField(typeHandler=...)` 与 `@Encrypt` 成对，null 直通。
- [ ] 没对加密列做唯一索引或等值比较。
- [ ] 精确匹配走盲索引列，模糊需求走非敏感冗余字段。
- [ ] XML 动态 SQL 的 `#{}` 都显式带 typeHandler，或已改用 MP API。
- [ ] 线程级脱敏开关走 `runWithout...` API 封闭，没有手动 ThreadLocal set / remove。
- [ ] 导出原始数据用类级 `@DesensitizeIgnore` 显式声明。
- [ ] 密钥不进日志、异常、降级信息。
- [ ] 解密失败按 NULL 或 THROW 策略降级，不外泄密文与脏明文。
- [ ] 多密钥、多算法字段用 TypeHandler 子类指定，不在注解里硬塞参数。
