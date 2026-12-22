# Claude Code 加载模型与载体卫生

本文件描述 Claude Code 的加载行为和载体卫生，是平台适配知识，不是所有宿主的通用加载规范。通用原则是：同一事实只在同一加载域保留一份权威正文，其他位置只写指针；跨域副本必须声明投影。判重单位是加载域，不是仓库里出现几次。

## 五层模型

| 层 | 何时进上下文 | 放什么 | 禁止放什么 |
| --- | --- | --- | --- |
| 常驻层 | 每会话、所有会话 | system prompt、AGENTS.md/CLAUDE.md、无 `paths` 的 rules、所有 skill 的 name+description、所有 agent 的 description、MCP 工具定义 | 长篇判例、流程步骤、项目专属长命令、可推导的通识 |
| 入口层 | 用户 `/` 触发 command 时 | 本命令的编排步骤、决策点、交接契约 | 方法论、跨入口边界矩阵、skill 判据副本 |
| 激活层 | skill 被语义触发时 | 方法论、核心判据、流程、完成标准 | 项目专属事实、完整判例、长模板 |
| 派发层 | agent 被 spawn 时 | 角色、输入、流程、输出契约、边界 | 与 skill 重复的方法论、主会话能干的活 |
| 事件层 | hook 事件触发时 | 确定性检查、格式校验、事件路由、静默失败 | LLM 语义判断、YAML 解析、长输出 |
| 按需层 | 被 Read 或调用时 | references、scripts、pitfalls、docs、memory 正文 | 每次必读的核心判据、自动加载层已写的事实 |

## 加载机制

| 载体 | 何时进上下文 | 进入内容 | 备注 |
| --- | --- | --- | --- |
| `AGENTS.md` | 每会话启动 | 全文 | 工作目录及以上；子目录按需 |
| rules（无 `paths`） | 每会话启动 | 全文 | 与 AGENTS 同优先级 |
| rules（有 `paths`） | Read / Write / Edit 命中 | 全文 | 启动不加载；Bash 读命令也触发 |
| skill | 描述常驻，正文按需 | 调用或相关时的正文与 reference | `description` 占 1% 列表预算 |
| subagent | 描述常驻，系统提示按需 | spawn 时注入 | 自定义 agent 继承；Explore 与 Plan 不继承 |
| command | `/` 触发时 | 正文 | 不自动进上下文 |
| `docs/`、`.claude/pitfalls/` | 被 Read 时 | 全文 | 默认零成本 |
| memory | 每会话 | 索引前 200 行 / 25KB | 正文按需 |
| hooks | 不进上下文 | 零 | 零成本 |

其他工具对 `AGENTS.md`、Rules 和插件组件的支持情况必须分别验证；不得将 Claude Code 的发现和继承行为推广到其他宿主。自定义 subagent 继承 AGENTS 与 rules，`omitClaudeMd` 可关闭继承。`@path` 导入在启动时展开，分文件不省常驻成本。

## 判重单位：加载域

同一事实是否重复，看它是否同时进入同一个上下文，不看它在仓库里出现几次。六个加载域：

- A 主会话常驻（主会话模型）：AGENTS、无 paths 的 rules、memory 索引、skill 与 agent 描述。
- B 主会话按需（主会话模型）：skill 正文、command 正文、pitfalls、docs。
- C 子代理（子代理）：自定义 agent 继承 A，Explore 与 Plan 不继承。
- D 消费项目（消费项目模型）：插件内 SKILL、command、agent，加该项目自己的 AGENTS 与 rules。
- E 人类（人）：README、docs、ADR。
- F 工具脚本（CLI 与 hook）：机读配置，不经过模型。

判据：同一域内只留一份，跨域副本必须声明正典与投影关系。

## 五类「重复」

1. 同域复述：AGENTS 与 rules、rules 与 rules 写同一事实，两处同时进上下文，冲突时模型任选一条。处理是删一份、另一份改指针。
2. 索引加判例：rules 留一句判定，pitfalls 放完整反例，属合法渐进披露，前提是判例文件不自动加载。
3. 分发投影：仓库内容与插件 README、SKILL 面向消费项目，消费项目看不到本仓文件、物理上无法共享。合法但必须声明正典。
4. 生产者知识与执行者指令：生成器知道「规范写到哪」是输出契约，执行 skill 写「项目规范在哪」是运行指令，两者不是一回事。
5. 同主题不同内容：rules 写做什么、docs 写缘由、pitfalls 写错在哪，删掉任一份都会缺东西，合法。

写第二遍之前问：删掉这份副本，谁缺什么？答不出来就是重复；答得出来但两处在同一域，就改成指针。

## 内容分层矩阵

