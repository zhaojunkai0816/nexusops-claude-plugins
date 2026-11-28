# 规范标准与三层渐进加载

> Skill 规范是**两层**，别混为一谈：
>
> 1. **Agent Skills 开放规范**（agentskills.io，2025-12 由 Anthropic 开放、33+ Agent 产品采纳：Claude Code、OpenAI Codex、GitHub Copilot、Cursor、Gemini CLI、Kiro…）——跨 Agent 的可移植基线。
> 2. **Claude Code 扩展**——Claude Code 在开放规范之上加的私有能力（调用控制、subagent 执行、动态上下文注入等）。

> 处理原则：**写作基线取交集（就低兼容），平台增强按需叠加**。Claude Code 侧细节的真相源是官方文档快照 [claude-code-skills-official.md](claude-code-skills-official.md)，本文只给对照与推论。

## 一、最小形态与目录结构

一个 Skill 最少只需要一个文件：

```
skill-name/
├── SKILL.md          # 必需：YAML 元数据 + Markdown 指令
├── scripts/          # 可选：可执行脚本
├── references/       # 可选：按需加载的参考文档
└── assets/           # 可选：模板、资源文件
```

各目录定位：

| 目录 | 放什么 | 要求 |
| --- | --- | --- |
| `scripts/` | AI 可直接运行的可执行代码（Python/Bash/JS 常见） | 自包含或明确说明依赖；有用的错误提示；妥善处理边界情况 |
| `references/` | 按需读取的补充文档（详细技术参考、模板格式、领域文档） | **每个文件保持聚焦**——AI 按需加载，文件越小消耗上下文越少 |
| `assets/` | 静态资源：模板、图片、数据文件（查找表/Schema） | 不进上下文，被指令引用时使用 |

Claude Code 里 skill 的存放位置决定可见范围：企业（托管设置）＞个人 `~/.claude/skills/`＞项目 `.claude/skills/`；插件 skill 走 `插件名:skill名` 命名空间不与其他级别冲突；嵌套 `.claude/skills/`（monorepo 子包）按目录限定名生效。细节查官方快照「Skills 的位置」一节。

## 二、frontmatter：两层字段对照

SKILL.md = YAML frontmatter（元数据）+ Markdown body（指令正文）。

### 基线字段（两层都有，按较严约束写）

| 字段 | 开放规范 | Claude Code | 写作基线（取低） |
| --- | --- | --- | --- |
| `name` | **必填**；1-64 字符；仅小写字母/数字/连字符；不以连字符开头结尾、无连续连字符；**必须与父目录名一致** | 可选；仅 skill 列表显示名，命令名来自目录/插件命名空间 | **按开放规范写**：小写连字符且 = 目录名——两边行为一致，且是跨 Agent 分发的通行证 |
| `description` | **必填**；1-1024 字符；含帮助 AI 识别任务的关键词 | 推荐；与 `when_to_use` 合计在 skill 列表截断为 **1,536 字符** | ≤**1024** 字符；关键用例前置（截断砍尾） |
| `license` | 可选；许可证名或文件引用 | 不识别（忽略） | 分发时写 |
| `compatibility` | 可选；≤500 字符环境要求 | 不识别（忽略） | 跨工具分发时写 |
| `metadata` | 可选；自定义键值对 | 不识别（忽略） | 按需 |
| `allowed-tools` | 可选；空格分隔（实验性） | 可选；活动时**预授权**工具（不限制可用工具集） | Claude Code 语义更完整，按其文档写 |

```
正例：name: pdf-processing / data-analysis / code-review
反例：name: PDF-Processing（大写）/ -pdf（连字符开头）/ pdf--processing（连续连字符）
```

```
正例：description: Extracts text and tables from PDF files, fills PDF forms, and
   merges multiple PDFs. Use when working with PDF documents or when the user
   mentions PDFs, forms, or document extraction.
反例：description: Helps with PDFs.
```

### Claude Code 扩展字段（仅 Claude Code 生效；开放规范侧被忽略，不报错）

| 字段 | 作用 |
| --- | --- |
| `when_to_use` | 触发场景补充说明，附加到 description、共享 1,536 截断 |
| `argument-hint` / `arguments` | 自动完成参数提示 / 正文 `$name` 命名参数 |
| `disable-model-invocation: true` | 禁 Claude 自动触发（只剩用户 `/` 调用，**描述也不进上下文**） |
| `user-invocable: false` | 从 `/` 菜单隐藏（只剩 Claude 自动加载） |
| `disallowed-tools` | 活动期间从工具池移除指定工具（下一条消息即清除） |
| `model` / `effort` | 活动期间覆盖模型 / 推理力度 |
| `context: fork` + `agent` | 在分叉 subagent 里运行（skill 内容成为其提示，无对话历史） |
| `hooks` / `paths` / `shell` | skill 生命周期 hooks / 按 glob 限定激活文件 / Windows PowerShell |

