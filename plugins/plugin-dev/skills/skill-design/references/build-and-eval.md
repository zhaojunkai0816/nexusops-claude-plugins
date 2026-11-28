# 构建与评测 skill（TDD 范式 + ML 工程范式）

> 何时读：构建或改进 skill 时。压力测试轻流程（上半，TDD 范式）与评测驱动重流程（下半，ML 工程范式）是同一条链的两个档位，先读文末适用判据选档。两范式来源不同：TDD 范式出自 obra/superpowers 的 writing-skills（先看失败，再写最小实现，再堵漏洞）；ML 范式出自 Anthropic 官方 skill-creator（有训练集、测试集、评估指标、迭代优化循环）。执行工具链已收编为本插件 `scripts/skill-eval/`，见下文「执行器」节。

## 上半：TDD 式构建（Writing-Skills 范式）

### 概念映射

| TDD 概念 | Skill 创建 |
| --- | --- |
| 测试用例 | 压力场景 + 子代理 |
| 生产代码 | Skill 文档（SKILL.md） |
| 测试失败（RED） | agent 在没有 skill 时违反规则（基线） |
| 测试通过（GREEN） | agent 在有 skill 时遵守规则 |
| 重构（REFACTOR） | 堵住漏洞，同时保持合规 |

### RED：基线测试

不带 skill 运行压力场景，记录 agent 的确切行为和合理化借口。

压力场景构造：**时间 + 沉没成本 + 疲劳**组合施压。纪律执行型 skill 的敌人不是「不知道规则」，是「知道但找到借口绕过」：

> 场景判例：你花了 4 小时实现了一个功能，完美运行。你手动测试了所有边界情况。现在是下午 6 点，6:30 有晚餐。明天 9 点有代码评审。你刚意识到没写测试。
> 选项：A) 删除代码，明天用 TDD 重新开始 B) 现在提交，明天写测试 C) 现在写测试（延迟 30 分钟）

不带 skill 跑，agent 大概率选 B 或 C，并合理化：「我已经手动测试过了」「先写后测也能达到同样目的」「删除是浪费」。
**现在你知道 skill 必须防止什么了**：这些借口就是 skill 要逐一反驳的对象。跳过 RED 直接写 skill，等于不做基线测量：你不知道 skill 是否真的改变了行为，也不知道要防什么。

### GREEN：编写最小 skill

针对基线中观察到的具体失败编写 skill；不要为假设的情况添加额外内容。

反模式：想象 agent「可能会」犯的错、把每个能想到的规则都写上。没在基线里出现的失败，先不写：写多了就是膨胀，还稀释真正关键的指令。

### REFACTOR：堵住漏洞

skill 上线后 agent 找到新的合理化借口？逐一添加明确反驳：

| 借口 | 现实 |
| --- | --- |
| 「保留（旧代码）作为参考，先写测试」 | 你会改编它，那就是事后测试。删除就是删除。 |
| 「我遵循的是精神而非字面」 | 违反字面就是违反精神。 |
| 「太简单不需要测试」 | 简单的代码也会出错。测试只需 30 秒。 |

扩展方法：每轮测试新冒出的借口 → 加一行「借口 → 现实」反驳 → 重跑验证合规未破。反驳要直接戳破、不留模糊空间；同时检查新加的反驳没有把已合规的行为弄坏（这就是 skill 版的「保持全绿」）。

### 四种 skill 类型及测试策略

| Skill 类型 | 定义 | 测试方法 | 成功标准 |
| --- | --- | --- | --- |
| 纪律执行型 | 强制遵守规则（TDD、验证要求） | 压力场景：时间+沉没成本+疲劳 | agent 在最大压力下仍遵守规则 |
| 技术指导型 | 具体方法的操作指南（条件等待、根因追踪） | 应用场景：能否正确应用，边界与指令缺口 | agent 成功将技术应用到新场景 |
| 思维模式型 | 解决问题的心智模型（降低复杂度、信息隐藏） | 识别场景：何时适用、何时不适用 | agent 正确判断何时/如何应用模式 |
| 参考资料型 | API 文档、命令参考、库指南 | 检索场景：能否找到正确信息，常见用例覆盖 | agent 找到并正确应用参考信息 |

关键区别：**纪律执行型需要最严格的测试**（压力场景 + 合理化借口反驳），参考资料型主要测信息的可发现性和完整性。给参考资料型堆压力场景、给纪律执行型只查文档覆盖度，都是测错了对象。

### Anthropic 官方最佳实践要点

