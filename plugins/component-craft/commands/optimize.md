---
description: 对存量组件（skill、command、agent）做评审与优化手术的手动入口，先出基线报告、确认后再改，也支持只评审不修改
argument-hint: <组件文件、插件名或项目根，如：plugins/java/skills/junit；.claude/skills/my-skill>
allowed-tools: Read, Write, Edit, Grep, Glob, Bash, Agent, TodoWrite, AskUserQuestion, Skill
---

# 组件优化手术

对存量组件先评审、后动刀：派 `component-craft:reviewer` 取基线，出报告，用户确认后逐项手术，改完再派 reviewer 复评。插件里的组件和项目 `.claude/` 下的自建组件都适用。未经用户确认不动文件。

## 开工

- 用 TodoWrite 建五阶段：基线、报告、确认、手术、复评。进入置 in_progress，完成置 completed。
- 向用户预告要拍板的点：手术范围、是否连带相邻组件、每一项删除类改动。
- 对象按 `$ARGUMENTS` 自由文本理解，组件文件、插件名、项目根皆可。缺项用 AskUserQuestion 问一句优化哪个。
- 用户说明只要评审不要改时，流程在确认门停住，不请求动刀授权。
- 收录插件（有 `upstream.json`）如实报告禁改，只做只读评审。
- 一次评多个组件时开工报组件数与单件耗时，评审分批派，默认串行。

## 一、判定类型与范围

- 按路径判：`SKILL.md` 是 skill，`commands/` 下是 command，`agents/` 下是 agent。对象是插件名或项目根时先列组件，再问优化哪一类。
- 判断不了就问一次 AskUserQuestion。
- 加载 `component-craft:component-design`，手术判据取它的交付前自查门。

## 二、基线评审

- 派 `component-craft:reviewer` 评目标，取回 `status`、等级、分项、每条发现的行号证据、返工项。对象是项目根或插件名时给 reviewer 传范围与报告路径，读回报告。
- 把基线结论与返工项记下来，作为手术清单与复评对照。

## 三、报告与确认

- 报告先给用户看。每项发现三栏：症状与行号、手术方法、风险。风险写语义漂移的可能，拿不准的标「建议保留」。
- 用户只要评审时，报告给完即停，列下一步建议，不改文件。
- AskUserQuestion 逐项确认，单次不超过 4 题：按报告逐项拍板做或不做。删除类改动逐项拍板，不打包在「优化」里顺手删。
- 用户认可范围后开手术。未确认项保持原样，在收尾列出。

## 四、逐项手术

- 动刀前读 `component-craft:component-design` 的 `references/surgery.md`，按组件类型取手术清单。
- 按确认过的范围逐项改。逐文件 Read 后 Edit，禁脚本批量替换。
- 语义、阈值、裁定、命令、落点逐处人工判断，不因为精简误删。模板与自建实现公共化改写，不删。拿不准的保留并列为待确认。
- 每改完一处做语义交叉核对：逐条抽取正文里的机制断言，回被引的原文核对阈值、节名、reference 路径、CLI 子命令、枚举与协作归属，报告列已核清单。
- 成批新写的组件派 `component-craft:designer`，其余主会话直接改。每完成一项更新 TodoWrite。

## 五、复评

- 派 `component-craft:reviewer` 复评，用同一口径比较手术前后的等级、分项与返工项。
- 复跑机检，零 ERROR 才算过：

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check.py" <目标>
```

变量不可用时用 Glob 定位 `**/component-craft/scripts/check.py`。
- 优化的是触发或行为时，用同一组说法或用例做前后对照，只比较分数不算数。
- md 语法层跑 `nexusops-plugins md --check <对象>`，不可用则跳过并标注。发版前跑 `claude plugin validate <插件目录>`。

## 门控与失败

- 结论三态：`PASS`、`FAIL(原因)`、`SKIP(原因)`。行为对照没做时标 `SKIP(未验: 行为对照未做)`。
- 复评仍是 `REVISE` 且还有已确认未做的项，回到手术步。最多两轮。
- 两轮后仍未通过，停下向用户报告剩余问题，不继续改文案追分。
- 手术中发现要扩大范围、连带相邻组件、做不可逆的删除时，先问再动。

## 收尾

报告第一句给结论：已优化、修后可过或仍有问题，附前后等级。随后给改动清单、复评分项、语义核对已核清单、未确认项，以及下一步精确命令，可直接粘贴并附一行理由。

## 边界

- 从零设计新组件不在本命令 → `/component-craft:design`。
