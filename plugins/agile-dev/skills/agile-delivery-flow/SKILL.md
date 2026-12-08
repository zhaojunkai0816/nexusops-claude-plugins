---
name: agile-delivery-flow
description: "交付流执行纪律全集：交付工作空间与状态文件、大批量拆分与并行波次、受影响测试作用域、长任务上下文预算、敏感单元二次确认自审、收尾学习事件要求。当要发起或续接一次交付（需求到落码验收）、判断状态文件与证据落点、拆大批量单元、决定测试跑哪些、控制长任务上下文、或处理敏感路径单元时使用。"
user-invocable: false
---

# 交付流执行纪律

## 流程总览

- 起跑 / 续接：交付工作空间与状态文件 → [delivery-workspace.md](references/delivery-workspace.md)
- 拆分：大批量拆分与并行波次 → [batch-splitting.md](references/batch-splitting.md)
- 编码 / 测试：按节点 × 栈加载 skill → [stack-loading-map.md](references/stack-loading-map.md)
- 测试作用域：受影响集判定 → [affected-test-scope.md](references/affected-test-scope.md)
- 全程：上下文预算，见本文『上下文预算』节
- 过门：敏感单元二次确认自审，见本文『敏感单元二次确认自审』节
- 收尾：学习事件候选，见本文『收尾学习事件』节

## 一、交付工作空间（状态在文件，不靠会话记忆）

- 一交付一目录：`.claude/delivery/<YYYYMMDDHHmmss>-<slug>/`，时间戳字典序 = 时间序。
- 状态文件：
  - `INTENT.md`：有卡必备。
  - `PLAN.md` / `SUMMARY.md`：代码交付必备。仅需求设计路径 PLAN 只写一行、不写 SUMMARY。
  - `TASKS.md`：大批量必备。
  - `PRODUCT.md` / `TEST-DESIGN.md`：无 docs 需求库 / 测试设计门触发时。
  - `DESIGN.md` / `DECISIONS.md` / `TODO.md`：按需。
- 设计草稿（`UI-DESIGN.md`、`ui-states.json`、线框）落 `design/`，证据落 `attachments/`。
  - 决策台账有卡 `DECISIONS.md`，无卡不建全局台账，需要留档先建轻量卡。
- 审查与证据落点：
  - verdict 落 `SUMMARY.md`，需整改/需拍板项落 `DECISIONS.md`。
  - 所有 agent 产出与测试结果落 `attachments/`（gitignore、不入 git）。
- SUMMARY 不偷渡：它是证据索引不是结论自证。
  - 每条结论带证据指针，测试计数从结果文件重算，diff 对照 PLAN 范围。
  - 无证据或范围外未列 → `INTENT.status` 不得 `done`。
- 禁把「对话里说过」当唯一状态源，进度与结论以状态文件为准，过程文件永久保留。
- 交付提交带 `Task: <deliveryId>` trailer，代码与交付目录可反查。
- 结构由 PostToolUse hook 机检（命名 / INTENT 文头 / 必备文件 / 附件忽略 / 反向引用）。
  - 提交后核对 `Task` trailer 与交付卡的对应，命中按反馈修正。
- 职责表、文头模板、不重复规则 → [references/delivery-workspace.md](references/delivery-workspace.md)。

## 二、大批量拆分与并行波次

判据（命中任一即按大批量执行）：

- ≥3 个可独立交付单元（多 story / 多模块 / 多接口 / 多页面）。
- 预估新增或改动 ≥20 文件。
- 用户要求分批，或明示后续追加同类任务。
- 拿不准。

### 单元与计划

- 单元定义：可独立编码、独立过门、独立提交、独立回退的最小切片，参考上限 ≤10 文件/单元。
  - 显式声明改动文件清单，不含「顺便」改动。
  - 每单元标需求出处与类型，写不出出处即脑补，挪待确认。
- 计划与进度同表：`TASKS.md` 固定列记单元、状态、提交 sha、门控 verdict、证据路径、返工轮次、隔离与会话。
  - 逐单元完成即回写，不攒最后。
- 门控三态：`PASS` / `FAIL(原因)` / `SKIP(原因)`。SKIP 分三档：
  - `SKIP(替代补验: <手段>)`：门不可用但已做等价检查，可继续、可提交，仍记 SKIP、不计入 PASS。
  - `SKIP(未验: <原因>)`：无替代，不提交（门没过不提交），停下问用户。
  - `SKIP(不适用: <原因>)`：该门对本单元本就不适用（如纯文案单元无单测意义），不算降级。
  - 所有 SKIP 在交付汇总显式列出。
  - `SKIP(未验)` 的降级交付由用户决定是否接受，不静默放行。
