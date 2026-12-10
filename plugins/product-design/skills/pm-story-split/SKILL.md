---
name: pm-story-split
description: >-
  当用户说"用户故事"、"需求拆解"、"写 user story"、"拆分 story"、"拆 feature"、"AC"、"验收标准"时使用。
argument-hint: "feature 描述或 epic _index.md 的某个 feature，如：拆 feature-authentication 的登录相关 story"
---

# story 拆分

把一个 feature 拆成若干 `story-*.md`。每条 story 是可独立交付的用户故事，包含 AC 和业务规则。story 只写功能与约束值；字段呈现和交互细节移到交付设计或共享基线。

拆分前若不确定 story 与契约的边界，读 `product-design:requirements-design` 正文的「story、契约与交付设计的边界」节。规约已清楚就不加载。

## 输入

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| feature 描述 | 是 | 要拆的 feature 做什么，可粘贴 epic `_index.md` 对应段 |
| 已知 story 边界 | 否 | 用户若已有 story 划分就按其划分，否则按拆分模式自动拆 |
| 业务规则 | 否 | 已知规则直接填，未知标「[业务规则待确认]」 |
| 字段约束 | 否 | 已知值直接填，未知标「[约束待确认]」，不臆造 |

## 拆分流程

### 第 1 步：梳理 feature 全貌

- 列出涉及角色：谁会用，包括终端用户、管理员和运营。
- 列主路径与分支路径。
- 区分规则层级：跨 AC 的不变量，与字段级取值（必填、长度、唯一和默认值）。
- 列可独立验证的功能点。

完成判据：能写出一条用户目标与至少一个异常分支。

### 第 2 步：选拆分模式

| 拆分模式 | 适用场景 | 示例 |
| --- | --- | --- |
| 按工作流步骤 | feature 是一个完整流程 | 下单流程拆成选商品、填地址、选支付和确认订单 |
| 按业务规则变体 | 同一功能有多种规则 | 优惠计算拆成满减、折扣券、积分抵扣和组合优惠 |
| 按数据操作（CRUD） | feature 围绕一个数据对象 | 地址管理拆成新增、编辑、删除和设为默认 |
| 按角色视角 | 多角色使用同一功能 | 订单管理拆成用户看订单、商家处理订单和运营查数据 |
| 按复杂度递进 | 功能有简单版和完整版 | 搜索拆成关键词搜索、筛选过滤、搜索建议和搜索历史 |
| 按交互域 | feature 是整页或整模块迁移 | 地区设置页拆成查看分类、维护分类、归类城市和保存 |

- 先看 feature 像哪种模式，混合型组合使用。
- 目标是每条 story 端到端可交付，并在一个迭代内完成。
- 往已有 feature 加 story 前，先列现有 story 的拆分轴与体量；新 story 必须与同一拆分轴一致。
- 业务对象或隔离维度不同时，先回 `/product-design:pm-prd` 拆 feature，不硬塞进现有 feature。

### 第 3 步：校准粒度

命中任一即调整：

- story 数少于 2：可能太粗，检查是否有隐藏子功能。
- story 数超过 8：可能太细，或 feature 本身该拆成多个 feature，回看 epic `_index.md`。
- 一条 story 出现第二个「我希望」：检查是否该拆。
- 一条 story 覆盖两个以上可独立交付的交互域（查看、维护、搬运或保存）：拆。
- 单 story 的 AC 数达到同 feature 兄弟 story 中位数的 2 倍，或超过 20：强制拆分复核；确需保留须在拆分说明中给理由。
- 每条 story 端到端，包含前端交互、后端逻辑和 AC。
- 禁止横切「前端 story 与后端 story」；横切 story 无法独立交付。

拿不准就读 [references/story-granularity.md](references/story-granularity.md)，里面有 scope、兄弟对照和 feature 边界的判据与反例。粒度已清晰就不加载。

### 第 4 步：写 story-*.md

主会话先跑 CLI 生成骨架，文头、小节和 `status.yaml` 登记都由 CLI 完成；PM 只填正文：

```bash
nexusops-knowledge docs new story --epic <epic-kebab> --feature <feature-kebab> \
  --slug <简短标识> --id <域>-<nnn> --title "<中文名>" --session <会话 ID>
```

生成后填内容：用户故事、Given-When-Then AC、业务规则与字段约束表、依赖和非目标。字段约束表规则与 ID 规则见下。

#### 字段约束表规则

涉及用户输入、数据写入或状态流转的 story 必产字段约束表；纯查询、纯展示可以省。

- 没有字段约束表，或约束行缺「值、理由、越界 AC」任一列，返工。
- 字段约束与不变量共用连续的 `R<n>` 序号，不新增前缀。
- 一条 AC 可以承接多行约束。字段多时约束行变多，AC 数量不膨胀。
- 取值只在这里定义。spec 契约、feature 基线、交付设计和代码只引用 `R<n>`，不重抄取值。
- 取值写进交付设计、契约或基线、不写 story，同样返工，因为单源在 story。

