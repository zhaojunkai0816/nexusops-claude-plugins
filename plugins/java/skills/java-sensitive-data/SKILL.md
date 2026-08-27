---
name: java-sensitive-data
description: Java 后端敏感数据三态隔离规范（脱敏 + 字段加密）：DB 密文 / 内存明文 / 响应与日志掩码三态各归其层——存储层 SM4-GCM 透明加解密（@Encrypt + MyBatis TypeHandler 写加密读解密业务全程明文）、输出层 Jackson 序列化脱敏（@Desensitize 字段注解不改内存值）、密文特性（IV 随机密文不固定禁唯一索引等值比较、精确匹配用盲索引、模糊查询天然不支持）、XML 动态 SQL #{} 不带 typeHandler 绕过加密红线、解密失败降级（NULL/THROW 不泄密文脏明文）、密钥不进日志可换 KMS、三档脱敏开关（全局/类 @DesensitizeIgnore/线程级 runWithoutDesensitize）、ThreadLocal try-finally。当用户要「字段脱敏、手机号打码、身份证掩码、数据加密存储、SM4、国密、敏感字段怎么处理、@Desensitize、@Encrypt、EncryptTypeHandler、盲索引、加密字段怎么查询、脱敏注解、导出原始数据、个人信息保护合规」，或 review 敏感数据处理时使用。不要用于：日志侧脱敏策略与 @OperateLog（查 java:java-logging）、JSON 扩展列 TypeHandler 通用用法（查 java:mybatis）、纯前端正则打码、接口鉴权（token/权限）。
user-invocable: false
---

# java-sensitive-data —— 敏感数据三态隔离（脱敏 + 字段加密）

> 本 skill 讲**敏感数据在系统里的三种形态各归其层**：DB 存密文、内存跑明文、响应/日志出掩码。两个变换层（脱敏 / 加密）**平级互不依赖**——脱敏只发生在序列化输出层不碰存储，加解密只发生在持久化层不碰展示。
> **基建类名约定**：下文 `@Desensitize`/`DesensitizeType`/`DesensitizeContext`/`@Encrypt`/`EncryptTypeHandler`/`BlindIndexTypeHandler`/`KeyProvider` 等为 nexusops base 库的注解/类名，其他项目按等价基建替换——agent 运行时 Grep 项目现有脱敏/加密基建确认；没有等价基建时按 [`references/sensitive-data-templates.md`](references/sensitive-data-templates.md) 模板自建。
> 关联：日志脱敏（@OperateLog/LogDesensitizer）见 `java:java-logging`；TypeHandler 通用用法与 JSON 扩展列见 `java:mybatis`；ThreadLocal API 封闭坑见 java-coding-style 的 references/java-pitfalls；XML 动态 SQL typeHandler 红线同在 pitfalls。

## 一、三态模型（核心设计决策）

```text
      写入                          读取                      响应/日志
业务明文 ──@Encrypt TypeHandler──> DB 密文 ──TypeHandler 解密──> 内存明文 ──Jackson 序列化脱敏──> 138****5678
```

| 态 | 值 | 管辖层 | 实现载体 |
| --- | --- | --- | --- |
| **存储态** | 密文 | 持久化层 | `@Encrypt` + MyBatis `TypeHandler`（写库加密/读库解密，`null` 直通） |
| **内存态** | 明文 | 业务层 | 无变换——**必须**明文，业务逻辑/equals/计算才正常 |
| **输出态** | 掩码 | 序列化输出层 | `@Desensitize` + Jackson 序列化器拦截（响应与日志各一套，日志侧见 java:java-logging） |

- **为什么内存必须明文**：脱敏若改了内存对象（VO 字段被写成 `138****5678`），下游所有业务逻辑、缓存、equals、二次写库全被污染——**脱敏只发生在序列化那一刻，原对象不动**。
- **为什么存储要密文**：拖库/备份泄漏时，个人敏感字段不以明文形态外泄（合规底线）。
- 加密管「存储泄漏」、脱敏管「展示泄漏」，互补不替代——敏感字段通常**两个都上**。

## 二、什么算敏感 + 分级处理

- **典型敏感字段**：手机号、身份证号、邮箱、真实姓名、银行卡号、详细地址（对应内置策略枚举 PHONE/ID_CARD/EMAIL/NAME/BANK_CARD/ADDRESS，特殊格式用 CUSTOM）。
- **处理矩阵**：

| 字段 | 存储 | 响应展示 | 日志 |
| --- | --- | --- | --- |
| 手机号/身份证/银行卡 | 加密（合规硬要求） | 掩码 | 掩码 |
| 邮箱/姓名 | 视合规要求加密 | 掩码 | 掩码 |
| 地址 | 视合规要求 | 部分掩码 | 视级别 |

- 内部流转（Entity/Po/domain 对象）**不标脱敏**——内部要明文；只对**对外的 Vo/DTO** 字段标。
- 需要输出原始数据的场景（导出报表）用**类级跳过**（`@DesensitizeIgnore`）显式声明，不靠「把注解去掉」。

## 三、脱敏（输出层）使用规范

