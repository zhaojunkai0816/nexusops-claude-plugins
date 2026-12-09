# 性能编码纪律：数据结构与接口形态

## 简单性与复用

### P02 越简单越好

- 反例：为三个固定选项上「注册表加策略接口加反射工厂」；为一层包装再包一层。
- 正例：分支数、数据量在个位数到十几时，switch、简单查表、直接调用就够用。
- 踩坑：先有规模预期，再上结构。

### P04 相同数据的多次调用一次取出

- 反例：循环内每轮 `userSvc.getName(id)`；同一方法体内查三次同一配置。
- 正例：循环外或入口一次取出存局部变量，批量场景配合 P36 一次取一批。

### P11 避免重复代码

- 反例：同一段转换、校验、组装逻辑 copy 在多个方法里各自演化。
- 正例：提公共方法或工具类，调用方收敛到一处。
- 边界：P04 是同一次执行内的重复调用，P11 是跨处复制的重复逻辑。提取重构的完整手法见控制流结构 reference 的五个手法。

## 分支与集合选型

### P12 链式 equals 换 Set.contains

- 反例：`if ("NEW".equals(s) || "PAID".equals(s) || "DONE".equals(s) || ...)` 一串七八个。
- 正例：`private static final Set<String> TERMINAL = Set.of("NEW", "PAID", "DONE");`，然后 `TERMINAL.contains(s)`，这组值是什么在声明处一目了然。
- 踩坑：枚举场景直接用 `EnumSet` 或 `EnumMap`。

### P13 多层 if-else 查找换 Map 或 EnumMap

- 反例：按 `(type, state)` 双层 if-else 找 handler，每层四个分支共十六条路径逐个扫。
- 正例：`Map<String, Handler>`（key 用 `"type:state"`）或 `EnumMap<Status, Handler>` 注册，用 `getOrDefault` 兜底。
- 踩坑：策略对象的注册初始化只做一次。

### P15 选对集合实现

- 反例：枚举做 key 用 `HashMap<MyEnum, V>`；原始类型密集计算用 `List<Integer>` 装箱。
- 正例：枚举 key 用 `EnumMap`；int 密集场景用 `int[]` 或 `IntStream`，必要时引 fastutil 的原始类型集合。
- 踩坑：fastutil 是额外依赖，热点实测有差距再引。

### P17 Map 遍历姿势

- 反例：只要 key 却遍历 `entrySet`；要 key 加 value 却用 `keySet()` 在循环内 `map.get(key)` 反查。
- 正例：只要 key 用 `keySet()`；要 key 加 value 用 `entrySet()` 一次拿齐。
- 踩坑：遍历中删元素用 `iterator.remove()` 或 `removeIf`，for 内直接改会抛 `ConcurrentModificationException`。

## 序列化与空值语义

### P18 JSON 字符串别层层透传

- 反例：`void process(String jsonBody)` 从 Controller 一路透传，每层 `JSON.parseObject` 各自取字段。
- 正例：web 入口反序列化一次成强类型 DTO，内部层层传对象，再次序列化只发生在出参边界。
- 踩坑：层层透传还会丢类型和校验，字段名拼错到运行时才炸。

### P19 空对象替 null 出参

- 反例：查询无结果 `return null`；`void` 方法加出参对象塞结果，调用方忘判就 NPE。
- 正例：集合返回 `Collections.emptyList()`；对象返回空实例（字段带默认值），或按团队惯例用 `Optional`（仅返回值，别当字段或参数）。
- 踩坑：「无结果」是正常业务态，null 出参把判空义务转嫁给每个调用方；接口空语义（200 加空 data 还是 404）在接口设计里定。

## 条件与异常范围

### P20 避免多重否定

- 反例：`if (!(!a.isValid() && !b.isReady()) || !(c.isEnabled()))`。
- 正例：德摩根展开成正判断；复杂条件提取命名布尔变量 `boolean allReady = a.isValid() && b.isReady();`。
- 踩坑：多重否定 review 时难判对错，这条先保正确性，顺带减判断次数。

### P21 嵌套不超过三层

- 反例：if 套 if 套 for 套 if，正常逻辑缩进到第五层。
- 正例：用卫语句先排掉异常和边界态，提前 return 或 continue，正常路径平铺。
- 嵌套的预算和卫语句完整手法见控制流结构 reference。

### P31 缩小 try 范围

- 反例：整个方法体一个大 `try` 全包，`catch (Exception e)` 兜底。
- 正例：try 只包真正可能抛的最小语句段，catch 精确到异常类型，兜底转换交给全局异常处理器。
- 踩坑：局部 try 只留给需要就地恢复或降级的点。

## 批量处理

### P36 批量处理替代循环单条

- 反例：`for (Order o : orders) { orderMapper.insert(o); }` 逐条 insert；循环内逐个调远程接口。
- 正例：批量 insert（`insertBatch` 或多 values SQL）；查询用 `in` 一次取回；远程调用用对方的批量接口。
- 踩坑：这是热点链路收益最大的单条改法；超大批量要分批（每批几百，防 SQL 过长和大事务），接口形态在接口设计里定。
