# 陷阱清单三层结构约定（项目侧）

> 本文件是 `ainmm:initialize` 生成项目侧陷阱产物时的结构约定。核心问题：`.claude/rules/*.md` 会话**全量自动加载**，把完整陷阱清单放 rules/ 会占满每次上下文（nexusops 实测 24 文件 / 2732 行 / 231KB 全量加载）。拆三层：rules/ 只留红线索引（常驻省 token），完整清单下沉到 `.claude/pitfalls/`（按需读，不占常驻）。

## 为什么不直接放 rules/

`rules/` 的价值是「自动加载 → Claude 编码时无意识对照」。但陷阱清单是「偶尔踩坑时查」的参考，不是「每次编码都要无意识遵守」的硬约束。全集占常驻不划算——一个项目多栈，陷阱全集轻松几百行，每会话白白烧 token。

## 反模式分级（P0 / P1 / P2，借鉴淘天 AI Coding 文章）

三层结构本质是**按严重度分级**，与「严和好用冲突」的教训对应：

| 级别 | 含义 | 落点 |
| --- | --- | --- |
| **P0** | 必须拦截（不知道就会写错、后果重） | 第 1 层 `.claude/rules/known-bad-patterns.md` 红线精选（自动加载） |
| **P1** | 提醒不强拦（该注意但不致命） | 第 2 层 `.claude/pitfalls/<stack>-pitfalls.md` 完整清单（按需读） |
| **P2** | 仅 review 时建议（风格/倾向） | 各栈规范的 review 检查项 |

> **生成时的分级原则**：不是所有陷阱都进红线——全条目强校验会让开发者觉得「用 skill 比手写还累」，落地率下降。只有「不知道就会写错 + 最常踩」的才进第 1 层红线（每栈 3-5 条），其余放第 2 层。分级粒度随观测数据微调（`ainmm:ainmm-observation` 报告反馈）。

## 三层结构

### 第 1 层 · `.claude/rules/known-bad-patterns.md`

**会话自动加载**，所以严格控制体量（目标 ~100 行，硬上限 150）。只放：

1. **头部一句话**：说明完整陷阱清单在 `.claude/pitfalls/<stack>-pitfalls.md`，编码/审查涉该栈时**主动读**对应文件。
2. **每栈 3-5 条最致命红线**：从该栈完整清单挑「不知道就会写错 + 最常踩」的几条（不是全集）。`❌ 错误 → ✅ 正确 → 为什么` 三行结构。
3. **commit/workflow 通用红线**：同样挑高频几条；**协作流程偏航归 `collaboration-contract.md`，不在此重复**（两个 rules 文件都自动加载）。
4. **索引段**：列出 `.claude/pitfalls/` 下各文件 + 一句话内容。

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

**关键：放 `.claude/` 根下，不放 `rules/`**（放 rules/ 就会被自动加载，失去瘦身意义）。按栈分文件，每栈一个：

- `java-pitfalls.md` / `python-pitfalls.md` / `react-pitfalls.md` / `pytest-pitfalls.md` / `general-pitfalls.md`（按项目实际栈生成，没检测到的栈不生成）

内容 = 该栈**完整**陷阱清单：

- **通用骨架**：对应栈插件的 pitfalls reference（`java:java-coding-style` / `python:python-coding-method` 的 `references/python-pitfalls.md` / `react:react-coding-method` / `autotest:pytest-api-autotest` 的 `references/*-pitfalls.md`）+ `ainmm:ainmm-norms` 的 `references/general.md`。
- **项目特化填实**：Grep 项目代码库发现项目专属陷阱（项目特有的类/包/约定/已知债），整理进对应栈文件。`❌ 错误 → ✅ 正确 → 为什么` 结构。
- **新增项目专属陷阱前与用户确认**（不臆造）。

体量不限（按需读，不占常驻）——一个栈文件 200-400 行正常。

### 第 3 层 · 栈规范 `.claude/rules/<stack>-*.md`

命名/分层/注释等「每次编码都要无意识遵守」的硬约束留 rules/（如 `java-code-style.md`、`react-code-organization.md`）。这些和陷阱清单的边界：

- **栈规范**：「该怎么写」的正面约束（命名、分层、注释格式）——高频，留 rules/ 自动加载。
- **陷阱清单**：「不该怎么写 + 为什么」的反面避坑——偶尔查，下沉 pitfalls/。

两者职责不同，不要把陷阱塞进栈规范文件（会让规范文件变胖）。

## agent 怎么"知道"该读 pitfalls/

rules/known-bad-patterns.md 自动加载时，Claude 看到头部「完整清单在 .claude/pitfalls/，涉该栈时主动读」+ 索引段。编码/审查涉及某栈（如写 Java 后端代码），Claude 按索引主动 Read `.claude/pitfalls/java-pitfalls.md` 对照避坑。这个"触发"靠 rules 版的索引句 + agent 的栈判断。

## initialize 生成判定

- `.claude/rules/known-bad-patterns.md` 不存在 → 生成红线精选 + 索引版（~100 行）。
- `.claude/pitfalls/` 不存在 → 建目录 + 按检测到的栈生成各栈完整清单文件。
- 两者都已存在 → 跳过（不覆盖项目既有产物）。用户明确要求覆盖并确认后才重生成。
