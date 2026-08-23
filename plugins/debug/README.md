# debug

调试方法论 skill 插件。纯方法论、与语言/框架无关，借鉴 CodeBuddy 官方外部市场 `error-debugging` + `debugging-toolkit` 两插件的精华合并改造（三轴分类 / 栈帧分析 / 分布式调试 / 假设评分制），去掉其中大段可观测平台（Sentry/DataDog/OTel）集成代码与防御性编码（熔断/重试实现）——那是建设不是调试。

## 组件

- `skills/debug-method/`（`user-invocable: false`，Claude 调试相关任务时自动加载）
  - **SKILL.md**：三轴分类 → 排查六步 → Five Whys → 假设评分制 → 策略选择矩阵 → 修复验证纪律
  - `references/error-taxonomy.md`：三轴全表 + 分类→策略映射 + 错误聚合模式识别
  - `references/hypothesis-driven-debugging.md`：假设评分制流程 + 五种策略执行细节 + 埋点位置 + 生产安全技巧
  - `references/stack-trace-analysis.md`：读栈五步法 + 三个模式判例 + async 栈处理
  - `references/distributed-debugging.md`：级联失败判别 + correlation ID 追链路 + 熔断/重试干扰排除 + MQ 死信 + 跨服务时间线重建

## 边界

- 修复的回归测试流程 → `tdd:tdd-method`
- 具体语言日志写法 → `java:java-logging`
- 代码审查 → `code-review:code-review-method`
