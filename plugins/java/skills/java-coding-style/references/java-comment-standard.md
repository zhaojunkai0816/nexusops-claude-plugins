# Java 注释标准（机器门禁）

> 分工：本文件定义**可机检的注释存在性与格式**（C1–C10）及接入方式；[`java-code-style.md`](java-code-style.md) 定义**语义与追踪号纪律**（S1–S8）。机器门只回答「有没有、格式对不对」，不回答「写得好不好」。
> 边界：`@Tag` / `@Operation` / `@Schema` 是 OpenAPI 文档注解，不是 Javadoc，不在本标准内——写法见 `java:java-api-doc`。

## 一、强制项（C1–C10，构建期自动拦）

| 编号 | 规则 | 检查模块 |
| --- | --- | --- |
| C1 | 类 / 接口 / 枚举 / record / 注解声明必须有 Javadoc | `MissingJavadocType` |
| C2 | 所有方法（含私有）与构造器必须有方法级 Javadoc；`@Override`、测试生命周期注解、trivial accessor（get/is 前缀且无参、set 前缀且单参）与 Lombok 生成成员（构造器/访问器，源码无方法体可注释）豁免 | `MissingJavadocMethod` |
| C3 | public 字段必须有 Javadoc | `JavadocVariable` |
| C4 | 枚举常量逐个必须有 Javadoc | `JavadocVariable` |
| C5 | 禁单行 Javadoc，`/**` 与 `*/` 各占一行（纯文字单行同样拦） | `SingleLineJavadoc` + `RegexpSinglelineJava` |
| C6 | 禁行尾注释；`//` 另起一行写在被注释语句上方，多行用 `/* */` | `TrailingComment` |
| C7 | Javadoc 首句成句，以「。」结尾 | `SummaryJavadoc` |
| C8 | 块标签（`@param` / `@return` 等）前空一行 | `RequireEmptyLineBeforeBlockTagGroup` |
| C9 | 块标签描述非空 | `NonEmptyAtclauseDescription` |
| C10 | public / protected 方法的 Javadoc 必须含 `@param`（有参数时）与 `@return`（非 void 时） | `JavadocMethod` |

- 类型 Javadoc 不再要求 `@author` / `@date`：归属与创建日期由 git 历史承担，注释只写这个类型负责什么。
- 方法 Javadoc 写「做什么 + 边界」，不复述签名；私有方法一句话即可，**禁止为过门写空话**（过 C 门不免除 S4）。
- **trivial accessor 豁免按名字形态判定**（get/is 前缀且 0 参 = 读字段、set 前缀且 1 参 = 写字段）：方法名即语义，强制注释只会产出复述签名的零增量文本（实测一个 22k 行项目 ~45 处「获取接口计划类型编码。」式样板）；带真实逻辑的 accessor 门禁不拦，评审按 S4 对照。
- **Lombok 生成成员不要求 Javadoc**：`@RequiredArgsConstructor` / `@Getter` / `@Setter` 生成的构造器与访问器在源码里没有方法体，无从注释——原构造器 `@param` 语义在换成注解时并入对应**字段 Javadoc**（机检衔接：`java-manual-constructor` 命中修复时按此迁移，不是把注释删掉了事）。
- 测试源码分级豁免（`includeTestSourceDirectory=true` + `checkstyle-suppressions.xml`）：豁免仪式项——C10 `@param`/`@return`、C2 的测试生命周期注解方法（`@Test` / `@BeforeEach` 等，方法名即规格）；保留 C1 类级 Javadoc 与 C5–C9 格式纪律，helper/fixture 仍要求一句话说明。复述测试名的 Javadoc 正是本标准禁的空话，不为过门而写；**测试方法 javadoc 可选——写了就必须有方法名之外的增量**（钉住的行为 / 需求编号），纯复述测试名同样按 S4 处理。

## 二、语义项（S1–S8，评审门）

