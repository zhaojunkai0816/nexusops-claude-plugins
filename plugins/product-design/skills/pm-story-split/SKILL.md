---
name: pm-story-split
description: >
  在 feature 文件夹下拆 story-*.md（纵向切片 + INVEST + 只写功能 + Given-When-Then AC + 业务规则与字段约束表），建立需求文档体系 epic-feature-story 三层中的 story 层。
  落盘到 requirements/epic-<name>/feature-<name>/story-<简短标识>.md。
  当用户说"用户故事"、"需求拆解"、"AC"、"Story拆分"、"拆需求"、"拆feature"、"写user story"、
  "验收标准"、"拆story"、"写story文件"、"story切片"时触发。
  不要用于：epic 级文档（查 product-design:pm-prd）、优先级排序（查 product-design:pm-prioritize）。
argument-hint: "feature 描述或 epic _index.md 的某个 feature，如：拆 feature-authentication 的登录相关 story"
---

# pm-story-split —— 拆 story-*.md

把一个 feature 拆成若干 `story-*.md`——每个 story 是独立可交付的用户故事 + AC + 业务规则，符合 INVEST 原则、纵向切片、只写功能。这是需求文档体系 epic-feature-story 三层中的 **story 层**。

> 文档体系规约（story vs spec 边界 / 命名 / 产品视角 / 卡片风格 / 红线）见同插件 `product-design:product-design-method` 的 references/requirements-lifecycle.md，本 skill 只给拆分流程与模板，不重复规约。

## 定位（在三层体系中）

- **epic 层**（`/product-design:pm-prd` 产）：`requirements/epic-<name>/_index.md` —— epic 概述 + 各 feature 描述 + 实现顺序。
- **story 层**（本 skill 产）：`requirements/epic-<name>/feature-<name>/story-*.md` —— 用户故事 + AC + 业务规则 + 依赖。
- **详设层**（story 进入技术设计时）：`docs/spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md` 每 story 必产（交付设计：范围边界 / 核心链路 / 分层落位 / 技术决策 / 技术债 / 验收锚点）；同目录 `_baseline.md` 仅当同 feature 有 ≥2 个 story 共享非平凡呈现/交互/契约设计时建（共享基线，story spec 引用不重抄）——spec 目录镜像 requirements，禁止平铺。

> 判据：本 skill 产 **story 级**（讲"做什么"），不是 epic 级、不是 spec 级。story 只写功能与约束值，字段呈现/交互细节移 `spec/`，不塞回 story（红线）。

## 工作方式

- 输入一个 feature 的描述（或 epic `_index.md` 里某 feature 段）→ 在该 feature 文件夹下拆 `story-*.md`
- 纵向切片：每个 story 是端到端可交付的一小片（含前后端 + AC），不是按技术层横切（"前端 story / 后端 story"是反模式）
- INVEST 校验每个 story
- 产品视角：story 是产品设计规格，禁掺代码实现
- 卡片风格，少用表格

## 输入要求

| 字段 | 必填 | 说明 |
|------|------|------|
| feature 描述 | 是 | 要拆的 feature 做什么，可粘贴 epic `_index.md` 的 feature 段 |
| 已知 story 边界 | 否 | 用户若已有 story 划分则按其；否则按拆分模式自动拆 |
| 业务规则 | 否 | 已知规则直接填，未知则标注"[业务规则待确认]" |
| 字段约束 | 否 | 已知的必填 / 长度 / 唯一 / 格式 / 默认值直接填；未知标 `[约束待确认]`，不臆造（涉及输入 / 数据写入 / 状态流转时最终必产，见第三步） |

## 第一步：feature 需求全貌梳理

提取 feature 里的：
- **涉及角色**：谁会用？（终端用户、管理员、运营...）
- **核心流程**：主路径是什么？有哪些分支路径？
- **业务规则**：有哪些约束和条件？哪些是跨 AC 的不变量、哪些是字段级取值（必填 / 长度 / 唯一 / 默认值）？
- **功能点**：feature 要交付哪些可独立验证的功能

## 第二步：选择拆分模式

**6 种 story 拆分模式（按 feature 特点选择）**：

