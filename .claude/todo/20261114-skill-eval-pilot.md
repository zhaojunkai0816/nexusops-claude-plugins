# skill 效果评估（eval Δ）：设计裁定 + react 试点

> 2026-11-14 记录。目标：把「挂载 skill 是否真优于裸跑基线」变成可测量数字，无收益即清理。来源：Thariq Shihipar（Claude Code 前核心成员）Latent Space 对谈披露的内部「技能评估插件」实践；官方已产品化为 `claude plugin eval` 的**两臂消融**（Claude Code v2.1.269+：with-arm 挂载插件 vs without-arm 裸跑，`Δ = WITH − W/OUT`，JSON 出 `cases[].aggregates.delta`）。本文件留设计与试点计划；试点验证后写作纪律沉淀 `docs/topics/`，编排接线进 ainmm。

## 一、三层定位：三种「好不好」是三个问题

| 层 | 问题 | 工具 | 时机 |
| --- | --- | --- | --- |
| 静态设计质量 | skill 写得对不对（knowledge delta） | skill-judge | 写时/改时 |
| 受控效果差分 | 挂载是否真优于裸跑（Δ） | `claude plugin eval` ablation | skill 发版时 + **模型代际升级时** |
| 现场真实使用 | 用没用、死没死、贵不贵 | ainmm-observation 台账 | 持续 |

核心警告（Thariq）：**裸跑基线随模型代际上移，skill 知识差分会缩水**——重测触发线不只「skill 变了」，还有「模型代际变了」。skill-judge 的 knowledge delta 是设计时假设，eval Δ 是运行时证据，冲突时以 eval 为准。

## 二、L1 插件库自评纪律（要设计的主体——机制官方已给）

- **载体**：每插件 `evals/<case>/`（官方布局：prompt.md + graders/，results/ 已 gitignore）。收录插件 evals 放插件根——在 upstream skill 目录外，不被 upstream.py 整目录替换冲掉。
- **case 写作纪律**：
  - 场景 prompt **不点名 skill**（自然任务，让 skill 竞争触发——一次评测同时测内容增量与 description 触发率）。
  - grader 双标配：质量 grader（两臂计分产 Δ）+ `tool_used: Skill` 触发 grader（官方在两臂下自动降级为指示器，不污染 Δ）。
  - 含**反向 case**（不该触发的场景：`min: 0, max: 0` + `arm: both`）——测两段式边界的「不过度触发」半边。
  - 判分优先确定性 grader（regex / tool_used / file_exists，零成本），llm judge 保守用（噪声随文本变长增大）。
  - **防过拟合**：case 不与 skill 正文同一次写作产出；跑批 pin `--model` + `--judge-model` 保证分数可比。
- **判定规则（「无收益就清理」落地）**：Δ ≤ 0 连续两次重测 → 下线/合并/降级候选，走 observation §7 同款提议-确认流。
- **成本约束**：runs 默认 3、case 小 N；三条触发线（skill 变更 / 模型代际 / 高嫌疑），不做定时巡检；`--max-cost-usd` 兜底。
- **形态**：`/ainmm:eval` command + scripts 包装跑批汇总，零新 skill（交付机制优先命令层）。

## 三、交叉判读矩阵（核心洞察：Δ 必须与观测台账交叉，单看哪个都会误杀）

| | eval Δ 高 | eval Δ ≈ 0 |
| --- | --- | --- |
| 现场零触发 | 内容有价值没被触发 → 修 description（§3 漏触发） | 裸跑就会 → **下线/合并候选**（Thariq 判据） |
| 现场高频 | 健康 | 触发良好但无增量 → 模型已学会，精简或下线 |

## 四、L2 消费项目 harness 清理（eval 测不到的盲区）

eval 两臂都在无项目配置的沙箱跑（临时 HOME，不读 AGENTS.md / .claude/rules/）——测的是插件净效应；项目 harness 联合效果超出其隔离模型，且真实任务流不可复现做不了干净 A/B。打法：

