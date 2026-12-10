---
name: agile-delivery-flow
description: "当要发起或续接一次交付（需求到落码验收）、判断状态文件与证据落点、拆大批量单元、决定测试跑哪些、控制长任务上下文或处理敏感路径单元时加载。"
user-invocable: false
---

# 交付流执行纪律

到哪个阶段读哪个 reference，不要一上来全读。

- 起跑、续接：工作空间与状态文件，读 [delivery-workspace.md](references/delivery-workspace.md)。
- 拆大批量：单元、优先级、波次，读 [batch-splitting.md](references/batch-splitting.md)。
- 编码、测试：按节点和栈加载 skill，读 [skill-loading-rules.md](references/skill-loading-rules.md)。
- 测试作用域：受影响集怎么判，读 [affected-test-scope.md](references/affected-test-scope.md)。
- 全程：上下文预算，见本文「上下文预算」节。
- 过门：敏感单元二次确认，见本文「敏感单元二次确认自审」节。
- 收尾：学习事件候选，见本文「收尾学习事件」节。

## 一、交付工作空间

一次交付一个目录：`.claude/delivery/<YYYYMMDDHHmmss>-<slug>/`。时间戳按字典序排就是时间顺序。

状态文件按需建：

- `INTENT.md`：建了交付卡就必须有。
- `PLAN.md` 和 `SUMMARY.md`：代码交付必须有。只做需求设计时，PLAN 只写一行，不写 SUMMARY。
- `TASKS.md`：大批量必须有。
- `PRODUCT.md`：项目没有 docs 需求库时用。
- `TEST-DESIGN.md`：触发测试设计门时用。
- `DESIGN.md`、`DECISIONS.md`、`TODO.md`：按需。

东西放哪：

- 设计草稿，比如 `UI-DESIGN.md`、`ui-states.json`、线框，放 `design/`。
- 证据放 `attachments/`。这个目录 gitignore，不入 git。
- verdict 放 `SUMMARY.md`。需要整改或需要拍板的项放 `DECISIONS.md`。
- agent 产出和测试结果放 `attachments/`。

写 SUMMARY 时不要偷渡。它是证据索引，不是结论自证：

- 每条结论带证据指针。
- 测试计数从结果文件重算，不手敲。
- diff 对照 PLAN 的范围核。
- 没证据，或范围外改动没列，`INTENT.status` 就不能标 `done`。

不要把「对话里说过」当唯一状态源。进度和结论以状态文件为准，过程文件永久保留。

交付提交带 `Task: <deliveryId>` trailer。代码和交付目录可以互查。

目录结构由 PostToolUse hook 机检，检查命名、INTENT 文头、必备文件、附件忽略、反向引用。提交后核对 `Task` trailer 和交付卡对不对得上，有反馈就改。

职责表、文头模板、不重复规则见 [delivery-workspace.md](references/delivery-workspace.md)。

## 二、大批量拆分与并行波次

命中任一条就按大批量做：

- 有 3 个以上能独立交付的单元，比如多个 story、模块、接口或页面。
- 预估新增或改动 20 个以上文件。
- 用户要求分批，或明说后面还会追加同类任务。
- 拿不准。

### 单元与计划

单元是能独立编码、独立过门、独立提交、独立回退的最小切片；拆分上限与出处规则见 [batch-splitting.md](references/batch-splitting.md)。

- 显式写清改哪些文件，不含「顺便」改动。
- 每个单元标需求出处和类型。写不出出处就是脑补，挪到待确认。

计划和进度写在 `TASKS.md` 同一张表里。固定列有：单元、状态、提交 sha、门控 verdict、证据路径、返工轮次、隔离方式、会话。每完成一个单元就回写，不攒到最后。

门控结论只有三种：`PASS`、`FAIL(原因)`、`SKIP(原因)`。SKIP 又分三档：

- `SKIP(替代补验: <手段>)`：门不可用，但已经做了等价检查。可以继续、可以提交。仍记 SKIP，不算 PASS。
- `SKIP(未验: <原因>)`：没有替代检查。不提交，停下问用户。
- `SKIP(不适用: <原因>)`：这个门对本单元本来就不适用，比如纯文案单元没有单测意义。不算降级。

所有 SKIP 都要在交付汇总里列出来。`SKIP(未验)` 的降级交付由用户决定接不接受，不静默放行。

依赖波次：契约、数据模型、共享基建、feature 共享基线是先行波。这些串行先做，先提交成基线提交。依赖全部完成后，再进下一波。

### 并行与提交

交付在独占工作区推进。开工先看主工作区：有本交付之外的未提交改动（其他会话的、来源不明的），就从当前分支最新提交派生 `session-<会话前8位>-<deliveryId>`，编码、过门、提交都在里面做，合回后再清理；主工作区的改动不 stash、不并入、不代为提交。提交前只 `git add` 本单元文件清单，发现清单外有未提交改动，停下报告。

