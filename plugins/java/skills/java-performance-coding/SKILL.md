---
name: java-performance-coding
description: Java 高并发/低 CPU 性能编码纪律（36 条）。当用户要「性能优化、降 CPU、提升 QPS、高并发编码、热点路径优化、核心链路编码、性能 review、写性能敏感代码」，或提到「CPU 高、CPU 飙升、性能反模式、百万 QPS、热点方法」时使用。不要用于：JVM 调优/GC 参数/SQL 与索引优化/架构级扩容（本 skill 只管编码层微观性能，那些查对应专项）。
user-invocable: false
paths:
  - "**/*.java"
---

# java-performance-coding —— 高并发 / 低 CPU 编码纪律（36 条）

> 定位：写 / 审**热点路径**（高并发接口、核心链路、大数据量循环）Java 代码时的微观性能纪律，每条 ❌ → ✅ → 为什么见 references。
> 边界：只管**编码层微观性能**。异常体系归 `java:java-error-handling`、接口与序列化契约归 `java:java-api-design`、并发防护归 `java:java-concurrency-guard`、日志规范归 `java:java-logging`——本 skill 引用它们不重复展开。

## 一、三条总纲

1. **转换与创建都有隐形成本**：类型转换、对象分配、异常构造（fillInStackTrace）每次都真实付费，高频路径上类型链路统一、少分配、异常不控流程是最大头的节省。
2. **热点路径把每次重复放大 N 倍**：循环体内 / 每请求执行一次的逻辑，里面每个不变计算、每次拼接、每趟解析都被调用量放大——先盯循环体内和请求入口。
3. **结构选择决定每次调用的基本盘**：数据结构（数组 vs 链表、EnumMap vs HashMap）、查找结构（Map/Set vs 链式 if-else）、调用形态（批量 vs 逐条）选对，常数级收益且不需要维护成本。

## 二、适用判据（评估必做，微优化看判定）

**性能影响评估是每批编码的必做项**（三问与结论三态见 `java:java-coding-style` 的「性能影响评估」节）——每批都要判断有没有放大效应、规模效应、重复与远程成本，并留结论。本节 36 条是**判定为热点后再套用的微观纪律**：

- **套用**：评估结论为「有」的核心链路 / 高频接口 / 大数据量循环 / 大对象高频创建；编码时顺手做对，review 时逐组对照。
- **不套用**：评估结论为「无」的低频后台任务、一次性脚本、初始化逻辑——**可读性优先，不为微优化牺牲可读性**（位运算、字段排序这类技巧尤其如此）。「不套用」是评估后的结论，不是跳过评估。
- **顺序**：已有性能问题先测量（arthas / profile / 慢日志）定位热点再改；本清单是「写时做对」与「review 对照」两用，不是「到处套」。

## 三、36 条索引（P01–P36，按三个 reference 分组）

### 计算与执行路径

参考 [perf-cpu.md](references/perf-cpu.md)。

| 码 | 纪律 |
| --- | --- |
| P01 | 参数 / 局部 / 返回类型与数据源头一致，减少类型转换 |
| P03 | 循环内字符串拼接用 StringBuilder（禁 `+=` / `+` 拼变量） |
| P05 | 多条件拆分快速失败，廉价条件在前短路、昂贵条件最后 |
| P06 | 高频遍历选连续内存结构（数组 / ArrayList），链式结构换掉 |
| P07 | 高并发热点用普通 for，慎用 forEach/Lambda/Stream/parallelStream |
| P08 | 高频字符串分割解析改为启动时解析一次存结构 |
| P09 | 日期格式器静态常量复用（SimpleDateFormat 还线程不安全） |
| P10 | 异常只用于异常，禁用 try-catch 控制业务流程 |
| P27 | 循环不变的计算 / 调用提到循环外 |
| P29 | 高频路径拦截类异常复用预定义实例 |
| P30 | 预期内失败不打全堆栈，异常才带 e |
| P32 | 2^n 乘除取模用位运算（语义清晰处 + 注释） |
| P33 | Pattern 预编译 `static final`，禁每次 `Pattern.compile` / `matches()` |
| P35 | equals 常量前置（`"X".equals(var)`，null 安全 + 分支稳定） |

### 对象与内存

参考 [perf-memory.md](references/perf-memory.md)。

