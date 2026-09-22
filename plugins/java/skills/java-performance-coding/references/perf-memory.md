# 性能编码纪律 · 对象与内存（perf-memory）

> java-performance-coding skill 的 reference：「少创建、少占用、少装箱」的 9 条，每条 ❌ → ✅ → 为什么。
> 内容重构自京东技术《打造高性能、低CPU消耗系统—36种编码实战技巧》上 / 下篇（京东科技 黄增荣，2026-09）：
> 上篇 https://mp.weixin.qq.com/s/B-IPbwcQr3yp8_BJMKvdbA · 下篇 https://mp.weixin.qq.com/s/9xTFLXnCZIzU6mdYy1VFng
> 关联：计算 / 执行路径见 [perf-cpu.md](perf-cpu.md)；数据结构 / 接口形态见 [perf-structure.md](perf-structure.md)；Redis 缓存治理见 `java:redis-cache`（本文件只管 JVM 内集合）。

### P14 避免不必要的对象创建
- ❌ 每次调用 new 一个只读不变对象；热点方法内反复拼相同前缀 / 后缀字符串
- ✅ 不变对象提 `static final` 常量；无状态逻辑静态化；热点上对象池先测量再上（池化本身有锁 / 管理成本）
- **为什么**：分配 = 内存分配 + 构造 + 后续 GC 压力；高频路径减少分配直接降 GC 频率。极端反例（如重写 `equals` 每次构造比较 key）在《Effective Java》里同源。

### P16 减少字段为 null
- ❌ DB 列可空 → 代码里 `if (x != null)` 散落 N 处，漏一处就 NPE
- ✅ 非业务必需的可空列给默认值（0 / 空串 / 枚举默认态）+ DDL 非空约束；外部入参在边界一次归一化（null → 默认值），内部不再判
- **为什么**：判空本身廉价，贵的是同一判断散落 N 处的维护与漏判风险；null 字段把边界成本转嫁给每个消费方。

### P22 无状态方法用 static、常量用 static final
- ❌ 工具方法全部写成实例方法；常量声明为实例字段
- ✅ 不访问实例状态的方法 `static`；常量 `static final`；不打算被继承的类 / 方法按需 `final`
- **为什么**：static 调用无虚分派、无 this 传递，JIT 内联更积极；`static final` 常量编译期嵌入调用点。**注意**：语义上属于实例状态的方法别硬扭成静态——这是顺手法，不是重构理由。

### P23 字符优先 char、字节优先 byte
- ❌ 单字符标记位用 `String`（`flag.equals("Y")`）；协议 / 二进制处理转成 String 再逐字符操作
- ✅ 单字符标记 `char c = 'Y'; c == 'Y'` 判断；二进制流用 `byte[]` / `ByteBuffer` 原生处理
- **为什么**：String 是对象头 + char 数组的多层结构；char / byte 单值比较是最廉价路径，还免去每次的哈希 / 长度检查。

### P24 集合初始化预估容量
- ❌ 已知要装 1000 条还 `new HashMap<>()` / `new ArrayList<>()`
- ✅ `new HashMap<>((int) (expected / 0.75f) + 1)`（避触发扩容阈值重排）；`new ArrayList<>(expected)`
- **为什么**：HashMap 默认 16 桶，超阈值扩容要全表 rehash；ArrayList 扩容要数组全量拷贝。高频路径每次重建集合都付一遍。规模未知 / 很小时用默认即可（预估错反而浪费）。

### P25 及时清空大集合、解除引用
- ❌ `static Map` 本地缓存只进不出；处理完的大 list 仍被长生命周期对象持有
- ✅ 本地缓存设上限 + 淘汰（LRU / `LinkedHashMap.removeEldestEntry`）；大对象用完收窄作用域让 GC 可回收，确需显式置 null 的只限长生命周期持有者
- **为什么**：静态集合生命周期 = JVM 生命周期，无限增长是内存泄漏 + Full GC 常客。跨进程 / 可丢失的大缓存交给 Redis（治理规范见 `java:redis-cache`），本地 Map 只做小而短的缓存。

### P26 只读集合用不可变形态
- ❌ 把内部可变 `List` 直接返回给调用方
- ✅ 返回 `List.of(...)` / `Collections.unmodifiableList(...)`（或防御性副本，当调用方确实要改时）
- **为什么**：不可变结构免去并发同步开销，防调用方误改内部状态（正确性收益为主）。注意不可变视图上调用方 `add` 会抛 `UnsupportedOperationException`——接口文档写明只读语义。

### P28 包装类比较用 equals、高频计数用基本类型
- ❌ `if (orderStatusLong == targetStatusLong)` 两个 `Long` 用 `==`（-128~127 缓存内「碰巧对」，线上量一大必错）；循环计数器 / 累加器用 `Integer`
- ✅ 包装类一律 `equals`（或先拆成基本类型比较）；高频计数 / 累加用 `int` / `long`，集合场景见 P15
- **为什么**：`IntegerCache`/`LongCache` 只缓存 -128~127，缓存内 `==` 为 true 是测试通过、线上翻车的经典埋雷；装箱每次新对象（P14 近亲）。

### P34 字段按宽度降序声明，减内存对齐填充
- ❌ 实体字段随手声明：`boolean a; long b; int c; boolean d; long e;` 交错
- ✅ 按宽度分组排序：`long/double → int/float → short/char → byte/boolean → 引用`
- **为什么**：JVM 按 `对象头 + 字段（各自对齐）` 布局，宽度交错时 padding 填充浪费每个实例的内存；海量实例的领域对象（百万级缓存 / 大报表行）差异才显著。micro 优化：普通小对象按可读性分组声明即可，别为几个字节牺牲字段语义聚簇。
