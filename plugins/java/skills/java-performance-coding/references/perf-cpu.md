# 性能编码纪律 · 计算与执行路径（perf-cpu）

## 类型与字符串处理

### P01 减少数据类型转换

- 反例：方法参数 `String orderId`，体内 `Long.parseLong` 两次、出口又转回去；`Integer` 与 `Long` 来回赋值。
- 正例：参数 / 局部变量 / 返回值类型与数据源头一致（DB bigint → 全链路 `Long`），边界转换只转一次。
- 踩坑：转换边界也是格式校验漏洞高发点。

### P03 循环内字符串拼接用 StringBuilder

- 反例：`for (...) { result += item.getName(); }`，`+=` / `+` 拼变量一律禁。
- 正例：循环外 `new StringBuilder(预估容量)`，循环内 `sb.append(...)`。
- 踩坑：编译期常量拼接豁免，变量循环拼接才是坑；日志拼接同族（lint J06 红线 / J18 提醒）。

## 条件与遍历结构

### P05 多条件拆分快速失败

- 反例：一个 `if` 塞 8 个 `&&`，全算完才返回错误。
- 正例：按命中率拆多个 `if` 提前返回；廉价条件在前（内存判断）、昂贵条件最后（DB / 远程 / 正则）。

### P06 高频遍历选连续内存结构

- 反例：高频只读全量遍历的数据放 `LinkedList` 等链式结构。
- 正例：长期驻留 + 高频遍历用数组 / `ArrayList`，必要时启动时转好挂 `static final`。
- 踩坑：别为一次遍历临时转数组，高频 × 长驻才值得。

### P07 高并发慎用 forEach / Lambda / Stream

- 反例：百万 QPS 核心链路 `list.stream().filter(...).collect(...)`；小集合上 `parallelStream`。
- 正例：热点循环用普通 `for`；Stream 留给低频路径与复杂管道；parallelStream 只在大数据量 + CPU 密集 + 无序容忍时用。

## 解析与格式化

### P08 减少字符串分割解析

- 反例：每次请求 `config.split(",")` 现场解析。
- 正例：配置 / 路由表启动时解析一次存 `List` / `Map` / `Set`，运行时查结构。

### P09 日期格式器静态常量复用

- 反例：方法内 `new SimpleDateFormat("yyyy-MM-dd")`；每次 `DateTimeFormatter.ofPattern(...)`。
- 正例：`private static final DateTimeFormatter F = DateTimeFormatter.ofPattern("yyyy-MM-dd");`；能传 `LocalDateTime` / 时间戳就别传字符串。
- 踩坑：`SimpleDateFormat` 字段级复用并发下产出错值而非报错（lint J17 提醒）。

## 异常与循环热点

### P10 异常只用于异常

- 反例：校验失败靠 `try { parse } catch (NumberFormatException)` 控制流程；循环里高频抛业务异常。
- 正例：校验走返回值 / `Optional` / 正则预检；异常留给真正的意外路径。

### P27 循环不变量外提

- 反例：`for (int i = 0; i < list.size(); i++)` 且循环条件叠昂贵判断；循环体内每次 `format` / 查配置。
- 正例：`int n = list.size();` 循环外取；「输入不变结果就不变」的计算与查询全部提到循环外。
- 踩坑：`size()` 可能被 JIT 内联，复杂条件与远程调用不会。

### P29 高频路径复用异常对象

- 反例：QPS 峰值路径每次 `throw new BizException("参数错误")`。
- 正例：消息固定的拦截类异常提 `static final` 实例复用（无状态）。
- 边界：复用只给必然被全局处理器转固定文案的拦截类；需要定位根因的异常仍现抛现抓（异常体系见 `java:java-error-handling`）。

## 日志与底层运算

### P30 预期内失败不打全堆栈

- 反例：高频 catch 里 `log.error("参数校验未过", e)` 每条带全堆栈。
- 正例：预期内失败（校验不过 / 状态不符 / 幂等拦截）打 message + 业务关键标识；意外异常才带 e。`e.printStackTrace()` 是 lint J04 红线。
- 关联：日志规范见 `java:java-logging`。

### P32 位运算替代 2^n 乘除取模

- 反例：`hash % 8`、`level * 2`、状态组合用 `List<String>` 存。
- 正例：`hash & 7`（8-1）、`level << 1`、权限状态组合用位掩码。
- 踩坑：只对 2^n 且语义清晰处用，行内注释说明含义；可读性受损处宁用普通算术（见 SKILL.md「适用判据」）。

### P33 Pattern 预编译静态化

- 反例：方法内 `Pattern.compile(regex)` 每次；`str.matches(regex)`（内部隐式全量编译）。
- 正例：`private static final Pattern X = Pattern.compile("...");`，处处 `X.matcher(str)`（lint J16 提醒）。

### P35 equals 常量前置

- 反例：`var.equals("STATUS_ACTIVE")`，`var` 为 null 时直接 NPE。
- 正例：`"STATUS_ACTIVE".equals(var)`，null 安全（`var` 为 null 时反例直接 NPE）。
- 踩坑：与 lint J14 手写校验近亲，枚举值判断优先走 `@EnumValue` 校验注解（见 `java:java-validation`）。
