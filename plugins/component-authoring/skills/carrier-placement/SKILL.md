---
name: carrier-placement
description: "用户要「定内容放哪、rules 还是 skill、要不要建 ADR、pitfalls 怎么放、加载层怎么分、内容准入怎么判」时加载。内容载体选择与准入门：rules、AGENTS、agent md、skill、command、hook、pitfalls、ADR、docs、memory 的分流与判重。"
user-invocable: false
---

# 内容载体选择与准入门

先判内容放哪个载体，再按对应载体的设计规范写。本 skill 只管「放哪」与「准入」，不管某个载体的具体格式与写法。

## 核心原则

- 同一事实只放一个载体，其他位置写指针。判重单位是加载域，不是仓库里出现几次。
- 常驻层只放每会话都要用的判定；条件细节进按需层。
- 事实放进项目产物，插件只放方法论。插件不复制项目事实，也不互相引用 skill。
- 准入与写法分开。改准入门只改本 skill，改某个载体的格式只改对应设计 skill。

## 载体准入门

| 载体 | 必过门 |
| --- | --- |
| 常驻 rules / known-bad-patterns | 决策性、跨项目成立、非代码可推 |
| AGENTS.md | 项目稳定事实、不可从代码推导、地图非手册 |
| agent md | 角色隔离、工具边界、独立上下文、输出契约 |
| SKILL.md 正文 | 跨项目成立、非代码可推、有边界可证伪 |
| command 正文 | 手动触发、单次操作、阶段与门控 |
| hook | 确定性、事件驱动、无 LLM 判断 |
| references / pitfalls 底稿 | 跨项目成立、非代码可推 |
| docs/decisions ADR | 决策性、跨项目成立、有边界可证伪 |
| docs/ 知识文档 | 长期有效、非代码可推、唯一真相源 |
| memory | 本机、时序、个人工作记忆 |

判读顺序：

1. 每会话都必须生效的约束，放 rules 或 AGENTS。
2. 它是一个隔离角色，有独立工具面与输出契约，放 agent md。
3. 它是可复用的方法、判据或流程，放 skill。
4. 它是单次手动操作，放 command。
5. 它是确定性事件反应，放 hook 或 script。
6. 剩下的按知识载体分流：条件细节进 references，完整判例进 pitfalls，决策缘由进 ADR，长知识进 docs，本机记忆进 memory。

拿不准某条准入时读 [admission-gates.md](references/admission-gates.md)，逐条对照正例与边界。

判读顺序走完仍拿不准时，问一句「删掉这份载体，谁缺什么」。答不出就是重复；答得出但两处同域，改成指针。

## 加载域与判重

判重单位是加载域，不是仓库里出现几次。六个域、五类重复、六层加载与内容分层矩阵读 [loading-domains.md](references/loading-domains.md)。只判一条内容放哪时不读。

同一域内只留一份，跨域副本必须声明正典与投影关系。索引加判例、同主题不同内容、声明过的分发投影是合法的；同域复述与未声明的副本都要处理。

## 正文与按需层

- 每次触发都要照着做的判据、阈值、模板留正文；只在某个分支才用的细节进 reference。
- 每个 reference 写清什么时候读、读哪一份、读完产出什么。只有路径没有加载触发，等于没写。
- 拿掉全部 reference 后正文仍能完成核心任务，正文才算合格。
- reference 不回指自身 SKILL.md，不复制正文，不承担跨 skill 路由。
- 同一份 reference 只服务一个 skill；要被两个以上 skill 共读，先判它是方法论还是数据。方法论上提成独立 skill，小数据允许各留一份并写投影声明。
- 一份 reference 服务三种以上互不相干的工作流，按消费者拆文件。

### 链接方向

引用按职责定向，不是关系网。合法方向：

- 入口到细节：SKILL.md / command / agent 指向 reference。
- 消费者到 owner：引用共享契约的一方指向 owner。
- 索引到页面：README / docs 索引指向页面。

- 主子关系（owner → 子文档 / 子文档 → owner）可双向引用，不按环处理。
- 对等 peer 无 owner 时禁 A↔B 与 A→B→C→A；两边都要指向对方时，先判事实归谁，owner 写事实，另一边只留单向指针。
- 共享内容抽到公共 owner，双方都指向它，不互指。
- reference 不回指自身 SKILL.md；跨 skill 路由不进 reference。

### 引用经济性

引用只允许三类用途：决策点加载（需要 X 时读 Y）、顺序交接（先 A 后 B）、边界排除（X 不在本处做，归 Y）。三者皆否就删。

- 同一行不重复挂同一目标；skill 的 reference 索引表、「何时读 reference」与逐节证据清单保留，不按重复处理。
- 按加载机制判：自动加载 / 自动触发 / 预载的载体（AGENTS.md、rules、触发中的 SKILL.md、agent 预载 skill）已在上下文，不再写引用；**跨工具回退例外**——ZCode 等不支持 frontmatter 预载时，agent 正文的核心 skill 加载句保留，不算重复；主子关系（owner → 子文档 / 子文档 → owner）可引用，对等 peer 成环才判 owner。
- 禁自指链接、禁只写 `插件:skill` 不给加载动作的装饰性点名。
- AI 加载内容用行内代码路径，不用 markdown 链接；README / docs 等人读载体才用相对链接。
- 插件内容不链仓库 docs；docs 可以引插件基线作现状。

## 知识载体分工

| 内容 | 载体 |
| --- | --- |
| 每会话硬约束、门禁、红线 | rules |
| 项目地图、稳定事实、目录与命令 | AGENTS.md |
| 完整反例、正例、边界 | pitfalls |
| 决策背景、被否备选、后果 | ADR |
| 长期知识、概念消歧、SOP、排错 | docs |
| 本机会话经验与偏好 | MEMORY.md 与 `.claude/memory/` |
| 过程状态、待办、交付卡 | 工作空间或 `.claude/todo/` |

分工判据：

- 判定句进 rules，完整判例进 pitfalls，why 与历史进 ADR。三处各司其职，不互相复述。
- AGENTS 只写地图与不可推导事实，展开过长的知识下沉 docs，留一行链接。
- 过程产物不进任何知识载体。

## 投影与跨域副本

无法共享的跨域副本，首行写投影声明：

```markdown
> 投影：canonical=<相对路径>；只改正典，本处随同步更新。
```

只复制消费方无法到达的最小集，禁止整篇搬运。漂移时先改正典再同步投影，不做两边对等维护。同一份投影出现在三处以上时，改为生成或指针。投影声明的完整写法与跨域副本细则读 [projection.md](references/projection.md)。

执行 skill 读项目实例只写一句 canonical 条件句：

> 项目有 `AGENTS.md` 或 `.claude/rules/` 时按项目实例化约定执行。缺失时按本方法论执行，不凭记忆，不阻塞。

## 自检

- [ ] 每条内容只落一个载体，其余位置是指针。
- [ ] 准入门逐条过：决策性、跨项目成立、非代码可推、有边界可证伪。
- [ ] 常驻层没有条件细节、长判例与可推导通识。
- [ ] 每个 reference 有加载触发，正文拿掉 reference 仍能完成核心任务。
- [ ] 跨域副本有投影声明，正典唯一。
- [ ] 同一文件同一目标只指一次，无自指、末尾参考清单与装饰性点名。
- [ ] 没有与项目产物重复的插件副本，没有插件之间的 skill 互引。
