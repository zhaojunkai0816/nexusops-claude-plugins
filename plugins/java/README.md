# java 插件

Java 后端编码规范 skill 集 + PostToolUse 红线 lint hook。跨项目通用（规则真相源在本插件 reference，不读项目本地 rules）。

## 组成

- **skills/**：ddd-code-style / java-coding-style（+ java-code-style / java-comment-standard / checkstyle-comments / enum-convention / util-selection / java-pitfalls / java-gates / control-flow reference）/ java-performance-coding（高并发 / 低 CPU 编码纪律 36 条，+ perf-cpu / perf-memory / perf-structure reference，重构自京东技术《打造高性能、低CPU消耗系统—36种编码实战技巧》）/ java-performance-testing（性能量化取证：JMH 微基准 / async-profiler 火焰图 / arthas 在线诊断 / GC 与线程 dump；接口负载压测归 performance:performance-testing）/ java-validation / java-logging / java-error-handling（+ error-infrastructure / global-exception-handler 模板 reference）/ java-autoconfigure（+ autoconfigure-templates 模板 reference）/ java-concurrency-guard（+ guard-templates 模板 reference）/ java-sensitive-data（+ sensitive-data-templates 模板 reference）/ redis-cache（+ redis-cache-templates 模板 reference）/ java-api-doc（接口文档 swagger+knife4j，+ java-api-doc-templates 模板 reference）/ java-api-design（+ contract-deliverables 契约产出物组织 reference）/ flyway-consolidate（Flyway 迁移文件整合实操：上线前 `/java:flyway-consolidate` 主动调，扫描摸底→业务域划分设计拍板→终态式（默认）/拼接式生成→空库回放 schema+data dump 比对零差异→存量库重置指引；SKILL.md 单文件自包含 + scripts/ 3 个可执行脚本（四类判别/表归属摸底/双库回放比对，引擎 mysql/pg 参数化），上线后只前向禁合并）/ mapstruct / lombok / junit。语义类规范（分层依赖、枚举 code+label、Snowflake 序列化……）靠 skill + code-review-graph。
- **每批性能影响评估（硬约束）**：`java-coding-style` 的「性能影响评估」节——每批三问（放大效应 / 规模效应 / 重复与远程成本）必做并留结论，判定为「有」再加载 `java-performance-coding` 逐条对照；判定为「无」也要留理由。量化验证：接口负载压测与基线对比查 `performance:performance-testing`，Java 微基准 / JVM 取证查本插件 `java-performance-testing`。
- **hooks/**：PostToolUse lint——Edit/Write 落盘 `.java` 后自动跑机械可查的死规则：B 红线清单走 stderr + exit 2 反馈给 Claude 即时强修；W 提醒走 `hookSpecificOutput.additionalContext` 注入知悉（非阻塞，编辑已落盘）。规则在 `hooks/scripts/lint_core.py`（引擎）+ `rules_java.py`（19 条规则），依赖 python3/python/py 解析链；**Claude Code 与 ZCode 共用 PostToolUse**（ZCode 侧红线降级 additionalContext，检查结果不丢）。**格式化/通用 lint 归 L2 项目门禁（checkstyle + ArchUnit + surefire），本 hook 只做项目约定与快速投影（J09/J10 是 checkstyle 注释门的编辑时投影）；Uncle Bob 三件套等度量归 `autotest:quality-metrics`（L3 周期跑）**，分层见 [docs/references/lint-rules.md](../../docs/references/lint-rules.md)。
- **Stop 收尾复查 + 状态与失败模式**：Stop hook（`hooks/scripts/java-stop-review.py`）轮次结束时对 git 工作区未提交改动（含未跟踪文件）跑同一套引擎——有 B 红线 → `decision: block` 续跑一轮修复（`stop_hook_active` 护栏 + ZCode 连续 3 次续跑上限双防循环，复查器自身失败静默不锁会话）；仅 W → additionalContext。每次 hook 运行原子写状态 `.claude/hook-status/java-post-lint.json` / `java-stop-review.json`（文件名含插件与 hook，本机文件建议项目 gitignore，直接查看）。`JAVA_LINT_FAILURE_MODE=open|strict`（project.local，默认 open=引擎基础设施异常静默放行；strict 给明确原因后按工具语义拦截；**命中规则的拦截不受此开关影响**）。生成物 `.min.js/.min.css/.map` 不审。**AST 精查（可选增强，探测后取用）**：`pip install tree-sitter tree-sitter-java` 后，J06/J11/J15/J16/J18/J19/J20 七条走语法树精查——跨行日志拼接、控制流祖先链计深、注解精确归属（`catalog.info` 尾串误报、深缩进裸 if 误判、注解 ±行数窗口串档三类病根清零）；未装自动回退正则路径，只少进不退（登记见根 [PREREQUISITES.md](../../PREREQUISITES.md) §9）。

## lint 规则（lint_core.py 引擎 + rules_java.py 注册表，B=红线/W=提醒）

| 规则 ID | 码 | 档 | 规则 |
| --- | --- | --- | --- |
| java-javax-import | J01 | B | javax EE 包 import（Spring Boot 3 须 jakarta；JDK 自带 javax.crypto 等不误报；Boot 2 项目跳过） |
| java-junit4-import | J02 | B | JUnit4 import（须 org.junit.jupiter；Boot 2 项目跳过） |
| java-hutool-import | J03 | B | hutool import（字符串 commons-lang3、集合判空 Spring CollectionUtils） |
| java-print-stack-trace | J04 | B | `e.printStackTrace()`（须 `log.error(msg, e)`） |
| java-system-out | J05 | B | `System.out/err` |
| java-log-string-concat | J06 | B | 日志字符串拼接 / 异常拼进消息（须 `{}` 占位符 + 异常作末参） |
| java-save-or-update | J08 | B | `saveOrUpdate`（create/update 拆开） |
| java-single-line-javadoc | J09 | B | 单行 javadoc（`/** */` 各占一行；空 `/** */` 豁免） |
| java-trailing-comment | J10 | B | 行尾注释（`//` 另起一行；先剥字符串字面量，URL/文案 `//` 不误报） |
| java-class-level-validated | J11 | B | 类级 `@Validated`（须方法参数级 `@Valid`；`@ConfigurationProperties` 配置类豁免——Spring 标准用法） |
| java-dto-abbreviated-name | J12 | B | DTO 命名缩写（XxxReq/XxxResp → Request/Response） |
| java-collection-list-suffix | J13 | B | 集合变量 xxxList/xxxSet 后缀（用复数名词） |
| java-handwritten-validation | J14 | B | 手写防御性校验（@Pattern 手机号/身份证正则、Arrays.asList contains 枚举校验） |
| java-controller-doc | J15 | B | Controller 必标 `@Tag` / 接口方法必标 `@Operation`（`@Hidden` 类/方法豁免，见 java-api-doc skill） |
| java-pattern-compile-static | J16 | W | `Pattern.compile` 非 `static final` 声明（每次重建 NFA，见 java-performance-coding P33） |
| java-simple-date-format | J17 | W | `new SimpleDateFormat`（创建贵 + 线程不安全，用静态 `DateTimeFormatter`，见 P09） |
| java-loop-string-concat | J18 | W | for/while 循环体内字符串拼接 `+= "…"` / `= x + "…"`（O(n²)，用 StringBuilder，见 P03） |
| java-deep-nesting | J19 | W | 控制流嵌套 ≥5 层（控制关键字行缩进 ≥20 列；卫语句/提取降维/表驱动/状态机显式化，见 java-coding-style control-flow.md；tab 按 4 列折算） |
| java-else-if-chain | J20 | W | else-if 链 ≥5 分支（Set/Map 查表替代，见 control-flow.md 手法三） |

