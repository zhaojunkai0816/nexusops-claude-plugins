# JSON 扩展列：TypeHandler

> `java:mybatis` skill 的 JSON 列 reference：Map 扩展属性自定义 TypeHandler（项目自建）+ JacksonTypeHandler + `autoResultMap` 前提。

## 一、场景

业务表除固定列外常需保留一组不固定扩展属性（各租户/场景自定义字段），用一列 JSON 承载比频繁 DDL 加列灵活。TypeHandler 在持久化时自动完成 Map/对象 与 JSON 字符串互转，实体侧只面对 Map/对象，不感知序列化细节。

## 二、Map 扩展属性 → 自定义 TypeHandler（推荐）

```java
public class ExtAttrsTypeHandler extends BaseTypeHandler<Map<String, Object>> {

    /** 无状态对象，类共享单例即可；配置后只读使用，线程安全由 Jackson 保证 */
    private static final ObjectMapper objectMapper = new ObjectMapper();

    @Override
    public void setNonNullParameter(PreparedStatement ps, int i, Map<String, Object> parameter, JdbcType jdbcType) throws SQLException {
        if (parameter == null || parameter.isEmpty()) {
            ps.setNull(i, JdbcType.VARCHAR.TYPE_CODE);   // 空 Map 视作 null，不留空 JSON 对象
        } else {
            try {
                ps.setString(i, objectMapper.writeValueAsString(parameter));
            } catch (JsonProcessingException e) {
                throw new SQLException("Failed to serialize extAttrs to JSON", e);
            }
        }
    }

    @Override
    public Map<String, Object> getNullableResult(ResultSet rs, String columnName) throws SQLException {
        return parseJson(rs.getString(columnName));
    }

    @Override
    public Map<String, Object> getNullableResult(ResultSet rs, int columnIndex) throws SQLException {
        return parseJson(rs.getString(columnIndex));
    }

    @Override
    public Map<String, Object> getNullableResult(CallableStatement cs, int columnIndex) throws SQLException {
        return parseJson(cs.getString(columnIndex));
    }

    private Map<String, Object> parseJson(String json) throws SQLException {
        if (json == null || json.trim().isEmpty()) {
            return null;                                // null/空白 → null，不构造空 Map
        }
        try {
            @SuppressWarnings("unchecked")
            Map<String, Object> result = (Map<String, Object>) objectMapper.readValue(json, Map.class);
            return result;
        } catch (IOException e) {
            throw new SQLException("Failed to deserialize extAttrs from JSON", e);
        }
    }
}
```

要点：
- 继承**泛型** `BaseTypeHandler<Map<String, Object>>`，实现 `setNonNullParameter` + 三个 `getNullableResult` 重载即可被 MyBatis 正确回调。确认 mybatis-core 3.5.x（3.0.x 的非泛型 BaseTypeHandler 缺 `getNullableResult(ResultSet,int)` 抽象方法，不可用）。
- 序列化/反序列化失败**转抛 SQLException**（TypeHandler 约定，由框架统一处理），不把 Jackson 异常泄漏上层。
- null 语义统一：写时空 Map→NULL（不残留 `{}`）；读时 null/空白→null（实体 Map 保持 null）。

**PO 使用**：

```java
@Data
@TableName(value = "xxx_table", autoResultMap = true)   // ⚠️ typeHandler 读取生效的前提
public class XxxPo {

    @TableId(value = "id", type = IdType.ASSIGN_ID)
    private Long id;

    @TableField(typeHandler = ExtAttrsTypeHandler.class)  // 列名默认 snake_case 映射字段名
    private Map<String, Object> extAttrs;
}
```

## 三、⚠️ autoResultMap = true（最高频坑）

`@TableField(typeHandler=...)` **读取（select）要走 typeHandler，PO 必须 `@TableName(value=..., autoResultMap = true)`**。否则 resultMap 不生成 typeHandler 映射：insert/update 写入正常（参数侧 handler 生效），但 **select 读回的字段不经 handler** → 类型错误 / 数据丢失。忘配 autoResultMap 是 JSON 列最高频踩坑。

## 四、结构化 JSON 列 → JacksonTypeHandler

字段为固定结构（String 承载 JSON 原文 / List / 简单对象）时用 `JacksonTypeHandler`：

```java
@TableName(value = "xxx_table", autoResultMap = true)
public class XxxPo {
    /** 列存 JSON 文本，String 承载原文 */
    @TableField(value = "actions", typeHandler = JacksonTypeHandler.class)
    private String actions;
}
```

- 同样要求 `@TableName(autoResultMap = true)`。
- 选型：Map 扩展属性（值类型不定、各场景自定义）→ 自定义 TypeHandler；固定结构 JSON 列 → JacksonTypeHandler。

## 反模式

- ❌ `@TableField(typeHandler)` 忘配 autoResultMap → ✅ `@TableName(value=..., autoResultMap = true)`。
- ❌ 手写 JDBC 拼 JSON / String 拼接 → ✅ 走 TypeHandler。
- ❌ 空 Map 写 `{}` 留空对象 → ✅ 空 Map 写 NULL。
- ❌ 读 null/空白构造空 Map → ✅ 返回 null（实体保持 null）。
- ❌ 把 Jackson 异常抛上层 → ✅ 转抛 SQLException。

## Checklist

- [ ] 项目自建 Map↔JSON TypeHandler（或等价），PO 复用统一 handler。
- [ ] `@TableName(autoResultMap = true)` 已配，select 走 typeHandler。
- [ ] 写时空 Map→NULL；读时 null/空白→null。
- [ ] 失败转抛 SQLException，未泄漏 Jackson 异常。
- [ ] mybatis-core 3.5.x（泛型 BaseTypeHandler）。
