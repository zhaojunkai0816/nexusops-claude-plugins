---
name: java-performance-coding
description: "Java 高并发/低 CPU 性能编码纪律（36 条）。当用户要「性能优化、降 CPU、提升 QPS、高并发编码、热点路径优化、核心链路编码、性能 review、写性能敏感代码」，或提到「CPU 高、CPU 飙升、性能反模式、百万 QPS、热点方法」时使用。"
user-invocable: false
paths:
  - "**/*.java"
---

# java-performance-coding —— 高并发 / 低 CPU 编码纪律（36 条）

## 一、三条总纲

1. 类型转换、对象分配、异常构造每次真实付费，高频路径统一类型、少分配、异常不控流程。
2. 循环体与请求入口的每个不变计算、每次拼接解析都被调用量放大 N 倍。
3. 数据结构、查找结构、调用形态（批量 vs 逐条）选对，常数级收益零维护成本。

## 二、适用判据（评估必做，微优化看判定）

性能影响评估是每批编码的必做项（三问与结论三态见 `java:java-coding-style` 的「性能影响评估」节）。本 skill 36 条是判定为热点后再套用的微观纪律：

- 套用：评估结论为「有」的核心链路 / 高频接口 / 大数据量循环 / 大对象高频创建。
- 编码时顺手做对，review 时逐组对照。
- 不套用：评估结论为「无」的低频后台任务、一次性脚本、初始化逻辑。
  - 这类代码可读性优先，不为微优化牺牲可读性（位运算、字段排序这类技巧尤其如此）。
  - 「不套用」是评估后的结论，不是跳过评估。
- 顺序：已有性能问题先测量（arthas / profile / 慢日志）定位热点再改。
  - 本清单是「写时做对」与「review 对照」两用，不是「到处套」。

## 三、36 条索引（P01–P36，按三个 reference 分组）

按组加载，无需全读。本组动手前读对应 reference。

### 计算与执行路径

本组动手前读 [perf-cpu.md](references/perf-cpu.md)。

| 码 | 纪律 |
| --- | --- |
| P01 | 类型与数据源头一致，减少转换 |
| P05 | 多条件拆分快速失败，廉价条件在前 |
| P06 | 高频遍历选连续内存结构 |
| P07 | 热点循环用普通 for，慎用流式 API |
| P08 | 高频分割解析启动时做一次 |
| P09 | 日期格式器静态常量复用 |
| P27 | 循环不变的计算 / 调用提到循环外 |
| P29 | 高频拦截类异常复用预定义实例 |
| P30 | 预期内失败不打全堆栈，异常才带 e |
| P32 | 2^n 乘除取模用位运算（语义清晰处加注释） |
| P33 | Pattern 预编译为 `static final` |

模型已知基础纪律 P03（StringBuilder 拼接）、P10（异常不控流程）、P35（equals 常量前置）细节见 [perf-cpu.md](references/perf-cpu.md)。

### 对象与内存

本组动手前读 [perf-memory.md](references/perf-memory.md)。

| 码 | 纪律 |
| --- | --- |
| P16 | 减少字段为 null（DB 非空约束 + 默认值） |
| P22 | 无状态方法用 static，常量用 static final |
| P23 | 单字符标记用 char，二进制用 byte[] |
| P24 | 已知规模就预估集合容量 |
| P25 | 大集合 / 静态缓存及时清空、设上限 |
| P26 | 只读集合返回不可变形态 |
| P28 | 包装类比较用 equals，高频计数用基本类型 |
| P34 | 字段按宽度降序声明，减对齐填充 |

模型已知基础纪律 P14（避免不必要对象创建）细节见 [perf-memory.md](references/perf-memory.md)。

### 数据结构与接口形态

本组动手前读 [perf-structure.md](references/perf-structure.md)。

| 码 | 纪律 |
| --- | --- |
| P02 | 越简单越好，小数据量不上注册表 |
| P04 | 相同数据重复调用一次取出 |
| P11 | 重复逻辑提取公共方法 |
| P12 | 链式 equals 判断换 Set.contains |
| P13 | 多层 if-else 查找换 Map / EnumMap |
| P15 | 枚举 key 用 EnumMap，密集计算避装箱 |
| P17 | 只取 key 用 keySet，key+value 用 entrySet |
| P18 | JSON 字符串别层层透传 |
| P19 | 「无结果」返回空对象 / emptyList |
| P20 | 多重否定展开为正判断，复杂条件提命名变量 |
| P21 | 嵌套 ≤3 层，卫语句提前返回 |
| P31 | try 只包最小可能抛语句段 |
| P36 | 循环内逐条 DB / 远程调用改批量 |

## 四、lint 联动（ERROR 拦截，落盘 .java 自动触发）

| 规则 ID | 检出 | 对应条目 |
| --- | --- | --- |
| `java-pattern-compile-static` | 循环体内 `Pattern.compile`（每轮重编译） | P33 |
| `java-simple-date-format` | 字段声明处的 `new SimpleDateFormat`（并发复用线程不安全） | P09 |
| `java-loop-string-concat` | for/while 循环体内 `+=` / `+` 拼接变量 | P03 |

ERROR 档命中即拦；合法形态由检测作用域豁免（预编译只查循环内、日期格式器只查字段级），修复口径见对应条目。
