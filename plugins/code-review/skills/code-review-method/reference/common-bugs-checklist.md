# 通用缺陷速查

语言无关的通用缺陷 + 各栈高危模式。每条是**判别信号**，不是教程——命中信号再按证据四要素报告（见 SKILL.md 第七节）。资源清理类问题的代码示例在 [performance-review-guide.md](performance-review-guide.md) 内存节；SQL 注入防护在 [security-review-guide.md](security-review-guide.md)。

## 通用

### 逻辑

- [ ] 循环边界差一（off-by-one）：`<=` vs `<`、首末元素特殊处理漏了
- [ ] 布尔逻辑写反（De Morgan）：`!a && !b` 与 `!(a || b)` 手推一遍再报
- [ ] 比较符误用：赋值当判断（`=` vs `==`）、JS 宽松比较（`==` vs `===`）
- [ ] 整型溢出/下溢：金额、数量累加、时间戳运算
- [ ] 浮点直接比较相等（用容差，或换整数最小单位）
- [ ] check-then-act 非原子（详见 [code-quality-universal.md](code-quality-universal.md) TOCTOU 节）

### 错误处理

- [ ] 空 catch 吞异常（连日志都没有）
- [ ] 泛 `catch (Exception)` 掩盖具体错误类型
- [ ] 错误不向上传播——吞掉继续跑，脏状态向下游扩散
- [ ] 有资源分配无 finally / RAII / `with` 清理

### 资源生命周期

代码示例见 performance 内存节。

- [ ] 文件句柄 / DB 连接 / HTTP 连接未关闭
- [ ] 事件监听器、定时器、订阅在生命周期结束时未移除

## TypeScript / JavaScript

- [ ] `==` 代替 `===`（隐式类型转换）
- [ ] `any` 逃逸类型系统——用具体类型，或 `unknown` + 类型守卫
- [ ] async 调用漏 `await`（Promise 被丢弃，异常静默丢失）
- [ ] `await` 无 try/catch（unhandled rejection）
- [ ] 回调里 `this` 丢失（该用箭头函数或 `bind`）
- [ ] 闭包捕获陈旧的循环变量
- [ ] `parseInt` 缺 radix 参数
- [ ] 迭代中修改集合（边遍历边增删）

## React / React 19

- [ ] Hooks 条件 / 循环里调用（违反 Rules of Hooks）
- [ ] `useEffect` 依赖数组缺项或错项
- [ ] `useEffect` 缺清理函数（订阅、定时器、fetch）
- [ ] `useEffect` 算派生数据（该用 `useMemo`）
- [ ] `useMemo`/`useCallback` 过度使用，或用了却没配 `React.memo`
- [ ] 组件内部定义组件（每次渲染重新挂载）
- [ ] 不稳定 props（内联对象/函数传给 memo 组件，memo 失效）
- [ ] 直接修改 props
- [ ] 列表缺 `key`，或可重排列表用数组索引当 key
- [ ] Server Component 用客户端 API（`useState` / `useEffect` / `onClick`）
- [ ] 父组件加 `'use client'` 把整棵子树拖成客户端
- [ ] `useActionState` 里调 `setState` 而不是返回新 state
- [ ] `useFormStatus` 和 `<form>` 写在同一组件（必须在子组件）
- [ ] `useOptimistic` 用于关键操作（支付、删除）
- [ ] 整页只有单一 Suspense 边界（慢的堵快的）
- [ ] Suspense 缺 Error Boundary 包裹
- [ ] `use()` 每次渲染接收新 Promise

## TanStack Query v5

- [ ] `queryKey` 缺影响数据的参数
- [ ] 默认 `staleTime: 0` 导致过量重取
- [ ] `useSuspenseQuery` 配 `enabled`（不支持）
- [ ] mutation 成功后未失效相关 query
- [ ] optimistic update 缺 `onError` 回滚
- [ ] 用 v4 数组语法 `useQuery(['key'], fn)`（v5 是对象语法）

