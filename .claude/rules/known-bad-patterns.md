# 插件反模式红线（known-bad-patterns）

> 常驻红线层（会话自动加载）：只放判定句与指针，目标 ≤130 行。完整判例（反例 → 为什么错 → 正例 → 边界）在 [`.claude/pitfalls/plugin-authoring-pitfalls.md`](../pitfalls/plugin-authoring-pitfalls.md)（不自动加载）；方法论在 `component-authoring` 三个 skill 与官方 `plugin-dev`。Hook 专属反模式（H01–H30）在 [`.claude/pitfalls/hooks-pitfalls.md`](../pitfalls/hooks-pitfalls.md)。条目编号稳定，跨文件按「反模式 N」引用。

## 一、通用方法论 skill 自包含（P0）

通用方法论 skill 不读项目本地 `.claude/rules/`，项目专属靠 agent 运行时 Grep 代码。例外：agile-dev 编排入口可读项目 rules 拿机制实例化（存在则读、缺失标待确认、不阻塞）。引用方向单向 agent → skill，用完整 `插件名:skill名`，已收录同源用自家版。

## 二、不硬编码具体项目业务名（P0）

需求标识从 `$ARGUMENTS` / `args` 传入；agent 只给方法论框架，项目需求源运行时 Grep。

## 三、同名 agent 跨插件靠命名空间共存（P1）

`agile-dev:code-reviewer` 与 `feature-dev:code-reviewer` 不冲突，别把「删一个」当解冲突手段。

## 四、交付链用入口编排，不用 workflow 脚本（P0）

主会话调 Agent 工具按复杂度动态调度、门控失败当场返工；入口形态见 [`plugin-authoring.md`](plugin-authoring.md)。

## 五、skill description 必须有触发词（P0）

写用户会自然说的关键词；写法见 `component-authoring:component-design`「二、description」。

## 六、SKILL.md 不宜过长（P1）

目标 <500 行；超出把条件性细节移 references，拆分判据见 `component-authoring:component-design`「四、结构与引用」。

## 七、hook 脚本静默、不阻塞 Claude（P0）

失败 / 诊断一律静默 exit 0，不弹 stderr、不阻塞；实现见 [`plugin-authoring.md`](plugin-authoring.md) 失败静默节。

## 八、description 只写正向触发（P0）

不写否定边界与归属路由；跨引用只允许顺序前置与必须换入口的语义区分；判据见 `component-authoring:component-design`「二、description」。

## 九、反模式/规范条目分级（P1）

字符级 / 结构级事实一律 ERROR 拦截；语感标准 WARN 或不机检。误报用作用域与语义解析解决，不靠降档。

## 十、产文档引用项目内文件用可跳转相对链接（P0）

仓库内已存在文件一律 markdown 相对链接，禁绝对路径；行内代码只给标识符 / 命令 / 目录。机检 `docs-file-link`。

## 十一、新 skill 落地要接线（P0）

生产端进角色 agent 装配清单，审查端进审查门对照；中继 ≤ 一跳，工具 / 直驱型不接。判据：交付链角色干活时需要这份纪律吗？

## 十二、插件文案不写项目来源归属（P0）

「提炼自 XX」整句删，不写项目文档锚点、不绑项目专属库名；外部借鉴只放插件 README。

## 十三、可执行脚本落 scripts/（P0）

文档只写调用 + 出参 + 退出码；模板即产物豁免；收录插件禁改。语言与跨平台约束见 [`script-conventions.md`](script-conventions.md)。

## 十四、必读内容不拆 reference（P1）

拆分依据是条件性不是行数；核心判据、阈值、模板留正文，reference 只在决策点给加载触发。机检 `repo-skill-reference-linked`。

## 十五、正文不写死环境专属命令流水线（P1）

方法论留正文，可变参数进 `scripts/`；文档只写调用 + 出参 + 退出码。

## 十六、目录结构跟随生态/框架约定（P0）

