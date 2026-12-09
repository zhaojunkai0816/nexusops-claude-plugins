# update · memory 与学习沉淀对账

> `/ainmm:harness-update` 的分类对账明细。管：memory 位置与索引对账、学习沉淀三态回写。触发：用户点名 memory / 记忆 / 学习沉淀；未点名全量同步时同读。

## memory 位置约定

统一标准，漂移即错位：

- 正文：`.claude/memory/<name>.md`，一条一文件，frontmatter 带 name/description/metadata.type。
- 索引：仓库根 `MEMORY.md`。两者 gitignore，不进 git、不团队共享。
- 新建走 `nexusops-knowledge memory new --slug <kebab> --description <摘要> --type <类型>`，自动补索引。
- 校验跑 `nexusops-knowledge memory check`。
- 团队级知识落 rules/pitfalls/docs，不进 memory。
- `.gitignore` 必含 `.claude/memory/` 与 `MEMORY.md` 两行。
- 不写全局 `~/.claude/projects/.../memory/`：那是 harness 默认位置，本项目收在项目目录内，同样只在本机。
- 约定真相源：项目 `AGENTS.md`「记忆」段，不在此复制。

## memory 漂移检测

### 确定性对账（先跑 CLI）

- `.gitignore` 缺行：未排除 `.claude/memory/` / `MEMORY.md` → 机械补两行（自动修）。
- 索引对账：`nexusops-knowledge memory check` 拿确定性清单，再人工处置。
  - 孤儿正文：`.claude/memory/` 有文件而根索引无对应行 → 补索引或删正文。
  - 悬空索引：根索引指向不存在的正文 → 删索引行或补正文。
- 过时 memory：memory 是 point-in-time 观察，跑 `nexusops-knowledge freshness`（对象轴，确定性）。
  - 判定：引用源文件在条目落定后改过即 possibly_stale；memory 为 gitignore 例外显式纳入。
  - 处置：先核对当前代码再修；过时则修正或删除，不保留「已知错误」的历史 memory，同步根索引。

### 位置与残留

- 位置漂移：`MEMORY.md` 在 `.claude/memory/` 下而非仓库根 → 迁移为根索引 + 正文目录（自动修）。
- 旧目录残留：`.claude/agent-memory/` 等其他 memory 目录 → 迁移到 `.claude/memory/` 后删除；空目录直接删，非空列清单确认。
- frontmatter 缺失：正文缺 name/description/metadata.type 任一 → 标记补齐（自动修）。

### 归属漂移

- 团队知识误入 memory：条目命中知识库准入三判据 → 列迁移清单。
- 用户确认后搬归属载体（known-bad-patterns / pitfalls / docs ADR / domain 等），memory 留 reference 指针或删。

## memory 修正动作

- 自动修：补 frontmatter、索引对账、位置漂移迁移、`.gitignore` 补行、合并/删孤儿。
- 确认后落盘：团队知识误入的迁移。

## self-improving 学习沉淀对账

学习类条目（memory 学习事件 + rules/pitfalls 反例）按三态对账。学习事件的定义见 `ainmm:ainmm-self-improving` 的「五类学习事件」节。

### 三态处置

- 停用（过时）：条目引用的 `file:line`/命令/路径已变（Grep 当前代码核对）→ 以现状为准修正或删除，同步索引。
- 降权（存疑）：条目曾被命中但用户再次纠正/不适用 → 标注存疑并修订 description 边界。不直接删，失败本身是知识。

### 升维建议

同类沉淀出现 ≥3 次仍未升维 → 列升维候选：

- 知识型：提炼进 rules 自动加载层（known-bad-patterns 红线 / verification-gates 检查项）。
- 操作型（重复多步流程）：固化项目 skill（`.claude/skills/`，语义流程）或 hook（`.claude/settings.json`，确定性检查）。
- 判定跨项目通用的提议进插件库：skill 形态为主，只提议 + 迁移草稿。

### 固化效果对账

- 固化 skill 效果：项目 `.claude/skills/` 里升维固化的 skill，grep 全局观测台账 `~/.nexusops/observation/events.log` 的 skill 事件拿触发证据。同类任务仍次次手写不走 → 修 description 触发词/范围或降级回 memory。
- 草稿期转正：`disable-model-invocation: true` 的固化 skill（草稿区，见 `ainmm:ainmm-self-improving` 的「两区制」节），grep 台账拿显式调用证据。
  - 同类任务验证有效 → 提议转正（去 flag，用户确认后进生效区）。
  - 草稿期零调用零需要 → 提议撤回（降级回 memory 条目，不占 skill 位）。
- outcome 存疑候选：观测台账 outcome 事件（self-improving 收尾自报，1.70.0+）按 disputed 判据（failure ≥2 且 success=0 且跨 ≥2 会话）命中 → 并入三态对账清单（observe 只列清单，报告侧见 `ainmm:ainmm-observation` §4B）。
- 效果体检指路：高成本零证据的 harness 资产（rules 常驻字节大 / 项目 skill 长期零触发）→ 建议跑 `/ainmm:harness-optimize`。本命令不做效果实验，只管保鲜对账。

## self-improving 修正动作

三态处置 + 升维建议全部列清单，用户确认后落盘（沿 rules 确认红线）。索引对账随 memory 类走。
