# 上下文分层与载体卫生

> 定位：项目 harness 的载体分层判据——同一条事实写到哪个载体、何时进入上下文、跨载体副本怎么处理。

> 适用：AGENTS.md / `.claude/rules/` / skills / commands / agents / docs / pitfalls / memory / README。

> 机制来源：Claude Code 官方文档快照 [memory.md](../../../../docs/references/claude/memory.md)、[features-overview.md](../../../../docs/references/claude/features-overview.md)、[sub-agents.md](../../../../docs/references/claude/sub-agents.md)。

## 一、加载机制

| 载体 | 何时进上下文 | 进入内容 | 备注 |
| --- | --- | --- | --- |
| `AGENTS.md` / `CLAUDE.md` | 每会话启动 | 全文 | 工作目录及以上；子目录按需；两者并存时按设置抢占 |
| rules（无 `paths`） | 每会话启动 | 全文 | 与 `CLAUDE.md` 同优先级 |
| rules（有 `paths`） | Read / Write / Edit 命中匹配文件时 | 全文 | 启动不加载；`cat` / `head` 等算读取的 Bash 也触发 |
| skill | 每请求名字 + `description`；调用或相关时正文 | 描述常驻，正文与 reference 按需 | `description` 占 1% 列表预算 |
| subagent | 列表含 `description`；spawn 时系统提示 | 描述常驻，系统提示按需 | 自定义 agent 继承 AGENTS + rules；Explore / Plan 不继承 |
| command | 用户 `/` 触发时 | 正文 | 不自动进上下文 |
| `docs/`、`.claude/pitfalls/` | 被 Read 时 | 全文 | 默认零成本 |
| memory | 每会话 | 索引前 200 行 / 25KB | 正文按需 |
| hooks | 不进上下文 | 零 | 零成本 |

要点：

- 非 Claude 工具（Codex / Cursor / ZCode）读 `AGENTS.md`，不读 `.claude/rules/`。
- 自定义 subagent 继承 AGENTS + rules；`omitClaudeMd` 可关闭继承。
- `@path` 导入在启动时展开，分文件不省常驻成本。

## 二、判重单位：加载域

同一事实是否重复，看它是否同时进入同一个上下文，而不是看它在仓库里出现几次。

| 域 | 谁看 | 同时能看到什么 |
| --- | --- | --- |
| A 主会话常驻 | 主会话模型 | AGENTS + 无 paths 的 rules + memory 索引 + skill / agent 描述 |
| B 主会话按需 | 主会话模型 | skill 正文、command 正文、pitfalls、docs |
| C 子代理 | 子代理 | 自定义 agent 继承 A；Explore / Plan 不继承 |
| D 消费项目 | 消费项目模型 | 插件内 SKILL / command / agent + 该项目自己的 AGENTS / rules |
| E 人类 | 人 | README / docs / ADR |
| F 工具脚本 | CLI / hook | 机读配置，不经过模型 |

判据：同一域内只留一份；跨域副本必须声明正典与投影关系。

## 三、五类「重复」

1. **同域复述**：AGENTS 与 rules、rules 与 rules 写同一事实。两处同时进上下文，冲突时模型任选一条。处理：删一份，另一份改指针。
2. **索引 + 判例**：rules 留一句判定，pitfalls 放完整反例。合法渐进披露，前提是判例文件不自动加载。
3. **分发投影**：仓库内容与插件 README / SKILL 面向消费项目。消费项目看不到本仓文件，物理上无法共享。合法，但必须声明正典。
4. **生产者知识与执行者指令**：生成器知道「规范写到哪」是输出契约；执行 skill 写「项目规范在哪」才是运行指令。两者不是一回事。
5. **同主题不同内容**：rules 写做什么、docs 写为什么、pitfalls 写错在哪。删掉任一份都会缺东西，合法。

写第二遍之前问：删掉这份副本，谁缺什么？答不出来就是重复；答得出来但两处在同一域，就改成指针。

## 四、内容分层矩阵