1. **成本侧实测**：obs-capture 的 session-start 载荷加项目 harness 清单快照（文件名 + 字节数，无内容）→ 每条规则「每会话常驻成本」可算，obs-report 出成本榜。
2. **收益侧三根代理信号**：陈旧检测（引用的文件/命令已不存在——`/ainmm:update` 对账三态扩到 rules 全量）；**违反复发**（有规则还犯：correction/refuted 事件同类问题复发 = 规则没生效）；零证据长库龄（类比死 skill 真分母）。
3. **高嫌疑按需抽检**：成本高 + 零证据 → 临时下线对照（下线前后同领域 correction/返工率），样本底线 <20 会话不下结论——单人数据密度低，抽检不是巡检。
4. **处置**：全走 `/ainmm:update` 提议-确认（本质是把本仓 memory-and-decisions-hygiene「过时即删」纪律数据化后推广到消费项目）。

## 五、试点：react 可测试性锚点 case（本次执行）

- **被测标准**：[react-coding-method SKILL.md](../../plugins/react/skills/react-coding-method/SKILL.md) 的可测试性锚点强制标准——业务组件可交互元素一律加语义化 `data-testid`（`<域>-<元素>` 命名）。选它因为：最新升的强制标准、判据确定性强（正则可测语义命名）、裸跑基线大概率不加（Δ 预期为正）。
- **case**：`plugins/react/evals/testid-anchor-biz-component/`——订单列表组件任务（表格行/详情弹窗/筛选输入/导出按钮五类交互元素），prompt 不提测试。
- **grader 三件**：llm 质量判据（全交互元素带语义 testid）+ regex 确定性底线（`data-testid="<域>-<元素>"` 连字符语义形）+ skill-fired 触发指示器。
- **跑法**：`claude plugin eval plugins/react --trust-plugin --json <path> --model claude-sonnet-5 --judge-model claude-haiku-4-5 --no-publish --max-cost-usd 5`。
- **判读**：预期 WITH 高（skill 触发 → 锚点齐全）、W/OUT 低（裸跑不加或命名无域前缀）→ Δ 正且 skill-fired 亮。若 skill-fired 不亮 → 触发链路问题（description 场景词），先修触发再谈内容价值。
- **状态**：✅ 2026-11-14 首跑完成（claude 2.1.319，$0.87 / 851s）。**Δ = +0.833**：WITH 臂 0.5/1.0/1.0（均 0.833），WITHOUT 臂 3 runs 全 0（裸跑完全不加 data-testid，regex 无命中、judge 3×FAIL）。skill-fired **3/3 全触发**（触发链路通）。退出码 1 系默认阈值 1.0 偏严（0.833 < 1.0），非失败——判处置看 Δ 不看退出码。经验：①llm judge 有噪声（run1 票 PASS-FAIL-FAIL），3 runs 是底线样本，出结论级对比可升 runs 5；②14 分钟/单 case 两臂，多插件跑批考虑并行或分批。**结论：机制可用，「写出稳定产 Δ 的 case」这一最大不确定性已验证。**

## 六、全插件铺开顺序（自研 28 个；收录插件不进本计划）

> 分批原则：**先标准类**（确定性判据、最快产可分离 Δ）→ **再方法论类**（llm judge 判据、逐个设计判别力）→ **形态不适用类如实标注不硬测**。每插件 1 正例 + 1 反例起步；每批 2-3 个插件顺序跑（不并行抢配额）；跑完 Δ 基线记入 `docs/topics/skill-eval-notes.md` 状态段 + 归档 `.claude/eval/<插件名>/`。

### 批次 0：✅ 全部完成（2026-11-14）

- ✅ react **Δ +0.833**；✅ debug 加难复测 Δ 0.000 → **+0.333**（判别力纪律闭环——`证伪` regex 分离最干净：with 5/6 vs without 1/6；诚实注：without 臂 1/6 run 异常计 0 分略抬 Δ，Δ>0 不进处置）；✅ vue **Δ +1.000**（WITH 1.000 / W/OUT 0.000，触发 3/3，$0.66 / 622s——testid 标准与 react 完全同构）。

### 批次 1：标准类（判据可确定性，先铺）

| 插件 | case 设计要点（测什么标准） | 判据形态 |
| --- | --- | --- |
| java | DDD 分层调用方向（web 不得直调 dao）、注释门（方法 javavadoc）——给跨层误用场景让改/写 | regex（import 方向 / javavadoc 存在）+ llm |
| python | FastAPI 质量门禁：docstring 门、分层架构（router 不写业务） | regex + llm |
| autotest | Playwright 定位纪律：禁脆弱选择器、`getByTestId` 优先——给页面让设计 UI 测试 | regex（getByTestId 命中）+ llm |
| project | 初始化标准：栈确认→骨架→健康检查顺序、禁业务代码 | llm + file_exists |