| 拆分模式 | 适用场景 | 示例 |
|---------|---------|------|
| **按工作流步骤** | feature 是一个完整流程 | 下单流程 → 选商品/填地址/选支付/确认订单 |
| **按业务规则变体** | 同一功能有多种规则 | 优惠计算 → 满减/折扣券/积分抵扣/组合优惠 |
| **按数据操作（CRUD）** | feature 围绕一个数据对象 | 地址管理 → 新增/编辑/删除/设为默认 |
| **按角色视角** | 多角色使用同一功能 | 订单管理 → 用户看订单/商家处理订单/运营查数据 |
| **按复杂度递进** | 功能有简单版和完整版 | 搜索 → 关键词搜索/筛选过滤/搜索建议/搜索历史 |
| **按交互域** | feature 是整页 / 整模块迁移，一个页面承载多种操作 | 地区设置页 → 查看分类 / 维护分类 / 归类城市 / 保存 |

> **选择原则**：先看 feature 像哪种模式，混合型组合使用。目标是每个 story 端到端可交付、可在 1 个迭代内完成。

> **既有 feature 增量**：往已有 feature 加 story 前，先列现有 story 的拆分轴与体量，新 story 必须与同一拆分轴一致；业务对象或隔离维度不同 → 先回 `/product-design:pm-prd` 拆 feature，不硬塞进现有 feature。

**拆分粒度校准**：
- 拆出 story 数 < 2 个 → 可能拆得太粗，检查是否有隐藏子功能
- 拆出 story 数 > 8 个 → 可能拆得太细或 feature 本身该是多个 feature，建议回看 epic `_index.md` 的 feature 划分
- **一个用户目标**：一个 story 只承载一个用户目标；用户故事里出现第二个「我希望」→ 检查是否该拆
- **一个交互域**：一个 story 不得覆盖 ≥2 个可独立交付的交互域（如查看 / 维护 / 搬运 / 保存）；整页、整模块迁移默认按交互域拆
- **兄弟对照**：单 story 的 AC 数 ≥ 同 feature 兄弟 story 中位数的 2 倍，或绝对值 > 20 → 强制拆分复核；不拆须在拆分说明中给理由
- **纵向切片**：每个 story 端到端（含前端交互 + 后端逻辑 + AC），禁横切"前端 story / 后端 story"（横切 story 无法独立交付）

> **拆分粒度拿不准** → 必读 [references/story-granularity.md](references/story-granularity.md)（story 范围 / 兄弟对照 / feature 边界的判据与反例）；粒度已清晰、按上述模式与校准规则可直接拆时，不要加载该 reference。

## 第三步：写 story-*.md

每个 story 一个文件 `story-<简短标识>.md`（**简短标识取内容语义**，如 `todo-lists` / `清单导出`；不是 `todo-001` 这类 ID 编号——文件名不承载 ID），按以下模板（产品视角，只写功能与约束值）：

```markdown
---
id: {DOMAIN}-{NNN}          # story 稳定 ID：域前缀 + 域内序号，分配后不重排不复用（规则见 requirements-lifecycle 第十二节）
title: story-{简短标识}：{中文名}
type: story
epic: epic-{name}
feature: feature-{name}
---
# story-{简短标识}：{中文名}

## 用户故事

作为{真实用户角色}，我希望{做某事}，以便{业务价值}。

## 验收标准（AC）

- **{DOMAIN}-{NNN}-AC1（正常）**：Given {业务前提}，When {用户操作}，Then {预期业务结果}。
- **{DOMAIN}-{NNN}-AC2（异常）**：Given {异常前提}，When {用户操作}，Then {业务反馈/处理}。
- **{DOMAIN}-{NNN}-AC3（边界）**：Given {边界条件}，When {用户操作}，Then {预期处理}。
...

> **非功能要求（性能/容量/并发）**：有可量化指标时同样写成 AC（如「列表页 P95 ≤ 300ms @100 并发」），它是开发编码评估与 Gate5 性能验证的依据；没有指标不臆造，交技术侧评估后回填，不把「要快」当目标。

## 业务规则

### 不变量 / 跨 AC 约束

- **{DOMAIN}-{NNN}-R1** {产品级行为约束1，如"空间必须始终保留至少一名管理员"}
- **{DOMAIN}-{NNN}-R2** {产品级行为约束2}

### 字段约束（业务定值）

| 编号 | 字段 | 约束（单维度） | 业务理由 | 越界行为（AC） |
|------|------|----------------|----------|----------------|
| {DOMAIN}-{NNN}-R3 | phone | 必填 | 通知唯一通道 | AC4 |
| {DOMAIN}-{NNN}-R4 | phone | 长度 = 11 位数字 | 与手机号口径一致 | AC5 |
| {DOMAIN}-{NNN}-R5 | phone | 格式 `^1\d{10}$` | 通知唯一通道 | AC5 |

## 依赖

- 依赖 [story-xxx](story-xxx.md) 的 {什么}
- 被依赖：{其他 story 依赖本 story 的什么}

## 非目标（按需）

- {明确不做什么，划边界}
```