- 依赖波次：契约 / 数据模型 / 共享基建 / feature 共享基线为先行波，串行先做并提交成基线提交。
  - 依赖全部 done 进入下一波。

### 并行与提交

- 并行判据（写集不相交）：两单元触达文件集不重叠、都不碰共享文件、依赖均已过门，三者全满足才并行。
  - 同波在跑 developer ≤3，只读角色可全开。
- 并行隔离：用 Agent 原生 `isolation: "worktree"`，从基线提交起，只在自家分支提交并带 `Unit: <单元号>` trailer。
  - 不互看其他单元分支 / 工作树。
- 前后端单元并行以入库契约为交接面：设计期契约文档定形状，实现后 OpenAPI 快照与其生成的类型镜像是消费真相，前端不等活后端；后端改接口即重导出快照、与生成物同提交，类型对账由检查门兜底。
- 完工自审门（并行单元）：先自审再报。
  - 重读任务与 spec / 测试设计节，逐条把需求 / AC 追溯到实现与证据。
  - 报告固定含「完工自审」节，缺节或与明细矛盾退回重报。
  - 自审节在才合入。
- 过门即最小提交：显式 `git add <本单元文件清单>`（禁 `git add -A`），一个单元至少一个提交。
  - 提交结果不确定记 `wip(uncertain)`，不写 sha、不推进后续波次。
- 冲突归该单元 developer 解决（在自家 worktree 按基线形状 rebase 重放）；共享契约 / 敏感路径 / 2 轮未解才上抛用户。
- 合入用 rebase + fast-forward，禁 merge 提交。
- 完整拆分、优先级、并行、冲突与汇报纪律 → [references/batch-splitting.md](references/batch-splitting.md)。

## 三、受影响测试作用域（默认不全量）

- 受影响集 = 改动文件对应测试 + 被改符号的调用方测试（直接或一跳）。
  - 另有契约 / 共享层改动时升到受影响模块级。
- 全量触发条件（满足任一）：
  - 交付基线 / 发版 / CI、跨模块公共契约变更、影响面无法判定、用户明确要求、缓存 / 构建产物不可信。
  - 全量必须在证据里写「全量：<触发条件>」，没写即违规。
- 内环不跑打包：Gate1 只做增量编译 / 类型检查。
  - `mvn verify` / `npm run build` / 全栈启动属交付基线，一次交付跑一次。
- 返工收敛：评审返工只跑失败用例 + 本次返工新增的受影响用例。
  - 不重跑全量、不重建 worktree、不重装依赖，3 轮上限不变。
- 证据格式：命令 + 作用域 + 命中原因 + 结果，只说「测试全绿」不合格。
- 长日志：落 `.claude/logs/gate/<delivery>-<unit>.log`，会话只留失败摘要与路径。
  - 不把全量日志贴进证据或上下文。
- 不为看输出重复跑同一 Gate，需要时读已落日志与上次证据。
- 各栈受影响集命令与红线 → [references/affected-test-scope.md](references/affected-test-scope.md)。

## 四、上下文预算（先省，后压）

### 五级顺序

按代价从低到高，前四级不需要额外模型调用：

1. 剪无关：与当前单元无关的探索、旁支问答不进主线。
2. 控源头：能少拿就少拿。大范围搜索派子代理，命令输出落文件，大文件分段读。
3. 替换结果：用完的大段结果只留结论加出处（`file:line`、日志路径），需要时按出处重读，不靠回忆。
4. 折叠：阶段产物落盘（`TASKS.md`、`PLAN.md`、`DECISIONS.md`、交接），会话只留状态与指针。盘上文件才是事实源。
5. 摘要兜底：以上都做过仍接近水位，走 guardian 交接，不等自动压缩。

### 大范围探索交子代理

- 找代码、配置、模式在哪，多文件归纳，跨文件取证：派通用调研子代理，CRG 优先。
  - 主会话只收结论、关键 `file:line`、未确认项。
- 已知确切路径的单文件读取直接 Read，不派子代理。
- 子代理 prompt 只给目标和边界，不贴大段文件内容，让它自己按需读。
- 审查、测试、架构类角色本来就跑在独立上下文，主会话不回读它们的原始探索过程，只读产物。

### 命令输出落文件

长输出命令（测试、构建、安装、E2E）按下面形态跑：

```bash
<命令> > .claude/logs/gate/<delivery>-<unit>.log 2>&1; rc=$?
grep -nE 'FAIL|ERROR|AssertionError|Expected|✗|✘' .claude/logs/gate/<delivery>-<unit>.log | head -n 80
tail -n 40 .claude/logs/gate/<delivery>-<unit>.log
(exit $rc)
```