| 编号 | 规则 | 落点 |
| --- | --- | --- |
| S1 | 注释自包含：删掉追踪号后信息不减少 | [`java-code-style.md`](java-code-style.md)「注释的追踪号」 |
| S2 | 需求 / ADR / 不变量编号只作尾注，内容在前，ID 必须可解析 | 同上 |
| S3 | 禁过程痕迹（轮次 / 拍板 / 待确认 / 评审编号） | 同上 |
| S4 | 禁复述代码的零价值注释；关键链路写「为什么 / 约束」 | code-review 门 + [`java-pitfalls.md`](java-pitfalls.md)「注释复述代码 / 签名」 |
| S5 | web 层 DTO 字段（`@Schema(description)`）与 Controller 方法（`@Operation(summary)`）已表达语义的，Javadoc 不重复抄——**同文即删**，Javadoc 只写增量 | [`java-code-style.md`](java-code-style.md)「web 层注释密度」 |
| S6 | 注释语言中文（专有名词保留英文），面向改代码的人 | review |
| S7 | `@param` / `@return` 描述不得只复述参数名 / 类型；有格式 / 值域 / 单位 / 可空性及空值语义时必须写进描述 | [`java-code-style.md`](java-code-style.md)「@param / @return 描述纪律」 |
| S8 | ORM 注解（`@TableName` / `@TableField` / `@TableId`）已表达的表名 / 列名映射，Javadoc 不重复写（「对应 xxx 表」「主键 ID」）；只写增量（来源表 / 值域 / 约束） | [`java-code-style.md`](java-code-style.md)「ORM 注释密度」+ 机检 `java-orm-doc-duplicate` / `java-orm-doc-boilerplate` |

## 三、采纳

所有项目（新项目与存量项目重构）一律按本文件全量接入，不设降级档、不做 baseline / ratchet：C1–C10 与 S1–S8 全量执行；测试源码按第一节分级豁免（豁免仪式项，保留类级说明与格式纪律）。存量项目随重构把注释补齐，未通过即构建红。

## 四、接入（Maven）

1. 把 [`checkstyle-comments.xml`](checkstyle-comments.xml) 与 [`checkstyle-suppressions.xml`](checkstyle-suppressions.xml) 拷到项目构建根**同一目录**（`configLocation` 指向前者；filter 经 `${config_loc}` 取后者，文件缺失时按未豁免全量执行）。
   - **必须配 `propertyExpansion`**（下方 `config_loc=${maven.multiModuleProjectDirectory}`）——maven-checkstyle-plugin 3.6.0 在 `configLocation` 用文件路径时不自动注入 `config_loc`，不配会报 `Property ${config_loc} has not been set`。
2. 父 pom 加插件，绑 `validate` 阶段，`failOnViolation=true`：

```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-checkstyle-plugin</artifactId>
    <version>3.6.0</version>
    <dependencies>
        <dependency>
            <groupId>com.puppycrawl.tools</groupId>
            <artifactId>checkstyle</artifactId>
            <version>14.4.0</version>
        </dependency>
    </dependencies>
    <configuration>
        <configLocation>${maven.multiModuleProjectDirectory}/checkstyle-comments.xml</configLocation>
        <includeTestSourceDirectory>true</includeTestSourceDirectory>
        <consoleOutput>true</consoleOutput>
        <failOnViolation>true</failOnViolation>
        <violationSeverity>warning</violationSeverity>
        <linkXRef>false</linkXRef>
        <propertyExpansion>config_loc=${maven.multiModuleProjectDirectory}</propertyExpansion>
    </configuration>
    <executions>
        <execution>
            <id>checkstyle</id>
            <phase>validate</phase>
            <goals>
                <goal>check</goal>
            </goals>
        </execution>
    </executions>
</plugin>
```

3. Gate1（`mvn compile`）即含注释门；违规按 Gate 红处理，当批返工。
4. 执行层级：
   - 编辑时：java 插件 hook 即时提示（正则 / AST 级，快速反馈；`java-orm-doc-duplicate` / `java-orm-doc-boilerplate` 需 `nexusops-rules` CLI ≥ 8.5.0）
   - 构建时：Checkstyle（AST 级，权威门禁）
   - 评审时：S1–S8 + code-review

## 五、验证清单

- [ ] 新增类型：多行 Javadoc，说明该类型负责什么
- [ ] 新增 / 改方法：方法级 Javadoc（`@Override` 与 trivial accessor 豁免），私有方法一句话说明做什么
- [ ] public 字段与枚举常量有 Javadoc
- [ ] 无单行 Javadoc、无行尾注释
- [ ] Javadoc 首句以「。」结尾；块标签前空行、描述非空
- [ ] public / protected 方法：有参数标 `@param`，非 void 标 `@return`
- [ ] `@param` / `@return` 描述有增量，无「复述参数名」薄描述（S7）
- [ ] web 层 DTO / Controller：与 `@Schema` / `@Operation` 同文的 javadoc 已删，只留增量（S5）
- [ ] ORM 持久化对象：类 javadoc 不写「对应 xxx 表」，字段 javadoc 不写「主键 ID」式纯标签，只留来源 / 值域 / 约束增量（S8）
- [ ] 语义项 S1–S8 已对照（评审门）
- [ ] 测试源码：测试类有类级 Javadoc；`@Test` 等测试方法可无方法 Javadoc（方法名即规格），写了必须有增量；无行尾注释、无单行 Javadoc
