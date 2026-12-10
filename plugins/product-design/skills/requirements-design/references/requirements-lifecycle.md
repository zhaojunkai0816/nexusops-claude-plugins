# 文档体系：放哪、怎么流转、怎么迁移

> 本文件管目录语义与生命周期。story 内容规则见 [writing-rules.md](writing-rules.md)，spec 内容规则见 [spec-contract.md](spec-contract.md)，标识符见 [identifiers.md](identifiers.md)，存量迁移见 [migration.md](migration.md)。

## 一、四个目录

### `backlog/`

- 未确认要做：讨论中 / 方案可变 / 可能不做。
- 结构自由，不强求 epic-feature-story。
- 落盘 `nexusops-knowledge docs new backlog --slug <kebab>`。
- 确认要做才迁 `requirements/`，feature 台账标 `planned`。

### `requirements/`

- 已确认要做（含准备实现未动手），epic-feature-story 三层。
- 产品视角，不掺代码实现。
- 状态只在 feature `status.yaml`，不写 Markdown 文头。

### `spec/`

- story 契约 + feature 共享基线，长期约束。
- 镜像 requirements，禁平铺。
- 内容、D 决策与单源规则见 [spec-contract.md](spec-contract.md)。

### `architecture/`

- 系统架构与 HLD，跨 epic / feature。
- 按子系统 / 域平铺命名，不映射单个 story。

判定口诀：

- 未确认 / 方案飘忽 → `backlog/`
- 已确认要做（含准备实现）→ `requirements/`（台账 `planned` 起，+ `spec/` 写契约）
- 系统架构 → `architecture/`

一句话总览：`backlog/` 方案未定 · `requirements/` 做什么 · `spec/` 长期契约 · `architecture/` 系统怎么构建。

## 二、requirements 三层结构与命名

```text
requirements/
  epic-<kebab>/
    _index.md
    feature-<kebab>/
      status.yaml
      story-<简短标识>.md
```

命名卡片：

- epic 文件夹：`epic-<english-kebab>`，一个业务大块一个。
- epic 索引：`_index.md`，epic 内唯一。
- feature 文件夹：`feature-<english-kebab>`，不带序号。
- story 文件：`story-<简短标识>.md`，同 feature 内不重复；稳定 ID 在 `metadata.id`（`<域>-<NNN>`，全小写），文件名不承载 ID。
- feature 层单源二选一：两层模型（默认，不建 `_feature.md`，描述与规则只在 epic `_index.md`）或三层模型（项目显式采用，`_feature.md` 是 feature 级真相源）。一个项目只选一种，不强制迁移。
- 目录、文头与 `status.yaml` 由 `nexusops-knowledge docs new` 创建，不手写。

实现顺序写在 epic `_index.md` 的「实现顺序」小节：一项一行、一项只挂一个链接；先后用列表序号表达，禁项内 `→` 串联；批次说明放列表后的独立行。

## 三、spec 目录

- 镜像路径：`docs/spec/epic-<kebab>/feature-<kebab>/`。
- story 契约与需规同名；基线固定 `_baseline.md`。
- 禁平铺；`docs/spec/` 根下禁放 `story-*.md` / `feature-*.md`。
- 内容、D 决策、`sources` 单源与交付设计边界见 [spec-contract.md](spec-contract.md)。

## 四、生命周期与状态台账

```text
backlog（未确认）
   │ 确认要做
   ▼
requirements（做什么）+ spec（长期约束）
   │ planned → in_progress → implemented
   ▼
epic 状态由 feature 台账汇总，不写 Markdown 文头
```

台账位置：`docs/requirements/epic-<kebab>/feature-<kebab>/status.yaml`，每个 feature 一份，story ID 为 key。字段与校验以 `nexusops-knowledge docs status --help` 与 `docs check` 为准。

四态：

- `planned`：已确认要做、准备实现，还没动手。
- `in_progress`：已动手但未全部完成；`remaining` 必填，逐条列未完成项。
- `blocked`：外部依赖阻塞，waiting on 明确对象；汇总按非 `implemented` 处理。
- `implemented`：代码落地 + 测试通过；`evidence` 是非空字符串数组，至少一条。

枚举固定四态，禁新增 `partially_implemented` / `done` / `verified` 等词；部分完成用 `in_progress` + `remaining` 表达。

汇总口径：feature 状态 = 该 feature 下 story 汇总；epic 状态 = 该 epic 下 story 汇总。全部 `implemented` → `implemented`；全部 `planned`（或无 story）→ `planned`；其余 → `in_progress`（`blocked` 计入）。

- 唯一写入口：`nexusops-knowledge docs status set <story-id> <status> --evidence <...> --remaining <...>`（两个参数都可重复）。
- 项目在 `project.yaml` 的 `nexusops.knowledge.status_ledger: true` 开启台账模式；`docs check` 校验台账完整性、枚举与 evidence。
- 派生快照 `.nexusops/status.json` 只给看板 / agent 读，不作为真相源，不手改。
- Markdown 文档（story / `_index.md` / `_feature.md` / spec）一律不写 `status`，正文也不写「已实现 / 进行中」等进度句。
- 待确认事项统一在 epic `_index.md` 维护，story 不重复登记。

## 五、需求文档文头（由 CLI 生成）

文头由 `nexusops-knowledge docs new <type>` 生成，不手写；字段与校验以 `docs check` 为准。

- description 只写一句话简介，不重复 name / 文件名 / 标题前缀。
- `originSessionId` 运行 `nexusops-host session-id` 取真实会话 ID；取不到向用户要。
- spec 的 `sources` 是对应需规的唯一载体；正文不写「对应需规」，需规不反向挂 spec 链接。
- 不写作者 / 日期 / 决策人；git 回答提交人、时间与拍板人。
- 决策行固定 `| 编号 | 结论 | 理由与被否备选 | 关联 |`；ID 不抄进 frontmatter。

## 六、现状迁移

迁移范围与卡片见 [migration.md](migration.md)：只补台账里 `planned` / `in_progress` 的 epic，`implemented` 默认不动。

## 七、目录与状态红线

- `requirements/` 禁放未确认要做的需求（放 `backlog/`）。
- 状态只在 feature `status.yaml`；Markdown 文头与正文都不写 status。
- `implemented` 禁虚标：必须代码落地 + 测试通过 + evidence 非空。
- feature 文件夹禁带序号；spec 禁平铺；story 契约每 story 必产。
- 字段约束取值单源在 story；spec / 基线只引用 `R<n>`。
- 依赖用可跳转 markdown 链接；spec → 需规只走 `sources` 单向关联。
