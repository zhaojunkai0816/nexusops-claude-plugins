---
description: AINMM 上下文初始化脚手架。Context Day 工程化落地——扫项目现状生成 ML1 起点上下文骨架（AGENTS.md ~100-200 行地图 + docs/ 目录 + MEMORY.md 空索引），探索代码库提取填实协作机制 rules（verification-gates/collaboration-contract/known-bad-patterns/memory-convention），并默认装观测基建（.claude/observation/ 采集 hook + settings.json 注册）。让 AI 认识项目、构建仓库即真相源。当用户要「初始化 AI Native 上下文/建 AGENTS.md/Context Day/项目上下文脚手架/让 AI 认识项目/建机制 rules/装观测 hook/ML1 起点」时使用。
argument-hint: "[--force]  # 已有 AGENTS.md/rules/observation 默认不覆盖，--force 强制重生成"
allowed-tools: Read, Glob, Grep, Bash, Write, Edit
---

# /ainmm:init —— AINMM 上下文初始化脚手架

Context Day 的工程化落地。扫项目现状，生成 AINMM ML1 起点所需的上下文骨架 + 协作机制 rules，让 AI 从"一无所知"到"认识项目"。借鉴 AINMM 框架。

## 执行流程

### 1. 读模板（先加载，不凭记忆）

读 [references/context-template.md](references/context-template.md) 拿 AGENTS.md / docs/README.md / MEMORY.md 骨架与生成判定。

### 2. 扫项目现状（收集证据，不臆造）

用 Glob/Grep/Read/Bash 扫：
- **技术栈**：`pom.xml`/`build.gradle`（Java 栈与版本）、`package.json`（前端框架与版本）、`go.mod`/`requirements.txt`/`pyproject.toml` 等（按项目实际）。
- **目录结构**：项目根关键目录 + 一句话用途（只列 AI 不知道会写错的，不面面俱到）。
- **已有文档**：项目根有无 `AGENTS.md`、`docs/`、`MEMORY.md`、`.claude/rules/`（逐文件查 4 个机制文件存不存在）。
- **本地开发/部署**：`deploy/` 脚本、`Taskfile.yml`/`Makefile`、README 里的起服务命令、端口、网关入口。
- **构建/测试命令**：从 pom.xml 的 `<module>`/`<modules>`、package.json `scripts`、Taskfile/Makefile、pytest 配置（`pyproject.toml`/`pytest.ini` 的 markers）提取真实命令。

### 3. 生成 AGENTS.md（~100-200 行，地图而非手册）

按 [context-template.md](references/context-template.md) 的骨架，用扫到的真实信息替换占位符：
- 项目概览/技术栈/目录结构/关键编码约定/本地开发/禁止事项/AI 能力边界。
- **占位符原则**：扫到的填实，扫不到的保留 `<按项目实际填>` 占位符，**不臆造**。
- **信息分级**：「AI 不知道就会写错」的放 AGENTS.md；「只是写不够好」的放 docs/ 链接。
- **禁止事项**：若项目已有 `.claude/rules/known-bad-patterns.md`（红线精选）或 `.claude/pitfalls/`（完整清单），**仅扫其存在性 + Read 提炼 rules 版前几条高频红线句**进 AGENTS.md「禁止事项」（只放提炼后的红线句，不复制全文、不改原文件、不读其规则内容作为通用知识——通用知识在 `ainmm:ainmm-norms` skill 里）。

**--force 判定**：若用户传 `--force` → 覆盖已有 AGENTS.md；否则已有 AGENTS.md 则跳过、只补缺失项（docs/ 骨架/MEMORY.md/机制 rules）。

### 4. 生成 docs/ 骨架 + 文档库结构索引

- 建 `docs/` 目录（若已有则跳过）+ `docs/README.md` 索引骨架（按模板）。
- 不强行往 docs/ 塞内容——它是给项目自己往里放设计文档的容器。
- **文档落点约定写进 AGENTS.md「目录结构」段**（见 [references/context-template.md](references/context-template.md)）：requirements/spec/architecture/backlog 各放什么 + 路径形态，几句话。不单开索引文件——文档库地图本就属于 AGENTS.md。没 `docs/` 则按规约骨架建空目录（requirements/spec/architecture/backlog 各一个 `.gitkeep`）。扫到的结构填实，扫不到的留 `<按项目实际填>`。