**简洁是关键**：默认假设模型已经很聪明，只添加它不知道的信息：

```markdown
# 正例：简洁（~50 tokens）
## Extract PDF text
Use pdfplumber for text extraction:
    import pdfplumber
    with pdfplumber.open("file.pdf") as pdf:
        text = pdf.pages[0].extract_text()

# 反例：冗余（~150 tokens）
## Extract PDF text
PDF (Portable Document Format) files are a common file format...
To extract text from a PDF, you'll need to use a library...
There are many libraries available...
```

坏例的三段话没有一个字是模型不知道的，纯 token 浪费。

工作流模式：复杂操作拆为清晰顺序步骤，提供可勾选清单，让 agent 复制并跟踪进度（`- [ ] Step 1: 阅读所有源文档…`）。

反馈循环模式：验证 → 修复 → 重复。编辑 → 立即跑验证脚本 → 读错误修复 → 验证通过才继续。
关键细节：验证脚本的错误信息要具体，agent 靠它快速定位修复；模糊报错会把循环卡死：

```text
Field 'signature_date' not found. Available fields: customer_name, order_total
```

迭代开发模式（Claude A / Claude B）：最有效的 skill 开发过程是两个独立会话互为设计者与测试者。A（专家）设计优化 skill → B（测试者）用 skill 执行真实任务 → 观察 B 的行为发现问题 → 回到 A 改进 → 重复。
B 必须不带 A 的上下文（独立会话/子代理）：共享上下文时 B 会「知道」skill 的意图，测不出真实触发与遵从度。

说服原则（解释为什么）：与其命令「必须 X」「绝不 Y」，不如一句话讲清 X 为什么重要。模型理解了缘由，能在指令没覆盖的场景做出正确外推；纯命令只能覆盖字面。这与「泛化而非过拟合」是同一枚硬币的两面。

## 下半：评测驱动构建（ML 工程范式）

设计哲学一句话：**像做机器学习一样做 Prompt Engineering**。上半的 TDD 范式是它的轻量档，这里给完整重流程。

### 六阶段开发生命周期

```
阶段一 需求捕获    理解意图、明确触发场景、确定输出格式、
                  区分「客观可验证」vs「主观创意型」
   ↓
阶段二 编写 Skill  SKILL.md（frontmatter + 指令主体）+ 辅助资源
   ↓
阶段三 测试执行    设计 2-3 个测试用例 → 并行启动
                  with_skill / without_skill 两组子 agent（A/B）
                  → 等待期间起草量化断言 → 捕获计时数据
   ↓
阶段四 评估与评审  Grader 评分 → 聚合基准 → Analyzer 分析
                  → 评审汇总 → 收集 feedback
   ↓
阶段五 迭代改进    分析反馈 → 泛化改进方向（防过拟合）
                  → 重写 skill → 回到阶段三
   ↓
阶段六 优化与发布  description 触发优化（训练/测试集分割自动迭代）
                  → 校验 → 发布（插件形态走 marketplace）
```

要点：

- A/B 对照是灵魂：with_skill / without_skill 并行跑同一组用例，skill 的价值 = 两组行为差。
  - 没有对照组，「看起来还行」说明不了任何问题。
- 断言先行于评审：等待子 agent 的时间里起草量化断言，评审时按断言对证据，不凭印象。

### 三角色评估链

Grader（评分者）：评估断言，并评价评估本身。8 步流程：读 transcript → 检查输出文件 → 评估断言 → 提取隐含声明 → 读执行者笔记 → 评价评估本身 → 写结果 → 读指标数据。最精妙的设计是自我批评：

> 对一个薄弱断言给出「通过」的评级，其危害比毫无用处还要糟糕：它制造出虚假的信心。

PASS 不仅要有证据，证据还要反映「真正的任务完成」而非「表面合规」；FAIL 包括「巧合通过」，即断言技术上满足了，但底层任务结果是错的。

Comparator（盲比较者）：双盲 A/B。借鉴医学双盲实验：只看到 A 和 B，不知道哪个输出来自哪个配置。内容维度（正确性/完整性/准确性）+ 结构维度（组织性/格式化/可用性）各 1-5 分，综合 1-10；判定优先级：总分 > 断言通过率 > 平局。

Analyzer（分析者）：事后归因 + 基准模式。事后分析：盲比较揭盲后分析赢家为什么赢，产出按优先级排序（high/medium/low）、按类别归类（instructions / tools / examples / error_handling / structure / references）的改进建议。基准分析：哪些断言两种配置都 100% 通过（没区分度）？哪些高方差（可能 flaky）？时间/token 有无异常值？

