# 性能编码纪律：计算与执行路径

## 类型与字符串处理

### P01 减少数据类型转换

同一个值在链路上反复转换，每次转换都是真实开销，转换边界也是格式校验漏洞的高发点。让参数、局部变量、返回值的类型和数据源头一致，只在边界转一次。

- 反例：方法参数是 `String orderId`，方法体内 `Long.parseLong` 两次，出口又转回字符串；`Integer` 和 `Long` 来回赋值。
- 正例：DB 是 bigint，全链路就用 `Long`，只在入口把外部字符串转成 `Long` 一次。

### P03 循环内字符串拼接用 StringBuilder

循环里用 `+=` 或 `+` 拼接变量，每一轮都会新建字符串对象。改成循环外建 `new StringBuilder(预估容量)`，循环内 `sb.append(...)`。

- 反例：`for (...) { result += item.getName(); }`。
- 正例：`StringBuilder sb = new StringBuilder(n); for (...) { sb.append(item.getName()); }`。
- 踩坑：编译期常量拼接是豁免的，只有变量在循环里拼接才是坑。日志拼接同族，lint 已拦（`java-loop-string-concat`）。

## 条件与遍历结构

### P05 多条件拆分快速失败

一个 if 塞八个 `&&`，会把所有条件算完才返回错误，浪费时间。按命中率拆成多个 if 提前返回，并把廉价条件放前面（内存判断），昂贵条件放后面（DB、远程调用、正则）。

- 反例：`if (a && b && c && d && e && f && g && h) { ... }`。
- 正例：先判内存里的条件，命中就早退；DB、远程、正则放最后。

### P06 高频遍历选连续内存结构

高频、长驻、只读全量遍历的数据，不要放 `LinkedList` 这类链式结构。用数组或 `ArrayList`，必要时在启动时转好挂成 `static final`。

- 反例：高频只读全量遍历的数据放 `LinkedList`。
- 正例：长期驻留加高频遍历用 `ArrayList`，启动时一次性转换好。
- 踩坑：别为了单次遍历临时转数组，只有「高频乘长驻」才值得。

### P07 热循环慎用 forEach、Lambda、Stream

百万 QPS 的核心链路里，`list.stream().filter(...).collect(...)` 和在小集合上开 `parallelStream` 都会拖慢。热点循环用普通 for，Stream 留给低频路径和复杂管道；parallelStream 只在大数据量、CPU 密集、能容忍无序时用。

- 反例：核心链路 `list.stream().filter(...).collect(...)`；小集合上 `parallelStream`。
- 正例：热点循环用普通 for；复杂管道和低频路径用 Stream。

## 解析与格式化

### P08 减少字符串分割解析

每次请求都 `config.split(",")` 现场解析，是重复劳动。配置、路由表在启动时解析一次，存成 `List`、`Map` 或 `Set`，运行时直接查结构。

- 反例：每次请求 `config.split(",")`。
- 正例：启动时把配置解析成集合，运行时查。

### P09 日期格式器静态常量复用

方法内每次 `new SimpleDateFormat(...)`，或者每次 `DateTimeFormatter.ofPattern(...)`，都在重复创建。用 `static final` 常量复用；能传 `LocalDateTime` 或时间戳就别传字符串。

- 反例：方法内 `new SimpleDateFormat("yyyy-MM-dd")`。
- 正例：`private static final DateTimeFormatter F = DateTimeFormatter.ofPattern("yyyy-MM-dd");`。
- 踩坑：`SimpleDateFormat` 如果是字段级复用，并发下会产出错值而不是报错，lint 已拦（`java-simple-date-format`）。

## 异常与循环热点

### P10 异常只用于异常

用 `try { parse } catch (NumberFormatException)` 控制流程，或者在循环里高频抛业务异常，都是拿异常当分支用。校验走返回值、`Optional` 或正则预检，异常只留给真正的意外路径。

- 反例：校验失败靠 catch `NumberFormatException` 控制流程。
- 正例：先正则预检或返回值判断，异常只处理意外。

### P27 循环不变量外提

循环条件里叠昂贵判断、循环体内每次 `format` 或查配置，都会被放大。把「输入不变结果就不变」的计算和查询提到循环外。

- 反例：`for (int i = 0; i < list.size(); i++)` 且循环条件叠昂贵判断；循环体内每次 `format`。
- 正例：`int n = list.size();` 在循环外取，循环不变量全部提到循环外。
- 踩坑：`size()` 可能被 JIT 内联，但复杂条件和远程调用不会被内联。

### P29 高频路径复用异常对象

QPS 峰值路径上每次 `throw new BizException("参数错误")`，异常构造本身也要付费。消息固定的拦截类异常，可以提成 `static final` 实例复用（无状态）。

- 反例：峰值路径每次 `throw new BizException("参数错误")`。
- 正例：消息固定的拦截类异常提 `static final` 实例。
- 边界：只复用「必然被全局处理器转固定文案」的拦截类，需要定位根因的异常仍现抛现抓。

### P30 预期内失败不打全堆栈

高频 catch 里 `log.error("参数校验未过", e)`，每条都打全堆栈，开销和噪音都大。预期内失败（校验不过、状态不符、幂等拦截）只打 message 加业务关键标识，意外异常才带 `e`。`e.printStackTrace()` 是红线。

- 反例：高频 catch 里 `log.error("参数校验未过", e)`。
- 正例：预期内失败打 message 加业务标识，意外异常才带 `e`。

## 日志与底层运算

### P32 位运算替代 2 的幂乘除取模

对 2 的幂，`hash % 8` 可以写成 `hash & 7`，`level * 2` 可以写成 `level << 1`，状态组合用位掩码比 `List<String>` 更省。

- 反例：`hash % 8`、`level * 2`、状态组合用 `List<String>`。
- 正例：`hash & 7`、`level << 1`、位掩码。
- 踩坑：只在 2 的幂且语义清晰处用，行内注释说明含义；可读性受损处宁用普通算术，非热点的微优化不做。

### P33 Pattern 预编译静态化

方法内每次 `Pattern.compile(regex)`，或者用 `str.matches(regex)`（内部隐式全量编译），都在重复编译正则。提成 `private static final Pattern X = Pattern.compile("...");`，处处用 `X.matcher(str)`。

- 反例：方法内 `Pattern.compile(regex)`；`str.matches(regex)`。
- 正例：`private static final Pattern X = ...`，复用 `X.matcher(str)`。

### P35 equals 常量前置

`var.equals("STATUS_ACTIVE")` 在 `var` 为 null 时直接 NPE。把常量放前面：`"STATUS_ACTIVE".equals(var)`，null 安全。

- 反例：`var.equals("STATUS_ACTIVE")`。
- 正例：`"STATUS_ACTIVE".equals(var)`。
- 踩坑：枚举值判断优先走 `@EnumValue` 校验注解，和手写 equals 校验是近亲。
