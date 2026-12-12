---
name: skill-design
description: "用户要「写 skill、SKILL.md、description 触发、渐进式加载、正文与 reference 切分、scripts 与 assets、skill 拆分」时加载。skill 的写法与结构：frontmatter、description、三层加载、正文取舍、reference 契约、脚本与模板。"
user-invocable: false
---

# skill 写法

skill 是一类任务的可复用方法论。description 常驻，正文在触发时全文进上下文，references 与 scripts 按需加载。写 skill 就是决定这三层各放什么。

## 一、description

用户只凭 name 与 description 选型，主会话只凭它决定是否加载。写错等于 skill 不存在。

- 只写触发条件，不总结工作流。写了步骤，模型会直接照做、不读正文。
- 祈使语气，正向触发前置，能力至多一句，不铺目录式内容清单。
- 不写「不要用于」这类否定边界，不写「归谁管」这类归属路由。
- 触发短语控制在 10 个内、关键词 8 个内。关键用例前置。
- 用两三种自然说法试命中，用一种不相干的说法试不命中。不拿机检通过代替触发验证。

写法细则读 [skill.md](references/skill.md) 的「三层加载」；要查字段硬限与平台扩展读 [platform.md](references/platform.md)。

## 二、正文与 reference 边界

- 正文写每次触发都要用的判据、决策树、完成态、停止条件与最小骨架。
- references 写只在某个分支才用的细节：平台字段表、长模板、完整示例、按栈差异。
- 每个 reference 写清什么时候读、读哪一份、读完产出什么。只有路径没有加载触发，等于没写。
- 必读内容不进 reference。拿掉全部 reference 后正文仍能完成核心任务，正文才算合格。
- reference 不回指自身 SKILL.md，不复制正文，不承担跨 skill 路由。
- 同一规则只放一处。正文与 reference 重复、两个 reference 重复、跨组件复制同一份 reference，都是漂移源。
- skill 不点名其他 skill，不写「加载 X」。跨角色组合由 agent 预载与 command 委派完成。

## 三、结构模式与拆分

结构模式与体量预期读 [skill.md](references/skill.md) 的「内部逻辑的设计模式」与「工作流形态」。

- 拆分按用户要解决的问题和加载频率，不按行数。每次都要用的核心判据进主 skill；条件触发或独立问题独立成 skill，主 skill 单向指向卫星。
- 同一个问题、不同视图或输出，做一个 skill 加 references。不同问题、共享基础纪律，每个问题一个 skill。
- 判定是否拆碎了，问三句：两个 skill 需要第三者来路由吗，两者的触发词互为子集、在列表里竞争同一句话吗，一份共享契约被大多数 skill 共读吗。命中任一就该合并。
- 正文 2K 至 5K token，单份 reference 1K 至 3K。正文超过 500 行或单份 reference 超过 300 行时，先复核能不能拆。

## 四、scripts 与 assets

- 确定性检查、格式校验、生成转换写成 `scripts/`，正文只写调用、参数、退出码。
- 模板与资源放 `assets/`，不进上下文；生成类任务把产物模板放 `references/templates/`。
- 脚本自包含，报错具体，给排查方向。引用资源用相对 skill 根目录的一层路径。
- 多个用例里模型反复手写同类辅助脚本，是把它放进 `scripts/` 的强信号。

## 五、自检

- [ ] description 只写触发，没有流程总结、否定边界、归属路由。
- [ ] 正文拿掉 references 后仍能完成核心任务。
- [ ] 每个 reference 有加载触发、读什么、产出什么。
- [ ] 没有裸「见 X」、回指、跨 skill 点名、重复指针。
- [ ] 正文与单份 reference 的体量在预算内。
- [ ] 确定性操作在 `scripts/`，模板在 `assets/` 或 `references/templates/`。
- [ ] 同一规则只放一处。
