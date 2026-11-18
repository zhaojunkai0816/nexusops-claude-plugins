# Java 后端验证门禁（Gate 参考）

> java-coding-style 的 Gate reference：后端编码每批改完**跑什么、什么算过**。每条给命令形态 + 通过标准。

> 方法论（Gate0-4 是什么、怎么判）见 `ainmm:ainmm-guide` 的 `references/verification-gates.md`；本文件只给该栈的完整命令形态。**项目特化**（真实模块名、覆盖率基线、base 模块名）由 `ainmm:initialize` 填实到项目 `.claude/rules/verification-gates.md`，本文件不绑具体项目。

> 关联：DDD 分层见 `java:ddd-code-style`；命名/注释见 [java-code-style.md](java-code-style.md)；踩坑见 [java-pitfalls.md](java-pitfalls.md)。

## Gate 1 — 编译 / 类型

最低门槛：代码能编译通过、类型正确。后端无独立类型检查（Java 编译即类型检查）。

| 目标 | 命令（按项目实际模块/路径替换） | 通过标准 |
| --- | --- | --- |
| 后端单模块（+依赖） | `mvn -q -pl <模块A>,<模块B> -am compile` | BUILD SUCCESS |
| 后端全量 | `mvn -f <后端根 pom 路径> clean compile -DskipTests` | BUILD SUCCESS |
| 改了 base 先重装 | 项目 base 模块（若有）`mvn -q -pl <base-某模块> -am install -DskipTests` | BUILD SUCCESS（其他服务才能拿到新 base jar） |

> **内环只做增量编译**：每批 Gate1 用「后端单模块（+依赖）」行，不全量编译、不 `clean`、不 `package`；全量与 `clean` 留给交付基线、依赖变更或产物疑似脏时。
> **`clean` 是常见坑**：不 clean 的增量编译可能跳过 ecj 病桩脏 class（见 [java-pitfalls.md](java-pitfalls.md) "ecj 病桩"条）。走构建脚本（脚本内已 clean）或显式 `clean compile`——但 `clean` 属全量重编，按上一条只在必要时用。

## Gate 2 — 架构 / 约束

DDD 分层合规、无循环依赖、不违反踩坑清单（[java-pitfalls.md](java-pitfalls.md)）。

| 手段 | 用法 | 关注 |
| --- | --- | --- |
| **java 插件 lint hook** | 装 java 插件后 Edit/Write 落盘 `.java` **自动跑**（无需手动）；全量扫描 `bash <插件>/hooks/scripts/java-lint.sh <dir>` | 机械可查红线兜底（javax/junit4/hutool/printStackTrace/日志拼接/saveOrUpdate/单行 javadoc/行尾注释/类级 @Validated/DTO 缩写/集合 List 后缀/手写校验/swagger 注解/方法形参 >4）；**档位**：ERROR 拦截（exit 2 强修，含文档注解规则）；合法形态由检测作用域豁免（循环内预编译 / 字段级日期格式器 / 循环外拼接） |
| **code-review-graph** `detect_changes` | 改完后跑，看风险打分 + 受影响函数/流 | 改动是否越层（web 直接碰 infra、domain 引入 Spring 注解） |
| `get_impact_radius` / `get_affected_flows` | 评估改动爆炸半径 | 是否意外波及无关执行路径 |
| 分层自检 | 对照 `java:ddd-code-style`（web/biz/domain/infra 四层职责 + 依赖方向） | 层间依赖方向、域模型不掺框架注解 |
| 文档注解自检 | 对照 [java-code-style.md](java-code-style.md) DTO 注释密度前置铁律 | 本批新增/改动的 Request/Vo 类与字段已标 `@Schema(description)`（null 语义/取值边界）、`@Operation` 同步——只写 javadoc 不标 @Schema = 文档无字段说明 |
| 踩坑对照 | 逐条核对 [java-pitfalls.md](java-pitfalls.md) | `javax.*`、`saveOrUpdate`、裸 `name()`、清空字段 set null、hutool 等 |

## Gate 3 — 单元测试

**作用域默认只跑受影响集**（改动对应测试 + 被改符号的调用方测试），全量须有触发条件（交付基线/公共契约/影响面不可判/CI）；无触发条件的全量不算 Gate3 证据。

| 目标 | 命令（按项目实际替换） | 通过标准 |
| --- | --- | --- |
| 后端单类/少数类（每批默认） | `mvn -q -pl <改动模块> -am -Dtest=<Class1,Class2> -Dsurefire.failIfNoSpecifiedTests=false test` | 受影响测试全绿 |
| 后端受影响模块 | `mvn -q -pl <改动模块>,<依赖模块> -am test` | 模块内测试全绿（不跨模块） |
| 后端测试编译 | `mvn -q -pl <改动模块> -am test-compile` | BUILD SUCCESS（先确保测试代码本身能编译） |
| 后端全量（例外） | `mvn -f <后端根 pom 路径> test` | 全绿；证据须写全量触发条件 |
| 后端覆盖率 | 跑完受影响测试后看 `*/target/site/jacoco/index.html`；交付基线再核全量 | 新增/修改的服务类覆盖率不下降（JaCoCo 已接入 base pom；基线按项目实际） |

> `mvn verify` / `mvn clean` / `mvn package` **不是 Gate3 内环命令**：它们含打包/集成验证，留给交付基线、部署前或 CI，一次交付跑一次，不在每批/每次返工重跑。`clean` 仅在依赖变更、JDK 切换或增量产物疑似脏（ecj 病桩）时用。
> **覆盖率策略是 ratchet「不下降」**，不硬挂 `jacoco:check` 阈值（见 pom 注释）。新增/修改的代码应补测到项目既有基线水平。单测写法见 `java:junit`。

## 后端默认最小验证集

- 纯后端改动：Gate1（`mvn compile`，改动模块 + `-am`）→ Gate2（`detect_changes` + 分层自检）→ 触及逻辑则 Gate3（受影响单测；全量只在交付基线/公共契约/影响面不可判时）
- 改了 base：先 `mvn install` base，再验依赖它的服务编译
- 任一 Gate 红即返工当前批，不进下一批（分批编码纪律见 SKILL 正文）
