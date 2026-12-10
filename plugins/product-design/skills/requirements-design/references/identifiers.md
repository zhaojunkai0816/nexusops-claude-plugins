# 需求与决策标识符

> 文档与代码互相引用时用可解析 ID；禁只写 `AC5` / `§4.1` 这种离开所在文档就找不到的局部编号。

## 一、标识总表

| 标识 | 含义 | 作用域 | 形态 |
| --- | --- | --- | --- |
| Epic | 一条完整业务能力 | 项目 | `epic-<name>`（目录） |
| Feature | epic 下的功能分组 | epic | `feature-<name>`（目录） |
| Story | 可独立验收的一条需求 | feature | `<DOMAIN>-<NNN>` |
| AC | 验收条款 Given-When-Then | story | `<STORY-ID>-AC<n>` |
| R | 产品级业务规则（含字段约束取值） | story | `<STORY-ID>-R<n>` |
| BR | 跨 story 的 epic 级规则 | epic | `<DOMAIN>-BR<n>` |
| INV | 领域不变量 | 域 | `<DOMAIN>-INV<n>` |
| D | 技术设计决策 | story / 域 | `<STORY-ID>-D<n>` / `<DOMAIN>-D<n>` |
| ADR | 架构决策记录 | 项目 | `adr-YYYYMMDD-<slug>` |

## 二、编号规则

- Story 号在域内分配，写在 `metadata.id`，全小写；分配后不重排、不复用。
- AC / R / story 级 D 一律带 story 前缀；`grep <STORY-ID>` 同时命中定义与代码引用。
- 层 ↔ ID 不混用：需求层只用 AC / R / BR / INV；技术契约层只用 D；架构裁定用 ADR。
- 域前缀不得取保留词 `AC` / `R` / `BR` / `INV` / `D` / `ADR` / `PLAT`。
- 禁裸 `D-<n>`、裸 `INV-N`、`ADR-0007` 短号；必须带 story / 域前缀或完整日期制文件名。
- 跨域约束归权威域或 `PLAT-INV<n>`。

## 三、D 决策归属

- story 级 `<STORY-ID>-D<n>` 定义在 story 契约；域级 `<DOMAIN>-D<n>` 定义在 feature 基线。
- 全域连续编号：新增前 `grep -rn "<DOMAIN>-D[0-9]*" docs` 取最大值 +1，禁各 feature 从 1 重编。
- 同一决策只在定义处出现一次；引用基线写「D 编号 + 节锚点」。
- 上收 / 下沉只换定义位置、ID 不变；换前缀同批全量重映射，旧号不复用。

## 四、引用与治理

- 字段约束用同一 R 空间：字段约束表编号列就是 `R<n>`，与不变量共用连续序号。
- AC 标注测试层级（`API/UI/E2E/UNIT`，可多选）；测试用例名 / Allure 标题 / Gherkin 注释写全 AC ID。
- UI / E2E 型 AC 必须由对应层自动化引用；视觉 / 交互 AC 写明可观察验收点。
- ADR 用日期制 ID；`name` 就是 ID，不另写 `id`；禁短号。
- 代码注释：内容在前、ID 在尾；ID 写全，不写 URL；限类 / 方法级非显然规则。
- ID 生命周期：改名 / 移动只改索引路径，ID 不变；拆分 / 合并旧 ID 标 `superseded` 废弃，新 story 取新号；已删 ID 永不复用。

## 五、定义处与校验

| 类型 | 定义处 | 写法 |
| --- | --- | --- |
| Story | story frontmatter | `id: order-003` |
| AC / R | story 正文标签 | `**order-003-ac5**` |
| D | 契约决策行 | `order-003-d2` / `order-d4` |
| 字段约束 | story 字段约束表 | `order-003-r2` |
| BR | epic `_index.md` | `**order-br3**` |
| INV | `docs/domain/<域>.md` | `**order-inv6**` |
| ADR | ADR 文头 | `name: adr-YYYYMMDD-<slug>` |

- `docs/domain/<域>.md` 跑 `nexusops-knowledge docs new domain --slug <域>` 建骨架。
- 验收：`grep -rn "<ID>" docs <code-root>` 必须同时命中定义处与引用处。

## 六、存量迁移

已有文档里的 `AC1` / `R1` / `BR-1` / 域内决策短号 / 裸 `INV-N` / `ADR-0007` 短号，按「所属 story / 域 / 日期式 ADR + 原序号」渐进迁移；迁移前保持原样，不强制一次改完。
