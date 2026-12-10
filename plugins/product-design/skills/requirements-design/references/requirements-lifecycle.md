# 文档体系：放哪、怎么流转、怎么迁移

> 本文件管目录语义与生命周期。story 内容规则见 `product-design:pm-story-split` 正文，spec 内容规则归`product-design:spec-design` skill。
>
> 下文目录都在项目 `docs/` 下。

## 一、四个目录

### `backlog/`

- 未确认要做：讨论中、方案可变或可能不做。
- 结构自由，不强求 epic-feature-story。
- 落盘用 `nexusops-knowledge docs new backlog --slug <kebab>`。
- 确认要做才迁到 `requirements/`，feature 台账标 `planned`。

### `requirements/`

- 已确认要做，含准备实现但还没动手，按 epic-feature-story 三层组织。
- 产品视角，不掺代码实现。
- 状态只在 feature 的 `status.yaml`，不写 Markdown 文头。

### `spec/`

- story 契约和 feature 共享基线，都是长期约束。
- 镜像 requirements，禁止平铺。
- 内容、D 决策和单源规则归`product-design:spec-design` skill；目录与命名见下一节。

### `architecture/`

- 系统架构和 HLD，跨 epic 或 feature。
- 按子系统或域平铺命名，不映射单个 story。

判定口诀：

- 未确认或方案飘忽，进 `backlog/`。
- 已确认要做，含准备实现，进 `requirements/`，台账从 `planned` 起，另在 `spec/` 写契约。
- 系统架构进 `architecture/`。

一句话总览：`backlog/` 方案未定，`requirements/` 写做什么，`spec/` 写长期契约，`architecture/` 写系统怎么构建。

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

- epic 文件夹用 `epic-<english-kebab>`，一个业务大块一个。
- epic 索引用 `_index.md`，epic 内唯一。
- feature 文件夹用 `feature-<english-kebab>`，不带序号。
- story 文件用 `story-<简短标识>.md`，同 feature 内不重复；稳定 ID 写在 `metadata.id`，形如 `<域>-<NNN>`，全小写，文件名不承载 ID。
- feature 层单源二选一：默认用两层模型，不建 `_feature.md`，描述与规则只写在 epic `_index.md`；项目显式采用三层模型时，`_feature.md` 是 feature 级真相源。一个项目只选一种，不强制迁移。
- 目录、文头和 `status.yaml` 由 `nexusops-knowledge docs new` 创建，不手写。

实现顺序写在 epic `_index.md` 的「实现顺序」小节：一项一行，一项只挂一个链接；先后用列表序号表达，禁止在列表项内用箭头串联；批次说明放在列表后的独立行。

## 三、spec 目录

- 镜像 requirements：`docs/spec/epic-<kebab>/feature-<kebab>/`。
- story 契约用 `story-<同名>.md`；基线固定 `_baseline.md`。
- 禁止平铺；`docs/spec/` 根下禁放 `story-*.md` 和 `feature-*.md`。
- 内容、D 决策与 `sources` 单源归`product-design:spec-design` skill。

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

台账位置是 `docs/requirements/epic-<kebab>/feature-<kebab>/status.yaml`，每个 feature 一份，story ID 为 key。字段与校验以 `nexusops-knowledge docs status --help` 和 `docs check` 为准。

四态：

- `planned`：已确认要做、准备实现，还没动手。
- `in_progress`：已动手但未全部完成；`remaining` 必填，逐条列未完成项。
- `blocked`：被外部依赖阻塞，waiting on 明确对象；汇总时按非 `implemented` 处理。
- `implemented`：代码落地且测试通过；`evidence` 是非空字符串数组，至少一条。

枚举固定四态，禁止新增 `partially_implemented`、`done`、`verified` 等词；部分完成用 `in_progress` 加 `remaining` 表达。

汇总口径：feature 状态由该 feature 下的 story 汇总，epic 状态由该 epic 下的 story 汇总。全部 `implemented` 就汇总为 `implemented`；全部 `planned` 或没有 story 就汇总为 `planned`；其余汇总为 `in_progress`，`blocked` 计入。