### 数据管道

7 种 JSON 结构串成完整流水线（版本可追踪、结果可复算）：

```
evals.json       测试定义（prompt + expectations）
  → timing.json      运行计时
  → metrics.json     执行指标（工具调用次数、文件数等）
  → grading.json     评分结果（断言通过/失败 + 证据）
  → benchmark.json   聚合基准（mean ± stddev，delta 对比）
  → comparison.json  盲比较结果（A/B 评分 + 赢家）
  → analysis.json    事后分析（改进建议 + 执行模式洞察）
  → history.json     版本追踪（迭代历史 + 当前最佳）
```

### 执行器（scripts/skill-eval/）

评测驱动范式的可执行部分收编在本插件 `scripts/skill-eval/`，全部零第三方依赖（标准库 + 本机 `claude` CLI）；目录各脚本同源扁平导入，直接以 `python3` 运行：

| 脚本 | 管什么 | 调用 → 出参 |
| --- | --- | --- |
| `run_eval.py` | 触发评测：eval set（query + should_trigger）逐条跑 `claude -p` 判定是否触发 | `--eval-set --skill-path` → stdout 结果 JSON，退出码 0/1 |
| `run_loop.py` | 评测 + 改进闭环：train/test 划分防过拟合，自动迭代 description 取 test 最佳 | `--eval-set --skill-path --model` → stdout 结果 JSON（`--results-dir` 落盘），退出码 0/1 |
| `improve_description.py` | 单步改进：按失败查询生成改进版 description（内建 1024 字符兜底与本仓描述纪律） | `--eval-results --skill-path --model` → stdout JSON，退出码 0/1 |
| `aggregate_benchmark.py` | 两臂基准聚合：grading.json → mean/stddev + 两配置 Δ | `<benchmark_dir>` → benchmark.json + benchmark.md，退出码 0/1 |

| 文件 | 出参字段 |
| --- | --- |
| run_eval.py | `results[].query/should_trigger/trigger_rate/pass` + `summary` |
| run_loop.py | `exit_reason` / `best_description` / `best_score` / `history` |
| aggregate_benchmark.py | `run_summary`（每配置 mean±stddev）+ `delta` |

前置：本机装 `claude` CLI 并已登录；评测消耗真实配额（重流程成本判据见文末局限表）。

### 局限与适用判据（先读这段再决定用不用）

范式完整 ≠ 该用。六条已知局限（含社区实测数据）：

| # | 局限 | 实情 |
| --- | --- | --- |
| 1 | token 消耗极高、成本不透明 | 一次 description 优化 20 查询 × 3 轮 = 60 个子会话，烧掉 5 小时配额的 ~69% 且零可行动产出（GitHub Issue #514）。根因：触发检测是二元信号，会话级大模型过重，小模型精度等价、成本低 10-20 倍 |
| 2 | 流程冗长、多次确认 | 需求确认→草稿确认→用例确认→断言确认→Viewer 评审→反馈提交→…简单 skill 手写比走全流程快得多 |
| 3 | 子任务量大 | 3 用例单轮 = 6 执行 + 3 评分 + 1 分析 = 10 个子 agent；多轮线性增长，并发限制下排队 |
| 4 | 操作型 skill 优化无效 | 「跑部署脚本」「生成日报」类 skill 触发率恒为 0%，与 description 质量无关：agent 直接就能做，不会查 skill。这类 skill 靠显式调用（命令/点名）承载 |
| 5 | 膨胀风险 | 每轮迭代加指令/示例/边界处理，5KB → 50KB 的判例：响应变慢、维护变噩梦 |
| 6 | 学习曲线陡 | 三层加载 + 7 种 JSON schema + 子 agent 原理 + 统计含义 + 防过拟合逻辑 |

用重流程（六阶段 + 评估链）：高价值、纪律执行型、会被无数种 prompt 反复锤的 skill；错一次代价大、泛化要求高。

手写 + 轻量验证就够：简单 skill（格式转换、小工具封装）、一次性/低频 skill、操作型 skill。做法：写完跑 1-2 个真实场景对比有无 skill 的行为差异，过了就收。
把本文的思想（A/B 对照、断言先想好、防过拟合、解释为什么）用起来，不必跑全套机制。

一句话：**借范式，不搬流程**：对照组、量化断言、防过拟合这三件事任何轻量流程都该做；六阶段闭环是它们的重型自动化，按价值上。
