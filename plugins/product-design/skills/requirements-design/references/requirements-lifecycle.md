# 文档体系：放哪、怎么流转、怎么迁移

> 本文件管 `features/` 的目录、契约文件与生成物。story 内容规则见 `product-design:pm-story-split` 正文；技术设计归 `product-design:spec-design` skill（不进契约）。

## 两个目录

- `docs/`：知识库（architecture / flows / services / domain / decisions / debt 等），不承需求与契约。
- `features/`：需求与契约。顶层 `features/features.json` 是全局最高契约；每个 feature 一个工作区 `features/<epic>/<feature>/`。

```text
features/
├── features.json
├── epic-<kebab>/
│   └── feature-<kebab>/
│       ├── contract.json         # 唯一契约（手写）
│       ├── story-*.md            # 生成视图
│       └── ui-states.json        # UI 状态契约（有 UI 才建）
```

判定口诀：

- 未确认或方案飘忽，进 `docs/backlog/`。
- 已确认要做，进 `features/<epic>/<feature>/contract.json`。
- 系统架构进 `docs/architecture/`。

## 全局契约 features.json

- `schema`：1。
- `prefixes`：域前缀注册表，`<prefix>: {domain, epic}`；小写 2–5 位字母数字，全局唯一，不复用。
- `epics[]`：`id` / `title` / `description` / `features[]`（`{id, title, summary}`）/ `order`（story ID 列表）。epic 是最大层级：feature 挂在 epic 下，不再单列顶层 features，不再有 epic 级 rules（与 AC 重复）。
- 唯一手写；改完跑契约校验（`features check`）。

## feature 工作区

- `contract.json`：唯一手写契约，只装需求与验收：story（用户故事 / AC）+ 状态。
- `story-*.md`：由契约生成，只读；手改即被过期门判红。
- `ui-states.json`：UI 状态契约，沿用既有 schema；不改写契约里的 AC 文本，只引用 AC ID。

## contract.json

顶层：`schema`、`epic`、`feature`、`stories[]`（JSON 字段顺序 epic 在 feature 前）。

- `stories[]`：`id`、`slug`、`title`、`user_story`、`status`、`evidence`、`remaining`、`blocked_on`、`acs`、`extra_sections`。
- `acs[]`：`id`、`summary`、`primary_layer`、`given`、`when`、`then`；可选 `state`（`blocked` / `deferred`）与 `state_reason`。
- 精确取值（长度、格式、阈值、默认值、可配置口径）并入对应 AC 的 `given` / `then` 文本；不设独立字段约束表或 R 编号。
- 没有 `rules`（业务规则与 AC 重复，已删）、没有 `spec`（范围 / 假设 / 锚点 / D 决策 / 验收锚点 / 共享基线都不进契约）、没有 `dependencies`、`description`、`origin_session_id`、`split_note`。
- JSON 枚举值一律小写（`primary_layer` 取 `unit` / `api` / `ui` / `e2e` / `db`；`status` 取 `planned` / `in_progress` / `blocked` / `implemented`）。

状态四态：`planned` / `in_progress` / `blocked` / `implemented`。

- `in_progress` 必须有非空 `remaining`；`blocked` 必须有 `blocked_on`；`implemented` 必须有非空 `evidence`。
- feature / epic 状态由脚本按 story 汇总，不落文件。
- 唯一写入口是项目的 feature 契约工具（如 `scripts/features.py`）；内容可手改，状态由 CLI 写。

```text
backlog（未确认）
   │ 确认要做
   ▼
features（需规 + 契约，contract.json）
   │ planned → in_progress → implemented
   ▼
```

## 前缀与 ID

- 前缀在 `features.json` 的 `prefixes` 注册；一个域一个前缀，跨 epic 共享域只登记一次；不改、不复用。
- story ID：`<prefix>-<NNN>`，三位补零，序号取该前缀现有最大值 + 1，不回收；story 跨 feature 迁移 ID 不变。
- AC 一律带 story ID 前缀：`<story-id>-ac<n>`。
- 小写是机器 ID 的规范形态；展示标签（`AC1`）可大写。存量大写 ID 在解析入口归一，新写入一律小写。
- 校验：前缀已注册且与 epic 一致；同前缀序号不重复；AC 前缀与 story 一致；引用可解析。

## AC 与测试层级

- 每条 AC 只设一个主责层 `primary_layer`，取值小写 `unit` / `api` / `ui` / `e2e` / `db`；不再写多值 `层级：`。
- 一个失败模式一个主责层；其他层只写本层独有事实，不重复主层断言；两层硬编码同一字面量才算重复。
- 测试引用 AC：标题写全 ID，或使用标注 `@Ac` / `@pytest.mark.ac` / `acTest`。
- `trace` 从 contract.json 与测试引用派生 AC → 测试 → 主责层覆盖；其他层引用只记证据，不要求；主责层无测试引用记 WARN。

## 生成物与门禁

- 生成物：`story-*.md`。
- 视图的 AC 区渲染为 `### <AC ID> <摘要>` + `Given` / `When` / `Then` 三行列表；`primary_layer` 等契约元数据只留 contract.json，不重复进视图。
- 门禁：`features check`、`features render --check`；`trace` 只读报告（WARN，不阻断）。
- 生成 md 入库但只读；过期门判红；禁止手改生成物。

## 迁移

- `docs/requirements/` 与 `docs/spec/` 按 feature 迁入 `features/<epic>/<feature>/contract.json`；状态从 `status.yaml` 并入 story 的 `status` / `evidence`。
- 迁移时只保留需求与验收内容（用户故事、AC、状态）；字段约束表里的精确取值并入对应 AC 文本，`fields` 不迁入；`rules` / `spec` / `_baseline` / `anchors` / `D 决策` / `acceptance` / 业务链路覆盖矩阵 / 测试层归属 / 迁移保真清单不进契约。确实有长期技术取舍的写 `docs/decisions/` ADR。
- `ui-states.json` 随 feature 迁入 `features/<epic>/<feature>/`，`source` 指向 `contract.json`。
- 迁移后旧 `status.yaml`、旧 `docs/spec/`、旧 `docs/requirements/` 对应目录随迁删，修正全仓旧路径链接；链接按新位置重写相对路径。

## 红线

- `contract.json` 是唯一契约；`story-*.md` 是生成视图，不手改；不新建 `spec.md` / `_epic.md` / `_feature.md`。
- 状态只在 `contract.json` 的 story（AC 例外用 `state`）；不写 Markdown 进度句，不新建 `status.yaml`。
- 前缀先在 `features.json` 注册，小写、唯一、不复用；AC 必须带 story ID。
- 每条 AC 一个主责层；跨层不重复完整断言；文案与错误码引用基线编号。
- `features.json` 只放全局（前缀、epic、feature 索引与实现顺序），不写 story 级内容或状态。
- 可验收行为写 AC 并把精确取值并入 AC 文本；不可验收边界不写进契约（需要约束的不做行为写成 AC）；技术约束/决策不进 contract.json。

越线的代价：契约变回设计文档与重复堆叠，契约与生成视图漂移，追溯断链。
