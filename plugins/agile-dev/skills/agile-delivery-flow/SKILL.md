---
name: agile-delivery-flow
description: "当要发起或续接一次交付（需求到落码验收）、判断状态文件与证据落点、拆大批量单元、决定测试跑哪些、控制长任务上下文或处理敏感路径单元时加载。"
user-invocable: false
---

# 交付流执行纪律

到哪个阶段读哪个 reference，不要一上来全读。

- 起跑、续接：先跑 `delivery_audit.py`（`${CLAUDE_PLUGIN_ROOT}/scripts/`）；交付卡字段见入口命令正文。
- 拆大批量：单元、优先级、波次，读 [batch-splitting.md](references/batch-splitting.md)。
- 编码、测试：按节点和栈加载 skill，读 [skill-loading-rules.md](references/skill-loading-rules.md)。
- 测试作用域：受影响集怎么判，读 [affected-test-scope.md](references/affected-test-scope.md)。
- 全程：上下文预算，见本文「上下文预算」节。
- 过门：敏感单元二次确认，见本文「敏感单元二次确认自审」节。
- 收尾：学习事件候选，见本文「收尾学习事件」节。

## 一、交付卡以机检为准

交付卡的目录、必备文件、文头与落盘归属由入口命令正文规定。写盘由 PostToolUse hook 机检，结论由 `scripts/delivery_audit.py` 机检；本 skill 不复制字段表。

起跑和续接先跑确定性对账：`scripts/delivery_audit.py`（命令里用 `${CLAUDE_PLUGIN_ROOT}` 定位）。有 ERROR 先修；声明 done 前必须跑一次。退出码 0 无 ERROR，1 有 ERROR，2 用法错误。

## 二、大批量拆分与并行波次

命中任一条就按大批量做：3 个以上能独立交付的单元；预估新增或改动 20 个以上文件；用户要求分批或后续还会追加同类任务；拿不准。

命中后先读 [batch-splitting.md](references/batch-splitting.md)，按它拆单元、排波次、并行与提交。本 skill 只留硬约束：

- 单元能独立编码、过门、提交、回退；写不出需求出处就是脑补，挪待确认。
- 并行三条全满足才开：写集不相交、不碰共享文件、依赖都已过门；同波 developer 最多 3 个。
- 并行用 Agent 原生 `isolation: "worktree"`，从交付分支当前 HEAD 起，只在自家分支提交，带 `Unit: <单元号>` trailer。
- 前后端并行以入库契约为交接面；后端改接口就重导出 OpenAPI 快照与类型镜像，和代码同提交。
- 单元合入交付分支用 rebase + `git merge --ff-only`，禁 merge 提交；冲突归原单元 developer，共享契约 / 敏感路径 / 2 轮未解才上抛。
- 门控结论只有 `PASS` / `FAIL(原因)` / `SKIP(原因)`。SKIP 分替代补验 / 未验 / 不适用三档：未验不提交，所有 SKIP 在汇总里列出。

## 三、受影响测试作用域

默认只跑受影响集：改动文件对应的测试，加上被改符号的调用方测试（直接或一跳）；契约或共享层改动升到受影响模块级。

全量是例外，只在 reference 的触发条件命中时跑，并在证据里写「全量：<触发条件>」。返工只跑失败用例加本次新增的受影响用例，不重跑全量、不重建 worktree、不重装依赖。

跑测试前读 [affected-test-scope.md](references/affected-test-scope.md)，拿全量触发条件、各栈命令、日志落点与证据格式。证据至少写：命令、作用域、命中原因、结果。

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
  - 五类：被纠正（correction）、被排除（refuted）、已验证（verified）、证据不足（insufficient）、已过时（outdated）。
  - 每条给事件类型、一句事实、出处；可选建议落点与草稿。只报，不落盘。
  - 角色不加载 `harness:harness-self-improving` 自行沉淀。
- 角色不内置固定末节，没要求就不写。
- 主会话收尾先汇总各角色候选和自己的第一手观察：没有候选 → 在 `SUMMARY.md` 记「本轮无沉淀项」，不加载方法论；有候选 → 加载 `harness:harness-self-improving` 判定，结果合并进 `SUMMARY.md` 的「学习事件候选」节后落既有载体。

## 八、决策与风险（主会话）

子代理只报待确认点与遗留风险，决策由主会话做，要求可见可追溯。

- 返回格式：问题、需要拍板的点、建议（含推荐）、回退。缺要素退回重报。
- 每次 Agent 返回先过三道校验：自洽（结论与明细矛盾、并行单元缺完工自审）、契约（结论或改动清单、证据、待确认点与置信度、规范自查）、人工介入（验收口径、范围边界、不可逆操作、敏感路径拿不准）。
- 能自主决定的直接定，记一行「结论 + 理由 + 回退」到 `DECISIONS.md`；需要用户拍板的汇总一次问清；敏感或不可逆项必须问。
- 汇总报三个数：自主决定 N 项、待你确认 M 项、遗留风险 K 项。M>0 时不宣称交付。

## 九、派工契约

派工 prompt 必须给全六样；并行单元再加两样。派发前跑 `scripts/delivery_dispatch.py --check`（`${CLAUDE_PLUGIN_ROOT}/scripts/`）校验，缺项先补；Agent 调用前 hook 会再查一次，缺项以 additionalContext 提示。

- 交付卡：`.claude/delivery/<id>/`，未建卡写「无」。
- 任务：一句话做什么。
- 上游产出：路径与节定位，不搬全文；无写「无」。
- 期望产出与落点：状态文件在卡根，设计草稿 `design/`，证据 `attachments/`，`TEST-DESIGN.md` 在卡根。
- 范围与禁做项：改动文件清单，禁仓库级格式化 / 生成 / 装依赖。
- 技能清单：主会话按 `skill-loading-rules` 预判命中项写入。
- 并行单元：完工自审 + worktree 纪律。

校验只查字段在不在，内容质量仍归主会话。
