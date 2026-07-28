# 待办：java-coding 插件 skill 完善（skill-judge 评估后）

> 用 `.claude/skills/skill-judge`（8 维 120 分）评估 java-coding 的 3 个 skill 后的改进清单。
> 评估结论：**内容是专家级（Knowledge Delta 都不错），包装层有系统性问题**——去项目化尾巴 + 死链 + 体量。修包装不重写内容。
> 相关：清项目本地 rules 引用见 [[todo-clean-skill-local-rules]]（java-coding-method 在该清单 4 处）。

## 评估得分

| Skill | 行数 | E:A:R | Total | % | Grade | 最致命问题 |
| --- | --- | --- | --- | --- | --- | --- |
| java-coding-method | 66 | 70:28:2 | 79/120 | 66% | D | description 末尾读项目本地 `.claude/rules/java-*.md`（违 known-bad-patterns §一） |
| java-validation | 122 | 75:22:3 | 97/120 | 81% | B | 3 处死链（指向不在本 skill 的文件） |
| java-logging | 225 | 72:25:3 | 97/120 | 81% | B | 死链 + 225 行偏长 + 通用化兜底括号啰嗦 |

## 一、改名：java-coding-method → java-coding-style（P0）

`java-coding-method` 名字与内容（方法论+DDD+Gate+踩坑）不太贴，改名 `java-coding-style`（用户决定）。
新名全仓库**无冲突**（已 grep 确认）。目录改名 + 8 处引用同步：

- [ ] 目录改名：`plugins/java-coding/skills/java-coding-method/` → `java-coding-style/`
- [ ] SKILL.md frontmatter `name: java-coding-method` → `java-coding-style`
- [ ] SKILL.md 一级标题 `# java-coding-method —— ...` → `# java-coding-style —— ...`
- [ ] `README.md:20` 插件列表里的 `java-coding-method` → `java-coding-style`
- [ ] `plugins/feature-e2e-dev/workflows/feature-e2e-dev.mjs:191` tech-lead 段 `java-coding:java-coding-method` → `java-coding:java-coding-style`
- [ ] `plugins/feature-e2e-dev/workflows/feature-e2e-dev.mjs:256` backend-developer 段 `java-coding:java-coding-method` → `java-coding:java-coding-style`
- [ ] `plugins/feature-e2e-dev/agents/backend-developer.md:29` 引用 + 描述
- [ ] `plugins/feature-e2e-dev/agents/tech-lead.md:29` 引用 + 描述
- [ ] `plugins/feature-e2e-dev/commands/feature-e2e-dev.md:60` 示例引用
- [ ] `.claude/plans/feature-e2e-dev-refactor.md:155`（plan 文件，可选同步）

> marketplace.json / plugin.json 里只有插件名 `java-coding`，无 skill 名，**不用改**。

## 二、去项目化尾巴（P0，违 known-bad-patterns §一红线）

`java-coding-style`（原 java-coding-method）skill 仍读项目本地 `.claude/rules/`，与该插件自己的 agent（已改引用 skill）不一致——feature-e2e-dev 调它时会被误导（见 [[todo-clean-skill-local-rules]]）。

- [ ] description 末尾「规则细节读项目本地 .claude/rules/java-*.md」→ 删，只留方法论 + 触发词（分批编码/Gate/DDD 分层/base 依赖/jakarta 迁移）
- [ ] 「何时读规则文件」段（line 57-66）自相矛盾：既说查本 skill ref/同插件 skill（自包含），又说读项目本地 `.claude/rules/java-error-response-convention.md`（若有先确认存在再读缺失跳过不凭记忆）—— 后者正是 known-bad-patterns §一反例原文，删掉改写「错误响应见项目全局异常处理器现状，agent 运行时 Grep 查」
- [ ] description 补触发词：「当后端 Java 编码需要方法论指引时使用」太泛 → 加「DDD 分层、分批编码、Gate1-3、base 依赖、jakarta 迁移、踩坑返工」

## 三、修死链（P1）

`java-validation` / `java-logging` 的 markdown 相对链接指向的文件**不在本 skill 目录**：
- `java-error-response-convention.md` → 在 ainmm 插件 references/（且是项目特化规则，公共插件本就不该硬链）
- `known-bad-patterns.md` → 在 ainmm 插件 references/
- `java-code-style.md` → 在 java-coding-style/references/（改名后目录）

死链处：java-validation line 9/88；java-logging line 9/110/161。

- [ ] 改跨插件命名空间引用：去 markdown 链接，正文写「详见 `ainmm:project-rules` 的 references/known-bad-patterns」「错误响应见项目全局异常处理器现状（Grep 查）」「命名注释见 `java-coding:java-coding-style` 的 references/java-code-style」。不自建副本（符合 skill 自包含 + 跨插件复用原则，避 known-bad-patterns「信息只存一处」）
- [ ] java-coding-style SKILL.md 内部对 java-code-style.md 的引用：改名后用相对路径 `references/java-code-style.md` 仍有效，确认不断

## 四、体量精简（P2）

- [ ] java-logging 225 行偏长：「九、特殊场景」「十、生产配置约定」拆 `references/`，SKILL.md 留核心（分级 + 占位符 + TraceId + 红线）
- [ ] java-logging 通用化兜底括号啰嗦：「（示例，项目若有对应实现则用；无则按通用方式手写…）」line 27/34/41/48/55/108/109/110/119/139 等重复 10+ 次 → 统一句「以下类名为 nexusops 实现，其他项目按等价基建替换」放开头，正文不再逐处括号
- [ ] 改完用 skill-judge 复评，目标三个都上 B+/A

## 顺序建议

1. 先改名（一）—— 目录改名后引用全量替换，避免改到一半目录名和引用错位
2. 再去项目化（二）—— 改 java-coding-style 的 description + 何时读规则段
3. 再修死链（三）—— java-validation / java-logging 的链接
4. 最后体量（四）—— java-logging 拆 reference / 精简括号
5. skill-judge 复评