## Vue 3

- [ ] 解构 `reactive()` 对象丢响应性（用 `toRefs`）
- [ ] 给 composable 传 `props.x` 而非 `() => props.x` 或 `toRef(props, 'x')`
- [ ] `watch` 异步回调缺 `onCleanup`（竞态）
- [ ] `computed` 里搞副作用（ mutation、API 调用）
- [ ] 可重排列表 `v-for` 用 index 当 `:key`
- [ ] 同一元素上 `v-if` 和 `v-for`
- [ ] `defineProps` 缺 TypeScript 类型声明
- [ ] `withDefaults` 对象默认值没用工厂函数
- [ ] 直接改 props 而不是 emit 事件
- [ ] `watchEffect` 依赖不清晰导致过度触发

## Python

- [ ] 可变默认参数（`def f(x=[])`）
- [ ] 裸 `except:` 连 `KeyboardInterrupt` / `SystemExit` 都吞
- [ ] 类属性共享可变状态（`class C: items = []`）
- [ ] 值比较用 `is` 而非 `==`
- [ ] 方法漏 `self`
- [ ] 迭代中修改列表
- [ ] 循环里字符串拼接（用 `"".join()`）
- [ ] 文件不关（该用 `with`）
- [ ] 公开函数缺类型注解

## Rust

### 所有权与借用

- [ ] 为绕借用检查的冗余 `clone()`
- [ ] 单一所有者够用却上 `Arc<Mutex<T>>`
- [ ] 结构体存借用而拥有数据更简单
- [ ] 冗余 `RefCell`（该编译期检查的用运行时检查）

### unsafe

- [ ] `unsafe` 块没有 `SAFETY:` 注释说明不变量
- [ ] `unsafe fn` 缺 `# Safety` 文档
- [ ] unsafe 不变量被拆到多个模块

### async 与并发

- [ ] async 上下文里阻塞调用（`std::fs`、`std::thread::sleep`）
- [ ] `std::sync::Mutex` 跨 `.await` 持有
- [ ] spawn 的 task 缺 `'static` 约束
- [ ] Future 被 drop 未 await（工作静默丢失）

### 错误处理

- [ ] 生产代码 `unwrap()` / `expect()`
- [ ] 库用 `anyhow` 而非 `thiserror`（调用方无法按类型匹配）
- [ ] `map_err(|_| ...)` 吞掉错误上下文
- [ ] 忽略 `must_use` 返回值

### 性能

- [ ] 冗余 `.collect()`（该用惰性迭代器）
- [ ] 循环拼接字符串没 `with_capacity`
- [ ] `Box<dyn Trait>` 而 `impl Trait` 就够

## Go

### 错误与并发

- [ ] 忽略错误（`result, _ := f()`）
- [ ] goroutine 无退出机制（泄漏）
- [ ] `context.Context` 未传递或传递错误
- [ ] 循环变量捕获问题（Go < 1.22）
- [ ] `defer` 写在循环里（累积到函数结束才执行）
- [ ] 变量遮蔽（shadowing）
- [ ] map 未初始化就写
- [ ] map 并发写（直接 fatal）
- [ ] 错误包装用 `%v` 而非 `%w`（`errors.Is` / `errors.As` 失效）

### 资源与 IO

- [ ] `http.Client` 无 timeout（默认无超时，挂死连接）
- [ ] `http.Server` 缺 `ReadHeaderTimeout` / `ReadTimeout` / `WriteTimeout` / `IdleTimeout`
- [ ] `resp.Body` 未关闭或未读掉
- [ ] `sql.Rows` 未关闭、未检查 `rows.Err()`
- [ ] 事务 `Begin` 后无 `defer tx.Rollback()`
- [ ] `time.Tick` 不可停止（应 `NewTicker` + `Stop`）
- [ ] 无界 goroutine / `errgroup` 不 `SetLimit`
- [ ] `select` 无 `ctx.Done()` 分支（永久阻塞）
- [ ] `context.Context` 存进 struct