- 失败先看失败行，再看末尾摘要。需要堆栈按行号 `Read` 日志区间，不整文件读。
- 退出码原样透传：末行用子 shell 退出，不会被管道吃掉，也不会在交互终端里直接关掉会话。
- 日志路径带交付 id 与单元号，返工复用。Gate 证据只带摘要与路径。
- 短输出一眼能看完时不落文件，不为形式而形式。
- 多步只读取证（批量 Grep / Read、日志统计、跨文件比对）合成一条命令流水或临时脚本一次跑完，只回结论与出处。
- 写文件仍逐处 Edit，禁脚本批量改。

### 读文件先定位再取段

- 大文件先看目录、大纲或符号，用 Grep 或 CRG 定位小节，再用 `Read` 的 `offset` / `limit` 取段。
- 同一文件同一次任务内不反复全文读，改完只读改动附近。
- 图谱查询默认 `detail_level=minimal`，不够再升。列表类结果有界，不主动放大 cap。

### 交接

- 阶段结束把结论写进交付卡或 `TASKS.md`，会话里只留下一步与文件路径。下一阶段不靠回读历史恢复状态。
- 上下文到 guardian 水位，运行 `/guardian:handoff` 写交接。
  - `What is ruled out`、`Next move`、`Do not` 必填。
  - `User ask (verbatim)` 保留用户原话与关键约束。
  - 交接引用证据用 `file:line`、日志路径、commit，不复述全文。

## 五、敏感单元二次确认自审

### 触发

满足任一即触发：

- 支付 / 资金 / 计费。
- 鉴权 / 权限 / 越权边界。
- 文件上传 / 下载。
- 外部系统调用（第三方支付、短信、消息、远程服务）。
- DB 结构变更 / migration。
- CI / 发布配置。
- 依赖升级。
- 删改既有公共 API。

用户明确要求时也触发，记 `用户要求`。

### 机制

1. 常规评审门（合规、质量、验收）返回 `PASS`。
2. 主会话向同一审查者发第二次确认请求，附原产物、原 verdict、原证据路径。
3. 确认请求的要求，原话写进 prompt：
   - 重新读取 spec、story、契约与全部证据，不沿用上一轮结论。
   - 逐条追溯需求、约束、边界与失败路径。
   - 重复提交未改动的结论。
   - 任何结论变化或新发现都必须明说，不得为了保持一致而压掉。
4. 结论未变，记 `self-audit: confirmed`，原 PASS 生效。
5. 结论变化或出现新发现，原 PASS 作废，按新结论返工重审。
   - 返工后重新走该门，仍受 3 轮返工上限约束，见 [batch-splitting.md](references/batch-splitting.md)。

### 记录

`TASKS.md` 的对应单元行追加：

```text
self-audit: confirmed   # 或 changed: <一句变化点>
```

交付汇总的门控一栏写：

```text
<审查门> PASS；self-audit confirmed
```

未做二次确认的敏感单元，按门控不完整返工，不宣称交付。

### 边界

- 只对敏感单元执行，不扩散到普通单元。每个单元每道门只确认一次，不递归。
- 确认者必须与原审查者相同，同一会话或同一 agent 角色。换个审查者重审是重审，不是确认。
- 不替代原门。确认通过不等于重新做全套审查，原门的证据要求照旧。
- 必须要求重读基准与证据并逐条追溯，只说「我确认」不算 confirmed。
- 结论变化是正常结果，不是审查者失误。记录下来，按新结论处置。

## 六、加载纪律

- 未加载细则时按本 skill 的阈值执行，阈值不足以判定再读对应 reference，不凭记忆。
- 开工读 [agent-common-protocol.md](references/agent-common-protocol.md)，角色 agent 公共协议以该页为准。

## 七、收尾学习事件（调用方要求时）

- 派工时要求角色在报告末附学习事件候选（五类 + 重复操作识别）。
  - 五类：correction / refuted / verified / insufficient / outdated。
  - 逐条给事件类型 + 一句事实 + 出处，只报不落盘。
  - 判据与落点路由归 `ainmm:ainmm-self-improving`。
- 角色不内置固定末节，未要求不写。
- 主会话把各角色候选与自己的第一手观察合并判定，无命中显式记「本轮无沉淀项」。

## 八、模板与角色公共协议

- 建交付卡 → [intent.md](references/templates/intent.md)
- 写交付摘要 → [delivery-summary.md](references/templates/delivery-summary.md)
- 派工任务书 → [task-brief.md](references/templates/task-brief.md)
- 决策与风险条目 → [decisions.md](references/templates/decisions.md)
- 角色 agent 公共协议 → [agent-common-protocol.md](references/agent-common-protocol.md)

复制模板，填占位符，不增删固定节。
