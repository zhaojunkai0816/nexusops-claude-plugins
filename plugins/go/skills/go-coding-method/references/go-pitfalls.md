# Go 常见陷阱清单

> 写完一批自审时按分组对照；编码过程中不预载。P0 = 线上故障/数据错，P1 = 维护性/性能隐患，P2 = 风格与可读性。

## 一、错误处理（P0）

1. **忽略错误**：`result, _ := f()`、`json.Unmarshal` 不查错、`Close()` 不查错。至少 `_ =` 前有一行说明为什么可忽略。
2. **`%v` 包装**：`fmt.Errorf("load: %v", err)` 丢掉链；用 `%w`。
3. **错误只 log 不返回**：上层以为成功；要么返回、要么处理，不双写。
4. **重复记录**：每层都 log 同一个错误，日志里同一故障出现 N 次；只在边界记录一次。
5. **用字符串比较错误**：`err.Error() == "not found"` 脆弱；用 sentinel + `errors.Is`。
6. **panic 表达业务失败**：handler 里 `panic("not found")`；返回 error，由边界映射状态码。

## 二、并发（P0）

7. **无主 goroutine**：`go f()` 没有退出条件、没人等；用 `errgroup` / `WaitGroup` / `ctx.Done()`。
8. **map 并发写**：多 goroutine 写同一 map 直接 fatal；用锁、`sync.Map` 或单写者。
9. **循环变量捕获**：Go < 1.22 闭包捕获同一变量；循环内 `v := v` 或升级。
10. **`time.Tick` 泄漏**：不可停止；用 `time.NewTicker` + `defer Stop()`。
11. **channel 无缓冲死锁**：发送方等接收方、接收方等发送方；明确缓冲与关闭责任。
12. **关闭已关闭的 channel**：panic；只由发送方关闭，或用 `sync.Once`。
13. **`select` 无超时**：只等一个 channel，上游卡住即永久阻塞；加 `ctx.Done()` / `time.After`。
14. **锁拷贝**：struct 含 `sync.Mutex` 按值传递/返回，`go vet` 会报；用指针。

## 三、context（P0）

15. **下游用 `context.Background()`**：调用方取消/超时不传导；一路传 `ctx`。
16. **context 存进 struct**：生命周期错乱；作为函数第一个参数。
17. **忘记 cancel**：`context.WithTimeout` 的 cancel 不调用，泄漏 timer；`defer cancel()`。
18. **用 context 传业务参数**：类型断言脆弱；业务参数显式入参。

## 四、资源（P0/P1）

19. **HTTP response body 未关**：连接不复用、泄漏；`defer resp.Body.Close()`，并读掉/丢弃剩余 body。
20. **`sql.Rows` 未关**：连接池耗尽；`defer rows.Close()` 且检查 `rows.Err()`。
21. **defer 写在循环里**：资源累积到函数结束；循环体拆函数或显式关闭。
22. **HTTP client 无 timeout**：默认无超时；显式 `Timeout` 或 per-request ctx。
23. **HTTP server 无 timeout**：`ReadHeaderTimeout` / `ReadTimeout` / `WriteTimeout` / `IdleTimeout` 缺失，慢连接耗尽资源。
24. **文件未关/未 flush**：写文件后未 `Close`，缓冲区丢数据。

## 五、数据与序列化（P1）

25. **JSON 数字精度**：大整数走 `float64` 丢精度；用 `json.Number` 或字符串。
26. **时间格式不统一**：混用本地时间与 UTC；API 统一 RFC3339 UTC。
27. **nil slice vs 空 slice**：JSON 一个 `null` 一个 `[]`；对外契约要稳定时显式初始化。
28. **map 遍历顺序随机**：依赖顺序的输出/测试会 flaky；排序后再用。
29. **string 与 []byte 反复转换**：热路径分配放大；按需复用 buffer。

## 六、SQL / 存储（P0/P1）

30. **字符串拼 SQL**：注入风险；用 sqlc / 参数化查询。
31. **事务未回滚**：`Begin` 后错误分支直接返回，连接挂着；`defer tx.Rollback()` 并在成功后忽略 `ErrTxClosed`。
32. **循环内查询（N+1）**：批量查或 join；查询次数随行数线性增长。
33. **无分页的全量查询**：数据增长后内存与延迟爆炸；强制 limit/cursor。
34. **迁移不可逆/破坏性变更**：先 expand 后 contract；大表加索引用并发建索引。

## 七、包与 API（P1/P2）

35. **包级可变全局**：测试互相污染、并发不安全；显式注入。
36. **`init()` 副作用**：导入即连库/读配置，测试无法控制；移到 `main` 或构造函数。
37. **接口污染**：实现方预铺大接口、返回接口而非具体类型；接口由消费方声明。
38. **`utils` 包**：无职责边界；按领域拆包。
39. **导出过多**：默认小写，需要跨包才导出。
40. **注释复述代码**：写「为什么」与约束，不写「做了什么」的字面翻译。
