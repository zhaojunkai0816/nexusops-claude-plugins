# 需求与决策标识符

> 文档与代码互相引用时用可解析的 ID；禁只写 `AC5` 或 `§4.1` 这种离开所在文档就找不到的局部编号。

## 一、标识总表

| 标识 | 含义 | 作用域 | 形态 |
| --- | --- | --- | --- |
| Epic | 一条完整业务能力 | 项目 | `epic-<name>`（目录） |
| Feature | epic 下的功能分组 | epic | `feature-<name>`（目录） |
| Story | 可独立验收的一条需求 | feature | `<domain>-<nnn>` |
| AC | 验收条款 Given-When-Then | story | `<story-id>-ac<n>` |
| R | 产品级业务规则，含字段约束取值 | story | `<story-id>-r<n>` |
| BR | 跨 story 的 epic 级规则 | epic | `<domain>-br<n>` |
| INV | 领域不变量 | 域 | `<domain>-inv<n>` |
| D | 技术设计决策 | story 或域 | `<story-id>-d<n>` 或 `<domain>-d<n>` |
| ADR | 架构决策记录 | 项目 | `adr-YYYYMMDD-<slug>` |

## 二、编号规则

- Story 号在域内分配，写在 `metadata.id`，全小写；分配后不重排、不复用。
- AC 和 R 标签一律带 story ID 前缀；`grep <story-id>` 同时命中定义与代码引用。
- epic 级规则用 `<域>-br<n>`；领域不变量用 `<域>-inv<n>`。
- 层与 ID 不混用：需求层只用 AC、R、BR 和 INV；技术契约层只用 D；架构裁定用 ADR。
- 域前缀不得取保留词 `AC`、`R`、`BR`、`INV`、`D`、`ADR` 或 `PLAT`；跨域约束归权威域或 `PLAT-INV<n>`。
- 禁裸 `D-<n>`、裸 `INV-N` 和 `ADR-0007` 短号；必须带 story 前缀、域前缀或完整日期制文件名。
- 拆分或合并 story 时，旧 ID 标 `superseded` 废弃，新 story 取新号；已删 ID 永不复用。

## 三、定义处与校验

| 类型 | 定义处 | 写法 |
| --- | --- | --- |
| Story | story frontmatter | `id: order-003` |
| AC、R | story 正文标签 | `**order-003-ac5**` |
| D | 契约决策行 | `order-003-d2` 或 `order-d4` |
| 字段约束 | story 字段约束表 | `order-003-r2` |
| BR | epic `_index.md` | `**order-br3**` |
| INV | `docs/domain/<域>.md` | `**order-inv6**` |
| ADR | ADR 文头 | `name: adr-YYYYMMDD-<slug>` |

- `docs/domain/<域>.md` 跑 `nexusops-knowledge docs new domain --slug <域>` 建骨架。
- 验收：`grep -rn "<ID>" docs <code-root>` 必须同时命中定义处和引用处。

## 四、测试层与引用

- AC 标注测试层级（`API`、`UI`、`E2E`、`UNIT`，可多选）；测试用例名、Allure 标题和 Gherkin 注释写全 AC ID。
- UI 或 E2E 型 AC 必须由对应层自动化引用；视觉或交互 AC 写明可观察的验收点。
- 代码注释内容在前、ID 在尾；ID 写全，不写 URL；只标类或方法级的非显然规则。

## 五、D 与 ADR 的边界

- D 与 ADR 的产出、连续编号与定义处归 `product-design:spec-design`；本文件只记编号形态与引用方式。
- ADR 用日期制 ID，`name` 就是 ID，不另写 `id`。

## 六、存量迁移

已有文档里的 `AC1`、`R1`、`BR-1`、域内决策短号、裸 `INV-N` 和 `ADR-0007` 短号，按「所属 story、域或日期式 ADR 加原序号」渐进迁移；迁移前保持原样，不强制一次改完。