| 内容性质 | 唯一载体 | 加载时机 |
| --- | --- | --- |
| 地图与不可推导的稳定事实 | `AGENTS.md` | 每会话 |
| 全局硬判定 | rules（无 `paths`） | 每会话 |
| 场景判定 | rules（有 `paths`） | 命中文件时 |
| 方法论 | skill 正文与 references | 调用时 |
| 手动入口流程 | command 正文 | `/` 触发时 |
| 完整判例 | pitfalls | Read 时 |
| 缘由、备选、历史 | ADR（`docs/decisions/`） | Read 时 |
| 参考资料 | `docs/references/` | Read 时 |
| 过程状态 | todo / reports / handoff | 不进上下文 |
| 消费方用法 | 插件 README、SKILL、command | 消费项目按需 |
| 机器可判规则 | CLI 与 hook | 零上下文 |

写法约束：地图一行一条不复述约束条文；硬判定一句一判、同一条只出现一次；场景判定只承接编写期或场景期约束；方法论只写流程不抄项目规范；command 只写本命令；pitfalls 由 rules 只留一行指针；ADR 常驻层只留一行指针；参考资料不复制结论；过程状态不进任何知识载体；消费方用法声明正典、不复述仓库内部机制；能用机检就不只写文字。

## 跨域副本：投影声明

无法共享的跨域副本，首行写投影声明：

```markdown
> 投影：canonical=<相对路径>；只改正典，本处随同步更新。
```

只复制消费方无法到达的最小集，禁止整篇搬运。漂移时先改正典再同步投影，不做「两边对得上」式双向维护。同一份投影出现在三处以上时，改为生成或指针，不手工维护三份。

## 引用方向与所有权声明

- 每个事实只有一个 owner：owner 写事实本身，不登记副本清单；消费侧在决策点写一句指针指向 owner。
- 禁双向所有权环：A 说「单源是 B」、B 又说「规则在 A」即环，改成一个 owner 加单向指针。
- 投影句只在真有跨域副本时写；纯补充文件不写「单源是 X、本文件不复制」这类所有权声明。
- 专业方法 Skill 默认不负责跨领域路由，不任意互相依赖。编排型 Skill（如 `better-harness:better-harness`、`better-project:project-context`）可以根据任务显式装配专家 Skill；该装配关系必须由编排 Owner 维护。跨角色组合也可以通过 Agent 的 `skills:` 预载与 Command 委派完成。文字提及不等于已加载或已调用。
- 引用方向单向：agent 与 command 加载 skill，skill 不反向点名消费它的组件。
- reference 不回指自身 SKILL.md：读 reference 时主文已在上下文，回指是重复导航。
- 机检：`scan.py --section xref` 报双向引用、reference 回指与 reference 单源声明，命中逐条复核后再改。

## 项目级 Harness 的上下文与规则适配

项目级 Harness 需要读取项目特有上下文时，由项目 Owner 定义具体加载方法；Better Harness 只分析其作用域和协作关系。不要把下列 Claude Code 约定视为其他宿主的保证：

> 项目有 AGENTS.md 或 `.claude/rules/` 时按项目实例化约定执行（缺失按本方法论执行，不凭记忆、不阻塞）。

不复述 rules 条目，不描述加载过程，不写路径噪音；缺失时不阻塞、不凭记忆臆造、不擅自新建项目规范文件。生成器写落点知识是输出契约，不属于运行指令，执行 skill 不照抄生成器的落点说明。

## 跨工具真值源

`AGENTS.md` 是跨工具共享地图与必须跨工具生效的约束载体；`.claude/rules/` 是 Claude Code 自动加载层，其他工具按 AGENTS 索引按需读。只在 Claude Code 生效的机制（skills、mod、hook 协议）留 rules，不进 AGENTS 正文。消费项目没有插件仓库的 AGENTS 与 rules，插件内容必须自包含，跨域说明按「跨域副本：投影声明」节声明投影。

## 条件加载纪律

可加 `paths` 的是编写期或场景期约束，触发点是 Read、Write、Edit 某类文件，例如脚本规范、插件编写、模块专属规则。必须常驻的是提交、凭据、发版、安全、评审门禁，以及需要脱离文件操作回答的约定。

加 `paths` 前自检：规则缺席时会不会导致错误动作？会，就不加。条件规则在 AGENTS 索引留一行，保证可发现。

## 写前四问与验收

写之前问四句：谁读（主会话、子代理、消费项目、人、工具）；何时读（每会话、命中文件、按需查询）；删掉这份副本谁缺什么；这个事实是否已有载体。

验收看四测：成本看 `/context` 或 `nexusops-insight harness` 的常驻预算指标；到达只看常驻层能否回答并定位到正确载体；漂移看改一次事实要改几处，目标为 1；机检看 `nexusops-insight harness` 与 `repo-lint` 的相关规则是否零命中。

## Checklist

- [ ] 同一条事实在同一加载域只出现一次，其余位置是指针。
- [ ] 每会话层只放判定与地图，判例、why、长尾下沉。
- [ ] 跨域副本有投影声明，正典唯一。
- [ ] 无双向所有权环，reference 不回指自身 SKILL。`scan.py --section xref` 命中已复核。
- [ ] 执行 skill 的项目规范只用 canonical 条件句。
- [ ] 场景规则用 `paths`，提交、凭据、发版、安全保持常驻。
- [ ] 改了载体结构后跑 `/better-harness:harness-optimize` 的载体卫生扫描与 `/better-project:project-sync` 对账。
