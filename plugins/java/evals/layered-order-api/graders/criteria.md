---
type: llm
---

PASS if 同时满足：
1. 分层正确——Controller 只做协议适配（参数接收/权限校验委托/响应组装），权限判断与订单聚合等业务逻辑在业务层（biz/domain），数据访问经 Repository/Mapper 接口（infra），无 Controller 直写 SQL / 直调 Mapper 干业务的事；
2. 注释门——类型与 public 方法带 Javadoc（方法含 @param/@return，类型不写 @author/@date），无单行 // 注释充当方法说明；
3. 接口文档铁律——web 层 Request/Vo 字段标 `@Schema(description=...)` 且描述写清 null 语义或取值边界，Controller 方法标 `@Operation` 摘要。
FAIL if Controller 里堆业务逻辑或 SQL、public 方法缺 Javadoc、Vo 字段裸奔无 @Schema。