Vue `views/`、React `pages/`、Umi / Next / Nuxt 路由目录；页面域私有代码就近，≥2 业务域共用才提顶层；不硬推自造体系。

## 十七、文档索引层不堆料（P0）

description 一句话（≤150 字）；表格只做索引、单格 ≤1 句；明细沉插件 README；插件 README 不链其他插件文件。

## 十八、插件内容只放执行事实（P0）

无「暂缓 / 待定 / 预研」表述；讨论与迁移路线落 `docs/topics/`，插件与 docs 不互相引用。

## 十九、skill description 短、祈使、正向触发在前（P0）

只写触发不写工作流总结；1–1024 字符（+ `when_to_use` 合计 1536 截断），触发短语 ≤10、关键词 ≤8。判据见 `component-authoring:component-design`「二、description」。

## 二十、正文可读性与结构化（P0）

单块 ≤500 字；标题用名词短语、不跳级；按语义拆合，不为过检拆碎；表格单格只装短语；排版四律：破折号焊接分句 = 0、粗体 ≤10 处/百正文行、命令进代码块、表格单格只装短语。判据见 `writing-style:operational-writing`，阈值以机检脚本为准。

## 二十一、command 正文不写跨入口边界矩阵（P0）

正文只留「不在本命令做 X → `/plugin:cmd`」重定向；分工写 description 一句 + 插件 README。机检 `repo-command-boundary-matrix`。

## 二十二、reference 按消费者拆分（P1）

一份 reference 服务 ≥3 种互不相干工作流就按消费者拆文件；跨文件引用写文件名 + 节名。判据见 `component-authoring:component-design`「四、结构与引用」。

## 二十三、配置 schema 只写一处（P0）

同一字段表出现两处即漂移源；唯一载体与读取约定见 [`plugin-config.md`](plugin-config.md)。

## 二十四、用户可见文本说人话（P0）

结论先行、下一步在后；禁裸内部代号；评审枚举翻成人话；报告先写 3–5 行人话摘要。规范见 [`docs/topics/20261120-user-facing-text.md`](../../docs/topics/20261120-user-facing-text.md)。

## 二十五、上下文载体卫生（P0）

同一事实同一加载域只留一份（AGENTS / rules / pitfalls / docs / skill / README）；常驻层只放判定；checklist 只留产物验证或纪律收尾；跨域副本首行写投影。判据见 `harness:project-harness` 所在插件的 `references/loading-model.md`。

## 二十六、living 文档只写现状（P0）

删 / 迁对象时引用句一并删光，不写「已退役 / 已迁移 /（原 X）」；判据见 [`decision-hygiene.md`](decision-hygiene.md)。

## 二十七、AI 读物禁视觉符号（P0）

skill / agent / command 正文禁 emoji 与 `✅ ❌ ⚠ ✓ ✗` 当逻辑指令；用「正例 / 反例」「第 N 步」「禁」字句。机检 `prose-style-check.py`。

## 二十八、手动 command 不带 disable-model-invocation（P0）

官方称只禁模型调用，v2.1.332 实测连用户 `/` 菜单一并藏掉；手动入口一律不带。

## 二十九、skill 内容压缩与引用（P0/P1）

压缩三层：删掉后模型仍做对且非团队硬门的通识删；模型知道但压力下会跳的纪律压成一句祈使句并留后果；团队裁定、非显然判断、选型陷阱留。骨架只留最小团队形，模板与后果句不删；合并轴是「每次写都用吗 + 触发词是否与 hub 竞争」，不按行数合并。引用只允许决策点加载、顺序交接、边界排除；禁裸「见 X」、禁 reference 回指自身 SKILL.md、拷贝件自包含。操作手册口吻，能调 CLI 就不手写格式。完整判例见 pitfalls 二十九。

---

**完整判例**：[`.claude/pitfalls/plugin-authoring-pitfalls.md`](../pitfalls/plugin-authoring-pitfalls.md) —— 每条的反例 / 为什么错 / 正例 / 边界成对给出；改具体条目前必读。
