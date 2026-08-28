# java 插件

Java 后端编码规范 skill 集 + PostToolUse 红线 lint hook。跨项目通用（规则真相源在本插件 reference，不读项目本地 rules）。

## 组成

- **skills/**：ddd-code-style / java-coding-style（+ java-code-style / enum-convention / util-selection / java-pitfalls / java-gates reference）/ java-validation / java-logging / java-error-handling（+ error-infrastructure / global-exception-handler 模板 reference）/ java-autoconfigure（+ autoconfigure-templates 模板 reference）/ java-concurrency-guard（+ guard-templates 模板 reference）/ java-sensitive-data（+ sensitive-data-templates 模板 reference）/ redis-cache（+ redis-cache-templates 模板 reference）/ java-api-design / mapstruct / lombok / junit。语义类规范（分层依赖、枚举 code+label、Snowflake 序列化……）靠 skill + code-review-graph。
- **hooks/**：PostToolUse 红线 lint——Edit/Write 落盘 `.java` 后自动跑机械可查的死规则，发现违规把清单反馈给 Claude 即时修复（非阻塞，编辑已落盘）。

## lint 规则（rules/ 一规则一文件）

| 码 | 规则 |
| --- | --- |
| J01 | javax EE 包 import（Spring Boot 3 须 jakarta；JDK 自带 javax.crypto 等不误报） |
| J02 | JUnit4 import（须 org.junit.jupiter） |
| J03 | hutool import（字符串 commons-lang3、集合判空 Spring CollectionUtils） |
| J04 | `e.printStackTrace()`（须 `log.error(msg, e)`） |
| J05 | `System.out/err` |
| J06 | 日志字符串拼接 / 异常拼进消息（须 `{}` 占位符 + 异常作末参） |
| J08 | `saveOrUpdate`（create/update 拆开） |
| J09 | 单行 javadoc（`/** */` 各占一行；空 `/** */` 豁免） |
| J10 | 行尾注释（`//` 另起一行；先剥字符串字面量，URL/文案 `//` 不误报） |
| J11 | 类级 `@Validated`（须方法参数级 `@Valid`；`@ConfigurationProperties` 配置类豁免——Spring 标准用法） |
| J12 | DTO 命名缩写（XxxReq/XxxResp → Request/Response） |
| J13 | 集合变量 xxxList/xxxSet 后缀（用复数名词） |
| J14 | 手写防御性校验（@Pattern 手机号/身份证正则、Arrays.asList contains 枚举校验） |

## 新增规则

往 `hooks/scripts/rules/` 丢一个脚本，文件名建议 `<规则码>-<slug>.sh`（`_` 前缀不参与发现），遵循契约：

- 入参：待检 `.java` 文件路径
- 输出：命中行 `<行号>\t<规则码>\t<提示>`（无命中无输出）
- 恒 `exit 0`

总入口 `java-lint.sh` 自动发现并聚合，零改动。

## 手动全量扫描

```bash
bash <插件目录>/hooks/scripts/java-lint.sh <file.java | dir>
```

退出码 0=干净、1=有违规；输出 `file:line: [Jxx] 提示`。目录递归自动跳过 `target/` / `generated-sources/` / `build/` / `.git/`。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——lint 反馈经 PostToolUse exit 2 送 stderr，非阻断。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则进 skill，不塞 lint。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。
