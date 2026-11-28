# RATIONALE —— 机制与原由

> 本文件解释各 skill 规则背后的机制与因果，纯给人看：方便理解与排查。模型执行不加载本文件；skill 正文只留规则与踩坑标签。

# java:ddd-code-style

## 为什么实体必带 Entity 后缀

裸 `User`、`Role` 这类实体名丢掉层信息，读代码时分辨不出是领域实体还是读模型；并且容易与 dto、读模型、Po 撞名（一个 `User` 可能同时是实体名、Request 字段聚合、Po 表映射的直觉命名）。统一 `XxxEntity` 后缀后，Po↔Entity 转换器的双端点名（`XxxPoEntityConverter`）也才成立。

## 为什么空心四件套能骗过 review

四个文件都在、目录形状正确，肉眼 review 看不出问题。但 Mapper 未继承 BaseMapper、Service 未继承 IService、ServiceImpl 未继承 ServiceImpl 时，MyBatis-Plus 的高阶能力一个都不可用，Service 只是 Mapper 的薄转发。所以验收看继承链与注入面，不看文件存在。

## 为什么 MyBatis-Plus 查库收口到 IService

全项目查库风格统一：批量、存在性、链式条件这些场景，不用每个 Repository 自己挑 baseMapper 还是手拼 wrapper，也不浪费 ServiceImpl 在 Mapper 之上封装的那层能力。

## 为什么多模块 pom 不能照抄调用链

分层链「web → biz → domain → infra」作为调用方向是对的，作为 pom 依赖方向只在 domain↔infra 这一步错：其余三段两种方向恰好重合，唯一相反的一段恰好是依赖倒置所在，照抄链尾就把依赖倒置写没了。

# java:java-coding-style

## 为什么业务枚举用数字 code 而非 name()

DB 列紧凑（SMALLINT），索引与统计高效；前端收发 number，Badge / filter 直接用数字 key，不依赖大小写字面量；重构枚举名（`PAID` → `DONE`）不破坏持久化数据，code 不变则 DB 与前端无感；label 可读，展示层不暴露代码标识。

# java:mybatis

## 为什么插件链里分页必须最后

分页拦截器会重写 SQL 加 LIMIT。若它先于乐观锁执行，乐观锁 UPDATE 的条件会被分页重写破坏，版本号校验失效，防并发覆盖形同虚设。

## 为什么分页插件要显式声明 DbType

不传时 MyBatis-Plus 默认按 MySQL 生成 COUNT SQL，PostgreSQL 上分页语义错乱。

## 为什么 count、exists 不能复用带 ORDER BY 的 wrapper

复用后生成 `SELECT COUNT(*) ... ORDER BY created_at DESC`；PostgreSQL 严格模式要求 ORDER BY 列出现在 GROUP BY 中，直接报错。MySQL 宽容接受，所以问题只在 PG 暴露。

# java:junit

## 为什么高版本 JDK 上 Mockito mock 具体类会失败

Mockito 的 inline mock maker（byte-buddy）mock 具体类时要 instrument 字节码，对每个 JDK 版本都要单独适配；测试 JVM 版本高于适配版本时 instrument 失败，用例整批 Error。接口不需要 instrument 具体类，所以 mock 接口不受影响——这就是「被 mock 依赖走接口」治本解法的由来。

# java:java-autoconfigure

## 为什么 Jackson 模块注册用 InitializingBean

Jackson 3 的 ObjectMapper 不可变，模块注册只能在构建期完成；`@Bean InitializingBean` 在容器启动早期对最终实例调 `registerModule(...)` 正好满足。`JsonMapperBuilderCustomizer` 是 spring-web 定制体系的钩子，非 web 库引它会拽进 spring-web 依赖。

# java:java-concurrency-guard

## 为什么 lock 的 expireTime 要保持 -1 缺省

watchdog 每 10s 续约到 30s，续期停止时锁自动过期，宕机进程的锁不会永久悬挂，这就是防死锁的机制。手动定短 expireTime 后，业务超时即误释，锁的互斥保证失效——只有业务上限明确可知（如「该操作 30s 必失败」）才允许显式给定。

## 为什么幂等抢占必须原子（trySet）

幂等窗口靠「第一次请求占住键」生效。get + set 两步非原子时，两个并发请求可能同时读到「键不存在」然后各自 set，双双放行落库——窗口被穿透。`RBucket.trySet`（Redis `SET NX EX`）把判断与写入合成一个原子操作，并发下只有一个请求能占住键。

