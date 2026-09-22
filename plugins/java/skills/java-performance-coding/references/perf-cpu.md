# 性能编码纪律 · 计算与执行路径（perf-cpu）

> java-performance-coding skill 的 reference：热点路径上「每条指令更省」的 14 条，每条 ❌ → ✅ → 为什么。
> 内容重构自京东技术《打造高性能、低CPU消耗系统—36种编码实战技巧》上 / 下篇（京东科技 黄增荣，2026-09）：
> 上篇 https://mp.weixin.qq.com/s/B-IPbwcQr3yp8_BJMKvdbA · 下篇 https://mp.weixin.qq.com/s/9xTFLXnCZIzU6mdYy1VFng
> 关联：对象 / 内存维度见 [perf-memory.md](perf-memory.md)；数据结构 / 接口形态见 [perf-structure.md](perf-structure.md)；异常体系规范见 `java:java-error-handling`；日志规范见 `java:java-logging`。

### P01 减少数据类型转换
- ❌ 方法参数 `String orderId`，体内 `Long.parseLong` 用了两次、出口又 `String.valueOf` 转回去；`Integer` 参数与 `Long` 字段来回赋值
- ✅ 参数 / 局部变量 / 返回值类型与数据源头一致（DB 是 bigint → 全链路 `Long`/`long`），确需边界转换只转一次
- **为什么**：每次转换都是解析 CPU + 新对象分配；高频路径类型不统一 = 每请求重复付转换税，且转换边界正是格式校验漏洞的高发点。

### P03 循环内字符串拼接用 StringBuilder
- ❌ `for (...) { result += item.getName(); }` / `result = result + item;`
- ✅ 循环外 `StringBuilder sb = new StringBuilder(预估容量);` 循环内 `sb.append(...)`
- **为什么**：`+=` 每轮 new 一个新 StringBuilder + 全量数组拷贝，n 轮是 O(n²) 字符拷贝；编译期常量拼接（`"a" + "b"`）编译器会合并，**变量**循环拼接才是坑。日志拼接同族，是 lint J06 红线 / J18 提醒。

### P05 多条件拆分快速失败
- ❌ 一个 `if` 塞 8 个 `&&` 条件，全算完才返回错误
- ✅ 按命中率拆多个 `if` 提前返回；短路顺序「廉价条件在前（内存判断）、昂贵条件最后（DB / 远程 / 正则）」
- **为什么**：多数失败请求只命中一个因，提前返回省掉后续全部判断；条件顺序决定每次调用的平均判断成本。

### P06 高频遍历选连续内存结构
- ❌ 高频只读全量遍历的数据放在 `LinkedList` / 链式结构
- ✅ 长期驻留 + 高频遍历的只读数据用数组 / `ArrayList`（必要时启动时转好挂 `static final`）
- **为什么**：数组连续内存 CPU 缓存行命中率高，链表每跳一个节点一次 cache miss。**注意**：别为「一次遍历」临时转数组（转换本身有成本），高频 × 长驻才值得。

### P07 高并发慎用 forEach / Lambda / Stream
- ❌ 百万 QPS 核心链路 `list.stream().filter(...).map(...).collect(...)`；小集合上 `parallelStream`
- ✅ 热点循环用普通 `for`；Stream 留给低频路径 / 复杂管道；parallelStream 只在大数据量 + CPU 密集 + 无序容忍时用
- **为什么**：Stream 每级管道是 lambda 实例 + 间接调用；parallelStream 的 ForkJoinPool 任务切分调度在小数据量上远贵于计算本身。可读性收益在非热点兑现，热点让路给 for。

### P08 减少字符串分割解析
- ❌ 每次请求 `config.split(",")` / `route.split("\\|")` 现场解析
- ✅ 配置 / 路由表启动（或首次）解析一次存 `List` / `Map` / `Set` 结构，运行时查结构
- **为什么**：`split` 多字符分隔符走正则引擎（单字符非正则有 fastpath，也别依赖）；高频路径每次现场解析是纯重复付费。