并行要同时满足三条：两个单元改的文件不重叠、都不碰共享文件、依赖都已过门。同波在跑的 developer 最多 3 个，只读角色可以全开。

并行隔离用 Agent 原生的 `isolation: "worktree"`。从基线提交起，只在自家分支提交，提交带 `Unit: <单元号>` trailer。不要互看其他单元的分支或工作树。

前后端单元并行时，以入库契约为交接面。设计期契约文档定形状，实现后 OpenAPI 快照和它生成的类型镜像是消费真相。前端不等活后端。后端改接口就重导出快照，和生成物同提交，类型对账由检查门兜底。

并行单元先自审再报。重读任务和 spec、测试设计节，逐条把需求或 AC 追溯到实现和证据。报告固定有「完工自审」节。缺节，或自审结论和明细矛盾，退回重报。有自审节才合入。

过门就做最小提交。显式 `git add <本单元文件清单>`，禁 `git add -A`。一个单元至少一个提交。提交结果不确定就记 `wip(uncertain)`，不写 sha，不推进后续波次。

冲突归该单元的 developer 解决：在自家 worktree 按基线形状 rebase 重放。共享契约冲突、敏感路径冲突、2 轮没解决，才上抛用户。

合入用 rebase 加 fast-forward，禁 merge 提交。

完整拆分、优先级、并行、冲突和汇报纪律见 [batch-splitting.md](references/batch-splitting.md)。

## 三、受影响测试作用域

默认不全量。

受影响集等于：改动文件对应的测试，加上被改符号的调用方测试。直接调用或一跳都算。有契约或共享层改动时，升到受影响模块级。

满足任一条才跑全量：

- 交付基线、发版、CI。
- 跨模块公共契约变更。
- 影响面无法判定。
- 用户明确要求。
- 缓存或构建产物不可信。

跑全量必须在证据里写「全量：<触发条件>」。没写就是违规。

内环不跑打包。Gate2 只做增量编译或类型检查。`mvn verify`、`npm run build`、全栈启动属于交付基线，一次交付跑一次。

返工只跑失败用例，加上本次返工新增的受影响用例。不重跑全量，不重建 worktree，不重装依赖。3 轮上限不变。

证据格式要写四样：命令、作用域、命中原因、结果。只说「测试全绿」不合格。

长日志落 `.claude/logs/gate/<delivery>-<unit>.log`。会话里只留失败摘要和路径，不要把全量日志贴进证据或上下文。

不要为了看输出重复跑同一个门。需要时读已落日志和上次证据。

各栈的受影响集命令和红线见 [affected-test-scope.md](references/affected-test-scope.md)。

## 四、上下文预算

按代价从低到高做，前四级不需要额外模型调用：

1. 剪无关：和当前单元无关的探索、旁支问答，不进主线。
2. 控源头：能少拿就少拿。大范围搜索派子代理，命令输出落文件，大文件分段读。
3. 替换结果：用完的大段结果只留结论和出处，比如 `file:line`、日志路径。需要时按出处重读，不靠回忆。
4. 折叠：阶段产物落盘，比如 `TASKS.md`、`PLAN.md`、`DECISIONS.md`、交接文件。会话只留状态和指针。盘上文件才是事实源。
5. 摘要兜底：以上都做了还接近水位，走 guardian 交接，不等自动压缩。

大范围探索交子代理：

- 找代码、配置、模式在哪，做多文件归纳，跨文件取证，派通用调研子代理，CRG 优先。主会话只收结论、关键 `file:line`、未确认项。
- 已知确切路径的单文件，直接 Read，不派子代理。
- 子代理 prompt 只给目标和边界，不贴大段文件内容，让它自己按需读。
- 审查、测试、架构类角色本来就跑在独立上下文。主会话不回读它们的原始探索过程，只读产物。

长输出命令，比如测试、构建、安装、E2E，按这个形态跑：

```bash
<命令> > .claude/logs/gate/<delivery>-<unit>.log 2>&1; rc=$?
grep -nE 'FAIL|ERROR|AssertionError|Expected|✗|✘' .claude/logs/gate/<delivery>-<unit>.log | head -n 80
tail -n 40 .claude/logs/gate/<delivery>-<unit>.log
(exit $rc)
```

- 失败先看失败行，再看末尾摘要。需要堆栈就按行号 Read 日志区间，不整文件读。
- 退出码原样透传。末行用子 shell 退出，不会被管道吃掉。
- 日志路径带交付 id 和单元号，返工复用。门控证据只带摘要和路径。
- 短输出一眼能看完，不落文件，不为形式而形式。
- 多步只读取证，比如批量 Grep、Read、日志统计、跨文件比对，合成一条命令流水或临时脚本一次跑完，只回结论和出处。