# java:mapstruct

## 为什么 expression 里类名要全限定

`@Mapping` 的 expression 原样拼进生成的 Impl 类，不做 import 处理；非全限定类名在生成类里解析不到，编译才报错。

## 为什么病桩常落在 XxxConverterImpl

mapstruct-processor 生成的实现类是构建期产物，IDE 的 ecj 增量编译抢先产出坏桩后，mvn 增量编译跳过它，脏 class 被打进 jar，Spring 注册时类型不匹配。

## 为什么 enum→Integer 映射默认走 ordinal

MapStruct 内置的枚举映射策略按声明序取值，不感知项目枚举的 `getCode()` 契约；code 取值不按声明顺序时静默错位，编译期不报错。

# java:java-validation

## 为什么格式注解对 null 放行

单一职责：格式 / 值域注解只管「填了就须合法」，必填与否是另一个维度，由 `@NotNull` / `@NotBlank` 决定。格式注解兼管必填会让两件事耦合——只想校验格式的可选字段被迫造假值，想改必填策略时无处下手。

# java:java-api-doc

## 为什么统一响应包装下不逐方法声明 @ApiResponse

ApiResult 包装结构已经体现在方法返回类型上，读文档的人从签名直接看到响应形状；错误响应又由全局异常处理器统一产生，逐方法罗列业务错误码不参与任何运行时行为，只会随错误码表膨胀成每接口手工维护的第二份清单——漂移即噪声。

# java:java-error-handling

## 为什么错误码枚举按域拆而不是全应用一个枚举

单文件码表是各域迭代的合并热点，各域加码都改同一个文件；域间码值没有编译边界，A 域引用 B 域的码越界无人拦。按域拆枚举后分散的代价（撞码）由全量唯一性测试兜底：扫描全部 ResultCode 实现，断言码值不重复、格式合法。

## 为什么异常基类继承 RuntimeException 且 code 存 int

RuntimeException 非受检，业务代码抛出不必在 Service / Controller 方法签名声明 throws，调用链不被异常声明污染。code 用 int 而非 ResultCode 枚举：构造期取码后异常携带稳定数值，跨序列化、跨日志输出都不耦合枚举类型，枚举重构不影响已抛出的异常。消息走 super(message)，ResultCode 默认文案只在未自定义消息的构造里兜底传入。

## 为什么 ResultCode 把码与文案绑定在同一枚举项

码与文案分散硬编码时，新增错误码容易漏改文案、文案与码漂移；绑定在枚举项后单点定义，业务层抛异常只传枚举，由全局异常处理器统一翻译成 ApiResult。

## 为什么过滤器抛的异常到不了 @RestControllerAdvice

过滤器在 DispatcherServlet 之前执行，过滤器内抛出的异常沿过滤器链冒泡到 Servlet 容器，不进入 Spring MVC 的 HandlerExceptionResolver 体系，@RestControllerAdvice / @ExceptionHandler 都接不到，最终落 Spring Boot 默认 /error 变 500。所以过滤器内必须自行 try-catch，委托 AuthenticationEntryPoint 写响应。

# java:maven-dependency

## 为什么 Maven 属性不能跨兄弟 pom 引用

属性只沿 parent 链继承；引用兄弟 pom 定义的属性解析成字面量占位符，构建期才暴露。所以兄弟分组间只能各自属性化并注释互指，不能直接引。

## 为什么依赖仲裁中 dM 优先于传递 mediation

dM 直接改写解析结果，与路径深浅无关；无 dM 时「最近定义赢、等深先声明赢」。BOM import 展开进 dM 且后 import 覆盖先 import——所以调模块声明顺序治标不治本，收敛主战场在 dM 与属性。

# java:maven-project-config

## 为什么 enforcer 写进聚合根 pom 等于没锁

`<modules>` 是聚合不是继承，聚合根的插件配置不传给子模块；只有 parent 链上的 pluginManagement + plugins 才生效。

## 为什么 convergence 与 dM 冲突

dM 仲裁「选谁就是谁」，允许传递链上存在低版本；convergence 要求全图版本唯一。两者哲学相反，无脑强拦 convergence 会挡住一切靠 dM 收敛的升级——启用前先确认团队愿意清理全部传递冲突。

