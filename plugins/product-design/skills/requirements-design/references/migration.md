# 需求文档现状迁移

> 目录级映射：旧 `software-requirements-specification/` → `requirements/`、`high-level-design/` + `low-level-design/` → `architecture/` + `spec/`。下列为接触单个文档时的渐进拉齐。
>
> 迁移范围：只补台账里 `planned` / `in_progress` 的 epic；`implemented` 的 epic 默认不动，除非该 feature 本次要改。

## 迁移卡片

- 状态散落 → 建台账：feature 无 `status.yaml` 时，按代码 / 测试证据建一份，删除 story / epic / spec 的 Markdown 状态与正文进度句；之后只走 `nexusops-knowledge docs status set`。
- `f0x-<name>/` → `feature-<name>/`：去掉 feature 序号前缀，原实现顺序整理进 epic `_index.md` 的「实现顺序」，同步改相对链接。
- 旧状态字段 → 迁台账：`draft` / `in-review` / `confirmed` / `target-model` / `tobe` / `已实现` 等迁入 `status.yaml`，按代码实际改标四态；删除 Markdown 状态。
- as-built 代码细节 → 剥离：requirements 里的权限码 / API / 类名 / scope / DB 字段剥离，回归产品视角；实现手段移 `architecture/`。
- 字段呈现 → 移交付设计或基线：story 里的字段呈现细节，跨 story 共用进 `_baseline.md`，单次实现进交付 `DESIGN.md`；story 只留功能与约束取值。
- story 契约含实现叙事 → 拆到交付设计：核心链路 / 分层落位 / Props / 文件落位 / 时序图 / API 细节移 `DESIGN.md`；契约只留范围 / 锚点 / D / 债索引 / 验收锚点。
- spec 平铺 → 镜像目录：`docs/spec/` 根下的 `story-*.md` / `feature-*.md` 按需规镜像迁入 `epic-<kebab>/feature-<kebab>/`（story 同名，feature 改 `_baseline.md`），同批修正相对链接。
- 字段约束值 → 补 story 约束表：约束只散在交付设计或代码注解时，补字段约束表（续编 `R<n>`，已有编号不变）。取值必须产品侧确认，不从代码反向抄；确认不了标 `[约束待确认]` 并列进 epic 待确认事项。
- 表格 → 卡片：可卡片化的表格转成卡片；字段约束表 / 权限矩阵等二维对照保留。