### 5. 生成 MEMORY.md（根，空索引）

- 项目根无 `MEMORY.md` 则建空索引骨架（按模板，全是注释占位）。
- 已有则不覆盖。
- 记忆正文存 `.claude/memory/<name>.md`，索引在根 `MEMORY.md`——存放约定详见 `ainmm:ainmm-norms` skill 的 references/memory-convention.md。

### 5.5 探索代码库生成机制 rules（填实，不复制占位符）

若项目 `.claude/rules/` 缺以下文件，**扫项目代码库提取真实信息生成填实版**（同 AGENTS.md 逻辑：扫真实技术栈/命令/约定填实，不臆造、不留空占位；扫不到的项才留 `<按项目实际填>`）。以 `ainmm:ainmm-norms` skill 的 references 对应文件为方法论骨架底，往里填项目实情：

- **`verification-gates.md`**：以 `ainmm:ainmm-norms` 的 references/verification-gates.md 为方法论骨架 + **对应栈插件的 Gate reference 为命令形态**（检测到 Java → `java:java-coding-style` 的 `references/java-gates.md`；前端 → `react:react-coding-method` 的 `references/react-gates.md`），再扫 pom.xml/package.json/Taskfile/Makefile/pytest 配置提取**项目真实命令**填进 Gate1-4（如 Maven → `mvn -pl <实际模块> -am compile`；pnpm → `pnpm type-check`；poetry pytest → `poetry run pytest -m <实际 marker>`）；扫 deploy 脚本提取端口/网关入口填进 Gate4。Gate 方法论骨架保留，命令栏填项目真实命令，扫不到的留 `<按项目实际填>`。
- **`versioning.md`**：以 `ainmm:ainmm-norms` 的 references/versioning.md 为方法论骨架（SemVer + 开发期 bump），填项目现状（当前版本号、模块结构、是否 0.y.z-SNAPSHOT 初始开发、各模块独立 bump 还是统一版本）。已有版本规范则跳过。
- **`.claude/rules/known-bad-patterns.md`（红线精选 + 索引，控制在 ~100 行内）**：本文件**会话自动加载**，只放「每栈 3-5 条最致命红线 + 指向完整清单的索引」，不放陷阱全集（全集占常驻上下文不划算）。结构：① 一句话说明「完整陷阱清单在 `.claude/pitfalls/<stack>-pitfalls.md`，编码/审查涉该栈时主动读」；② 按检测到的栈，每栈挑 3-5 条「不知道就会写错、且最常踩」的红线（从对应栈插件 pitfalls reference + 项目代码库提取，`❌ 错误 → ✅ 正确 → 为什么`）；③ commit/协作/workflow 通用陷阱同样挑高频几条（来源 `ainmm:ainmm-norms` 的 `references/general.md`）。项目专属红线前与用户确认（不臆造）。**详见 [references/pitfalls-layout.md](references/pitfalls-layout.md) 的三层结构约定。**
- **`.claude/pitfalls/<stack>-pitfalls.md`（完整陷阱清单，按需读，不自动加载）**：放`.claude/` 根下（**不放 `rules/`**——rules/ 全量自动加载，放那就失去瘦身意义）。按检测到的技术栈，每栈一个文件（`java-pitfalls.md` / `react-pitfalls.md` / `pytest-pitfalls.md` / `general-pitfalls.md`），内容是该栈**完整**陷阱清单：以对应栈插件 pitfalls reference（`java:java-coding-style` / `react:react-coding-method` / `pytest:api-test-method` 的 `references/*-pitfalls.md`）+ `ainmm:ainmm-norms` 的 `references/general.md` 为通用骨架，再**探索项目代码库发现项目专属陷阱**（Grep 项目真实的类/包/约定/踩坑，如项目特有分层依赖约束、专属工具类、已知债）填实。`❌ 错误 → ✅ 正确 → 为什么` 结构。**新增项目专属陷阱前与用户确认**。检测不到的栈不生成对应文件（不硬凑）。rules/known-bad-patterns.md 的索引指向这些文件。
- **`collaboration-contract.md`**：纯方法论（契约四件套/置信度路由/8 阶段 SOP/偏航检测），不绑技术栈，以 `ainmm:ainmm-norms` 的 references/collaboration-contract.md 为底生成（可原样）。
- **`memory-convention.md`**：纯约定（项目内 `.claude/memory/` + 根 `MEMORY.md` 索引），直接生成。

