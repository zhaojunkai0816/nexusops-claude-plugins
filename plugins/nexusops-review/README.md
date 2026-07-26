# nexusops-review

NexusOps 规则审查插件——加载项目本地 `.claude/rules/` 逐条核对代码/文档，对话输出分级报告 + 落档 `.claude/review-reports/`。

## 设计理念：规则跟项目走，skill 不复制规则

本插件的 skill **只写审查流程指令**（读哪些规则文件、怎么核对、怎么输出报告），**不复制规则内容**。规则真相源是各项目内的 `.claude/rules/`：

- 一套 skill 装到 **nexusops devops** → 读 nexusops 的 `.claude/rules/` 审
- 装到 **test-ledger** → 读 test-ledger 的 `.claude/rules/` 审
- 两边规则各自演进，skill 永不漂移——不存在「skill 里写了一版旧规则、项目规则已更新」的错位

这是与 hook 型插件（`wechat-notify`/`crg-auto-update`）的本质区别：审查是 LLM 语义任务，要理解规则去逐条核对，不是 bash 模式匹配能做的。

## 内含 skill

| skill | 审什么 | 规则文件 |
| --- | --- | --- |
| `uiux-review` | 前端代码（`.tsx`/`.ts`/`.css`/`.less`） | `.claude/rules/react-*.md`（design-values/tailwind/table-layout/code-organization/api-placement/comment） |
| `backend-review` | 后端 Java（`.java`） | `.claude/rules/java-*.md`（code-style/validation/error-response/logging）+ `known-bad-patterns.md` |
| `requirements-review` | 需求文档（`_index.md`/`story-*.md`/`spec/*.md`） | `.claude/rules/requirements-lifecycle.md`（目录分流/产品视角/三层结构/卡片优先/生命周期） |
| `pytest-review` | pytest 用例（`tests/`/`ao/`/`services/`/`data/factories/`/`models/`） | `.claude/rules/pytest-*.md`（ao-layer/assertion/allure/db-assertion/test-structure/model，按项目实际有的核对） |

> 后续可继续加：`doc-architecture-review`（审架构文档）。

## 用法

### 审前端

```
/nexusops-review:uiux-review                          # 审 git diff 改动
/nexusops-review:uiux-review src/pages/UserManage      # 审指定目录
/nexusops-review:uiux-review src/components/Table/NexusTable.tsx  # 审单文件
```

### 审后端

```
/nexusops-review:backend-review                        # 审 git diff 改动
/nexusops-review:backend-review nexusops-devops-platform/src/main/java/org/nexusops/devops/platform/web
```

### 审需求文档

```
/nexusops-review:requirements-review                                    # 审 git diff 改动
/nexusops-review:requirements-review docs/requirements/epic-workspace   # 审指定 epic
/nexusops-review:requirements-review docs/requirements/epic-workspace/feature-workspace-lifecycle/story-create.md  # 审单 story
```

### 审 pytest 用例

```
/nexusops-review:pytest-review                                          # 审 git diff 改动
/nexusops-review:pytest-review tests/epic_workspace_management          # 审指定 epic
/nexusops-review:pytest-review ao/platform/user_ao.py                    # 审单 AO 文件
```

> 不同项目 pytest 规则集不同（nexusops 6 个、test-ledger 仅 test-structure），skill 按项目实际有的规则核对，缺的不凭记忆补。

### 报告形态

- **对话输出**：分级 markdown（❌ 违反 / ⚠️ 待确认 / ✅ 通过），每条带 `file:line` + 违反哪条 + 怎么修
- **落档报告**：写到项目根 `.claude/review-reports/<时间戳>-<类型>-<范围>.md`，对话里给摘要 + 落档路径

## 输入范围

| 调用方式 | 审查范围 |
| --- | --- |
| 带路径参数 | 审该路径（文件或目录） |
| 不带参数 | fallback 到 `git diff --name-only HEAD`（只审未提交改动） |

## 前置依赖

- 项目内有 `.claude/rules/react-*.md`（uiux-review）/ `java-*.md` + `known-bad-patterns.md`（backend-review）。**没有规则文件 skill 会告知并结束**——不凭自带记忆审，避免规则漂移。
- 项目在 git 仓库（仅 fallback git diff 模式需要；指定路径模式不需要）。

## 安装

见仓库根 [README.md](../../README.md)，启用 `nexusops-review@nexusops-plugins`。

## 设计要点

- **skill 型插件**：本仓库此前约定「只 hook 型」，本插件放开为 skill 型（审查是 LLM 语义任务，hook bash 做不了）。skill 最简结构 = `.claude-plugin/plugin.json` + `skills/<name>/SKILL.md`。
- **规则与 skill 分离**：skill 不存规则副本，只写审查流程；规则真相源在各项目 `.claude/rules/`。
- **两边通用**：nexusops devops 与 test-ledger 的 `.claude/rules/` 高度重合（test-ledger 规则本就拷自 nexusops），一套 skill 装两边各自读各自规则，各自演进。
- **只读审查**：skill 只读不改被审文件，修是用户的事。
- **落档可追溯**：报告写项目内 `.claude/review-reports/`，跟项目走、可 git 跟踪（若需）。