### 字段约束表规则

涉及用户输入 / 数据写入 / 状态流转的 story 必产；纯查询、纯展示可省。

- **只收业务拍板的值**：必填与否、长度上限、唯一性、格式、取值范围、默认值、枚举取值——换个人来定、业务方会反对的那些。**不收** 校验时序（哪层先校验）/ trim 的实现方式 / DB 类型 / 字符集 / 错误文案措辞 / 控件选型（这些是约束的机械推导或呈现工艺，归 `spec/` / `architecture/`）。
- **编号用同一 R 空间**：字段约束与不变量共用连续 `R<n>` 序号，不新增前缀；多行可指向同一条 AC，所以字段多时约束行变多而 AC 数量不膨胀。
- **一行一个约束维度**：同一字段的必填 / 长度 / 格式 / 唯一 / 默认值各占一行、各拿一个 `R<n>`（如 phone 的必填与长度分开）。判据是**能否独立失败**——构造一个输入能让某一维度失败而其他维度成立，就必须拆；限定语（大小写不敏感、是否忽略首尾空格）属于该谓词的语义，随行一起写、不单拆。同一谓词的多组边界值（min-1/min/max/max+1）是用例集，不算多行。
- **每行可对账**：约束 + 业务理由 + 越界行为（AC）三列必填；无用户可见越界的在「越界行为」写「内部不变式」，且**内部不变式仅限领域不变量**（如「至少保留一名管理员」）——数据形状 / 接口字段 / 序列化口径不算，一律归 `spec/` / 契约 / `architecture/`。
- **单源**：取值只在这里定义；`spec/` 的字段卡片写呈现（顺序 / 分组 / 空态 / 文案）并引用 `R<n>`，不重抄取值。

### ID 规则

story frontmatter 的 `id:` 是稳定 ID 的真相源，文件名不承载 ID；AC / R 标签一律带 story 前缀（`<ID>-AC<n>` / `<ID>-R<n>`），便于 `grep <ID>` 同时命中需求定义与代码引用。epic 级规则用 `<域>-BR<n>`，域内不变量 `<域>-INV<n>`，跨域不变量 `INV-<n>`——缩写含义与完整编号规则见 `product-design:product-design-method` 的 requirements-lifecycle 第十二节。

### 文头 schema

需求文档统一三键信封 `name` / `description` / `metadata`；story 在 `metadata` 写 `type: story`、`id`（全小写，如 `order-003`）、`status`（`planned / in_progress / blocked / implemented`）、`originSessionId`；AC/R 标签随 ID 小写。完整 schema 见 requirements-lifecycle 第十三节。

## story 质量评估

### AC 质量评估

每条 AC 必须满足：
- **具体**：Given 有明确业务前提（如"用户已登录且余额≥100"），而非"用户已登录"
- **可测试**：Then 有可验证的业务结果（如"订单状态变为已支付且扣减余额"），而非"支付成功"
- **业务行为**：主语是用户行为，禁接口动词（拉取/返回/调用），禁字段清单当 AC
- **单一判定**：一条 AC 只含一个可独立判 pass/fail 的结果；同一操作下多个独立结果（如字段集、必填标记、提示文案、初始值）拆成多条
- **单一场景**：一条 AC 只覆盖一个 Given 分支；权限有无、修改/删除等不同场景各成一条，禁在 Given 里用"或"、在 Then 里并列分支
- **覆盖边界**：每个 story 至少 1 条正常 AC + 1 条异常 AC；涉及输入 / 数据写入 / 状态流转的另需至少 1 条**边界 AC**（空值 / 超限 / 重复提交 / 状态非法转换至少覆盖其一，与字段约束行的「越界行为」呼应）

> 边界：同一业务结果的多个自然 UI 效果不拆（如「提示保存成功、关闭弹窗、列表刷新」是一条保存结果，不是三条 AC）。

