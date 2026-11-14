---
max_turns: 10
allowed_tools: [Skill, Read, Glob, Grep]
---

线上支付服务每周抛几十次 NullPointerException，栈顶固定在 com.order.service.PaymentService.applyDiscount(PaymentService.java:88)。几个特征：只在高峰时段出现；把该服务扩容到 3 倍后频率没降；本地压测复现不出来；有人在出问题的调用路径上加了几行日志，之后那台实例再没出现过。先别急着改代码，给我一套能把根因钉死的排查方案。
