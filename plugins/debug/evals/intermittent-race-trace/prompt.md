---
max_turns: 10
allowed_tools: [Skill, Read, Glob, Grep]
---

我们有个 Java 服务的订单状态偶尔会被误更新成已取消，大概每 1000 笔出现 1 笔，本地复现不了。日志里能看到两次 update 被几乎同时触发。帮我排查一下这种间歇性失败怎么定位根因。