```java
public class UserDetailVo {
    @Desensitize(type = DesensitizeType.PHONE)
    private String phone;        // 序列化后前端拿 138****5678，内存字段仍是明文

    @Desensitize(type = DesensitizeType.EMAIL)
    private String email;        // z***@example.com
}
```

- **三档开关**，从粗到细：全局 `enabled=false`（整模块不装配）→ 类级 `@DesensitizeIgnore`（导出原始数据）→ 线程级 `DesensitizeContext.runWithoutDesensitize(...)`（块内输出明文，块外恢复）。
- **线程级开关必须走 API 封闭**（`runWithout(Runnable/Supplier)` 内部 try-finally 清理 ThreadLocal），**禁**手动 set/remove——异常路径泄漏 ThreadLocal 是开关类最危险的坑（详见 java-pitfalls）。
- 实现机制是 Jackson `BeanSerializerModifier` 装配阶段为带注解字段注入序列化器——**不改对象、不复制对象、不碰 getter**；新加脱敏字段不改业务代码只加注解。
- 兜底意识：脱敏是输出层能力，**别拿它当访问控制**——无权看手机号的接口不该返回该字段（Vo 里就不放），而不是返回个掩码。

## 四、加密（存储层）使用规范

```java
@TableField(typeHandler = EncryptTypeHandler.class)
@Encrypt(algorithm = Algorithm.SM4_GCM)
private String phone;

// 需要精确匹配时另存盲索引列
@TableField(typeHandler = BlindIndexTypeHandler.class)
private String phoneBlindIndex;
```

- **透明性**：业务代码全程明文——TypeHandler 写库前加密、读库后解密、`null` 直通；Service/Query 写法与非加密字段一致（MP API 自动生效）。
- **算法首选 SM4-GCM**（国密合规 + AEAD 认证加密）；密钥经 `KeyProvider` SPI 注入——默认从配置读，可换 KMS，**密钥不进日志、不进异常消息、不进降级日志**。
- **多算法/多密钥字段**：`@TableField(typeHandler=X.class)` 只能传类名带不了参数——需要不同算法/密钥时**继承 TypeHandler 覆盖 algorithm/keyId 字段**，PO 指定子类。
- **解密失败降级**（密钥配错/历史脏明文）：
  - `NULL`（默认）：告警日志**只记列名与异常类型**（不记明文/密文/密钥）+ 返回 `null` 不阻断业务；
  - `THROW`：密钥轮换期临时启用暴露脏数据。
  - 两种都**不返回原始密文/脏明文**——密文经脱敏层外泄、脏明文误导业务。

## 五、密文特性三连（IV 随机的必然推论）

SM4-GCM 每次加密 IV 随机（12 字节）→ **同明文每次密文不同**。由此三条硬约束：

1. **禁对加密列做唯一索引 / 等值比较**——每次密文不同，比较必不相等，唯一约束必冲突。
2. **精确匹配用盲索引**——另存 HMAC 盲索引列，`WHERE phone_blind_index = ?`（查询参数经同一 TypeHandler 转哈希）；`equals/hashCode` 照常用内存明文（读出来已是明文）。
3. **模糊查询天然不支持**——加密/哈希都不可分段匹配；确需模糊搜索的业务，另存**非敏感冗余字段**（如姓、区号）供检索。

## 六、XML 动态 SQL 红线（最易绕过加密的路径）

```xml
<!-- ❌ 不带 typeHandler：#{} 直接写明文，绕过 @TableField(typeHandler=...) -->
<if test="phone != null">AND phone = #{phone}</if>

<!-- ✅ 显式声明 -->
<if test="phone != null">AND phone_blind_index = #{phone, typeHandler=...BlindIndexTypeHandler}</if>
```

- XML 动态 SQL 里 `#{}` **必须显式带 `typeHandler`**——注解只在 MP 实体路径生效，XML 手写 SQL 是旁路。
- **优先用 MP API**（`LambdaQueryWrapper` / `LambdaUpdateWrapper`）——TypeHandler 自动生效，无旁路。
- 唯一约束改到盲索引列上（见五-1）。

## 验证清单

处理敏感字段 / review 敏感数据代码前逐条勾：

- [ ] 字段敏感性已判定（手机/身份证/银行卡默认加密+掩码），处理矩阵过一遍
- [ ] 内存态保持明文：脱敏只标对外 Vo/DTO 字段，实现不改对象值
- [ ] 加密字段 `@TableField(typeHandler=...)` + `@Encrypt` 成对；`null` 直通
- [ ] 没对加密列做唯一索引/等值比较；精确匹配走盲索引列；模糊需求走非敏感冗余字段
- [ ] XML 动态 SQL 的 `#{}` 都显式带 typeHandler（或已改用 MP API）
- [ ] 线程级脱敏开关走 `runWithout...` API 封闭，无手动 ThreadLocal set/remove
- [ ] 导出原始数据用类级 `@DesensitizeIgnore` 显式声明
- [ ] 密钥不进日志/异常/降级信息；解密失败按 NULL/THROW 策略降级，不外泄密文与脏明文
- [ ] 多密钥/多算法字段用 TypeHandler 子类指定，不在注解里硬塞参数
