# 性能编码纪律 · 数据结构与接口形态（perf-structure）

## 简单性与复用

### P02 越简单越好

- 反例：为 3 个固定选项上「注册表 + 策略接口 + 反射工厂」；为一层包装再包一层。
- 正例：分支数 / 数据量在个位数到十几时，switch / 简单查表 / 直接调用够用。
- 踩坑：先有规模预期，再上结构。

### P04 相同数据的多次调用一次取出

- 反例：循环内每轮 `userSvc.getName(id)`；同一方法体内查 3 次同一配置。
- 正例：循环外 / 入口一次取出存局部变量（批量场景配合 P36 一次取一批）。

### P11 避免重复代码

- 反例：同一段转换 / 校验 / 组装逻辑 copy 在多个方法里各自演化。
- 正例：提公共方法 / 工具类，调用方收敛到一处。
- 边界：P04 是同一次执行内的重复调用，P11 是跨处复制的重复逻辑。提取重构完整手法见 `java:java-coding-style` 的 references/control-flow。

## 分支与集合选型

### P12 链式 equals 换 Set.contains

- 反例：`if ("NEW".equals(s) || "PAID".equals(s) || "DONE".equals(s) || ...)` 一串七八个。
- 正例：`private static final Set<String> TERMINAL = Set.of("NEW", "PAID", "DONE");` → `TERMINAL.contains(s)`；这组值是什么在声明处一目了然。
- 踩坑：枚举场景直接 `EnumSet` / `EnumMap`（见 P15）。

### P13 多层 if-else 查找换 Map / EnumMap

- 反例：按 `(type, state)` 双层 if-else 找 handler，每层 4 分支共 16 条路径逐个扫。
- 正例：`Map<String, Handler>`（key `"type:state"`）或 `EnumMap<Status, Handler>` 注册，`getOrDefault` 兜底。
- 踩坑：策略对象注册初始化只做一次（P08 精神）。

### P15 选对集合实现

- 反例：枚举做 key 用 `HashMap<MyEnum, V>`；原始类型密集计算用 `List<Integer>` 装箱。
- 正例：枚举 key 用 `EnumMap`；int 密集场景用 `int[]` / `IntStream`，必要时引入 fastutil 原始类型集合。
- 踩坑：fastutil 是额外依赖，热点实测有差距再引（P02 精神）。

### P17 Map 遍历姿势

- 反例：只要 key 却 `entrySet` 遍历；要 key+value 却 `keySet()` 循环内 `map.get(key)` 反查。
- 正例：只要 key → `keySet()`；要 key+value → `entrySet()` 一次拿齐。
- 踩坑：遍历中删元素用 `iterator.remove()` 或 `removeIf`，for 内直接改抛 `ConcurrentModificationException`。

## 序列化与空值语义

### P18 JSON 字符串别层层透传

- 反例：`void process(String jsonBody)` 从 Controller 一路透传，每层 `JSON.parseObject` 各自取字段。
- 正例：web 入口反序列化一次成强类型 DTO，内部层层传对象；再序列化只发生在出参边界。
- 踩坑：层层透传还丢类型与校验（字段名拼错到运行时才炸）；跨端序列化契约见 `java:java-api-design` 五。

### P19 空对象替 null 出参

- 反例：查询无结果 `return null`；`void` 方法 + 出参对象塞结果，调用方忘判就 NPE。
- 正例：集合返回 `Collections.emptyList()`；对象返回空实例（字段带默认值）或按团队惯例 `Optional`（仅返回值，别当字段 / 参数）。
- 踩坑：「无结果」是正常业务态，null 出参把判空义务转嫁给每个调用方（P16 同族）；接口空语义（200 + 空 data 还是 404）见 `java:java-api-design`。

## 条件与异常范围

### P20 避免多重否定

- 反例：`if (!(!a.isValid() && !b.isReady()) || !(c.isEnabled()))`。
- 正例：德摩根展开成正判断；复杂条件提取命名布尔变量 `boolean allReady = a.isValid() && b.isReady();`。
- 踩坑：多重否定 review 时难判对错，这条先保正确性，顺带减判断次数。
- 关联：条件重构完整手法见 `java:java-coding-style` 的 references/control-flow。

### P21 嵌套不超过 3 层

- 反例：if 套 if 套 for 套 if，正常逻辑缩进到第 5 层。
- 正例：卫语句先排掉异常 / 边界态提前 return / continue，正常路径平铺。
- 嵌套预算与卫语句完整手法见 `java:java-coding-style` 的 references/control-flow。

### P31 缩小 try 范围

- 反例：整个方法体一个大 `try` 全包 `catch (Exception e)`。
- 正例：try 只包真正可能抛的最小语句段，catch 精确到异常类型；兜底转换交给全局异常处理器。
- 踩坑：局部 try 只留给需要就地恢复 / 降级的点（错误体系见 `java:java-error-handling`）。

## 批量处理

### P36 批量处理替代循环单条

- 反例：`for (Order o : orders) { orderMapper.insert(o); }` 逐条 insert；循环内逐个调远程接口。
- 正例：批量 insert（`insertBatch` / 多 values SQL）；查询用 `in` 一次取回；远程调用用对方批量接口。
- 踩坑：热点链路收益最大的单条改法；超大批量分批（每批几百，防 SQL 过长与大事务），接口形态见 `java:java-api-design` 八。
