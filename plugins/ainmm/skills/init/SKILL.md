---
name: init
description: AINMM 上下文初始化脚手架（借鉴 AINMM 框架，来源 https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g）。Context Day 工程化落地——扫项目现状生成 ML1 起点上下文骨架（AGENTS.md ~100-200 行地图 + docs/ 目录 + MEMORY.md 空索引），让 AI 认识项目、构建仓库即真相源。当用户要「初始化 AI Native 上下文/建 AGENTS.md/Context Day/项目上下文脚手架/让 AI 认识项目/ML1 起点」时使用。
argument-hint: "[--force]  # 已有 AGENTS.md 时默认不覆盖，--force 强制重生成"
allowed-tools: ["Read", "Glob", "Grep", "Bash", "Write", "Edit"]
---

# init —— AINMM 上下文初始化脚手架

Context Day 的工程化落地。扫项目现状，生成 AINMM ML1 起点所需的上下文骨架，让 AI 从"一无所知"到"认识项目"。借鉴 AINMM 框架（来源 https://mp.weixin.qq.com/s/VBbr0jqHSQQn1W-iwRuG8g）。

## 执行流程

### 1. 读模板（先加载，不凭记忆）

读 [references/context-template.md](references/context-template.md) 拿 AGENTS.md / docs/README.md / MEMORY.md 骨架与生成判定。

### 2. 扫项目现状（收集证据，不臆造）

用 Glob/Grep/Read/Bash 扫：
- **技术栈**：`pom.xml`/`build.gradle`（Java 栈与版本）、`package.json`（前端框架与版本）、`go.mod`/`requirements.txt` 等（按项目实际）。
- **目录结构**：项目根关键目录 + 一句话用途（只列 AI 不知道会写错的，不面面俱到）。
- **已有文档**：项目根有无 `AGENTS.md`、`docs/`、`MEMORY.md`、`.claude/rules/known-bad-patterns.md`。
- **本地开发/部署**：`deploy/` 脚本、`Taskfile.yml`/`Makefile`、README 里的起服务命令。

### 3. 生成 AGENTS.md（~100-200 行，地图而非手册）

按 [context-template.md](references/context-template.md) 的骨架，用扫到的真实信息替换占位符：
- 项目概览/技术栈/目录结构/关键编码约定/本地开发/禁止事项/AI 能力边界。
- **占位符原则**：扫到的填实，扫不到的保留 `<按项目实际填>` 占位符，**不臆造**。
- **信息分级**：「AI 不知道就会写错」的放 AGENTS.md；「只是写不够好」的放 docs/ 链接。
- **禁止事项**：若项目有 `.claude/rules/known-bad-patterns.md`，**仅扫其存在性 + Read 提炼前几条高频红线句**进 AGENTS.md「禁止事项」（只放提炼后的红线句，不复制全文、不改原文件、不读其规则内容作为通用知识——通用知识在 `ainmm:project-rules` skill 里）；文件不存在则该节留占位符。

**--force 判定**：若用户传 `--force` → 覆盖已有 AGENTS.md；否则已有 AGENTS.md 则跳过、只补缺失项（docs/ 骨架/MEMORY.md）。

### 4. 生成 docs/ 骨架

- 建 `docs/` 目录（若已有则跳过）+ `docs/README.md` 索引骨架（按模板）。
- 不强行往 docs/ 塞内容——它是给项目自己往里放设计文档的容器。

### 5. 生成 MEMORY.md（根，空索引）

- 项目根无 `MEMORY.md` 则建空索引骨架（按模板，全是注释占位）。
- 已有则不覆盖。
- 记忆正文存 `.claude/memory/<name>.md`，索引在根 `MEMORY.md`——存放约定详见 `ainmm:project-rules` 的 references/memory-convention.md。

### 6. 验证（ML1 达标自检）

读生成的 AGENTS.md，自答三问——「项目做什么？特定领域知识是什么？哪些事不能做？」答对即 ML1 起点达标。答不全 → 补 AGENTS.md 对应段落。

### 7. 输出

列生成的文件清单 + 一句话提示下一步：
```
✓ AGENTS.md（生成/已存在跳过）
✓ docs/README.md（生成/已存在跳过）
✓ MEMORY.md（生成/已存在跳过）

下一步：跑 /ainmm:assess 评估当前成熟度等级 + 短板，再用 /ainmm:evolve 补到下一级。
跑需求时：/feature-e2e-dev:start <需求> 引擎各 agent 会读 AGENTS.md/MEMORY 恢复上下文。
```

## 红线

- **不臆造**：扫不到的信息留占位符 `<按项目实际填>`，不编技术栈/命令/约定。
- **不碰规则文件**：`.claude/rules/` 是项目自己的规则，init 不读不改（规则知识在 `ainmm:project-rules` skill 里）。只从 `known-bad-patterns.md`（若有）**提炼红线句**进 AGENTS.md，不复制全文、不改原文件。
- **不覆盖已有**：AGENTS.md/docs/MEMORY.md 已有则默认跳过（--force 才重生成），避免破坏用户既有文档。
- **不碰代码**：init 只建文档骨架，不改任何源代码。
- **失败不阻塞**：扫不到某项就留占位符，不报错中断。

## 何时读 reference

本 skill 给流程骨架。AGENTS.md/docs/MEMORY 模板片段与生成判定在 [references/context-template.md](references/context-template.md)，生成时必读。memory 存放约定引用本插件 `project-rules` skill 的 references/memory-convention.md。
