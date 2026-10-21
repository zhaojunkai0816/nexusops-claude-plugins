---
max_turns: 10
allowed_tools: [Skill, Read, Glob, Grep]
---

线上抛了个堆栈，帮我分析一下怎么定位根因：java.lang.NullPointerException at com.order.service.PaymentService.applyDiscount(PaymentService.java:88)，生产环境每周出现几十次。想知道怎么系统性地分析这类 stack trace 找 root cause，而不是每次都靠猜。
