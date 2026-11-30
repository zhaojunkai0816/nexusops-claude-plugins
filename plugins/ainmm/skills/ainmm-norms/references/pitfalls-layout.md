# 陷阱清单三层结构约定（项目侧）

> 本文件是 `/project:new` 生成项目侧陷阱产物时的结构约定：拆三层，rules/ 只留红线索引（会话全量自动加载，常驻省 token），完整清单下沉 `.claude/pitfalls/`（按需读，不占常驻），P0/P1/P2 分级定落点。nexusops 实测全集全量加载 24 文件 / 2732 行 / 231KB，rules/ 放不下全集。

## 反模式分级（P0 / P1 / P2，借鉴淘天 AI Coding 文章）

三层结构按严重度分级，落点对应：

| 级别 | 含义 | 落点 |
| --- | --- | --- |
| P0 | 必须拦截（不知道就会写错、后果重） | 第 1 层 `.claude/rules/known-bad-patterns.md` 红线精选（自动加载） |
| P1 | 提醒不强拦（该注意但不致命） | 第 2 层 `.claude/pitfalls/<stack>-pitfalls.md` 完整清单（按需读） |
| P2 | 仅 review 时建议（风格/倾向） | 各栈规范的 review 检查项 |

> 生成时的分级原则：只有「不知道就会写错 + 最常踩」的进第 1 层红线（每栈 3-5 条），其余放第 2 层，不全条目强校验。分级粒度随观测数据微调（`ainmm:ainmm-observation` 报告反馈）。

## 条目准入与升维（付费制）

条目只收踩过的，不按栈凑百科；seed 出的项目侧文件首行加 `投影：canonical=ainmm:ainmm-init references/pitfalls/<栈>-pitfalls.md`，本地只改项目特化条目，改正典走底稿。

- 准入三问占其一：近版本生态断层（模型训练数据不可靠，如 Boot 4 starter 换名）；团队裁定（禁 hutool、Snowflake 序列化 String）；项目侧实测 AI 复发 ≥2 次（评审驳回 / 返工有现场）。
- 升维：第 1 次踩坑落项目侧栈文件；同类复发 ≥2 次且跨项目通用 → 提议升 ainmm-init 底稿（迁移草稿，人在插件仓库发版）；高频致命且 ≥3 次 → 升第 1 层红线精选。
- 淘汰：断层条目训练数据追平或跨 2 个大版本后删；无复发记录的条目深审从严复判。
- 没踩过的不写；底稿清空即删文件，不留空壳（python / go 已无底稿）。

## 三层结构

### 第 1 层 · `.claude/rules/known-bad-patterns.md`

会话自动加载，严格控制体量（目标 ~100 行，硬上限 150）。只放：

1. 头部一句话：说明完整陷阱清单在 `.claude/pitfalls/<stack>-pitfalls.md`，编码/审查涉该栈时主动读对应文件。
2. 每栈 3-5 条最致命红线：从该栈完整清单挑「不知道就会写错 + 最常踩」的几条（不是全集），「反例 → 正例 → 错因」三行结构。
3. commit/workflow 通用红线：同样挑高频几条。
4. 协作流程偏航归 `collaboration-contract.md`，不在此重复（两个 rules 文件都自动加载）。
5. 索引段：列出 `.claude/pitfalls/` 下各文件 + 一句话内容。

模板：

```markdown
# Known Bad Patterns（红线精选 + 陷阱索引）

> 完整陷阱清单按栈分文件在 `.claude/pitfalls/`（不自动加载），编码/审查涉该栈时主动读对应文件。
> 本文件只放每栈最致命红线（自动加载，省上下文）。

## 后端红线（Java/Spring Boot）
### javax → jakarta
- ❌ `import javax.validation.constraints.NotNull;`
- ✅ `import jakarta.validation.constraints.NotNull;`
- **为什么**：Spring Boot 3 切 jakarta，`javax.*` 不存在编译报错。
（…每栈最多 5 条最常踩的…）

## 前端红线（React/antd/Tailwind）
（…同上…）

## 通用红线（commit/workflow）
（…同上…；协作流程偏航不重复，见 collaboration-contract.md）

## 完整清单索引（按需读）
- [`.claude/pitfalls/java-pitfalls.md`](../pitfalls/java-pitfalls.md) —— Java/Spring Boot/MyBatis-Plus 完整陷阱
- [`.claude/pitfalls/react-pitfalls.md`](../pitfalls/react-pitfalls.md) —— React/antd/Tailwind 完整陷阱
- [`.claude/pitfalls/pytest-pitfalls.md`](../pitfalls/pytest-pitfalls.md) —— pytest 完整陷阱
- [`.claude/pitfalls/general-pitfalls.md`](../pitfalls/general-pitfalls.md) —— commit/workflow 完整陷阱（协作偏航见 collaboration-contract.md）
```

### 第 2 层 · `.claude/pitfalls/<stack>-pitfalls.md`

关键：放 `.claude/` 根下，不放 `rules/`（放 rules/ 就会被自动加载，失去瘦身意义）。按栈分文件，每栈一个：

- `java-pitfalls.md` / `react-pitfalls.md` / `vue-pitfalls.md` / `pytest-pitfalls.md` / `general-pitfalls.md`（按项目实际栈生成，没检测到的栈不生成）

内容 = 该栈完整陷阱清单：

- 通用骨架：`ainmm:ainmm-init` 的 [references/pitfalls/](../../ainmm-init/references/pitfalls/) 底稿（java / react / vue / pytest / general），无底稿的栈（python / go 等）由项目发现填实，不预写教科书。
- 项目特化填实：Grep 项目代码库发现项目专属陷阱（项目特有的类/包/约定/已知债），整理进对应栈文件，「反例 → 正例 → 错因」结构。
- 新增项目专属陷阱前与用户确认（不臆造）。

体量不限（按需读，不占常驻），一个栈文件 200-400 行正常。

### 第 3 层 · 栈规范 `.claude/rules/<stack>-*.md`

命名/分层/注释等「每次编码都要无意识遵守」的硬约束留 rules/（如 `java-code-style.md`、`react-code-organization.md`）。这些和陷阱清单的边界：

- 栈规范：「该怎么写」的正面约束（命名、分层、注释格式），高频，留 rules/ 自动加载。
- 陷阱清单：「不该怎么写 + 错因」的反面避坑，偶尔查，下沉 pitfalls/。

两者职责不同，不要把陷阱塞进栈规范文件（会让规范文件变胖）。

## agent 怎么"知道"该读 pitfalls/

rules/known-bad-patterns.md 自动加载时，Claude 看到头部「完整清单在 .claude/pitfalls/，涉该栈时主动读」+ 索引段。编码/审查涉及某栈（如写 Java 后端代码），Claude 按索引主动 Read `.claude/pitfalls/java-pitfalls.md` 对照避坑。这个"触发"靠 rules 版的索引句 + agent 的栈判断。

## initialize 生成判定

- `.claude/rules/known-bad-patterns.md` 不存在 → 生成红线精选 + 索引版（~100 行）。
- `.claude/pitfalls/` 不存在 → 建目录 + 按检测到的栈生成各栈完整清单文件。
- 两者都已存在 → 跳过（不覆盖项目既有产物）。用户明确要求覆盖并确认后才重生成。