| 码 | 纪律 |
| --- | --- |
| P14 | 避免不必要的对象创建（不变对象提常量、无状态逻辑静态化） |
| P16 | 减少字段为 null（DB 非空约束 + 默认值，边界归一化一次） |
| P22 | 无实例状态的方法用 static，常量用 static final |
| P23 | 单字符标记用 char、二进制用 byte[]，别用 String |
| P24 | 已知规模就预估集合容量（HashMap 按 n/0.75+1） |
| P25 | 大集合 / 静态缓存及时清空、有上限，防无限增长 |
| P26 | 只读集合返回不可变形态（List.of / unmodifiable） |
| P28 | 包装类比较用 equals（-128~127 缓存陷阱）；高频计数用基本类型 |
| P34 | 字段按宽度降序声明（long→int→short→byte→引用），减对齐填充 |

### 数据结构与接口形态

参考 [perf-structure.md](references/perf-structure.md)。

| 码 | 纪律 |
| --- | --- |
| P02 | 越简单越好，小数据量不上注册表 / 策略工厂 |
| P04 | 相同数据的重复调用一次取出存局部变量 |
| P11 | 重复逻辑提取公共方法（跨处复制版 P04；提取重构详见 `java:java-coding-style` 的 references/control-flow） |
| P12 | 链式 equals 判断换 `Set.contains` |
| P13 | 多层 if-else 查找换 Map / EnumMap 注册 |
| P15 | 枚举 key 用 EnumMap，原始类型密集避免装箱集合 |
| P17 | 只取 key 用 keySet，key+value 用 entrySet（禁 keySet+get 反查） |
| P18 | JSON 字符串别层层透传，边界反序列化一次传强类型对象 |
| P19 | 「无结果」返回空对象 / emptyList，别 null 出参逼调用方判空 |
| P20 | 多重否定展开为正判断，复杂条件提命名布尔变量（条件重构详见 `java:java-coding-style` 的 references/control-flow） |
| P21 | 嵌套 ≤3 层，卫语句提前返回（嵌套预算与卫语句详见 `java:java-coding-style` 的 references/control-flow） |
| P31 | try 只包真正可能抛的最小语句段 |
| P36 | 循环内逐条 DB / 远程调用改批量 |

## 四、与其他 skill 的分工

| 主题 | 归属 |
| --- | --- |
| 异常体系 / 全局处理器 / 错误码 | `java:java-error-handling`（本 skill 只管异常的性能面 P10/P29/P30/P31） |
| 接口批量形态 / 序列化契约 | `java:java-api-design`（八、批量与异步；五、序列化约定） |
| Redis 缓存治理（TTL / 上限 / 三防） | `java:redis-cache`（P25 只管本地 Map / 静态集合） |
| 日志规范与占位符 | `java:java-logging`（`java-log-string-concat` 近亲） |
| 并发防护（锁 / 幂等 / 限流） | `java:java-concurrency-guard`（性能 ≠ 防护，两个维度） |

## 五、lint 联动（ERROR 拦截，落盘 .java 自动触发）

| 规则 ID | 检出 | 对应条目 |
| --- | --- | --- |
| `java-pattern-compile-static` | 循环体内 `Pattern.compile`（每轮重编译） | P33 |
| `java-simple-date-format` | 字段声明处的 `new SimpleDateFormat`（并发复用线程不安全） | P09 |
| `java-loop-string-concat` | for/while 循环体内字符串拼接（`+= "…"` / `= x + "…"`） | P03 |

ERROR 档命中即拦；合法形态由检测作用域豁免（预编译只查循环内、日期格式器只查字段级），修复口径见对应条目。

## 验证清单

热点方法编码完 / 性能 review 时逐条勾：

- [ ] 类型链路统一：入参 → 局部 → 返回无来回转换（P01）
- [ ] 循环体内无字符串 `+=` 拼接、无不变计算 / 不变调用（P03/P27）
- [ ] 高频解析（split / 日期 / 正则）已预编译或启动时一次解析（P08/P09/P33）
- [ ] 高并发热点未用 Stream / parallelStream / forEach 替普通 for（P07）
- [ ] 集合初始化带预估容量、遍历姿势正确（keySet/entrySet）（P17/P24）
- [ ] 异常未控制流程、高频拦截异常复用、预期内失败不带全堆栈（P10/P29/P30）
- [ ] 链式 equals / 多层 if-else 查找已换 Set / Map（P12/P13）
- [ ] 循环内无逐条 DB / 远程调用，已批量化（P36）
- [ ] JSON 未以字符串透传多层（P18）；「无结果」未用 null 出参（P19）
- [ ] 大集合 / 静态缓存有上限与清理（P25）；包装类比较用 equals（P28）
- [ ] 非热点代码没有被过度优化牺牲可读性（P32/P34 只用于该用的地方）