规则 ID 全局唯一（`java-<规则名>`），输出与代码注释都用它；实现见 `hooks/scripts/rules_java.py` 的 `rule_j*` 函数与末尾 `RULES` 注册表；全量登记见 [docs/references/lint-rules.md](../../docs/references/lint-rules.md)。短码 Jxx 只作插件内索引。

档位判据：**B 红线**（exit 2 → stderr，Claude 当场修）用于确定性规则；**W 提醒**仅用于「检测本身是启发式、B 会必然误报」的规则（J16-J20 的局部合法形态/缩进启发），不因存量面大小降档。

## 新增规则

在 `hooks/scripts/rules_java.py` 写 `rule_<name>(path, text)` 函数（docstring 写清：检什么/为什么/怎么修），再到文件末尾 `RULES` 加一行：

```python
Rule("java-<规则名>", "J<NN>", "B", (".java",), rule_<name>)
```

同步三处：规则函数、`RULES` 注册表、[docs/references/lint-rules.md](../../docs/references/lint-rules.md) 登记表；加一条 pytest 用例锁误报边界。不需要新增文件，引擎自动发现。

## 手动全量扫描

```bash
bash <插件目录>/hooks/scripts/java-lint.sh <file.java | dir>
```

退出码 0=干净或仅 W 档提醒、1=有 B 档红线违规；输出首列档位（人看剥掉），格式 `<档位>\tfile:line: [规则 ID] 提示`。目录递归自动跳过 `target/` / `generated-sources/` / `build/` / `.git/`。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——B 档红线经 PostToolUse exit 2 送 stderr（非阻断），仅 W 档提醒走 `hookSpecificOutput.additionalContext` 注入知悉。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则进 skill，不塞 lint。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。

## 搭配推荐：代码智能 LSP（消费侧自装）

装官方 **jdtls-lsp** 插件（Eclipse JDT LS）获得 Java 代码智能——跳转定义/引用查找/符号搜索走 LSP，与 CRG 图谱互补（图谱管调用链/影响面结构查询，LSP 管精确符号定位）：

```
/plugin install jdtls-lsp@claude-plugins-official
```

比插件自带 `.lsp.json` 稳（版本随官方插件维护、不自带 server 产物），本插件不捆绑、消费方按需安装。
