# java 插件

Java 后端编码规范 skill 集 + PostToolUse 红线 lint hook（规则实现已迁 `nexusops-rules` CLI）。跨项目通用（编码方法论真相源在本插件 reference，不读项目本地 rules）。

规则背后的机制与因果解释（为什么这样规定）收在 [RATIONALE.md](RATIONALE.md)，纯给人看，模型执行不加载。

## 组成

### skill 清单

- **skills/**：每种能力一个 skill——
  - ddd-code-style / java-coding-style（+ java-code-style / java-comment-standard / checkstyle-comments / enum-convention / util-selection / java-pitfalls / java-gates / control-flow reference）。
  - java-performance-coding（高并发 / 低 CPU 编码纪律 36 条，+ perf-cpu / perf-memory / perf-structure reference，来源见下「来源」节）。
  - java-performance-testing（性能量化取证：JMH 微基准 / async-profiler 火焰图 / arthas 在线诊断 / GC 与线程 dump；接口负载压测归 performance:performance-testing）。
  - java-validation / java-logging / java-error-handling（+ error-infrastructure / global-exception-handler 模板 reference）。
  - java-autoconfigure（+ autoconfigure-templates 模板 reference）。
  - java-concurrency-guard（+ guard-templates 模板 reference）。
  - java-sensitive-data（+ sensitive-data-templates 模板 reference）。
  - redis-cache（+ redis-cache-templates 模板 reference）。
  - java-api-doc（接口文档 springdoc/OpenAPI3、面向 Boot 4，+ java-api-doc-templates 模板 reference）。
  - java-api-design（+ contract-deliverables 契约产出物组织 reference）。
  - flyway-consolidate（Flyway 迁移文件整合实操）：
    - 上线前 `/java:flyway-consolidate` 主动调：扫描摸底 → 业务域划分设计拍板 → 终态式（默认）/拼接式生成 → 空库回放 schema+data dump 比对零差异 → 存量库重置指引。
    - SKILL.md 单文件自包含 + scripts/ 3 个可执行脚本：四类判别 / 表归属摸底 / 双库回放比对，引擎 mysql/pg 参数化。
    - 上线后只前向禁合并。
  - maven-project-config（Maven 配置项目化，克隆即用）：五件盘点（wrapper / enforcer / settings 归属 / checkstyle 漂移 / sibling 消费链）→ 缺件补装 → 漂移检查接线，判据=新克隆 + 装好 JDK 即可 `./mvnw install`；scripts/ = checkstyle 正典漂移比对（只读）+ sibling 仓本地安装，+ enforcer-rules / ci-adoption reference。
  - maven-dependency（Maven 依赖全生命周期治理）：落位判定树（团队 base dM → 分组 pom dM → 禁模块字面）→ scope/exclusions 纪律 → `dependency:tree` 收敛 → 升级 playbook（含团队 base 仓 ↔ 下游仓联动）；scripts/ = dependency_audit.py 纯静态巡检 R1–R9（字面版本/多版本/未定义属性/内部混引/双栈/命名分裂/文档漂移/悬空引用/属性复制），出报告不做拦截。
  - mapstruct / lombok / junit。

### 交付纪律

- 语义类规范（分层依赖、枚举 code+label、Snowflake 序列化……）靠 skill + code-review-graph。
- **每批性能影响评估（硬约束）**：`java-coding-style` 的「性能影响评估」节——每批三问（放大效应 / 规模效应 / 重复与远程成本）必做并留结论，判定为「有」再加载 `java-performance-coding` 逐条对照；判定为「无」也要留理由。量化验证：接口负载压测与基线对比查 `performance:performance-testing`，Java 微基准 / JVM 取证查本插件 `java-performance-testing`。
- **Stop 收尾复查 + 状态与失败模式**：Stop hook（`hooks/scripts/java-stop-review.sh`）轮次结束时对 git 工作区未提交改动（含未跟踪文件）跑同一套引擎——有 ERROR 拦截 → `decision: block` 续跑一轮修复（`stop_hook_active` 护栏 + ZCode 连续 3 次续跑上限双防循环，复查器自身失败静默不锁会话）；仅 WARN 不拦（W 已由 PostToolUse 对改动文件报过，Stop 不重复，工作区长期 dirty 也不刷屏）
- **SessionStart 健康探测 + 测试伴随提醒**：会话启动探测 nexusops-rules CLI / Node 是否就绪（缺失经 additionalContext 一次性提示，门禁不假绿）；PostToolUse 改实现文件而本会话未动测试时提醒补测（会话内一次、不阻断）。

## 来源

- `java-performance-coding`（含 perf-cpu / perf-memory / perf-structure 三个 reference）内容重构自京东技术《打造高性能、低CPU消耗系统—36种编码实战技巧》上 / 下篇（京东科技 黄增荣，2026-09）：[上篇](https://mp.weixin.qq.com/s/B-IPbwcQr3yp8_BJMKvdbA) · [下篇](https://mp.weixin.qq.com/s/9xTFLXnCZIzU6mdYy1VFng)。
- 方法参数上限规则（`java-max-params`，确定性门禁化）的实践参考：阿里技术《[AI 写代码越来越快，谁来守住章法？](https://mp.weixin.qq.com/s/jwPPuBWg6J9mu89rBXAXrQ)》（2026-11-17，源自 Uncle Bob 直播及其开源工具族）。

## lint 规则（实现在 nexusops-rules CLI）

32 条规则全部在独立 CLI 仓：`nexusops-rules list --stack java` 看总表，
`nexusops-rules explain <规则ID>` 定位实现文件与文档；规则台账见 CLI 仓
[`docs/rules/java/`](https://codeup.aliyun.com/nexusops/ai/nexusops-rules-cli/tree/dev/docs/rules/java)
（按主题 9 份分类台账）。手动全量：`nexusops-rules lint --stack java <路径>`。

其中 **`java-repository-mapper-injection` / `java-service-mapper-injection`（CLI ≥ 2.9.0）把 DDD 数据访问依赖收口成 ERROR 拦截**：前者禁 `RepositoryImpl` 直注 Mapper（须经 `repo/service` 的 IService），后者禁 biz / domain 层依赖 `repo.mapper`、`com.baomidou.mybatisplus.*`、`org.apache.ibatis.*` 或 `BaseMapper`——写出来当场命中，不用等编译或人工评审。

**`java-max-params`（CLI ≥ 2.19.0）方法形参 > 4 即 ERROR 拦截**：收拢成参数对象 / DTO——补丁式逐个加参是参数膨胀主因（AI 高发模式），AST 精确计数每次落盘即拦；record 组件豁免。

**`java-manual-logger` / `java-manual-constructor` / `java-manual-accessors`（CLI ≥ 8.1.0）Lombok 样板红线三条 ERROR 拦截**：手写 `LoggerFactory` 日志字段（→ `@Slf4j`）、纯赋值构造器（→ `@RequiredArgsConstructor`）、≥3 个纯样板 getter/setter（→ `@Getter`/`@Setter`）——Lombok 能生成的样板手写即拦；record、已标生成注解的类、意图构造器豁免，条文与修法见 `java:lombok` §五。

## 手动全量扫描

```bash
nexusops-rules lint --stack java <file.java | dir>
```

退出码 0=干净或仅 WARN 档提醒、1=有 ERROR 档红线违规；输出首列档位（人看剥掉），格式 `<档位>\tfile:line: [规则 ID] 提示`。目录递归自动跳过 `target/` / `generated-sources/` / `build/` / `.git/`。gitignored 文件默认仍在枚举面内（构建产物留在工作区时单栈跑会拉进噪声）；加 `--respect-gitignore`（CLI ≥ 1.2.0）按 `.gitignore` 过滤。

## 维护约定

- hook 失败静默（exit 0），绝不阻塞 Claude——ERROR 档红线经 PostToolUse exit 2 送 stderr（非阻断），仅 WARN 档提醒走 `hookSpecificOutput.additionalContext` 注入知悉。
- lint 只收**模式匹配可查、无需语义理解**的规则；语义类规则进 skill，不塞 lint。
- 版本/描述改动须同步 `plugin.json` 与根 `marketplace.json`（逐字一致）。

## 搭配推荐：代码智能 LSP（消费侧自装）

装官方 **jdtls-lsp** 插件（Eclipse JDT LS）获得 Java 代码智能——跳转定义/引用查找/符号搜索走 LSP，与 CRG 图谱互补（图谱管调用链/影响面结构查询，LSP 管精确符号定位）：

```
/plugin install jdtls-lsp@claude-plugins-official
```

比插件自带 `.lsp.json` 稳（版本随官方插件维护、不自带 server 产物），本插件不捆绑、消费方按需安装。
