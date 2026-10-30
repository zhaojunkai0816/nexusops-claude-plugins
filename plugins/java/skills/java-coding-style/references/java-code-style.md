# Java 代码风格规范

## 命名约定

- **DTO 全拼不缩写**：请求 `XxxRequest`、响应 `XxxResponse`（web 层亦可用 `XxxVo`），禁 `XxxReq`/`XxxResp`；普通 DTO 用 `XxxDTO`。
- **Controller 一文件一类**：一个 `.java` 只放一个 Controller。
- **实体/持久化命名**：实体 `XxxEntity`（非 `Xxx`）、持久化 `XxxPo`、分页参数 `pageNum`/`pageSize`。
- **集合复数**：`tenants`/`members`，禁 `tenantList`/`memberArrayList`。
- **布尔前缀**：`isActive`/`hasPermission`/`canDelete`，禁裸 `active`/`permission`。
- **常量全大写下划线**：`MAX_LENGTH`/`DEFAULT_PREFIX`，禁 `maxLength`。

---

请不要使用行尾注释:方法内部单行注释，在被注释语句上方另起一行，使用//注释。方法内部多行注释使用/* */注释。注意与代码对齐。


必须符合lowerCamelCase命名风格：方法名、参数名、成员变量、局部变量都统一使用lowerCamelCase，必须遵从驼峰形式。

所有的枚举类型字段必须要有注释，说明每个数据项的用途。

所有的类都必须添加创建者信息。

说明：在设置模板时，注意IDEA的@author为${USER}，而eclipse的@author为${user}，大小写有区别，而日期的设置统一为yyyy/MM/dd的格式。

/**  
 * Demo类  
 *   
 * @author zhaojunkai0816  
 * @date 2016/10/31  
 */  
public class CodeNoteDemo {  
}

---

## web 层 DTO 注释密度（不与 @Schema 重复）

> **前置铁律**：Request/Vo 类与字段**必标 `@Schema(description=...)`**（写法与 description 边界见 `java:java-api-doc`）——本节只解决「@Schema 与 javadoc 并存时的去重」，**未标 @Schema 不构成豁免**。只写字段 javadoc 不标 @Schema = swagger 文档无字段说明，是缺陷不是风格选择（文档层消费的是 @Schema，不是 javadoc）。

web 层 DTO（`XxxRequest` / `XxxVo` / `XxxQO`）字段已用 `@Schema(description=...)` 表达字段语义，**字段级 javadoc 不再重复 `@Schema` 的描述**——重复即噪音。

- ❌ 字段 javadoc 只是把 `@Schema` 的描述抄一遍：
  ```java
  /** 空间名称 */
  @Size(max = 100)
  @Schema(description = "空间名称")
  private String name;
  ```
- ✅ 字段 javadoc 写 `@Schema` 没有的**实现约束 / 为什么这么标**（校验注解的防御意图、null 放行语义、上限取舍依据等），才保留：
  ```java
  /**
   * 空间编码。组织内唯一，常作 URL 标识；
   * 禁含空白字符，防空格致 URL / 匹配异常。
   */
  @NoSpaces
  @Size(max = 50)
  @Schema(description = "空间编码")
  private String code;
  ```
- **类级 javadoc 保留**：说明这个 DTO 的职责 / 设计意图（如「状态变更走 /status 接口，本接口不 set status 以免绕过状态机」），不是单字段语义，不与 `@Schema` 重复。
- 判定口诀：**字段 javadoc 如果删掉，信息一点不少（都在 @Schema 里）→ 删；删掉会丢「为什么 / 约束取舍」→ 留。**

> 适用范围仅 web 层 DTO；domain/biz/infra 的实体、Service、枚举仍按原注释规范（枚举字段必注释、3 层 javadoc），不在此列。