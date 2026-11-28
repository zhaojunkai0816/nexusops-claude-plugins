# 性能编码纪律 · 对象与内存（perf-memory）

> 边界：只管 JVM 内集合与内存布局，跨进程缓存治理见 `java:redis-cache`。

## 对象创建与字段声明

### P14 避免不必要的对象创建

- 反例：每次调用 new 一个只读不变对象；热点方法内反复拼相同前缀 / 后缀字符串。
- 正例：不变对象提 `static final` 常量；无状态逻辑静态化；热点上对象池先测量再上（池化本身有锁 / 管理成本）。

### P16 减少字段为 null

- 反例：DB 列可空，代码里 `if (x != null)` 散落 N 处，漏一处就 NPE。
- 正例：非业务必需的可空列给默认值（0 / 空串 / 枚举默认态）+ DDL 非空约束；外部入参在边界一次归一化，内部不再判。

### P22 无状态方法用 static、常量用 static final

- 反例：工具方法全部写成实例方法；常量声明为实例字段。
- 正例：不访问实例状态的方法 `static`；常量 `static final`。
- 踩坑：语义上属于实例状态的方法别硬扭成静态，这是顺手法不是重构理由。

## 基本类型与集合容量

### P23 字符优先 char、字节优先 byte

- 反例：单字符标记位用 `String`（`flag.equals("Y")`）；二进制处理转成 String 逐字符操作。
- 正例：单字符标记 `char c = 'Y'; c == 'Y'` 判断；二进制流用 `byte[]` / `ByteBuffer` 原生处理。

### P24 集合初始化预估容量

- 反例：已知要装 1000 条还 `new HashMap<>()`。
- 正例：`new HashMap<>((int) (expected / 0.75f) + 1)`；`new ArrayList<>(expected)`。
- 踩坑：规模未知或很小时用默认容量即可，预估错反而浪费。

### P25 及时清空大集合、解除引用

- 反例：`static Map` 本地缓存只进不出；处理完的大 list 仍被长生命周期对象持有。
- 正例：本地缓存设上限 + 淘汰（LRU / `LinkedHashMap.removeEldestEntry`）；大对象用完收窄作用域让 GC 回收，显式置 null 只限长生命周期持有者。
- 踩坑：跨进程可丢失的大缓存交给 Redis，本地 Map 只做小而短的缓存。

## 不可变、包装与内存布局

### P26 只读集合用不可变形态

- 反例：把内部可变 `List` 直接返回给调用方。
- 正例：返回 `List.of(...)` / `Collections.unmodifiableList(...)`；调用方确实要改时给防御性副本。
- 踩坑：不可变视图上调用方 `add` 会抛 `UnsupportedOperationException`，接口文档写明只读语义。

### P28 包装类比较用 equals、高频计数用基本类型

- 反例：两个 `Long` 用 `==` 比较（-128~127 缓存内碰巧对，线上量一大必错）；循环计数器用 `Integer`。
- 正例：包装类一律 `equals` 或先拆基本类型；高频计数 / 累加用 `int` / `long`，集合场景见 P15。

### P34 字段按宽度降序声明，减内存对齐填充

- 反例：实体字段交错声明 `boolean a; long b; int c; boolean d;`。
- 正例：按宽度分组排序 `long/double → int/float → short/char → byte/boolean → 引用`。
- 踩坑：只对百万级实例的缓存对象显著；普通小对象按可读性分组声明即可，别为几个字节牺牲字段语义聚簇。
