# 文档文头与固定结构机器检查（ADR + 需求文档）

> 2026-11-16 记录，未动代码。起点：`nexusops-rules docs check` 对 ADR 只查文件名（D03）与文头（D11），固定章节不查；固定结构是确定性规则，可进 B 拦截。
> 2026-11-16 追加：ADR 只是同源问题的一个实例——**需求文档（epic / story / spec）文头格式也不统一**，见第零节。
> 2026-11-16 进展：文头 schema 已拍板为 **YAML frontmatter**；插件模板 `pm-prd` / `pm-story-split` 与项目本地 `requirements-writing` 已更新；项目侧 48 篇需求文档已迁移（33 story + 3 epic + 3 feature + 9 spec）。剩余：CLI D20 实现/发版、reviewer 规则接线、存量 ADR 补段。

## 零、同源问题：文头与结构漂移不是 ADR 独有

### 0.1 需求文档文头现状（2026-11-16 实测）

| 文档类型 | 文头载体 | 现有字段 | 数量 |
| --- | --- | --- | --- |
| story | YAML frontmatter | 仅 `id` | 33 篇 |
| epic `_index.md` | 正文粗体行 | 版本 / 作者 / 日期 / 状态 | 3 篇 |
| spec | 正文粗体行 | 对应需规 / 追溯映射 / 状态 / 迁移名称（按需加老侧输入） | 9 篇 |
| ADR | YAML frontmatter | `title` / `description` / `status` / `decision_maker` / `id` | 40 篇 |

**诊断**：四种文档、三种载体、四套字段。story 只有 `id`，连 `title` / 父级都没有；epic / spec 的 `status` 在正文；ADR 在 frontmatter。机器无法统一读取，H1 与标题一致、状态枚举、作者、父级链路都查不了。

### 0.2 共同根因

- 规范分散在模板里，**模板本身就不一致**：`pm-prd` 的 epic 模板用正文粗体元数据，`pm-story-split` 的 story 模板只写 `id`；项目本地 `requirements-writing` 再分叉一次。
- docs check 只查零散字段（D03 / D11 / D17 / D18 等），没有统一文头 schema。
- 确定性结构（载体 / 字段集合 / 顺序 / H1 一致）应 B 级机检；内容语义（粒度、内容质量）不归 lint，继续走评审门。

### 0.3 结论

不逐条补散规则，按「文档类型 + 固定结构 schema」做规则族：

- **D19** `docs-adr-structure`：ADR 固定章节（本文原有重点）。
- **D20** `docs-requirements-header`：需求文档文头 schema（本次追加重点）。
- **D21** `docs-story-structure`：story 固定 H2 集合与顺序、AC/R 前缀。
- **D22** `docs-table-format`（可选）：表格分隔符统一，单独一条，不与文头问题混在一起。

## 一、ADR 现状

- 规则实现在独立仓 **nexusops-rules-cli** `src/docs/check.ts` + `catalog.ts`（当前 npm 2.10.0，D01–D18 已占用，新规则从 **D19** 起）。
- 本仓只在 [docs/references/lint-rules.md](../../docs/references/lint-rules.md) 登记索引、AGENTS.md 写 CLI 版本要求。
- 标题解析已做代码围栏感知（`check.ts` 约 1146 行），H2 写在 ``` 块内不会误报，可直接复用。
- ADR 模板方法论：[knowledge-methodology.md:58](../../plugins/ainmm/skills/ainmm-knowledge/references/knowledge-methodology.md#L58)——`adr-YYYYMMDD-<slug>.md`、标题 `# ADR：<决策标题>`、frontmatter `decision_maker` 必填、blockquote 只留 `> 来源: … · 落地: …`、正文固定 **背景 → 备选 → 结论 → 后果**。

## 二、建议检查项（D19 起步，后续 D20 / D21 / D22）

### 2.1 D19 `docs-adr-structure`

| # | 检查项 | 判定方式 |
| --- | --- | --- |
| 1 | H2 必备段：背景 / 备选 / 结论 / 后果 | 标题**前缀**匹配，允许 `结论（用户拍板）`、`后果与演进` 这类后缀 |
| 2 | 段落顺序 | 背景 → 备选 → 结论 → 后果；备选若存在必须在背景与结论之间 |
| 3 | 每段非空 | 标题到下一个 H1/H2 之间至少一行正文（防空壳） |
| 4 | `> 来源:` blockquote 存在 | 正则 `^> 来源[:：]`；`落地` 可缺 |
| 5 | frontmatter `title` == H1 文本 | 字符串相等，防改标题漏改 frontmatter |
| 6 | H1 恰好一个 | 计数（D07 现在只查「有」，不查唯一） |
| 7 | 备选不允许静默省段 | 段必须存在；确实无备选时正文写「无备选（单一可行路径）」 |

可选（W，待定）：`结论` 标题里重复日期/决策人（如 `## 裁定（2026-11-14，赵俊凯）`）——日期已在文件名、决策人已在 frontmatter，属冗余。

### 2.2 D20 `docs-requirements-header`（新增，建议全 B）

统一载体：**YAML frontmatter**（ADR 已在用，机器可读）。建议 schema：

| 文档类型 | 必需字段 | 禁止/备注 |
| --- | --- | --- |
| story | `id`、`title`、`type: story`、`epic`、`feature` | **禁 `status`**（状态只在 epic `_index.md`） |
| epic | `title`、`type: epic`、`version`、`author`、`date`、`status` | `status` 枚举：待实现 / 实现中 / 已实现 |
| spec | `title`、`type: spec`、`status`、`sources`、`trace` | `sources` 为需规链接列表；`trace` 为映射表路径 |

