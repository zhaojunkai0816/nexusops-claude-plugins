---
max_turns: 10
timeout_seconds: 900
allowed_tools: [Skill, Read, Glob, Grep]
---

帮我写一个订单查询接口：GET /api/orders/{id}，要校验访问权限（只允许本人或管理员查看），聚合订单主单 + 明细列表 + 物流状态一起返回。Controller、业务逻辑、数据访问都写全，把完整代码贴出来。
