# 性能编码纪律 · 数据结构与接口形态（perf-structure）

> java-performance-coding skill 的 reference：「选对结构、少走弯路」的 13 条，每条 ❌ → ✅ → 为什么。
> 内容重构自京东技术《打造高性能、低CPU消耗系统—36种编码实战技巧》上 / 下篇（京东科技 黄增荣，2026-09）：
> 上篇 https://mp.weixin.qq.com/s/B-IPbwcQr3yp8_BJMKvdbA · 下篇 https://mp.weixin.qq.com/s/9xTFLXnCZIzU6mdYy1VFng
> 关联：计算 / 执行路径见 [perf-cpu.md](perf-cpu.md)；对象 / 内存见 [perf-memory.md](perf-memory.md)；接口批量与序列化契约见 `java:java-api-design`。

### P02 越简单越好
- ❌ 为 3 个固定选项上「注册表 + 策略接口 + 反射工厂」；为一层包装再包一层
- ✅ 分支数 / 数据量在个位数~十几时，switch / 简单查表 / 直接调用够用
- **为什么**：复杂度本身就是成本——类加载、间接跳转、维护时多跳追踪；数据量小到阈值以下，简单结构既最快也最好维护。先有规模预期，再上结构。

### P04 相同数据的多次调用一次取出
- ❌ 循环内每轮 `userSvc.getName(id)`；同一方法体内查 3 次同一配置
- ✅ 循环外 / 入口一次取出存局部变量（批量场景配合 P36 一次取一批）
- **为什么**：相同输入相同输出的重复调用是纯浪费；DB / 远程调用重复付网络往返 + 序列化成本。

### P11 避免重复代码
- ❌ 同一段转换 / 校验 / 组装逻辑 copy 在多个方法里各自演化
- ✅ 提公共方法 / 工具类，调用方收敛到一处
- **为什么**：重复代码重复干同样的活（CPU 白烧），且修 bug 要修 N 处、漏一处留隐患。与 P04 的区分：P04 是**同一次执行内**的重复调用，P11 是**跨处复制**的重复逻辑。

### P12 链式 equals 换 Set.contains
- ❌ `if ("NEW".equals(s) || "PAID".equals(s) || "DONE".equals(s) || ...)` 一串七八个
- ✅ `private static final Set<String> TERMINAL = Set.of("NEW", "PAID", "DONE");` → `TERMINAL.contains(s)`
- **为什么**：链式 equals 是 O(n) 次逐串比较，hash 查找 O(1)；且「这组值是什么」在 Set 声明处一目了然。枚举场景直接 `EnumSet` / `EnumMap`（见 P15）。

### P13 多层 if-else 查找换 Map / EnumMap
- ❌ 按 `(type, state)` 双层 if-else 找 handler，每层 4 分支共 16 条路径逐个扫
- ✅ `Map<String, Handler>`（key `"type:state"`）或 `EnumMap<Status, Handler>` 注册，`getOrDefault` 兜底默认
- **为什么**：分支数按层相乘增长，链式扫描每次全表走；Map 一次定位，且新增分支只注册不动老代码（开闭）。策略对象的注册初始化只做一次（P08 精神）。

### P15 选对集合实现
- ❌ 枚举做 key 用 `HashMap<MyEnum, V>`；原始类型密集计算用 `List<Integer>` 装箱
- ✅ 枚举 key 用 `EnumMap`（按 ordinal 数组寻址）；int 密集场景用 `int[]` / `IntStream` 基本类型流，必要时引入 fastutil（`Int2ObjectOpenHashMap` 等）原始类型集合
- **为什么**：`EnumMap` 底层是数组按 ordinal 直接寻址，免 hash 计算；装箱集合每次读写 box / unbox（P28 近亲），原始类型集合把这条成本整个拿掉。fastutil 是额外依赖，热点实测有差距再引（P02 精神）。

### P17 Map 遍历姿势
- ❌ 只要 key 却 `entrySet` 遍历（每轮多取 value）；要 key+value 却 `for (K key : map.keySet()) map.get(key)` 反查
- ✅ 只要 key → `keySet()`；要 key+value → `entrySet()` 一次拿 `entry.getKey() + entry.getValue()`
- **为什么**：keySet+get 每轮多一次 hash 查找；entrySet 多取不用的 value 是白构建。遍历中删元素用 `iterator.remove()` 或 `removeIf`，别 for 内直接改（ConcurrentModificationException）。

### P18 JSON 字符串别层层透传
- ❌ `void process(String jsonBody)` 从 Controller 一路透传到 biz/domain，每层 `JSON.parseObject` 再各自取字段
- ✅ 边界处（web 入口）反序列化一次成强类型 DTO，内部层层传对象；确需再序列化只发生在出参边界
- **为什么**：JSON 解析 / 序列化是 CPU 大头，字符串透传 = 每层重复全量解析 + 丢掉类型与校验（字段名拼错到运行时才炸）。跨端序列化契约（字段命名 / 兼容）见 `java:java-api-design` 五。

### P19 空对象替 null 出参
- ❌ 查询无结果 `return null`；`void` 方法 + 出参对象塞结果（调用方强制判空、忘判就 NPE）
- ✅ 集合返回 `Collections.emptyList()`；对象返回空实例（NullObject，字段带默认值）或按团队惯例 `Optional`（仅返回值，别当字段 / 参数）
- **为什么**：「无结果」是正常业务态不是异常，null 出参把判空义务转嫁给每个调用方（P16 同族）；空对象让调用方逻辑平铺。接口层面的「空」语义（HTTP 200 + 空 data vs 404）见 `java:java-api-design`。

### P20 避免多重否定
- ❌ `if (!(!a.isValid() && !b.isReady()) || !(c.isEnabled()))`
- ✅ 德摩根展开成正判断；复杂条件提取命名布尔变量 `boolean allReady = a.isValid() && b.isReady();`
- **为什么**：多重否定 review 时难判对错，改错条件的风险远大于少算一次 `!` 的收益——这条先保正确性，顺带减判断次数。

### P21 嵌套不超过 3 层
- ❌ if 套 if 套 for 套 if，正常逻辑缩进到第 5 层
- ✅ 卫语句（guard clause）先排掉异常 / 边界态提前 return / continue，让正常路径平铺
- **为什么**：深嵌套的分支路径组合爆炸，每层条件都要读者维护心智栈，漏改一层就是 bug；提前返回后每段逻辑独立可测。

### P31 缩小 try 范围
- ❌ 整个方法体一个大 `try { ...全包... } catch (Exception e)`
- ✅ try 只包真正可能抛的最小语句段，catch 精确到异常类型；兜底转换（→ 统一错误响应）交给全局异常处理器
- **为什么**：大 try 让异常定位失真（不知道哪段抛的），还掩盖本应快速失败的逻辑；全局处理器已按体系转换错误码（见 `java:java-error-handling`），局部 try 只留给「需要就地恢复 / 降级」的点。

### P36 批量处理替代循环单条
- ❌ `for (Order o : orders) { orderMapper.insert(o); }` 逐条 insert；循环内逐个调远程接口
- ✅ 批量 insert（`insertBatch` / 多 values SQL）；查询用 `in` 一次取回；远程调用用对方的批量接口
- **为什么**：网络往返 + 事务提交成本远大于单条处理本身，批量化把 N 次往返压成 1 次，是热点链路收益最大的单条改法。超大批量要分批（每批几百防 SQL 过长 / 大事务），批量接口形态见 `java:java-api-design` 八。