#### ID 规则

- story 稳定 ID 写在 `metadata.id`，形如 `<域>-<NNN>`，全小写，域内分配后不重排、不复用。
- AC 和 R 标签一律带 story ID 前缀：`<id>-ac<n>` 或 `<id>-r<n>`，便于 `grep <id>` 同时命中需求定义与代码引用。
- epic 级规则用 `<域>-br<n>`；领域不变量用 `<域>-inv<n>`。
- 域前缀不得取保留词 `AC`、`R`、`BR`、`INV`、`D`、`ADR` 或 `PLAT`；跨域约束归权威域或 `PLAT-INV<n>`。
- AC 标注测试层级（`API`、`UI`、`E2E`、`UNIT`，可多选）；测试用例名、Allure 标题和 Gherkin 注释写全 AC ID。
- 拆分或合并 story 时，旧 ID 标 `superseded` 废弃，新 story 取新号；已删 ID 永不复用。
- 验收：`grep -rn "<ID>" docs <code-root>` 必须同时命中定义处和引用处。
- D 决策与 ADR 的编号归 `product-design:spec-design`，本 skill 不展开。
- 完整标识总表、定义处、测试层引用与存量短号迁移见 [identifiers.md](references/identifiers.md)。

#### 文头

文头由 `nexusops-knowledge docs new story` 生成，不手写；story 文头不写 `status`，状态由 CLI 写入 feature 的 `status.yaml`，story ID 为 key。

### 第 5 步：质量评估

#### 产品视角

- story 只写用户可观察的行为与约束，不写权限码、API 路径、类名、方法名、DB 字段或技术机制。
- 字段呈现细节，包括顺序、分组、空态、文案和控件，移到交付设计或共享基线。
- 判定口诀：产品经理或用户关心，留下；程序员关心，移走。

#### AC 质量

每条 AC 必须满足：

- 具体：Given 有明确业务前提，例如「用户已登录且余额不少于 100」，不是「用户已登录」。
- 可测试：Then 有可验证的业务结果，例如「订单状态变为已支付且扣减余额」，不是「支付成功」。
- 业务行为：主语是用户行为，禁用接口动词（拉取、返回、调用），禁把字段清单当 AC。
- 单一判定：一条 AC 只含一个可独立判 pass/fail 的结果。同一操作下的字段集、必填标记、提示文案和初始值分别成条。
- 单一场景：一条 AC 只覆盖一个 Given 分支。权限有无、修改或删除等不同场景各成一条；禁止在 Given 里用「或」，也禁止在 Then 里并列分支。
- 覆盖边界：每条 story 至少一条正常 AC 和一条异常 AC；涉及输入、数据写入或状态流转的，再加至少一条边界 AC。
  - 边界取空值、超限、重复提交或状态非法转换之一，与字段约束行的越界行为呼应。
- 非功能指标可量化时写成 AC；不可量化就不臆造。

边界：同一业务结果的多个自然 UI 效果不拆，例如「提示保存成功、关闭弹窗、列表刷新」是一条保存结果，不是三条 AC。

#### R 质量

每条 R（含字段约束行）必须满足：

- 单一谓词：一条 R 只表达一个约束、只有一个失败原因。
  - 同一字段的必填、长度、格式、唯一和默认值各占一行，各拿一个 `R<n>`，例如 phone 的必填与长度分开。
  - 拆分判据：构造一个输入能让子句 A 失败而 B 成立，例如「过滤区分大小写」成立但「不做拼音匹配」不成立，就必须拆条。
  - 谓词边界：限定语（大小写不敏感、是否忽略首尾空格）属于谓词语义，随谓词一起写，不单拆。
  - 同一谓词的多组边界值（min-1、min、max、max+1）是用例集，不算多条规则。
- 有值有理由：约束可判定，不写「合理长度」「必要字段」；业务理由写清依据，例如「通知唯一通道」「打印联行长限制」。
- 互补不复述：AC 验用户可观察行为，R 只写 AC 表达不了的产品级约束。AC 已覆盖的用「见 acx」引用。
- 可承接：每条 R 要么有 AC 印证，要么注明「内部不变式」或「不可直接验收」；两者皆无，视为漏 AC。
  - 内部不变式仅限领域不变量，例如「至少保留一名管理员」。数据形状、接口字段和序列化口径不算，归交付设计、契约或 `architecture/`。
- 产品级：只收业务拍板的值，包括必填与否、长度上限、唯一性、格式、取值范围、默认值和枚举取值。
  - 不收实现口径：数据更新策略（「只更新非空字段」）、存储或序列化口径（「统一为多值」）、操作顺序（「先删明细再删主单」）、并发策略和单号生成机制。
  - 不收呈现工艺：校验时序、trim 实现方式、DB 类型、字符集、错误文案措辞和控件选型。
  - 实现口径与呈现工艺归交付设计、契约或 `architecture/`；产品侧只写用户可观察结果，例如「未修改的字段保持原值」。