检查方式：

1. 四类文档存在 YAML frontmatter；
2. 按类型核对必需键齐全；
3. `title` == H1 文本；H1 恰好一个；
4. `status` 枚举合法；story 出现 `status` 即 B；
5. story `id` 符合 `<域>-<NNN>`；`epic` / `feature` 指向存在的目录；
6. 正文不再重复 frontmatter 已有字段（如 epic 正文的 `**状态**`、spec 正文的 `**状态**`）。

### 2.3 D21 `docs-story-structure`（建议 B）

- 固定 H2 集合：用户故事 / 验收标准（AC）/ 业务规则 / 依赖 / 非目标；`背景与范围` 是否纳入待定（当前 17/33 有）。
- 顺序固定，段非空。
- AC / R 编号带 story ID 前缀。
- 字段约束表存在性建议 W（关键词启发式），除非引入显式声明。

### 2.4 D22 `docs-table-format`（可选，W 或 B）

分隔符统一 `| --- | --- |`，只查分隔符形态与列数匹配，不查列宽对齐（避免大 diff）。自研插件 64 份文档实测 23 种风格，可一次性规范；与本次文头问题分开推进。

## 三、存量迁移成本

**ADR（40 篇，2026-11-16 实测）**

| 偏差 | 篇数 | 说明 |
| --- | --- | --- |
| 缺 `备选` 段 | 12 | 含 1 篇写成 `否决的备选` |
| 缺 `结论` 段 | 4 | 写成 `裁定`（`裁定（2026-11-14，赵俊凯）` 等） |
| 缺 `后果` 段 | 2 | 写成 `影响` |
| 缺 `> 来源` | 2 | — |
| title ≠ H1 / 多 H1 / 空段 | 0 | 这三项零成本上线 |

**需求文档（45 篇）**

- 33 篇 story：补 `title` / `type` / `epic` / `feature`（不加 `status`）。
- 3 篇 epic + 9 篇 spec：正文粗体元数据迁 frontmatter，正文删重复字段。
- 模板源头同步：`plugins/product-design` 的 `pm-prd` / `pm-story-split` 模板 + 项目本地 `requirements-writing`；不改源头，新文档仍会漂移。

## 四、明确不查（内容层）

- 段是否写实、备选是否真被考虑、结论是否真被拍板——语义判断，交评审/人工。
- story 粒度、AC 是否可独立判定、业务规则是否完整——归 `agile-dev:product-reviewer`，不进 lint。
- 段落最小行数/字数、结论标题里的日期/决策人冗余——启发式噪音大，最多 W。
- 文件名正则——D03 已覆盖，不重复。

## 五、落点与顺序

1. **定 schema**：确认 D20 字段表与载体（YAML frontmatter）、story 是否加 `title/epic/feature`、epic/spec 是否引入稳定 ID。
2. **改上游模板**：`plugins/product-design` 的 `pm-prd` / `pm-story-split` 模板改为统一 frontmatter；项目本地 `requirements-writing` 同步或引用插件模板。
3. **CLI 仓实现**：D19 先落地；D20 / D21（/ D22）按同一规则族实现，测试覆盖缺字段、H1 不一致、story 带 status、正文重复字段等用例。
4. **CLI 发版**（≥ 2.11.0），本仓更新 [lint-rules.md](../../docs/references/lint-rules.md) 索引 + AGENTS.md 版本要求。
5. **存量迁移**：ADR 一轮补段（约 15 篇）；需求文档 45 篇文头 frontmatter 化；跑 `nexusops-rules docs check` 零 B 命中后提交。
6. 同思路后续扩到 debt 详情固定小节（成因与取舍 / 影响 / 偿还 / 证据）。

## 六、待定

- [x] **载体**：统一 YAML frontmatter（已拍板并迁移）。
- [x] **story 字段**：`id`/`title`/`type`/`epic`/`feature`（已迁移）；`status` 保持禁止，状态只在 epic。
- [x] **epic / spec 是否引入稳定 ID**：epic/feature/spec 用路径 slug，不新增编号；story 保持 `<域>-<NNN>`（已按此迁移）。
- [x] **字段命名**：`author` / `date` / `status` / `status_note` / `sources` / `trace` / `migration` / `legacy_input` / `related` / `domain` / `rules`（已按此迁移）。
- [ ] **`背景与范围`**：纳入 story 固定章节（当前 17/33 有）还是从存量删除？
- [ ] **表格分隔符**：是否单列 D22 一次性规范（建议是，但与文头问题分开）。

## 七、回退

- 规则只新增不改旧档位：回退 = CLI 删 D19/D20 + 存量 frontmatter 保留（不影响阅读，只是多了规范字段）。
- 若存量迁移量大到阻塞，可先做「H1 == title / 单 H1 / story 无 status」三项零成本检查，其余后置。

## 八、证据

- 需求文档文头实测：33 篇 story 仅 `id`；3 篇 epic + 9 篇 spec 无 frontmatter、正文粗体元数据；40 篇 ADR 为完整 frontmatter。
- 模板源头：[pm-prd/SKILL.md](../../plugins/product-design/skills/pm-prd/SKILL.md)（epic 正文粗体元数据）、[pm-story-split/SKILL.md](../../plugins/product-design/skills/pm-story-split/SKILL.md)（story 仅 `id`）。
- 现有规则目录：[catalog.ts](../../../nexusops-rules-cli/src/docs/catalog.ts)（D01–D18）——本仓外路径，仅本机查阅。
- ADR 现状审计数据见第三节；表格分隔符 23 种风格为 D22 的独立证据。