读文件先定位再取段：

- 大文件先看目录、大纲或符号。用 Grep 或 CRG 定位小节，再用 Read 的 `offset`、`limit` 取段。
- 同一文件同一次任务内不反复全文读。改完只读改动附近。
- 图谱查询默认 `detail_level=minimal`，不够再升。列表类结果有界，不主动放大 cap。

交接：

- 阶段结束把结论写进交付卡或 `TASKS.md`。会话里只留下一步和文件路径。下一阶段不靠回读历史恢复状态。
- 上下文到 guardian 水位，运行 `/guardian:handoff` 写交接。
  - `What is ruled out`、`Next move`、`Do not` 必填。
  - `User ask (verbatim)` 保留用户原话和关键约束。
  - 交接引用证据用 `file:line`、日志路径、commit，不复述全文。

## 五、敏感单元二次确认自审

满足任一条就触发：

- 支付、资金、计费。
- 鉴权、权限、越权边界。
- 文件上传或下载。
- 外部系统调用，比如第三方支付、短信、消息、远程服务。
- DB 结构变更或 migration。
- CI 或发布配置。
- 依赖升级。
- 删改既有公共 API。

用户明确要求时也触发，记「用户要求」。

机制：

1. 常规评审门，比如合规、质量、验收，先返回 PASS。
2. 主会话向同一个审查者发第二次确认请求，附原产物、原 verdict、原证据路径。
3. 确认请求的要求，原话写进 prompt：
   - 重新读 spec、story、契约和全部证据，不沿用上一轮结论。
   - 逐条追溯需求、约束、边界和失败路径。
   - 重复提交没改动的结论。
   - 任何结论变化或新发现都要明说，不得为了保持一致压掉。
4. 结论没变，记 `self-audit: confirmed`，原 PASS 生效。
5. 结论变了或出现新发现，原 PASS 作废，按新结论返工重审。返工后重新走该门，仍受 3 轮上限约束，见 [batch-splitting.md](references/batch-splitting.md)。

记录：在 `TASKS.md` 对应单元行追加。

```text
self-audit: confirmed   # 或 changed: <一句变化点>
```

交付汇总的门控栏写：`<审查门> PASS；self-audit confirmed`。

没做二次确认的敏感单元，按门控不完整返工，不宣称交付。

边界：

- 只对敏感单元做，不扩散到普通单元。每个单元每道门只确认一次，不递归。
- 确认者必须和原审查者相同，同一会话或同一 agent 角色。换个审查者重审是重审，不是确认。
- 不替代原门。确认通过不等于重做全套审查，原门的证据要求照旧。
- 必须要求重读基准和证据并逐条追溯。只说「我确认」不算 confirmed。
- 结论变化是正常结果，不是审查者失误。记录下来，按新结论处置。

## 六、加载纪律

- 没加载细则时，按本 skill 的阈值执行。阈值不够判定，再读对应 reference，不凭记忆。

## 七、收尾学习事件

调用方要求时执行：

- 派工时要求角色在报告末附学习事件候选，五类加重复操作识别。
  - 五类：correction、refuted、verified、insufficient、outdated。
  - 每条给事件类型、一句事实、出处。只报，不落盘。
  - 判据和落点路由归 `harness:harness-self-improving`。
- 角色不内置固定末节，没要求就不写。
- 主会话把各角色候选和自己的第一手观察合并判定。没命中就显式记「本轮无沉淀项」。

## 八、决策与风险（主会话）

子代理只报待确认点与遗留风险，决策由主会话做，要求可见可追溯。

- 返回格式：问题、需要拍板的点、建议（含推荐）、回退。缺要素退回重报。
- 每次 Agent 返回先过三道校验：自洽（结论与明细矛盾、并行单元缺完工自审）、契约（结论或改动清单、证据、待确认点与置信度、规范自查）、人工介入（验收口径、范围边界、不可逆操作、敏感路径拿不准）。
- 能自主决定的直接定，记一行「结论 + 理由 + 回退」到 `DECISIONS.md`；需要用户拍板的汇总一次问清；敏感或不可逆项必须问。
- 汇总报三个数：自主决定 N 项、待你确认 M 项、遗留风险 K 项。M>0 时不宣称交付。

## 九、模板

- 建交付卡：[intent.md](references/templates/intent.md)
- 写交付摘要：[delivery-summary.md](references/templates/delivery-summary.md)
- 派工任务书：[task-brief.md](references/templates/task-brief.md)
- 决策与风险条目：[decisions.md](references/templates/decisions.md)

复制模板，填占位符，不增删固定节。
