---
description: 对存量组件（skill、command、agent、hook、rules）做单组件或小批量评审与优化手术的手动入口，支持只评审不修改
argument-hint: <组件文件或插件内目录，如：plugins/java/skills/junit；.claude/skills/my-skill>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, Agent, TodoWrite, AskUserQuestion, Skill
---

# 组件优化手术

对存量组件先评审、后动刀：派 `harness:component-reviewer` 取基线，出报告，用户确认后逐项手术，改完再派 component-reviewer 复评。插件里的组件和项目 `.claude/` 下的自建组件都适用。未经用户确认不动文件。

## 开工

- 用 TodoWrite 建五阶段：基线、报告、确认、手术、复评。进入置 in_progress，完成置 completed。
- 向用户预告要拍板的点：手术范围、是否连带相邻组件、每一项删除类改动。
- 对象按 `$ARGUMENTS` 自由文本理解，组件文件、插件内目录、插件名皆可；项目根与多资产深度优化走 `/harness:component-optimize`。缺项用 AskUserQuestion 问一句优化哪个。
- 用户说明只要评审不要改时，流程在确认门停住，不请求动刀授权。
- 收录插件（有 `upstream.json`）如实报告禁改，只做只读评审。
- 一次评多个组件时开工报组件数与单件耗时，评审分批派，默认串行。

## 一、判定类型与范围

- 按路径判：`SKILL.md` 是 skill，`commands/` 下是 command，`agents/` 下是 agent。对象是插件名时先列组件，再问优化哪一类。
- 判断不了就问一次 AskUserQuestion。
- 加载 `component-authoring:carrier-placement` 判载体；再按类型加载对应的设计 skill（skill-design、command-design、agent-design、hook-design、rules-design），手术判据取它的自查门。多组件批量手术时加载 `component-authoring:component-orchestration` 分批。

## 二、基线评审

- 派 `harness:component-reviewer` 评目标，取回 `status`、等级、分项、每条发现的行号证据、阻断项、返工项。对象是插件名时给 component-reviewer 传范围与报告路径，读回报告。harness 未安装时评审标 `SKIP(未验: harness 未安装)`，提示安装。
- 要求 component-reviewer 先给结构盘点与结构发现：文件清单、三层加载、reference 加载触发、孤儿、重复、死链、形态与角色。没有结构盘点、只有措辞与排版发现的基线退回补审。
- 把基线结论与返工项记下来，作为手术清单与复评对照。

## 三、报告与确认

- 报告先给用户看。每项发现三栏：症状与行号、手术方法、风险。风险写语义漂移的可能，拿不准的标「建议保留」。
- 结构问题单列一组：正文与 reference 的分层、reference 加载触发、孤儿、重复、死链、形态与角色。项目面或插件面再加协同、重复与覆盖缺口。
- 用户只要评审时，报告给完即停，列下一步建议，不改文件。
- AskUserQuestion 逐项确认，单次不超过 4 题：按报告逐项拍板做或不做。删除类改动逐项拍板，不打包在「优化」里顺手删。
- 用户认可范围后开手术。未确认项保持原样，在收尾列出。

## 四、逐项手术

- 动刀前按症状表分诊，命中哪类改哪类：

| 症状 | 手术 |
| --- | --- |
| 必读判据藏在 reference | 回正文，条件细节才留 reference |
| reference 无加载触发、孤儿、回指 | 补触发、删或合并，回指删掉 |
| 正文与 reference 大段重复 | 留一份，另一份改指针 |
| 正文或单份 reference 超长 | 先删通识，再按决策点拆 |
| 方法论在 command、入口在 skill、agent 复述 skill | 搬到正确形态，agent 改预载 |
| 通识、废话、缺后果句 | 删通识，易错处补一句后果 |
| command 装方法论、agent 带平台契约 | 移到 skill 或类型 reference，agent 只留契约 |
| 链接双向或多向环 | 先判 owner，删非 owner 一侧回链；共享内容抽公共 reference |
| 加粗整句、符号装饰、破折号焊接、表格塞段落、列表拆碎 | 纯文体派 `writing-style:document-editor`；结构与内容取舍归 designer |
- 按确认过的范围逐项改。逐文件 Read 后 Edit，禁脚本批量替换。
- 语义、阈值、裁定、命令、落点逐处人工判断，不因为精简误删。模板与自建实现公共化改写，不删。拿不准的保留并列为待确认。
- 每改完一处做语义交叉核对：逐条抽取正文里的机制断言，回被引的原文核对阈值、节名、reference 路径、CLI 子命令、枚举与协作归属，报告列已核清单。
- 手术默认由主会话执行：反馈循环紧，基线与用户确认都在主会话。批量修存量组件时按组件分派 `component-authoring:designer`，一个子代理一个组件，主会话给手术清单与范围并验收；主会话自改文体前用 Skill 工具加载 `writing-style:operational-writing`，只改文体的批次派 `writing-style:document-editor`（预载同一 skill）。删除、合并、改名仍由主会话发起并逐项确认。

## 五、复评

- 派 `harness:component-reviewer` 复评，必须新派一次，不复用基线会话。输入目标、基线报告与同一组用例，不传手术说明与自评。用同一口径比较手术前后的等级、分项与返工项。
- 结构指标前后对比：references 数、孤儿数、重复处数、正文约 token、形态与角色问题数。
- 复跑机检，零 ERROR 才算过：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" <目标>
```

变量不可用时用 Glob 定位 `**/component-authoring/scripts/check.py`。
- 优化的是触发或行为时，用同一组说法或用例做前后对照，只比较分数不算数。
- md 语法层跑 `nexusops-plugins md --check <对象>`，不可用则跳过并标注。发版前跑 `claude plugin validate <插件目录>`。

## 门控与失败

- 结论三态：`PASS`、`FAIL(原因)`、`SKIP(原因)`。行为对照没做时标 `SKIP(未验: 行为对照未做)`。
- 复评仍是 `REVISE` 且还有已确认未做的项，回到手术步。最多两轮。
- 基线或复评没有结构盘点、只有措辞发现，或 scorecard 缺结构行，判评审未完成，退回补结构盘点，不进入手术或结论；结构盘点完成后允许「无阻断项」结论。
- 两轮后仍未通过，停下向用户报告剩余问题，不继续改文案追分。
- 手术中发现要扩大范围、连带相邻组件、做不可逆的删除时，先问再动。

## 收尾

报告第一句给结论：已优化、修后可过或仍有问题，附前后等级。随后给改动清单、复评分项、语义核对已核清单、未确认项，以及下一步精确命令，可直接粘贴并附一行理由。写报告前用 Skill 工具加载 `writing-style:user-facing-writing`，收尾报告按它写；加载不到时按结论先行写并标未加载。