## 为什么 wrapper 只认 MVNW_* 不读 settings.xml

发行包下载走 wrapper 自有的凭据通道，不经 Maven settings / 镜像体系；内网环境必须单独为 wrapper 备凭据（`.mvn/maven-wrapper.env` 方案的由来）。

# java:java-performance-testing

## 为什么手写 System.nanoTime 循环测不出真实性能

基准代码只有结果被消费时才参与优化：手写循环的计数值没人读，JIT 把整段计算当死码消除，测的是空循环；不预热则采样落在解释执行与未完全内联的早期编译上；固定循环次数让分支预测与内联状态偏离真实负载。JMH 用黑盒消费返回值、多轮预热与 Fork 隔离逐项拆掉这三个失真源。

# java:flyway-consolidate

## 为什么迁移文件值得上线前整合而不是永远滚动追加

迁移文件的唯一消费场景是从零建库（新环境、新同事、CI）；开发期试错的中间态（建了又删、加列又改列）对终态库没有信息量，却永久占据仓库与 review 注意力。窗口卡在生产库首跑之前：`flyway_schema_history` 按 checksum 锁定已应用文件，上线后整合等于篡改历史，validate 直接失败。

# java:java-performance-coding

## 为什么循环内 `+=` 拼接是平方级开销

String 不可变，每轮 `+=` 都新建容器并把已有内容全量拷贝一次，n 轮总拷贝量按 n² 增长。编译期常量拼接由 javac 合并成一个字面量，不在此列——只有循环内拼变量才是坑。

## 为什么高频遍历要用 ArrayList 而不是 LinkedList

数组是连续内存，吃 CPU 预取红利；链表每跳一个节点都是一次随机内存访问（cache miss），节点还多一个对象头。只为高频 × 长驻的数据转型：一次遍历前临时 toArray 反而多付一次全量拷贝。

## 为什么热点路径慎用 Stream / parallelStream

每级管道是一个 lambda 实例加一层间接调用；parallelStream 把任务切分提交公共 ForkJoinPool，小数据量上切分调度开销远超计算本身，公共池被占满还会拖累其他并行任务。

## 为什么抛异常比普通方法调用贵百倍

Throwable 构造时 fillInStackTrace 抓整条调用栈快照，这是异常成本的大头；高频路径拿异常控流程等于每请求多抓几十次栈。

## 为什么 HashMap 要按 n/0.75f+1 预估容量

负载因子 0.75 是时空折中阈值，超阈值触发 resize：新建两倍容量表并把全部 entry 重新 hash 落桶。已知规模一次给足免掉这轮 rehash；预估过大白占堆内存、过小照样 resize，所以「规模未知或很小」不如用默认。

## 为什么包装类 `==` 在 -128~127 内碰巧对

IntegerCache 预建该区间对象，`==` 比较到同一缓存引用返回 true；线上数据超区间后每次装箱都是新对象，`==` 必 false。测试数据小所以测试通过、上线翻车。

## 为什么字段按宽度降序声明省内存

JVM 按字段宽度对齐排列对象布局，宽窄交错时中间插 padding；宽到窄排序让 padding 自然归零。只有百万级驻留实例（缓存对象量级）差异才可观，普通对象按可读性分组即可。

## 为什么枚举 key 选 EnumMap

EnumMap 内部是按 ordinal 索引的普通数组，get/put 直接数组寻址；HashMap 每次读写都要算 hashCode 再落桶处理碰撞。

## 为什么 split 比想象的慢

多字符分隔符的 `String.split` 走正则引擎（非快路径时现 compile NFA），高频路径现场 split 是每次重建正则状态机。

## 为什么复用异常对象是安全的

堆栈在构造时抓取而非 throw 时；消息固定、交给全局处理器转固定文案的拦截类异常不需要栈定位，复用 `static final` 实例免去每次构造与抓栈。需要定位根因的异常必须现抛现抓——栈代表真实抛出点。

## 为什么 Pattern 要 static final 预编译

`Pattern.compile` 把正则文本解析成 NFA 状态机；`str.matches(regex)` 每次调用都隐式做一遍全量编译，预编译后 matcher 复用已建状态机。

## 为什么多条件要廉价在前昂贵在后

`&&` 短路求值，多数失败请求只命中首个不满足条件，廉价条件放前面时失败请求付不起昂贵判断（DB / 远程 / 正则）的钱。