### 字段约束行质量评估

每行必须满足：
- **单一维度**：一行一个可独立失败的约束（必填 / 长度 / 格式 / 唯一 / 默认值各一行）；「必填、11 位、1 开头」这种同行多约束 = 一行拆三行
- **有值有理由**：约束可判定（不写「合理长度」「必要字段」），业务理由说清为什么这么定（「通知唯一通道」「打印联行长限制」）
- **有承接**：越界行为指向具体 AC；无用户可见越界写「内部不变式」，且只能用于领域不变量（数据形状 / 接口字段不算）
- **业务级**：只收业务拍板值（见上方字段约束表规则），trim 实现 / 校验时序 / DB 类型 / 文案措辞不收
- **不重述 AC**：AC 已写的用户可见行为不在约束行复述，约束行只给值和依据

### 业务规则质量评估

每条 R（含字段约束行）必须满足：
- **单一谓词**：一条 R 只表达一个约束、只有一个失败原因。构造一个输入能让子句 A 失败而 B 成立（「过滤区分大小写」成立但「不做拼音匹配」不成立）→ 必须拆条；限定语（大小写不敏感、是否忽略首尾空格）属于谓词语义，随谓词一起写。同一谓词的多组边界值是用例集，**不是**多条规则
- **互补不复述**：AC 验用户可观察行为，R 只写 AC 表达不了的产品级约束；AC 已覆盖的行为不在 R 复述（用「见 ACx」引用）
- **可承接**：每条 R 要么有 AC 印证，要么注明「内部不变式 / 不可直接验收」（内部不变式仅限领域不变量；数据形状 / 接口字段 / 序列化口径不算）；两者皆无视为漏 AC
- **产品级**：不写实现口径——数据更新策略（「只更新非空字段」）、存储 / 序列化口径（「统一为多值」）、操作顺序（「先删明细再删主单」）、并发策略、单号生成机制归 `spec/` / `architecture/`；产品侧只写用户可观察结果（如「未修改的字段保持原值」）
- **单一事实源**：同一约束只在一处（AC 或 R）定义，另一处引用

## 第四步：INVEST 校验

对每个 story 逐项校验：

| 原则 | 校验问题 | 不通过的处理 |
|------|---------|------------|
| **I**ndependent | 删掉这个 story，其他 story 还能独立交付吗？ | 有循环依赖的 story 需合并或重新拆 |
| **N**egotiable | story 描述的是"做什么"还是"怎么做"？ | 删掉实现细节，只保留用户价值 |
| **V**aluable | 这个 story 交付后，用户能感知到价值吗？ | 纯技术重构 story 需挂靠到用户可感知的功能 |
| **E**stimable | 需求清楚到能估算吗？ | 估算分歧大说明需求不清，先澄清 |
| **S**mall | 一个迭代内能完成吗？ | 超出的 story 继续拆 |
| **T**estable | AC 是否具体到 QA 可以直接写测试用例？字段约束行是否有明确值供 QA 写边界用例？ | 补充具体的边界值和预期结果 |

不通过的项标注警告并建议修正方案。

## 落盘与文档体系

落盘到项目 `requirements/epic-<name>/feature-<name>/story-<简短标识>.md`：

```
requirements/
  epic-<name>/
    feature-<name>/
      story-<简短标识1>.md    ← 本 skill 产
      story-<简短标识2>.md
```