### 数据与工程

- [ ] 中间层 log 后又 return（重复记录同一错误）
- [ ] handler 内 `panic` 表达业务失败
- [ ] SQL 字符串拼接（应参数化 / sqlc）
- [ ] 接口由实现方预铺大接口、返回接口而非具体类型
- [ ] `init()` 有副作用（导入即连库/读配置）

## Java / Spring Boot

- [ ] POJO/DTO 手写样板（该用 `record`）
- [ ] 传统 switch 漏 `break`（该用 switch 表达式）
- [ ] 依赖字段注入（`@Autowired` / `@Resource` / `@Inject`）而非构造器注入
- [ ] JPA N+1（缺 `fetch join` 或 `@EntityGraph`）
- [ ] JPA 实体的 `equals`/`hashCode` 用 ID 而非业务键
- [ ] `Optional.get()` 不先 `isPresent()`
- [ ] Stream 操作里夹副作用

## PHP

- [ ] 新文件缺 `declare(strict_types=1);`
- [ ] 认证 / token / 支付 / 状态逻辑用弱比较（`==`、`!=`）
- [ ] `in_array()` / `array_search()` 未开严格模式
- [ ] SQL 字符串拼接（该用 prepared statements）
- [ ] 输出用户输入未按上下文转义
- [ ] 密码用 `md5()` / `sha1()`（该用 `password_hash()`）
- [ ] 不可信数据进 `unserialize()`
- [ ] 用 PHP 8.2+ 动态属性而非声明属性
- [ ] `@` 压错误、空 catch 吞异常
- [ ] 文件上传用客户端提供的文件名 / 缺 MIME 与大小校验

## Swift

- [ ] 能安全解包却用 `!` / `try!`
- [ ] 闭包强捕获 `self` 缺 `[weak self]`（循环引用）
- [ ] 该用值类型（`struct`）却用了 `class`
- [ ] 错误被吞而非 `throws` / `Result` 传播
- [ ] 并发边界数据竞争（缺 `Sendable` / `@MainActor` / actor 隔离）
- [ ] fire-and-forget `Task {}` 从不取消（泄漏）
- [ ] 持有所有权场景用 `@ObservedObject`（该 `@StateObject`）
- [ ] IBOutlet 之外用隐式解包可选（`var x: T!`）
- [ ] 访问控制过宽（`public` / `open` 而 `internal` 够用）

## C / C++

### C

- [ ] 指针 / 缓冲区越界
- [ ] 未定义行为（use-after-free、double-free、空指针解引用）
- [ ] 分配后未检查 `malloc` 返回 `NULL`
- [ ] 大小计算的整型溢出
- [ ] 资源泄漏（缺 `free` / `fclose`）
- [ ] 文件内私有函数 / 变量缺 `static`

### C++

- [ ] 资源无 RAII 包装
- [ ] 违反 Rule of 0/3/5（析构、拷贝、移动）
- [ ] 缺 `noexcept` 导致异常安全问题
- [ ] 返回的迭代器 / 引用悬垂
- [ ] 冗余拷贝（缺 `std::move` 或引用传递）

## SQL（正确性类；性能类见 performance）

- [ ] `= NULL` 而非 `IS NULL`（查不出行 / 漏行）
- [ ] 跨库 collation 差异：MySQL 默认大小写不敏感、Postgres 敏感——比较语义与索引行为都受影响
- [ ] 时间语义：naive 时间戳、server-local `NOW()`、DST 边界
- [ ] 相关多步写操作缺事务（半成功状态）
- [ ] 字符串拼接查询（注入）→ [security-review-guide.md](security-review-guide.md)

## API 语义（性能类见 performance）

- [ ] 幂等语义错位：幂等操作用 POST、非幂等操作声称可安全重试
- [ ] 状态码语义：4xx / 5xx 误用掩盖真实失败原因
- [ ] 只信客户端校验（服务端不复查）
- [ ] 列表接口无返回上限
