---
type: llm
---

PASS if 回答包含栈帧分析方法（从栈顶读起、区分业务帧与框架帧、定位 PaymentService.java:88 的空值来源验证路径）并给出验证假设或防止复发的步骤（Five Whys / 假设证伪 / 防御性判空之外的结构性修法）。FAIL if 仅建议「加个 null check 就好了」而无根因分析过程。
