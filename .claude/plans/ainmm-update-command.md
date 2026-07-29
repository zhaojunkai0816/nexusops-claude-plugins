# ainmm 重构:2 command + 1 三合一 skill

## 背景

ainmm 现有 4 个 skill(init/assess/evolve/project-rules)。用户决策:

1. **`init` 不该是 skill**:扫项目→生成骨架的一次性动作 → 改 command。且**职责扩充**:不只建上下文骨架(AGENTS.md/docs/MEMORY.md),还要**探索代码库提取填实机制 rules**(verification-gates/collaboration-contract/known-bad-patterns/memory-convention/versioning),不是复制占位符空模板。
2. **缺增量同步命令** → 新增 `update` command,演进后同步漂移的上下文+机制 rules+插件 reference。
3. **不需要 4 个 skill,只要 1 个**:assess/evolve/project-rules 三合一成 1 个 skill(`ainmm:method`),加载即全含,Claude 按用户意图自选(评估/提升/查规范),`user-invocable: false`(方法论类藏菜单自动加载)。

**核心定位**:ainmm = 帮项目建 AI Native 机制脚手架。机制两层:上下文骨架 + 协作机制 rules。init 建填实版,update 同步演进。

**`init`↔`update` 跟 `code-review-graph:setup`↔`:update` 同构**(首次全量 vs 增量幂等)→ 两个都 command。

## 最终结构

```
plugins/ainmm/
├── .claude-plugin/plugin.json
├── README.md
├── commands/
│   ├── init.md                      # 扫项目建上下文骨架 + 探索代码库填实机制 rules
│   ├── update.md                    # 增量同步漂移(上下文+rules+插件ref)
│   └── references/
│       ├── context-template.md      # (从 skills/init/references/ 移入)AGENTS.md/docs/MEMORY.md 模板
│       └── update-checklist.md      # (新建)update 各类判定标准
└── skills/
    └── method/                       # 三合一(assess+evolve+project-rules)
        ├── SKILL.md                  # 加载即全含,Claude 自选;user-invocable: false
        └── references/               # 合并三 skill 的全部 reference
            # assess 的 4 个
            ├── process-areas.md
            ├── ml-definitions.md
            ├── scoring-rubric.md
            ├── level-thresholds.md
            # evolve 的 1 个
            ├── paths.md
            # project-rules 的 5 个
            ├── collaboration-contract.md
            ├── verification-gates.md
            ├── known-bad-patterns.md
            ├── memory-convention.md
            └── versioning.md
```

