# update · rules 与退役契约对账

> `/ainmm:harness-update` 的分类对账明细。管：`.claude/rules/` 增量同步、退役契约与规则 ID / CLI 版本下限。触发：用户点名 rules / 规则；退役契约对账每次必跑。下述本插件 reference 文件位于 `${CLAUDE_PLUGIN_ROOT}/skills/ainmm-norms/references/`（不可用时 Glob 定位 `**/ainmm/skills/ainmm-norms/references/*.md`）。

## rules 增量同步

### 原则

rules 是项目自定真相源：update 可以加减，但每项修改前必须与用户确认，不自动改、不臆造。扫 `.claude/rules/*.md`，无该目录则跳过。

### 过时检测

- 逐条核对是否仍指向项目现状存在的东西，靠 Grep 当前代码验证。
- 判例：rule 提到某类名就 Grep 确认该类还在；提到某命令就确认构建配置还在用。
- 不把 rules 内容当通用知识读。疑似过时项标出让用户确认移除。
- `.claude/rules/context-layering.md` 是插件侧方法论，项目侧不保留：载体边界在 AGENTS.md 的「上下文分层」段。发现即提议删除。
- verification-gates 测试作用域：Gate3/Gate4 缺受影响集命令或全量触发条件 → 列「建议人工确认」补，不自动改语义。

### 新增检测

- 探索代码库发现新踩坑/新约定未被 rules/pitfalls 覆盖 → 整理候选条目，用户确认后新增。
- 新陷阱进对应栈的 `.claude/pitfalls/<stack>-pitfalls.md`。
- 致命红线才同时提进 `.claude/rules/known-bad-patterns.md`。

### 重复检测

- 先跑 `nexusops-insight harness --root <项目根> --format json` 拿确定性清单（逐字 / 近重复 / 概念簇 / 跨 skill / 孤儿 / 路径噪音）。
- 按 `ainmm:ainmm-norms` 的 [context-layering.md](../skills/ainmm-norms/references/context-layering.md) 判读并提议，清单交用户确认后落盘。
- 处置口径：同域复述删副本改指针；跨域副本补 `投影：canonical=<路径>`；场景规则加 `paths` 条件加载；提交 / 凭据 / 发版 / 安全保持常驻。

### 体量分层

- `.claude/rules/*.md` 会话全量自动加载，单文件目标 ≤150 行（`known-bad-patterns.md` 硬上限 150）。
- 超限或明显堆料 → 提议把完整陷阱/判例下沉 `.claude/pitfalls/<stack>-pitfalls.md`，rules 只留红线精选 + 索引与触发句。
- 分层规则见 [pitfalls-layout.md](../skills/ainmm-norms/references/pitfalls-layout.md)，不在此复制。确认后执行。

### 版本模块形态漂移

- 无 `.claude/rules/versioning.md` 但项目出现版本化交付信号 → 按 freeze 标准补装（rule + `version-gate.sh` 薄入口 + pre-commit 版本行，判定同 `ainmm:project-harness` 步骤 8 机制 rules 的 versioning 行）。
- 交付信号：新增 `CHANGELOG.md`、已有发版提交 `chore(release): vX.Y.Z`、deploy 发版流水线、多模块版本依赖。
- 已装但项目停发版/纯文档化 → 提议退场。两向都要用户确认。

### 版本规范标准升级

已装 `.claude/rules/versioning.md` 的项目，按现行标准一次核完并整体落盘：列清单，一次确认，不逐项来回。

- rule 改写为「开发期冻结 + 功能点记录 + 发布点写版本」，删旧口径（每提交 bump / 每笔改动登记 / 纯手工逐笔交付用 bump）。
- rule 保留项目填实现状：当前版本号、模块布局、发版命令。
- `scripts/version-gate.sh` 的 `MODE` 固定 `freeze`；Maven 字面布局补 `POM_SYNC=1`。
- CHANGELOG 按发布单元合并，旧版本段保留为历史；Unreleased 改成功能点记录，内部重构/测试/构建条目移出。

### 协作契约形态对账

- 对照模板：项目 `.claude/rules/collaboration-contract.md` ↔ `ainmm:ainmm-norms` 的 [collaboration-contract.md](../skills/ainmm-norms/references/collaboration-contract.md)。
- 缺新增条目 → 提议补行，用户确认后落盘。
- 只补缺失条目，不改项目特化内容：项目版是运行时真相源，模板只作补丁比对，不整体替换。

## 退役契约对账（每次必跑）

旧口径残留会让 AI 继续按已废弃的规则执行，而且不会报错。

### 通用登记表扫描

- 读登记表 [retired-contracts.md](../skills/ainmm-norms/references/retired-contracts.md)，按每个契约的旧签名 Grep 项目 living 物料。
- 扫描面：全部 tracked Markdown（含子项目 README）、`.claude/rules/`、`.claude/pitfalls/`、`scripts/`、git hook 与 `.husky/`。不只扫根 README。
- 豁免历史与过程载体：`docs/decisions/`、`docs/review/`、`CHANGELOG.md`、文末状态段、`.claude/delivery/`、`.claude/specs/`、`.claude/plans/`、`.claude/todo/`、`.claude/handoff/`。命中只标记不改写。
- 分组处置：现行文档必修；`docs/backlog/` 等规划稿可延后；历史快照不改。
- 命中处置：现状描述改现行口径；旧脚本重拷模板或改接薄入口；退役规则 ID / 死豁免删除；判不准标 `unknown` 交用户确认。
- 改项目 rules / AGENTS.md 前按「rules 增量同步 · 原则」与命令正文红线先确认。

### 项目自有退役契约

- 从项目 `AGENTS.md`、`docs/decisions/`、`.claude/delivery/*/DECISIONS.md`、`.claude/specs/DECISIONS.md` 提取已退役/已替换对象：旧组件库、旧目录、旧服务名、旧 skill 名、旧载体链接。
- 扫 living 文档与子项目 README 的残留引用，对照 `AGENTS.md` 的现行指针。
- 子项目 README 仍列旧 skill/组件名 → 列清单改现行。
- 判例：旧组件库名仍出现在 spec / rules / `PRODUCT.md`；子项目 README 仍链接已删除的 `CLAUDE.md`。
- 处置：现行文档改现状或删；规划稿可延后；ADR / 评审快照 / 交付卡不改。

### 规则 ID 与 CLI 版本下限

- 规则 ID 对账：跑 `nexusops-plugins list` 拿当前 ID；扫 `project.yaml` 的 `nexusops.exemptions.ignore[].rule`、`.claude/rules/` 与 hook 参数。
- `nexusops-plugins explain <ID>` 返回不存在 → 退役 ID 或死引用；删死豁免，改引现行 ID。
- CLI 版本对账：`nexusops-plugins --version` 对照 `.claude/commands/project-workspace.md` 能力清单里的版本下限。
- 能力探测：`nexusops-plugins explain signature-unknown-identity`、`nexusops-plugins config nexusops.rules.provenance -f json`（允许空对象）；任一不可用即 CLI 过旧，旧规则可能仍在执行。
- 清单缺 `nexusops-plugins` 行或下限低于插件当前要求 → 提议补/改（用户确认）。
- 输出三类清单：旧口径命中文件 / 退役规则 ID / CLI 版本差，处置项逐条确认。
