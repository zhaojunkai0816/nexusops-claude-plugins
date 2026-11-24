# 技术债详情文件模板（docs/debt/）

> 本文件是 `ainmm:ainmm-knowledge` 的 [knowledge-debt.md](knowledge-debt.md) 配套模板。

- **每笔债务都有详情记录**（默认一笔一文件；同一模块可合并为一份模块级文件，一条债一个 `##`）——`debt/README.md` 只做索引（一行一条链到详情），不承载条目内容；只留一句话或一个编号的条目不收。
- 正文用固定小节展开，**不用表格承载条目**；表格只用于真正的多方案对比。

## 命名

`debt-YYYYMMDD-<域>-<3位序号>-<slug>.md`

- `YYYYMMDD` = **登记日期**（稳定标识，不随偿还/复审改）
- `<域>` / `<3位序号>` 与 `debt-<域>-<3位序号>` 一致（序号 3 位）
- `<slug>` = 内容语义 kebab-case（`retry-fixed-3`）
- 例：`debt-20261110-pay-003-retry-fixed-3.md`

## 文头

文头只放检索元数据：`name` / `description` / `metadata`（`docs check` 的 `docs-header-schema` 硬校验；debt **禁写 `metadata.status`**）。债务 ID 由文件名承载，类型 / 状态 / 复审日期写正文。

```markdown
---
name: debt-20261110-pay-003-retry-fixed-3
description: "重试次数硬编码不可配置，每次调整需改代码并回归"
metadata:
  type: debt
  originSessionId: <会话 ID>
  confirmed: 2026-11-10
  owner: <责任人，可选>
  scope: pay
  baseline_commit: <登记时代码基线，可选>
---

# 技术债：支付重试固定 3 次

> 来源：<主动欠债的交付决策 / 架构评审 / 质量度量 / 事故复盘 + 人>
> ID：debt-<域>-<3位序号> ｜ 类型：<设计/代码/测试/文档/依赖/运维/数据> ｜ 状态：open ｜ 复审：<YYYY-MM-DD>
```

- `name` 必须等于文件名去 `.md`；`description` 单行 ≤160 字（索引生成取它）。
- `confirmed` = 登记日期；`scope` / `baseline_commit` / `owner` 可选。
- **状态 / 类型 / 复审在正文**：debt 条目级字段不进文头；状态 `open`｜`accepted`（偿还验证通过即删文件，不留 `repaid` 长期态），`accepted` 项到期复审。
- 类型：设计 / 代码 / 测试 / 文档 / 依赖 / 运维 / 数据。

## 正文（固定四节）

```markdown
## 成因与取舍

为什么现在这样：交付窗口内先满足主链路，差异化重试下一迭代做。
没选的做法：引入重试框架（改动面过大）。

## 影响

每次调整重试策略需改代码、补测试、发版；无法按渠道差异化配置。

## 偿还

- 建议：重试次数配置化（改动面最小）
- 成功判据：配置可改，测试覆盖 1/3/5 次三档，无硬编码常量
- 回退：配置化后行为漂移 → 回退本次改动并重新定级
- 触发：下一迭代支付配置化 / 渠道接入
- 承接：`TODO.md` 行 / story ID / backlog 条目

> 状态为 `accepted` 时，本节换成「接受理由 + 下次复审日期 + 复审不通过怎么办」。

## 证据

- `src/.../Retryer.java:42`（`// debt-<域>-<3位序号>: <一句话维护成本>`）
- 非代码债务给清单 / 配置 / 文档路径
- 图或指标按实际给（CRG 热点 / CRAP / 覆盖率 / 事故记录），不编造
```

## 台账索引（机器生成）

`debt/README.md` 固定两段：简介 blockquote + `## 索引`。索引段由 `nexusops-rules docs index` 从详情文件文头生成，**禁手改**（`docs index --check` 比对漂移）：

```markdown
## 索引

- [技术债：支付重试固定 3 次](debt-20261110-pay-003-retry-fixed-3.md) —— 重试次数硬编码不可配置，每次调整需改代码并回归
```

- 索引只放标题（首个 H1，有 `title` 时优先）+ `description`（检索入口）；ID / 类型 / 证据 / 维护成本 / 偿还策略 / 状态 / 复审日期都在详情文件，不抄进索引——抄进去的活数据必腐。
- 详情文件的 H1 标题与 `description` 写全，索引才有内容；漏登记由 `docs check` 的 `docs-debt-index`（ERROR）拦，索引段缺失或含手写表格由 `docs-debt-index-generated`（ERROR，CLI ≥ 8.3.0）拦。

## 偿还与删除

偿还验证通过后，同一提交：删详情文件 + 删索引行 + 删代码标记。**Gate 证据与成功判据达成写进提交信息**——文件删了，证据不能只活在对话里。`accepted` 项保留文件，到期复审时偿还或更新接受理由。

> 同一模块多条债可合并为一份模块级文件：一条债一个 `##` 二级标题，标题下仍按上述四节（`###`）展开；README 索引逐条链到对应锚点。文件内同样不用表格承载条目。