- 唯一写入口是 `nexusops-knowledge docs status set <story-id> <status> --evidence <...> --remaining <...>`，两个参数都可重复。
- 项目在 `project.yaml` 的 `nexusops.knowledge.status_ledger: true` 开启台账模式；`docs check` 校验台账完整性、枚举和 evidence。
- 派生快照 `.nexusops/status.json` 只给看板或 agent 读，不作为真相源，不手改。
- Markdown 文档，包括 story、`_index.md`、`_feature.md` 和 spec，一律不写 `status`，正文也不写「已实现」「进行中」这类进度句。
- 待确认事项统一在 epic `_index.md` 维护，story 不重复登记。

## 五、需求文档文头

文头由 `nexusops-knowledge docs new <type>` 生成，不手写；字段与校验以 `docs check` 为准。

- description 只写一句话简介，不重复 name、文件名或标题前缀。
- `originSessionId` 运行 `nexusops-host session-id` 取真实会话 ID；取不到就向用户要。
- spec 的 `sources` 是对应需规的唯一载体；正文不写「对应需规」，需规也不反向挂 spec 链接。
- 不写作者、日期和决策人；提交人、时间和拍板人由 git 回答。
- 决策行固定为 `| 编号 | 结论 | 理由与被否备选 | 关联 |`；ID 不抄进 frontmatter。

## 六、现状迁移

只补台账里 `planned` 或 `in_progress` 的 epic；`implemented` 的 epic 默认不动，除非该 feature 本次要改。

迁移卡片：

- 状态散落：feature 没有 `status.yaml` 时，按代码与测试证据建一份，删除 story、epic、spec 的 Markdown 状态与正文进度句；之后只走 `nexusops-knowledge docs status set`。
- `f0x-<name>/` 改 `feature-<name>/`：去掉 feature 序号前缀，把原实现顺序整理进 epic `_index.md` 的「实现顺序」，同步改相对链接。
- 旧状态字段迁台账：把 `draft`、`in-review`、`confirmed`、`target-model`、`tobe`、`已实现` 等按代码实际迁成四态，删除 Markdown 状态。
- as-built 代码细节剥离：requirements 里的权限码、API、类名、scope 和 DB 字段剥离，回归产品视角；实现手段移到 `architecture/`。
- 字段呈现移交付设计或基线：跨 story 共用进 `_baseline.md`，单次实现进交付 `DESIGN.md`；story 只留功能与约束取值。
- story 契约含实现叙事：核心链路、分层落位、Props、文件落位、时序图和 API 细节移到 `DESIGN.md`；契约只留范围、锚点、D、债索引和验收锚点。
- spec 平铺改镜像目录：`docs/spec/` 根下的 `story-*.md` 和 `feature-*.md` 按需规镜像迁入 `epic-<kebab>/feature-<kebab>/`，story 同名，feature 改 `_baseline.md`，同批修正相对链接。
- 字段约束值补 story 约束表：约束只散在交付设计或代码注解时，补字段约束表，续编 `R<n>`，已有编号不变。取值必须产品侧确认，不从代码反向抄；确认不了标 `[约束待确认]` 并列进 epic 待确认事项。
- 表格改卡片：可卡片化的表格转成卡片；字段约束表和权限矩阵这类二维对照保留。

## 七、目录与状态红线

- `requirements/` 禁放未确认要做的需求，未确认的放 `backlog/`。
- 状态只在 feature 的 `status.yaml`；Markdown 文头与正文都不写 status。
- `implemented` 禁虚标：必须代码落地、测试通过且 evidence 非空。
- feature 文件夹禁带序号；spec 禁止平铺；story 契约每个 story 必产。
- 字段约束取值单源在 story；spec 和基线只引用 `R<n>`。
- 依赖用可跳转的 markdown 链接；spec 到需规只走 `sources` 单向关联。

越线的代价：台账与实际脱节，汇总不可信，评审返工。