### P09 日期格式器静态常量复用
- ❌ 方法内 `new SimpleDateFormat("yyyy-MM-dd").parse(s)`（还线程不安全）；每次 `DateTimeFormatter.ofPattern(...)`
- ✅ `private static final DateTimeFormatter F = DateTimeFormatter.ofPattern("yyyy-MM-dd");`（线程安全可静态）；能传 `LocalDateTime` / 时间戳就别传字符串
- **为什么**：格式器构建贵；`SimpleDateFormat` 复用为字段还藏并发解析错值 bug；字符串日期本身就是 P01 的转换税。lint J17 提醒。

### P10 异常只用于异常
- ❌ 校验失败靠 `try { parse } catch (NumberFormatException)` 控制流程；循环里高频抛 / 接业务异常
- ✅ 校验走返回值 / `Optional` / 正则预检；异常留给真正的意外路径
- **为什么**：异常构造要 `fillInStackTrace` 抓全调用栈，抛一次比普通方法调用贵百倍量级；高频抛异常直接吃满 CPU。

### P27 循环不变量外提
- ❌ `for (int i = 0; i < list.size(); i++)` 且循环条件里还叠昂贵判断；循环体内每次 `format` / 查配置常量
- ✅ `int n = list.size();` 循环外取；循环体里「输入不变结果就不变」的计算 / 查询全部提到循环外
- **为什么**：循环体执行 N 次，里面每个不变调用成本 ×N；`size()` 这类 JIT 可能内联，复杂条件与远程调用不会。

### P29 高频路径复用异常对象
- ❌ QPS 峰值路径每次 `throw new BizException("参数错误")`（每次 fillInStackTrace）
- ✅ 消息固定的拦截类异常提 `static final` 实例复用（无状态）；带上下文的根因异常不在此列
- **为什么**：同 P10 构造贵；业务拦截异常堆栈无诊断价值，复用无损。边界：需要定位根因的异常仍要现抛现抓，复用只给「必然被全局处理器转成固定文案」的拦截类——异常体系见 `java:java-error-handling`。

### P30 预期内失败不打全堆栈
- ❌ 高频 catch 里 `log.error("参数校验未过", e)` 每条带全堆栈
- ✅ 预期内失败（校验不过 / 状态不符 / 幂等拦截）打 message + 业务关键标识，不带 e；意外异常才带 e 全堆栈；`e.printStackTrace()` 是 lint J04 红线
- **为什么**：堆栈序列化 + IO 是单条日志最贵的部分；高频预期失败带堆栈把日志盘与 CPU 双吃。日志规范见 `java:java-logging`。

### P32 位运算替代 2^n 乘除取模
- ❌ `hash % 8`、`level * 2`、状态组合用 `List<String>` 存
- ✅ `hash & 7`（8-1）、`level << 1`、权限 / 状态组合用位掩码
- **为什么**：位运算单周期，除法 / 取模多周期；HashMap 桶定位就是这么干的。**注意**：只对 2^n 且语义清晰处用，行内注释说明含义——可读性受损的地方宁可用普通算术（见 SKILL.md 二）。

### P33 Pattern 预编译静态化
- ❌ 方法内 `Pattern.compile(regex)` 每次；`str.matches(regex)`（内部每次 compile）
- ✅ `private static final Pattern X = Pattern.compile("...");` 一次编译处处 `X.matcher(str)`
- **为什么**：`compile` 要构建正则 NFA（解析 + 对象树）；`matches()` 每次调用都隐式全量编译。lint J16 提醒。

### P35 equals 常量前置
- ❌ `var.equals("STATUS_ACTIVE")`
- ✅ `"STATUS_ACTIVE".equals(var)`
- **为什么**：`var` 为 null 时前者直接 NPE（正确性优先）；常量在前进 JVM 分支预测更稳。与 lint J14 手写校验近亲——枚举值判断优先走 `@EnumValue` 校验注解（见 `java:java-validation`）。