- 单一事实源：同一约束只在 AC 或 R 的一处定义，另一处引用。

任一项不满足即返工；返工项写进评审材料，不带进下一条 story。

越线的代价：story 退回技术设计，AC 无法逐条验收，字段取值双源漂移。

#### 文档风格

- 卡片优先，少用表格；权限矩阵和字段约束表这类二维对照才用表。
- 卡片单块不超过 300 字；长内容拆小节；标题用名词短语，不跳级。
- 列表两项以上用列表；禁止嵌套全角括号。
- 落盘后由主会话跑 `nexusops-knowledge docs check`，ERROR 必须零命中；PM 不跑。

### 第 6 步：INVEST 校验

按 I、N、V、E、S、T 过一遍。重点判据：

- Independent：删掉这条 story，其他 story 还能独立交付吗？有循环依赖就合并或重拆。
- Small：一个迭代内能完成吗？超出就继续拆。
- Testable：AC 具体到 QA 能直接写用例吗？约束行有明确值吗？

其余三项，即 Negotiable、Valuable 和 Estimable，按通用 INVEST 含义判。不通过就标警告并给修正方案。

### 第 7 步：落盘

落盘到项目 `docs/requirements/epic-<name>/feature-<name>/story-<简短标识>.md`：

```text
docs/requirements/
  epic-<name>/
    feature-<name>/
      status.yaml             ← 主会话按 CLI 建或补，story ID 为 key
      story-<简短标识1>.md    ← 本 skill 产
      story-<简短标识2>.md
```

- story 文件名用 `story-` 前缀加简短标识，英文 kebab 或中文短语均可，同 feature 文件夹内不重复，标识取内容语义。
  - 禁 `story-todo-001`、`story-ORDER-003` 这类 ID 编号名。
- 文件名是检索入口，编号不承载内容语义。
- feature 文件夹若只有 `.gitkeep` 占位，主会话在落首个 story 时删除。
- 主会话每个 feature 维护一份 `status.yaml`，story ID 为 key；新建 story 时同批登记 `planned`，不漏行。模板见 `product-design:requirements-design` 的 `references/requirements-lifecycle.md`「生命周期与状态台账」节。
- story 是叶子，但状态不写文头：story、epic 和 spec 的 Markdown 都不写 `status`，状态只在 `status.yaml`。
- epic 和 feature 状态由台账汇总，汇总口径见上一行的模板节。
- 待确认事项只在 epic `_index.md` 维护。story 只列本 story 专属的未决点；与 epic 重复的引用 epic，不重写。
- 拆分说明：拆完给一行拆分轴和独立交付块清单，写进 epic `_index.md` 的 feature 段或评审材料，不进 story 文件。
- 拆分或重编号会影响 AC、R、D ID 这些跨文档与代码的追溯锚点。拆 story 或重编 AC、R、D 后，同批列出并更新引用方，包括 story 契约、交付设计、测试、映射表和 epic 索引，避免 ID 悬空。
- D 随决策内容走，拆分或合并不重编；story 级 D 上收基线时保持原号，不改成域前缀。

## 红线

体系规约类红线见上一节「质量评估」；目录与状态红线随落盘模板核。本节只列文件操作与返工触发类：

1. story 不反向挂 spec 链接。依赖链接只能从 spec 指向 story；story 之间或 feature 之间的依赖用 `[xxx](xxx.md)` 链接，不用纯文本。
2. 不手写 epic。epic 由 `/product-design:pm-prd` 产，本 skill 只在 feature 文件夹下拆 story。
3. 文头缺必填字段或标签裸编号即返工：`metadata` 缺 `type` 或 `id`，story 文头出现 `status`，AC 或 R 标签仍是裸 `AC1`、`R1`，或 feature 缺 `status.yaml`、台账漏 story。

## 输入不足处理

- 没给 feature：用 AskUserQuestion 问要拆哪个 feature，候选从 epic `_index.md` 的 feature 划分列，不猜。
- 仅一句话 feature：先输出 feature 功能全貌脑图，确认范围后再拆 story。
- feature 太大，超过 8 条 story：建议回看 epic `_index.md` 的 feature 划分，可能该拆成两个 feature。
- 缺业务规则标「[业务规则待确认]」；缺字段约束标「[约束待确认]」。
- 字段取值未知标「[约束待确认]」，并列进 epic `_index.md`，给可能的假设供用户确认，不臆造值。

## 相关技能

- `/product-design:pm-prd`：先写 epic `_index.md`，明确 epic 边界与 feature 划分，再用本 skill 拆 story。
- `/product-design:pm-brainstorm`：feature 还在脑暴阶段、未确认要做时，先脑暴入 backlog，确认要做再走本 skill。
- `/product-design:pm-prioritize`：多条 story 并行时排优先级、规划 Sprint，排序结果落 backlog，不进 requirements。