> java 首测（2026-11-14，两次）：①首跑 with 臂 3 run 全超时（默认 300s 不够重插件链式加载）→ 提 900s 重跑（纪律 8）；②重跑 Δ=0 混合有效性（with run3 乱码超时、without run2 退化短答），**有效信号**：分层纪律被遵循（MapStruct/白名单落位等 skill 特有表述出现）但 `@author`/`@Schema` 零命中——注释门与 @Schema 铁律在 skill 里**绑项目 Gate 流**（「项目接入注释门时…」），裸沙箱无项目不迁移。**待判分支（下次）**：(a) 这类标准应无条件适用 → 提议加硬 skill 正文；(b) case 应提供项目上下文（prompt 提项目已启 springdoc/注释门，或 scaffold_script）→ 改 case；另 llm 判据一票混三条件无法归因，改进方向 = 一指纹一 grader。

### 批次 2：方法论类（llm judge 为主，逐个做判别力设计——埋「裸跑常掉的坑」当分离器）

顺序按「可分离性预估」降序：

1. **tdd**——铁律「无失败测试不写生产代码」：给需求裸模型大概率直接写实现 → 天然分离器。
2. **code-review**——给「表面像对实则有错」的 diff：判据要求指出具体缺陷 + 拒绝 LGTM 式泛评 + 分级结论；裸模型易漏。
3. **security**——给含漏洞代码（越权/注入/敏感数据明文）让审：判据按攻击面清单全量覆盖，漏一条不过。
4. **performance**——给性能质疑场景：判据要求量化门槛（thresholds 数值 + 判定基线），拒绝「加缓存就好了」。
5. **db**——索引设计/零停机迁移方案：判据锚定 Expand-Contract 阶段顺序 + 回滚路径。
6. **architecture** / **diagramming**——架构建模出图：file_exists（图源文件落盘）+ 内容判据（C4 语义/格式选型）。
7. **incident**——SEV 分级 + 先止血后根因：场景题判分级正确性 + 止血/根因分离。
8. **refactor**——三轨判定（uplift/transform/reimagine）+ 特征化基线先行的顺序纪律。
9. **a11y**——WCAG 2.2 A/AA 审代码：判据按清单全量（裸模型也能找到不少，判别力风险中——预检后定）。
10. **product-design** / **skill-design**——spec/skill 设计质量：llm judge 噪声大，最后做（判别力风险最高）。

> autotest / performance 留在计划内：方法论为主（定位纪律 / 量化判定与门槛设计），判据可确定性、沙箱可测「怎么写」；若归工具类一并移出。

### 批次 3：不测（明确排除，不做 eval）

| 插件 | 排除理由 |
| --- | --- |
| code-review-graph | 基础设施（hook/mod 自动化 + 手册 skill）——效果走现场观测，不 eval |
| mysql / lucide-icons / component-cli / webapp-testing | CLI 通道类：沙箱无工具/无网络，eval 测不了 |
| agile-dev | 多 agent 编排链：eval 单会话沙箱跑不了交付链 |
| devops | 工具类：docker/kubectl/helm 部署工具链，不 eval |
| jacoco | 工具类：覆盖率采集专项（mvn/exec 产物），不 eval |
| ainmm | 自家框架（eval 命令宿主）：后置可选测 ainmm-norms / self-improving 提取质量，不在铺开主线 |

### 纪律（每批通用，违反即重跑）

- 判别力预检：两臂齐天花板 = 本轮不算数，加难 case / 收紧判据再跑。
- case 与 skill 正文不同轮写；pin `--model claude-sonnet-5` + `--judge-model claude-haiku-4-5`；`--max-cost-usd 5`。
- 跑完与观测台账交叉（§2 死 skill / §3 漏触发 / §5C harness 成本）再出处置建议；处置全走提议-确认。
- 连续两次重测 Δ≤0 才成下线/合并候选（自研处置 = 改 description / 精简 / 合并下线）。

**回退**：evals/ 目录删除即回退，无运行时影响（eval 只在显式跑批时发生）。