- story 文件名 `story-` 前缀 + 简短标识（英文 kebab 或中文短语均可，同 feature 文件夹内不重复）；**简短标识取内容语义，禁直接用稳定 ID 编号**（`story-todo-001`、`story-ORDER-003` 这类文件名检索不出内容）。
- feature 文件夹若只有 `.gitkeep` 占位，落首个 story 时一并删除该 `.gitkeep`（目录已非空，占位无意义）。
- story 文头 frontmatter 必写 `id`/`title`/`type`/`epic`/`feature`（分配后不重排不复用），AC / R 标签带该前缀；文件名不承载 ID（规则见 requirements-lifecycle 第十二、十三节）。
- **story 只写功能与约束值**：字段呈现 / 交互 / 状态机 / 文案细节移 `docs/spec/epic-<kebab>/feature-<kebab>/story-<简短标识>.md`（每 story 产交付设计）；跨 story 共用的呈现/交互/契约结构进同目录 `_baseline.md` 共享基线。字段约束取值留本文档的字段约束表（`spec/` 引用 `R<n>` 不重抄）。
- **story 文头不写状态字段**（状态只在 epic `_index.md` 顶部）；**待确认事项只在 epic `_index.md` 维护**，story 仅列本 story 专属未决点，与 epic 重复的引用 epic、不重写。
- **拆分说明**：拆完后给一行拆分轴 + 独立交付块清单（写进 epic `_index.md` 的 feature 段或评审材料，不进 story 文件），供评审对照粒度，不靠体感。
- **拆分 / 重编号影响面**：AC/R/D ID 是跨文档与代码的追溯锚点；拆分 story 或重编 AC/R/D 后，同批列出并更新引用方（spec、测试、映射表、epic 索引），避免 ID 悬空；**D 随决策内容走，拆分 / 合并不重编**（story 级 D 上收基线保持原号，不改成域前缀）。
- 文档体系分流规则详见同插件 `product-design:product-design-method` 的 references/requirements-lifecycle.md。

## 红线

1. **story 是产品视角**：禁掺权限码/API 路径/类名/技术机制/DB 字段/实现口径（数据更新策略、存储形态、操作顺序、并发策略、单号生成机制）（"产品经理关心的还是程序员关心的"判据，业务规则留、实现手段去）。
2. **story 只写功能与约束值**：字段呈现（顺序 / 分组 / 空态 / 文案）/ 交互结构 / 状态机归 `spec/`，不塞回 story；字段的**约束取值**（必填 / 长度 / 唯一 / 默认值）留 story 字段约束表，不推给 `spec/`。
3. **AC 是业务行为**：Given-When-Then 主语是用户行为，禁接口动词（拉取/返回/调用），禁字段清单当 AC。
4. **纵向切片**：每个 story 端到端可交付，禁横切"前端 story / 后端 story"。
5. **依赖用可跳转 markdown 链接**：story 间/feature 间依赖用 `[xxx](xxx.md)` 链接，不用纯文本。**story 不反向挂 spec 链接**（spec→story 单向）。
6. **不手写 epic**：epic 由 `/product-design:pm-prd` 产，本 skill 只在 feature 文件夹下拆 story。
7. **文头必填且带前缀**：story frontmatter 缺 `id`/`title`/`type`/`epic`/`feature` 任一，或 AC / R 标签仍是裸 `AC1` / `R1` → 返工；ID 是跨文档与代码追溯的锚点。
8. **AC 一条一个可判定结果**：多个独立结果 / 多个 Given 分支混装 → 返工拆条（同一业务结果的多个自然 UI 效果除外）。
9. **业务规则与 AC 互补**：R 复述 AC、同一约束多头定义、无 AC 承接又不注明不可验收 → 返工。
10. **含输入的 story 缺字段约束表 → 返工**：表单 / 筛选 / 数据写入 / 状态流转类 story 无字段约束表，或约束行缺「值 / 理由 / 越界 AC」任一列 → 返工；取值写进 `spec/` 不写 story → 返工（单源在 story）。
11. **一条 R 混装多个可独立失败的约束 → 返工**：必须按失败独立性拆成多条 R（「A 失败而 B 成立」即独立）；同一谓词的多组边界值不算多约束，不拆。

## 输入不足处理

- **没给 feature**：用 AskUserQuestion 问要拆哪个 feature（候选从 epic `_index.md` 的 feature 划分列），不猜。
- **仅一句话 feature**：先输出 feature 功能全貌脑图，确认范围后再拆 story
- **feature 太大（超过 8 个 story）**：建议回看 epic `_index.md` 的 feature 划分，可能该拆成两个 feature
- **缺业务规则 / 缺字段约束**：标注"[业务规则待确认]"，字段取值未知标 `[约束待确认]` 并列进 epic `_index.md`，给可能的假设供用户确认，不臆造值

## 相关技能

- `/product-design:pm-prd`：先写 epic `_index.md` 明确 epic 边界与 feature 划分，再用本 skill 拆 story
- `/product-design:pm-brainstorm`：feature 还在脑暴阶段（未确认要做）→ 先脑暴入 backlog，确认要做再走本 skill
- `/product-design:pm-prioritize`：多个 story 并行时排优先级、规划 Sprint（排序结果落 backlog，不进 requirements story）