**已有则跳过**（同 init 一贯原则，不覆盖项目既有 rules）。`--force` 才重生成。

### 5.6 落地 Gate0 提交前门禁（版本检查 githook）

把版本/提交门禁脚本模板复制到项目并启用（**已存在则跳过**）：
- 复制 `ainmm:ainmm-norms` 的 `references/scripts/check-version-bump.sh` 到项目 `scripts/`（若无 scripts/ 目录则建）。
- **检测到 Maven（根有 pom.xml）**：额外复制 `ainmm:ainmm-norms` 的 `references/scripts/check-pom-version-sync.sh` 到项目 `scripts/`（pom 版本一致性门禁，拦「bump 漏跟」）。
- 复制 `ainmm:ainmm-norms` 的 `references/scripts/check-ai-signature.sh` 到项目 `scripts/`（**commit-msg 门禁**：剥自动注入的 AI Co-Authored-By + 拦 AI 署名 trailer。LLM 遵守「禁 AI 署名」规范是第一道防线，脚本是提交前兜底）。
- 接入 pre-commit hook（版本门禁）：前端项目（有 npm）→ `.husky/pre-commit` 加 `bash scripts/check-version-bump.sh`（Maven 项目再补一行 `bash scripts/check-pom-version-sync.sh`）；无 npm 的仓库（Java 等）→ `.githooks/pre-commit` + `git config core.hooksPath .githooks`。
- 接入 commit-msg hook（AI 署名门禁，只有 commit-msg 拿得到 message 文件路径）：前端项目（有 npm）→ `.husky/commit-msg` 加 `bash scripts/check-ai-signature.sh "$1"`；无 npm 的仓库 → `.githooks/commit-msg`（hooksPath 已在 pre-commit 接入时设过，同一套）。
- 不覆盖已有 hook 文件，只提示用户接入方式（脚本内部注释有接入说明）。
- 项目已有自己的版本门禁则跳过，不强制。

### 5.7 落地观测基建（**默认必装**，观测闭环是 PA5 自进化/ML4 量化的基建）

观测闭环（hook 采集 → 观测报告 → 反馈调优）是 ainmm 自进化的数据底座，**默认装**，不需要参数。产物在项目 `.claude/observation/`（拼全，不用缩写）：
- 复制 `ainmm:ainmm-observation` 的 `references/scripts/obs-capture.sh` 到项目 `.claude/observation/scripts/`（无则建目录）。
- 建 `.claude/observation/logs/` 目录 + `.claude/observation/.gitignore`（`logs/` 不入库，日志含敏感痕迹）。
- 生成 `.claude/observation/README.md`：4 类日志位置（skill-usage/prompts/commit-snapshot/edits）+ **settings.json hooks 接入片段** + 数据隐私红线（只记聚合字段、不记 prompt 明文）。
- **把 hook 注册进项目 `.claude/settings.json`**：读取现有 settings.json（无则建 `{}`），用 python3 合并 `hooks` 键（**保留项目已有 hooks，只追加缺失的观测条目，不覆盖**）写回：
  ```json
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Skill",
        "hooks": [
          {"type": "command", "command": "bash .claude/observation/scripts/obs-capture.sh"}
        ]
      },
      {
        "matcher": "Edit|Write",
        "hooks": [
          {"type": "command", "command": "bash .claude/observation/scripts/obs-capture.sh"}
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {"type": "command", "command": "bash .claude/observation/scripts/obs-capture.sh"}
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {"type": "command", "command": "bash .claude/observation/scripts/obs-capture.sh"}
        ]
      }
    ]
  }
  ```

  > ⚠️ hooks 条目格式必须是 `{"matcher", "hooks": [{"type": "command", "command"}]}` 嵌套结构。曾用扁平 `{"matcher", "hook": "..."}` 格式（2026-08-14 前的版本），Claude Code 校验报 `Settings file failed to parse: Expected array, but received undefined` 且**整个 settings.json 的 permissions 等全部失效**——新会话权限规则丢失即此因。