**扩展字段的使用纪律**：开放规范对未知字段是忽略不是报错，所以叠加扩展字段**不破坏可移植性**；但**核心行为不能依赖它们承载**——跨工具分发时这些字段不生效，行为就缺一角。扩展字段只做体验优化（藏菜单、预授权、隔离执行）；行为本体（做什么、何时做、怎么做）必须在 name+description+正文里自足。

**`argument-hint` 写作约定**：调用形态是「命令 + 一段自由描述」，不是「命令 + 开关」。hint 只写「后边跟一段什么描述」的人话示例（如 `"<需求描述，如：做认证管理，覆盖登录/个人资料>"`），**不写** `--flag` 语法、字段枚举、模式列表；选项由模型分析现状后经 AskUserQuestion 问（单次最多 4 题，超了分多次问）。`arguments` 命名参数不使用。

### 调用控制矩阵（Claude Code）

| Frontmatter | 用户可调 | Claude 可调 | 描述进上下文 |
| --- | :-: | :-: | --- |
| （默认） | 是 | 是 | 始终在，调用时加载全文 |
| `disable-model-invocation: true` | 是 | 否 | **不进**（Claude 根本不知道它存在） |
| `user-invocable: false` | 否 | 是 | 始终在，调用时加载全文 |

配套：`skillOverrides`（settings 层改可见性，on / name-only / user-invocable-only / off）、`Skill(...)` 权限规则可允许/拒绝特定 skill 的程序调用。

## 三、文件引用规范

- 引用一律用**相对 skill 根目录的路径**：`references/REFERENCE.md`、`scripts/extract.py`。
- **保持一层深度**，避免深层嵌套引用链——每多一层，agent 跟丢的概率翻倍。
- Claude Code 下引用捆绑脚本用 `${CLAUDE_SKILL_DIR}`（skill 目录）/ `${CLAUDE_PROJECT_DIR}`（项目根）替换变量，免受安装位置影响。

## 四、三层渐进式加载

开放规范最核心的设计，借鉴 UI/UX 渐进式信息披露：

| 层级 | 加载内容 | 加载时机 | Token 成本 |
| --- | --- | --- | --- |
| L1 目录层 | name + description | 会话启动（常驻） | 每 skill ~50-100 tokens |
| L2 指令层 | 完整 SKILL.md body | skill 被激活时 | 建议 <5000 tokens（正文 ≤500 行） |
| L3 资源层 | scripts/、references/、assets/ | 指令引用时按需 | 视文件大小 |

关键价值：装 20 个 skill，初始加载仅 1000-2000 tokens；相比单体式提示词，上下文使用量减少约 90%。

### Claude Code 侧的工程细节（官方快照核实）

- **描述列表有预算**：总预算 ≈ 模型上下文窗口的 1%（`skillListingBudgetFraction` 可调），每条 name+description(+when_to_use) 截断 1,536 字符。**超出预算从调用最少的 skill 开始裁描述**——所以关键用例必须前置，`/doctor` 可查列表上下文成本。
- **内容常驻会话**：调用后正文作为单条消息留存整场会话，不重读文件——skill 要写**常设指令**而非一次性步骤。
- **压缩有保留机制**：自动压缩后重挂最近调用的 skill（每个保留前 5,000 tokens，合计 25,000 预算，最近优先）——skill 过大时老调用会被压缩裁掉。
- **frontmatter 写错静默降级**：YAML 格式错时 Claude Code 照常加载正文但元数据为空——`/名字` 还能用，Claude 却没有 description 可匹配（永不自动触发）。`--debug` 可见解析错误。

### 设计推论（写 skill 时照此自查）

1. **L1 拳头**：name+description 是 skill 在 agent 眼里的全部第一印象。description 触发词不全 → 永远不被想到；触发面过宽 → 到处误触发（用 should-trigger / should-not-trigger 查询集测，不在描述里写归属路由）。先打磨 description，再写正文。
2. **L2 上限**：正文 ≤500 行 / <5000 tokens。超了往 references 拆——不是删知识，是分层。
3. **L3 要指路**：SKILL.md 引用资源文件时**写明何时读**，否则 agent 不知道该不该加载。好写法：「当 API 返回非 200 时，读取 references/api-errors.md」。反面：通篇罗列 references 列表却不给时机，agent 要么全读（浪费上下文）要么不读（知识白放）。
4. **references 小而聚焦**：一个文件讲一件事。AI 是按需整文件加载的——混装大文件 = 每次都为不需要的部分付 token。
5. **scripts 优先于指令**：能用确定性脚本做的（解析、生成、校验），写成脚本调用，比用自然语言让 agent「照步骤模拟」更稳、更省 token。
