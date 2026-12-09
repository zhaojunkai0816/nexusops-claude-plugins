# 机制 rules 与红线填实

> SKILL.md 步骤 8 读本文件：机制 rules、红线精选、陷阱清单的来源与填实步骤。主流程只保留 MEMORY.md 命令与文件/来源对照表。

## 载体分层边界（不生成项目侧副本）

- 不生成 `.claude/rules/context-layering.md`：它是插件侧维护 AI 上下文的方法论，项目不消费。
- 载体边界（什么放 AGENTS / rules / pitfalls / docs、同域唯一、条件加载）由 AGENTS.md 模板的「上下文分层」段承载，步骤 6 生成时保留该段。
- 需要完整判据时按需加载 `ainmm:ainmm-norms` 的 `references/context-layering.md`，不复制进项目。
- 场景规则可加 `paths`（如模块专属红线），提交、凭据、发版、安全保持常驻。

## verification-gates.md

- 底稿 = 本 skill 的 `references/verification-gates.md`。
- 复制到 `.claude/rules/` 后按下表填实：
  1. 按检测到的栈取「各栈命令形态速查」对应段。
  2. 扫构建与测试配置（`pom.xml`、`pyproject.toml`、`go.mod`、`package.json`、Taskfile、Makefile、pytest 配置）提取真实命令填进 Gate1-4。
  3. 命令一律落脚本入口（`bash scripts/check.sh` / `build.sh` / `test.sh <受影响参数>` / `dev.sh`）。
  4. 缺脚本先补薄脚本（Java 构建脚本内置坏桩防护）。
  5. 填实后删掉模板素材：各栈命令形态速查、未启用版本模块的 ①② 条目与表格行、工具分工表、通用示例清单；成品只留本项目判定与真实入口。
  6. 不留 init 期状态横幅（如「代码骨架未落库」）；现状漂移由 `/ainmm:harness-update` 对账。
- 真实命令留在脚本里，不写进 rules。
- 工具链模板按栈配 `project:project-scaffold` 的 references。

## versioning.md（仅 Q2 确认启用时生成）

- 骨架 = `project:version-management` 的 `references/versioning.md`。
- 填项目现状：当前版本号、模块结构、发版方式 / 脚本路径、是否 0.y.z-SNAPSHOT、多模块版本布局（`${revision}` 锁步还是字面）。
- 发版形态四类：产品库、持续部署服务、前端 monorepo、无发版脚本。
- 版本纪律按现行标准生成：开发期冻结 + 功能点记录 + 发布点写版本；Gate0 固定 `MODE=freeze`。
- 已有版本规范跳过；未启用不生成。

## 红线与陷阱

### `.claude/rules/known-bad-patterns.md`（100 行内）

- copy `known-bad-patterns.md.tmpl` → 填实 → check。
- 每栈挑 3-5 条「不知道就会写错、且最常踩」，条目格式「反例 → 正解 → 错因」。
- 通用红线只取 commit、workflow（底稿 [general.md](pitfalls/general.md)）。
- 项目专属红线前与用户确认，不臆造。
- 不复述 AGENTS.md 禁止事项（AGENTS.md 只留项目特有红线 + 本文件指针）。

### `.claude/pitfalls/<stack>-pitfalls.md`

- 每栈一个文件。
- 骨架 cp 本 skill `references/pitfalls/` 底稿（java / react / vue / pytest / general）。
- 无底稿的栈（python / go）由项目发现填实，不预写。
- 检测不到的栈不生成文件。
- Grep 项目代码库发现项目专属陷阱填实（「反例 → 正解 → 错因」，新增前与用户确认）。
- 三层落点、P0/P1/P2 分级见 `ainmm:ainmm-norms` 的 `references/pitfalls-layout.md`。

### `collaboration-contract.md`

- 整文件 cp，逐字一致不重打。
- 源 `ainmm:ainmm-norms` 的 `references/collaboration-contract.md`。
- 目标项目 `.claude/rules/`。

### 代码探索

- 落 AGENTS.md「代码探索」段（步骤 6）。
- repo_root 实际值多为机器私有信息，真相源在 `project.yaml` 的 `nexusops.code_review_graph` 与 `project.local.yaml`。
- 方法论在 `code-review-graph:code-review-graph` skill，落 rules 属复述。
- 存量 `.claude/rules/code-exploration.md` 由 `/ainmm:harness-update` 提议迁移。

完成判据：装配方案要求的文件逐一存在；已有机制文件与陷阱清单未被覆盖。