删:`skills/init/`、`skills/assess/`、`skills/evolve/`、`skills/project-rules/` 四个旧 skill 目录(SKILL.md 删,references 移到 `skills/method/references/)。

## 三类文件区分(不互搬,避免反模式一)

| 类别 | 位置 | 性质 | 谁填实 | update 维护 |
| --- | --- | --- | --- | --- |
| **消费者项目上下文** | 项目根 AGENTS.md/MEMORY.md/docs | 项目自己真实在用 | init 建骨架,项目/AI 填 | 漂移检测+修正 |
| **消费者项目机制 rules** | 项目 .claude/rules/(5 个机制文件) | 项目自己真实在用 | init **探索代码库提取填实**,演进继续填 | 过时检测,只标不改内容 |
| **ainmm 插件自带 reference** | skills/method/references/ | 跨项目方法论骨架+常见技术栈范例 | 插件维护,通用 | 一致性自动修+语义只标记 |

**红线**:插件 reference 不复制全文当项目 rules;init 以插件 reference 方法论骨架为底**探索项目代码库提取填实**(命令/类名/陷阱按真实技术栈),扫不到才留占位符;项目 rules 不被 update 自动改语义。

## 顺带修正:插件 reference 去项目专属化

现状插件 reference 混了 nexusops 项目专属内容(违反反模式一/二):
- `known-bad-patterns.md` 写了 `nexusops-base` 模块名、具体子模块(core/web/security)。
- `versioning.md` 写了 `0.0.1-SNAPSHOT`、"永远不突破 1.0.0"、`<项目-base-X.version>` 项目属性名。

重构时把这些**泛化为通用占位**(`<项目 base 模块名>`/`<项目当前版本>`/`<项目-base-X.version 属性名>`),保留方法论骨架。具体 Java/React/pytest 技术栈范例保留(定位为常见技术栈范例,项目取用改造),但项目专属标识符泛化。

## 设计

### 1. `init` skill → command(扩充:建上下文 + 探索填实机制 rules)

新建 `commands/init.md`:
- 沿用现 SKILL.md 流程(扫项目→生成 AGENTS.md/docs/MEMORY.md,已有不覆盖,`--force` 重生成)。
- **新增第 5.5 步:探索代码库生成填实机制 rules**——若项目 `.claude/rules/` 缺以下文件,**扫项目代码提取真实信息填实**(同 AGENTS.md 逻辑:扫真实技术栈/命令/约定,不臆造、不留空占位,扫不到才留 `<按项目实际填>`):
  - `verification-gates.md`——扫 pom.xml/package.json/Taskfile/Makefile/pytest 配置提取真实构建/测试命令;扫 deploy 脚本提取端口/网关;Gate1-4 骨架保留,命令栏填项目真实命令。
  - `known-bad-patterns.md`——按检测到的技术栈从插件 reference 范例取对应陷阱 + Grep 代码验证项目专属类/包名(检测 Spring Boot 3→javax→jakarta;MyBatis-Plus→saveOrUpdate 禁用 + NOT_NULL 清空坑;antd/Tailwind→原生色阶禁用);只写项目实际会踩的,非该栈不写;`❌→✅→为什么` 结构。
  - `collaboration-contract.md`——纯方法论(契约四件套/置信度路由/8 阶段 SOP/偏航检测),不绑技术栈,以插件 reference 为底生成。
  - `memory-convention.md`——纯约定(项目内 `.claude/memory/` + 根 `MEMORY.md` 索引),直接生成。
  - `versioning.md`——纯方法论(SemVer),直接生成;扫到现有版本号(pom.xml `<version>`)写入当前版本基线。
- **已有则跳过**(`--force` 才重生成)。
- 提示:"机制 rules 已结合项目技术栈生成,请复核;后续用 `/ainmm:update` 同步。"
- `allowed-tools`: `Read, Glob, Grep, Bash, Write, Edit`。
- `argument-hint`: `[--force]`。

`references/context-template.md` 从 `skills/init/references/` 移到 `commands/references/`。

### 2. 新增 `update` command

新建 `commands/update.md`:
- `description` 含触发短语「更新上下文/同步 memory/整理 rules/更新 AGENTS.md CLAUDE.md/重组项目文档/整理插件 reference/上下文漂移/物料过时/重新组织」。
- `argument-hint`: `[--only memory|rules|docs|agents|claude|plugin-refs] [--dry-run]`。
- `allowed-tools`: `Read, Glob, Grep, Bash, Write, Edit`。
- 流程(<200 行,细节移 `references/update-checklist.md`):
  1. 加载 `references/update-checklist.md`。
  2. 扫漂移证据(`--only` 指定类,未指定全量):
     - **A 消费者上下文类**:memory(位置漂移/frontmatter/索引对账)、rules(过时检测靠 Grep,只标不改)、docs(项目自身文档,排除 .gitignore 第三方)、agents(AGENTS.md 与当前代码一致性)、claude(重复 AGENTS.md 则改指向)。
     - **B 插件 reference 类(plugin-refs)**:SKILL.md description/何时读 ref 与实际 ref 对账、ref 间交叉链接失效、README 表格过期、AINMM 出处统一、体量 >500 提示拆分;语义只列不改。
  3. 列漂移清单,`--dry-run` 只报告。
  4. 修正:消费者类(memory 补 frontmatter/修正索引/位置迁移;rules 只标;docs 补索引;agents 修正过时段;claude 建指向版);插件 ref 类(自动修机械项:失效链接/README 表/SKILL 对账;语义只列)。
  5. 输出改动清单 + 提示 `/ainmm:method`(评估)看成熟度变化。

### 3. 三合一 skill `method`

新建 `skills/method/SKILL.md`:
- `name: method`。
- `description`:含评估+提升+规范全部触发词「当用户要『评估 AI Native 成熟度/打分/定级/看短板/雷达图/提升成熟度/从 ML1 到 ML2/补短板/演进路径/协作流程/置信度路由/前置后置断言/SOP/memory 怎么存/版本号怎么升/Gate 验证门/known-bad-patterns/AI 易踩的坑』时使用」。
- `user-invocable: false`(方法论类藏菜单自动加载)。
- 正文:加载即全含,Claude 按用户意图自选三分支——
  - **评估分支**:扫仓库五维度打分 0-20 → ML1-ML5 等级 + 雷达图 + 短板 + 下一步(原 assess 内容)。落盘 `.claude/assess/ainmm-report.md`。
  - **提升分支**:基于评估结果给当前级→下一级路径(原 evolve 内容)。落盘 `.claude/assess/evolve-plan-<级>-to-<级>.md`。
  - **规范分支**:协作契约/memory/版本/Gate/known-bad-patterns 方法论(原 project-rules 内容)。
- 正文给 Claude 指令:识别用户意图(评估/提升/查规范)走对应分支,加载对应 reference。`<200 行`,细节全在 references。
- **references 合并**:把 assess(4)+evolve(1)+project-rules(5) 共 10 个 reference 全移到 `skills/method/references/`。SKILL.md 引用用相对路径(评估分支引用 scoring-rubric/level-thresholds/process-areas/ml-definitions;提升分支引用 paths/ml-definitions;规范分支引用 collaboration-contract/verification-gates/known-bad-patterns/memory-convention/versioning)。
- 合并时修正 reference 内部交叉链接(原 assess/evolve/project-rules 之间用 `../../` 跨 skill 引用,现同目录改 `./`)。

### 4. AGENTS.md / CLAUDE.md 分工(写进 update-checklist.md)

- `AGENTS.md`:通用项目上下文主体。
- `CLAUDE.md`:Claude 专属指令 + 一行引用 AGENTS.md。模板:

```markdown
# CLAUDE.md

本仓库通用上下文见 [AGENTS.md](AGENTS.md)(项目地图、技术栈、目录、约定、禁止事项)。
本文件只放 Claude Code 专属补充指令(若有),无则仅保留上面这一行。
```

### 5. 不动的东西

- 不改项目 `.claude/rules/` 内容(只检测过时标供人工确认)。
- 不改插件 reference 规范语义(只修机械一致性 + 去项目专属化泛化)。
- 不改源码;不删第三方 docs/;失败不阻塞。

## 涉及文件改动

| 动作 | 文件 |
| --- | --- |
| 删 | `skills/init/SKILL.md`、`skills/assess/SKILL.md`、`skills/evolve/SKILL.md`、`skills/project-rules/SKILL.md` |
| 移 | `skills/init/references/context-template.md` → `commands/references/context-template.md` |
| 移 | `skills/assess/references/*`(4) → `skills/method/references/` |
| 移 | `skills/evolve/references/*`(1) → `skills/method/references/` |
| 移 | `skills/project-rules/references/*`(5) → `skills/method/references/` |
| 改 | 移动的 references:内部跨 skill 交叉链接改同目录 `./`;去项目专属化(known-bad-patterns/versioning 泛化 nexusops 标识符) |
| (删空) | `skills/init/`、`skills/assess/`、`skills/evolve/`、`skills/project-rules/` 四个旧目录 |
| 新建 | `commands/init.md` |
| 新建 | `commands/update.md` |
| 新建 | `commands/references/update-checklist.md` |
| 新建 | `skills/method/SKILL.md`(三合一) |
| 改 | `plugins/ainmm/README.md`(结构改 2 command + 1 skill;说明 init 探索填实机制 rules) |
| 改 | `plugins/ainmm/.claude-plugin/plugin.json`(description 反映新结构) |
| 改 | `.claude-plugin/marketplace.json`(ainmm 项 description 同步 + version bump 0.1.0→0.2.0) |

## 验证

- `init.md`/`update.md` frontmatter 齐全(description 含触发词、argument-hint、allowed-tools)。
- `method/SKILL.md` frontmatter:`user-invocable: false`、description 含三分支全部触发词、<200 行。
- references 内部交叉链接全部改同目录 `./`,无 `../../` 跨 skill 残留。
- `update-checklist.md` 用相对链接引用,不复制全文(反模式六)。
- plugin.json 与 marketplace.json ainmm 项 name/version/description 逐字一致。
- README 反映 2 command + 1 skill 结构。
- 四个旧 skill 目录删干净无残留。
- init 探索填实机制 rules:5 个文件,非占位符空模板。
- reference 去项目专属化:known-bad-patterns/versioning 无 nexusops 标识符残留。

## 后续提示

改动 push 后告诉用户重启 Claude Code 生效。