- **合并前先体检既有 hooks**：项目 settings.json 已有观测条目且是旧版扁平格式（条目带 `"hook"` 单数键）→ **先改成嵌套结构再合并追加**（init「已存在则跳过」不覆盖，坏格式会一直残留；用户确认后修复）。写回后用 python3 `json.loads` round-trip 校验一次，解析失败立即还原、不落盘。
- 已存在 `.claude/observation/` → 跳过（不覆盖项目已有产物）；`--force` 才重生成。

> 装完即可用 `ainmm:ainmm-observation` 跑 skill 使用观测报告（数据积累一段时间后才有意义）。

### 6. 验证（ML1 达标自检）

读生成的 AGENTS.md，自答三问——「项目做什么？特定领域知识是什么？哪些事不能做？」答对即 ML1 起点达标。答不全 → 补 AGENTS.md 对应段落。

### 7. 输出

列生成的文件清单 + 一句话提示下一步：
```
✓ AGENTS.md（生成/已存在跳过）
✓ docs/README.md（生成/已存在跳过）
✓ MEMORY.md（生成/已存在跳过）
✓ .claude/rules/verification-gates.md（结合项目技术栈填实/已存在跳过）
✓ .claude/rules/versioning.md（版本规范，结合项目现状填实/已存在跳过）
✓ .claude/rules/collaboration-contract.md（生成/已存在跳过）
✓ .claude/rules/known-bad-patterns.md（红线精选 + 索引，~100 行/已存在跳过）
✓ .claude/rules/memory-convention.md（生成/已存在跳过）
✓ .claude/pitfalls/<stack>-pitfalls.md（完整陷阱清单，按需读，按检测到的栈生成/已存在跳过）
✓ scripts/check-version-bump.sh + check-pom-version-sync.sh（Maven 项目）+ check-ai-signature.sh + pre-commit/commit-msg 接入（Gate0 版本/AI 署名门禁，已存在跳过）
✓ .claude/observation/（观测基建：obs-capture.sh + README + logs + settings.json hooks 注册，默认装/已存在跳过）

下一步：跑 /ainmm:ainmm-guide 让 AI 评估当前成熟度等级 + 短板，再给提升路径。
演进后物料漂移：/ainmm:update 增量同步。
自进化观测：/ainmm:ainmm-observation 出 skill 使用报告（数据积累一段时间后跑）。
跑需求时：需求开发工作流各 agent 会读 AGENTS.md/MEMORY 恢复上下文，按 AGENTS.md「目录结构」段的文档落点约定把需规与详设落项目文档库。
```

## 红线

- **不臆造**：扫不到的信息留占位符 `<按项目实际填>`，不编技术栈/命令/约定/陷阱。
- **不碰既有 rules / pitfalls**：`.claude/rules/` 已有的机制文件不覆盖（--force 才重生成）；`.claude/pitfalls/` 已有的陷阱清单不覆盖。两者都是项目自己的产物，init 只补缺失的，不改项目既有内容。规则通用知识在 `ainmm:ainmm-norms` skill 里。
- **不覆盖已有上下文**：AGENTS.md/docs/MEMORY.md 已有则默认跳过，避免破坏用户既有文档。
- **不碰代码**：init 只建文档骨架 + 机制 rules，不改任何源代码。
- **失败不阻塞**：扫不到某项就留占位符，不报错中断。

## 何时读 reference

本 skill 给流程骨架。AGENTS.md/docs/MEMORY 模板片段与生成判定（含文档落点约定）在 [references/context-template.md](references/context-template.md)，陷阱三层结构（rules 红线索引 + .claude/pitfalls/ 全集）约定在 [references/pitfalls-layout.md](references/pitfalls-layout.md)，生成时必读。机制 rules 的方法论骨架在 `ainmm:ainmm-norms` skill 的 references（verification-gates + 栈 gates / versioning / collaboration-contract / known-bad-patterns / memory-convention），生成机制 rules 时参照对应 reference 的骨架、往里填项目实情。观测基建的采集脚本与接入说明在 `ainmm:ainmm-observation` skill 的 references（scripts/obs-capture.sh + observation.md 的数据隐私红线），生成 `.claude/observation/` 时用。
