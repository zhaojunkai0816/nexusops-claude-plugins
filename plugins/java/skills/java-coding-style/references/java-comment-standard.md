# Java 注释标准（机器门禁）

> 分工：本文件定义可机检的注释存在性与格式（C1–C12）及接入方式；主文 [`SKILL.md`](../SKILL.md)「三、注释规范」定义语义与追踪号纪律（S1–S8）。机器门只回答「有没有、格式对不对」，不回答「写得好不好」。
> 边界：`@Tag` / `@Operation` / `@Schema` 是 OpenAPI 文档注解不是 Javadoc，不在本标准内，写法见 `java:java-api-doc`。

## 一、强制项（C1–C12，构建期自动拦）

| 编号 | 规则 | 检查模块 |
| --- | --- | --- |
| C1 | 类 / 接口 / 枚举 / record / 注解声明必须有 Javadoc | `MissingJavadocType` |
| C2 | 所有方法（含私有）与构造器必须有方法级 Javadoc，豁免见下 | `MissingJavadocMethod` |
| C3 | public 字段必须有 Javadoc | `JavadocVariable` |
| C4 | 枚举常量逐个必须有 Javadoc | `JavadocVariable` |
| C5 | 禁单行 Javadoc，`/**` 与 `*/` 各占一行（纯文字单行同样拦） | `SingleLineJavadoc` + `RegexpSinglelineJava` |
| C6 | 禁行尾注释；`//` 另起一行写在被注释语句上方，多行用 `/* */` | `TrailingComment` |
| C7 | Javadoc 首句成句，以「。」结尾 | `SummaryJavadoc` |
| C8 | 块标签（`@param` / `@return` 等）前空一行 | `RequireEmptyLineBeforeBlockTagGroup` |
| C9 | 块标签描述非空 | `NonEmptyAtclauseDescription` |
| C10 | `@param` / `@return` 按需写、不强制覆盖全部参数 / 返回；写了则参数名对齐、描述非空（描述是否真有增量归 S7 评审，机检只查「写了的是否合规」） | `JavadocMethod` |
| C11 | 方法体显式 `throw` 的异常（含 unchecked）必须有 `@throws`，描述触发条件；不想写就别显式抛 | `JavadocMethod`（`validateThrows=true`） |
| C12 | 禁空行注释、空块注释与裸 `TODO` / `FIXME` / `XXX` | `RegexpSinglelineJava` |

C2 豁免（按名字形态与注解判定）：

- `@Override` 方法、测试生命周期注解方法（`@Test` / `@BeforeEach` 等，方法名即规格）。
- trivial accessor：get / is 前缀且无参（读字段）、set 前缀且单参（写字段）。带真实逻辑的 accessor 门禁不拦，评审按 S4 对照。
- Lombok 生成成员（`@RequiredArgsConstructor` / `@Getter` / `@Setter` 生成的构造器与访问器，源码无方法体可注释）。原构造器 `@param` 语义在换成注解时并入对应字段 Javadoc（`java-manual-constructor` 命中修复时按此迁移，不是把注释删掉了事）。

补充口径：

- 类型 Javadoc 不写 `@author` / `@date`，归属与创建日期由 git 历史承担，注释只写这个类型负责什么。
- 方法 Javadoc 写「做什么 + 边界」，不复述签名；私有方法一句话即可，禁止为过门写空话（过 C 门不免除 S4）。C10 不强制标签正是为堵这条：强制每个 public 方法都写 `@param`/`@return` 只会量产复述参数名的零增量文本（`@param usercode 登录账号`），机检无法区分「自解释」与「需解释」，增量判断交 S7 评审与 code-review 门。
- 测试源码分级豁免：C2 的测试生命周期方法（`@Test` 等）经 `allowedAnnotations` 豁免，helper / fixture 仍要求一句话说明；保留 C1 类级 Javadoc 与 C5–C9 格式纪律。测试方法 javadoc 可选，写了就必须有方法名之外的增量（钉住的行为 / 需求编号），纯复述测试名按 S4 处理。
- C11 只查方法体里显式 `throw` 的异常；调用链传播的异常不要求逐层补 `@throws`。参数校验类异常（`IllegalArgumentException` / `IllegalStateException`）只要显式抛出，同样写清触发条件。
- C12 只拦「空」与「裸占位」：`//` 后没有内容、`/* */` 空块、`TODO` / `FIXME` / `XXX` 后没有描述。带内容的 TODO 合法，不要求删除。正则是行级、不解析文本块；文本块内恰好只有 `//` 或 `// TODO` 的行会被误报，确认是文本内容后按规则 ID 加豁免。

## 二、语义项（S1–S8，评审门）

| 编号 | 规则 | 落点 |
| --- | --- | --- |
| S1 | 注释自包含：删掉追踪号后信息不减少 | [`SKILL.md`](../SKILL.md)「注释的追踪号」 |
| S2 | 需求 / ADR / 不变量编号只作尾注，内容在前，ID 必须可解析 | 同上 |
| S3 | 禁过程痕迹（轮次 / 拍板 / 待确认 / 评审编号） | 同上 |
| S4 | 禁复述代码的零价值注释；关键链路写因果与约束 | code-review 门 |
| S5 | web 层 DTO 字段与 Controller 已有 `@Schema` / `@Operation` 表达语义的，Javadoc 不重复抄，同文即删 | [`SKILL.md`](../SKILL.md)「web 层注释密度」 |
| S6 | 注释语言中文（专有名词保留英文），面向改代码的人 | review |
| S7 | `@param` / `@return` 描述不得只复述参数名 / 类型；有格式 / 值域 / 单位 / 可空性时必须写进描述 | [`SKILL.md`](../SKILL.md)「@param / @return 描述纪律」 |
| S8 | ORM 注解已表达的表名 / 列名映射，Javadoc 不重复写；字段保留一句简明说明（Po / 实体无 `@Schema`，属唯一文档），不因短就删成裸字段 | [`SKILL.md`](../SKILL.md)「ORM 注释密度」+ 机检 `java-orm-doc-duplicate` / `java-orm-doc-boilerplate` |

> 不进本构建门：被注释掉的代码、复述代码的注释、注释 / javadoc 行数。Checkstyle 没有可靠模块（正则对文本块误报、行数无对应检查），前两项归 code-review 审查（S4），行数类按需留 CLI 启发式 WARN。

## 三、采纳

所有项目（新项目与存量项目重构）一律按本文件全量接入，不设降级档、不做 baseline / ratchet：C1–C12 与 S1–S8 全量执行，测试源码按第一节分级豁免。存量项目随重构把注释补齐，未通过即构建红。

## 四、接入（Maven）

1. 把 [`checkstyle-comments.xml`](checkstyle-comments.xml) 拷到项目构建根（`configLocation` 指向它）。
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
4. 执行层级：编辑时 java 插件 hook 即时提示（正则 / AST 级；ORM 注释机检需 `nexusops-plugins` CLI ≥ 8.5.0）；构建时 Checkstyle（AST 级，权威门禁）；评审时 S1–S8 + code-review。