| 内容性质 | 唯一载体 | 加载时机 | 写法约束 |
| --- | --- | --- | --- |
| 地图、不可推导的稳定事实 | `AGENTS.md` | 每会话 | 一行一条，不复述约束条文 |
| 全局硬判定 | rules（无 `paths`） | 每会话 | 一句一判，同一条只出现一次 |
| 场景判定 | rules（有 `paths`） | 命中文件时 | 只承接编写期或场景期约束 |
| 方法论 | skill 正文 / references | 调用时 | 只写流程，不抄项目规范 |
| 手动入口流程 | command 正文 | `/` 触发时 | 只写本命令 |
| 完整判例 | pitfalls | Read 时 | rules 只留一行指针 |
| 为什么 / 备选 / 历史 | ADR（`docs/decisions/`） | Read 时 | 常驻层只留一行指针 |
| 参考资料 | `docs/references/` | Read 时 | 不复制结论 |
| 过程状态 | todo / reports / handoff | 不进上下文 | 不进任何知识载体 |
| 消费方用法 | 插件 README / SKILL / command | 消费项目按需 | 声明正典，不复述仓库内部机制 |
| 机器可判规则 | CLI / hook | 零上下文 | 能用机检就不要只写文字 |

## 五、跨域副本：投影声明

无法共享的跨域副本，首行写投影声明：

```markdown
> 投影：canonical=<相对路径>；只改正典，本处随同步更新。
```

规则：

- 只复制消费方无法到达的最小集，禁止整篇搬运。
- 漂移时先改正典，再同步投影，不做「两边对得上」式双向维护。
- 同一份投影出现在三处以上时，改为生成或指针，不手工维护三份。

## 六、执行 skill 的项目规范指针

执行 skill 需要项目特有数据（真实 Gate 命令、目录名、编码约定）时，只写一次 canonical 条件句：

> 项目有 AGENTS.md / `.claude/rules/` 时按项目实例化约定执行（缺失按本方法论执行，不凭记忆、不阻塞）。

纪律：

- 不复述 rules 条目，不描述加载过程，不写路径噪音。
- 缺失时不阻塞、不凭记忆臆造、不擅自新建项目规范文件。
- 生成器写落点知识是输出契约，不属于运行指令；执行 skill 不照抄生成器的落点说明。

## 七、跨工具真值源

- `AGENTS.md` 是跨工具共享地图与必须跨工具生效的约束载体。
- `.claude/rules/` 是 Claude Code 自动加载层；其他工具按 AGENTS 索引按需读。
- 只在 Claude Code 生效的机制（skills、mod、hook 协议）留 rules，不进 AGENTS 正文。
- 消费项目没有插件仓库的 AGENTS / rules，插件内容必须自包含，跨域说明按第五节声明投影。

## 八、条件加载纪律

可加 `paths`：编写期或场景期约束，触发点是 Read / Write / Edit 某类文件，例如脚本规范、插件编写、模块专属规则。

必须常驻：提交、凭据、发版、安全、评审门禁，以及需要脱离文件操作回答的约定。

加 `paths` 前自检：规则缺席时会不会导致错误动作？会，就不加。条件规则在 AGENTS 索引留一行，保证可发现。

## 九、写前四问与验收

写前四问：

1. 谁读：主会话、子代理、消费项目、人、工具？
2. 何时读：每会话、命中文件、按需查询？
3. 删掉这份副本，谁缺什么？
4. 这个事实是否已有载体？

验收四测：

1. **成本**：`/context` 或 `harness-hygiene.py` 的常驻预算指标。
2. **到达**：只看常驻层，能否回答并定位到正确载体。
3. **漂移**：改一次事实需要改几处，目标为 1。
4. **机检**：`harness-hygiene.py` 与 `repo-lint` 的相关规则零命中。

## 十、Checklist

- [ ] 同一条事实在同一加载域只出现一次，其余位置是指针。
- [ ] 每会话层只放判定与地图，判例、why、长尾下沉。
- [ ] 跨域副本有投影声明，正典唯一。
- [ ] 执行 skill 的项目规范只用 canonical 条件句。
- [ ] 场景规则用 `paths`，提交 / 凭据 / 发版 / 安全保持常驻。
- [ ] 改了载体结构后跑 `/ainmm:eval` 的载体卫生扫描与 `/ainmm:update` 对账。
