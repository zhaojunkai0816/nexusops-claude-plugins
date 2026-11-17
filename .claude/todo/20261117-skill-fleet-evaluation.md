# skill 全量静态评估与优化（skill-judge 首轮）

> 2026-11-17 记录。背景：skill-judge 已升级为 `skills` 插件融合制评审（触发硬门 + 8 维锚点，裁定见 [docs/topics/skill-eval-notes.md](../../docs/topics/skill-eval-notes.md) 状态段）。目标：对全部自研 skill 跑一轮静态评审并按结果优化——硬门未过修 description、低分维按病修、与观测台账交叉后低价值者走下线/合并而非优化。与 [20261114-skill-eval-pilot.md](20261114-skill-eval-pilot.md)（eval Δ 动态评估）互补：本计划管「写得对不对」，那边管「挂了有没有用」。

## 范围

- **对象**：自研插件全部 skill（29 个插件、约 93 个 skill；以 `plugins/*` 无 `upstream.json` 者为准）
- **排除**：收录插件 9 个（antd / chrome-devtools-mcp / frontend-design / impeccable / playwright-cli / ui-style-presets / ui-ux-pro-max / vercel-composition-patterns / vercel-react-best-practices，共 21 skill）——upstream 内容禁改，不评不优
- **排除**：纯 hook/mod/CLI 无 skill 面（guardian 等）只评其 skill 部分

## 执行方式

- 评审模式：默认单评（`skills:skill-judge` 流程），结论级争议才 deep 多视角；每个 skill 必须引行号证据，不凭印象打分
- 台账一条一行记在本文件批次表（硬门 / 总分 / 等级 / 最低三维 / 处置），不一条一文件
- **评完即修**：每批复评结束就动手改，不攒到最后

## 批次

> 2026-11-17 首轮静态评审完成：93/93（实测数，含 lucide-icons；guardian 无 skill 面按约定豁免）。评审执行：7 个并行 agent 按 `skills:skill-judge` 单评，行号证据齐全，完整逐维报告在各 agent 回执（本表只留台账一行一 skill）。

| 批次 | 插件 | 状态 |
| --- | --- | --- |
| 0 | `skills` 插件自身（skill-design + skill-judge）——尺先过自己的硬门 | 已评（待修） |
| 1 | 栈编码：java(18) / react / vue / python（14） | 已评（待修） |
| 2 | 测试：autotest / tdd / jacoco / webapp-testing | 已评（待修） |
| 3 | 质量与运维方法论：code-review / debug / refactor / incident / security / db / devops / performance | 已评（待修） |
| 4 | 架构与设计：architecture(11) / diagramming / product-design / project / a11y | 已评（待修） |
| 5 | 平台与基础设施：ainmm / code-review-graph / mysql / component-cli / agile-dev / lucide-icons | 已评（待修） |

### 批次 0 台账（2）

| 插件 | skill | 硬门 | 总分 | 等级 | 最低三维 | 处置 |
| --- | --- | --- | --- | --- | --- | --- |
| skills | skill-design | 过 | 8.55 | B | D8/D4/D5 | P2d |
| skills | skill-judge | 过 | 8.9 | B | D8/D5/D7 | P2a |

### 批次 1 台账（32）

| 插件 | skill | 硬门 | 总分 | 等级 | 最低三维 | 处置 |
| --- | --- | --- | --- | --- | --- | --- |
| java | ddd-code-style | 过 | 8.10 | B | D8/D5 | OK（品牌名微修） |
| java | flyway-consolidate | 过 | 8.70 | B | D3/D5/D8 | OK |
| java | java-api-design | 过 | 6.80 | D | D1/D3/D5 | P2a |
| java | java-api-doc | 过 | 7.90 | C | D3/D4 | OK |
| java | java-autoconfigure | 过 | 7.40 | C | D5(3 孤儿)/D4 | P2c |
| java | java-coding-style | 过 | 6.65 | D | D8/D7/D3 | P2a（+反模式一整改） |
| java | java-concurrency-guard | 过 | 8.55 | B | D5/D7/D8 | OK（品牌名微修） |
| java | java-error-handling | 过 | 8.60 | B | D5-D8 | OK |
| java | java-logging | 过 | 7.30 | C | D5/D8 | P2a |
| java | java-performance-coding | 过 | 7.50 | C | D3/D7/D8 | P2a（+归属句迁 README） |
| java | java-performance-testing | 过 | 8.30 | B | D5-D8 | OK |
| java | java-sensitive-data | 过 | 8.40 | B | D5/D7/D8 | OK（品牌名微修） |
| java | java-validation | 过 | 7.10 | C | D3/D5/D7/D8 | P2a |
| java | junit | 过 | 7.50 | C | D3/D5/D8 | P2a |
| java | lombok | 过 | 7.30 | C | D5/D7/D8 | P2a |
| java | mapstruct | 过 | 7.90 | C | D5 | OK |
| java | mybatis | 过 | 8.20 | B | D3-D8 | OK |
| java | redis-cache | 过 | 8.50 | B | D5/D7 | OK（品牌名微修） |
| react | react-coding-method | 过 | 7.70 | C | D1/D5/D8 | OK（裁剪备注） |
| vue | vue-coding-method | 过 | 7.60 | C | D8/D1/D5 | P2a |
| vue | vue-performance | 过 | 6.95 | D | D1/D4 | P2d |
| vue | vue-standards | 过 | 7.10 | C | D5/D1/D2 | P2c |
| vue | vue-state-management | 过 | 7.00 | C | D1/D2/D3 | P2a |
| vue | vue-test | 过 | 7.70 | C | D2/D4 | OK（修悬空指针） |
| python | python-api-design | 过 | 7.60 | C | D2/D4/D5 | OK |
| python | python-async-runtime | 过 | 8.30 | B | 无<8 | OK |
| python | python-coding-method | 过 | 7.90 | C | D5 | OK |
| python | python-data-access | 过 | 7.90 | C | D5 | OK |
| python | python-observability | 过 | 7.20 | C | 六维7 | P2c |
| python | python-performance-testing | 过 | 8.40 | B | 无<8 | OK |
| python | python-quality-gates | 过 | 8.35 | B | D5 | P0（description 裸名） |
| python | python-testing | 过 | 7.60 | C | D5/D7/D8 | P2a |

### 批次 2 台账（11）

| 插件 | skill | 硬门 | 总分 | 等级 | 最低三维 | 处置 |
| --- | --- | --- | --- | --- | --- | --- |
| autotest | autotest-loop | 过 | 8.3 | B | D8/D4/D5 | OK |
| autotest | autotest-loop-cli | 过 | 8.2 | B | D3/D5/D8 | P2a |
| autotest | frontend-unit-test | 过 | 8.0 | B | D1/D5/D8 | P2a |
| autotest | playwright-ui-autotest | 过（2 组触发撞车） | 8.8 | B | D8/D7/D1 | P0（边界加限定） |
| autotest | pytest-api-autotest | 过（description 墓碑句） | 8.5 | B | D8/D5/D7 | P0（删墓碑句+边界） |
| autotest | pytest-bdd | 过 | 8.6 | B | D7/D8/D5 | P0（补 user-invocable: false） |
| autotest | pytest-unit-test | 过 | 8.1 | B | D5/D8/D1 | P2a |
| autotest | quality-metrics | 过 | 8.2 | B | D8/D3/D5 | P2a（删暂缓段） |
| tdd | tdd-method | 过 | 8.8 | B | D8/D7/D1 | P2a |
| jacoco | jacoco | 过 | 8.2 | B | D5/D4/D8 | P2a |
| webapp-testing | webapp-testing | 过（触发撞车） | 8.3 | B | D1/D3/D7 | P0（边界加限定） |

### 批次 3 台账（14）

| 插件 | skill | 硬门 | 总分 | 等级 | 最低三维 | 处置 |
| --- | --- | --- | --- | --- | --- | --- |
| code-review | code-review-method | 过 | 8.25 | B | D8 | OK（归属句迁 README） |
| debug | debug-method | 过 | 7.8 | C | D1 | P2c |
| refactor | refactor-method | 过 | 8.1 | B | D7(红线)/D5 | P2c（删反向引用句） |
| incident | incident-response | 过 | 7.7 | C | D1/D5 | P2c |
| security | frontend-anti-tamper | 过 | 8.6 | B | D2/D4/D5 | OK |
| security | pentest-method | 过 | 8.3 | B | 多维8 | OK（补前缀/修空指针） |
| security | secure-coding-method | 过 | 6.9 | D | D1/D2/D4/D8 | P2a |
| db | db-design-migration | 过 | 8.2 | B | 多维8 | OK（ref 触发条件化） |
| db | db-performance-testing | 过 | 7.9 | C | D1 | P2a |
| devops | deploy | 过 | 8.4 | B | D8 | OK |
| devops | docker | 过 | 8.6 | B | D2/D4/D6 | OK（补路径前缀） |
| performance | k6-performance-testing | 过 | 7.8 | C | D5(孤儿) | P2c |
| performance | performance-testing | 过 | 8.15 | B | 多维8 | OK |
| performance | web-performance-testing | 过 | 7.3 | C | D1/D2/D4 | P2a |

### 批次 4 台账（23）

| 插件 | skill | 硬门 | 总分 | 等级 | 最低三维 | 处置 |
| --- | --- | --- | --- | --- | --- | --- |
| architecture | architecture-health | 过 | 6.8 | D | D5/D8/D1 | P2c |
| architecture | c4-modeling | 过 | 6.9 | D | D5/D4/D1 | P2c（description 补边界） |
| architecture | dependency-impact | 过 | 7.15 | C | D5/D4/D6 | P2c |
| architecture | deployment-topology | 过 | 6.7 | D | D5/D8/D1 | P2c |
| architecture | evolution-planner | 过 | 7.3 | C | D5/D6/D8 | P2c |
| architecture | explore | 过 | 8.0 | B | D3/D1/D2 | OK |
| architecture | flow-mapping | 过 | 6.6 | D | D5/D8/D4 | P2c |
| architecture | legacy-discovery | 过 | 7.3 | C | D5/D6/D8 | P2c |
| architecture | risk-review | 过 | 7.05 | C | D5/D3/D2 | P2c |
| architecture | stakeholder-views | 过 | 6.7 | D | D5/D4/D1 | P2c |
| architecture | system-modeling | 过 | 6.7 | D | D5/D8/D1 | P2c |
| diagramming | diagram-format-selection | 过 | 7.0 | C | D4/D3/D5 | P2d（修 PlantUML 死路） |
| diagramming | drawio-delivery | 过 | 6.7 | D | D4/D2/D1 | P2d |
| diagramming | graphviz-diagrams | 过 | 7.15 | C | D5/D7/D3 | P2c |
| diagramming | mermaid-diagrams | 过 | 6.4 | D | D1/D8/D5 | P2a（语法例下沉） |
| product-design | pm-brainstorm | 过 | 4.95 | F | D1/D8/D3 | P1a 候选（先 P2a 压缩再评） |
| product-design | pm-prd | 过 | 6.55 | D | D8/D7/D5 | P2a |
| product-design | pm-prioritize | 过 | 5.45 | F | D1/D8/D3 | P1a 候选（先 P2a +清幻影引用） |
| product-design | pm-story-split | 过 | 7.2 | C | D5/D7/D8 | P2c |
| product-design | product-design-method | 过 | 6.65 | D | D8/D4/D3 | P2a |
| project | new | 过 | 8.0 | B | D8/D5/D1 | OK |
| project | update | 过 | 7.9 | C | D8/D5/D3 | OK |
| a11y | a11y-audit-method | 过 | 8.05 | B | D2/D1/D3 | OK |

### 批次 5 台账（11）

| 插件 | skill | 硬门 | 总分 | 等级 | 最低三维 | 处置 |
| --- | --- | --- | --- | --- | --- | --- |
| ainmm | ainmm-guide | 过 | 7.8 | C | D3/D8 | P2a（删来源归属句） |
| ainmm | ainmm-knowledge | 过 | 7.5 | C | D3/D2/D7 | OK（补 visibility） |
| ainmm | ainmm-norms | 过（与 CRG 撞车） | 7.5 | C | D3/D4/D7/D8 | P0（修 description） |
| ainmm | ainmm-observation | 过 | 7.25 | C | D5/D7/D8 | P2c（+红线：docs 互引/过时指针/墓碑段） |
| ainmm | ainmm-self-improving | 过 | 8.0 | B | D5/D8 | OK |
| ainmm | ainmm-versioning | 过 | 7.9 | C | D3 | OK |
| code-review-graph | code-review-graph | 过 | 8.65 | B | D5/D8 | OK |
| mysql | mysql-query | 过 | 7.05 | C | D1/D2/D3 | P2a |
| component-cli | component-cli-method | 过 | 7.3 | C | D8/D5 | P2a（删速览五节+补半孤儿触发） |
| agile-dev | stack-loading-map | 过 | 8.2 | B | D3 | OK |
| lucide-icons | **未过** | **未过（无边界段）** | 4.1 | F | D1/D3/D5/D8 | P0（重写 description）+P2a |

## 评审结果速览（2026-11-17 首轮）

- **硬门**：92/93 过；唯一未过 lucide-icons（过度触发形态：description 零边界段）。等级分布：A 0 · B 38 · C 38 · D 14 · F 3；全队均分 ≈7.63。批次均分：测试 8.36 > skills 8.73(仅2个) > 质量 8.00 > java 7.82 > 栈 7.66 > 平台 7.39 > 架构 6.92。
- **P0 触发面（7 项）**：lucide-icons 重写 description；ainmm-norms 去 CRG 撞车+补 self-improving 边界；playwright-ui-autotest↔webapp-testing、pytest-api-autotest↔playwright-ui-autotest 两组撞车加限定；pytest-api-autotest 删 description 墓碑句；pytest-bdd 补 user-invocable: false；python-quality-gates description 裸名改全名。
- **repo 红线（随 P0 批修）**：refactor-method L10 反向引用消费 command；java-coding-style L60 读项目 rules+与自包含声明矛盾；ainmm-observation L78 引 docs/topics + L236 过时 dev 指针 + L52-62/L169 演进史段迁 ADR；归属句 java-performance-coding ×4 / code-review-method L82 / ainmm-guide L9(+scoring-rubric.md) 迁 README；java 7 处 nexusops 品牌名泛称；quality-metrics L65 暂缓段。
- **悬空/幻影引用**：vue-test→「react 栈 skill」不存在；diagram-format-selection→PlantUML skill 不存在（>10 参与方时序图走死路）；pm-prioritize→未收录的 /用户反馈分析 /竞品分析；pentest-method L29「详见 ——」空指针；docker L17/L19 缺 references/ 前缀。
- **五大共性病**：①渐进披露双病——architecture 家族 9 个系统性孤儿 refs + k6/java-autoconfigure/component-cli 孤儿或半孤儿，且全员缺「不要加载」防过载句（标杆：a11y/docker/tdd/code-review）；②模型已会段稀释（pm-brainstorm ~110 行教程、pm-prioritize 框架表、mermaid 语法全例、secure-coding CSRF、java-api-design、mysql-query、vue-performance、frontend-unit-test、junit/lombok）；③正文重复段（java-coding-style 双索引、component-cli 速览五节、observation 三重叠、skill-judge 附节、python-testing TOML、system-modeling contract 重抄、CRG 调用协议四处重复应互指 code-review-graph:code-review-graph）；④description 巨长堆叠+触发词同义堆叠（截断风险）；⑤Checklist 复述膨胀（pytest-bdd 13 条三重复述）。
- **观测交叉**（窗口 2026-08-22 起，近期密集改名致失真，当前**无合格 P1 死刑候选**）：高频核心 9 个（refactor-method 48 / product-design-method 43 / ainmm-norms 40 / code-review-method 23 / ainmm-knowledge 21 / tdd-method 19 / java-coding-style 19 / ainmm-versioning 19 / ddd-code-style 16）——其中 3 个（refactor-method、ainmm-norms、java-coding-style）高使用量+带红线/P0，**修 复最优先**；零触发 2 个均 ≤1 周龄（skill-design 11-17 生、system-modeling 11-10 生）不判死；pm-brainstorm/pm-prioritize 低分×低频（各 2 次）→ 先压缩再评估，暂不下线。建议 1-2 个月后重跑观测交叉。
- **待统一边界判例**：读项目 `.claude/rules/verification-gates.md`——批次1b 判 react/vue/python 同类写法合规（对照数据≠方法论外包 + 缺失有通用兜底），批次1a 判 java-coding-style 违规（与自身「自包含」声明矛盾）。裁定建议：合规口径=缺失可退化执行且不与自身声明矛盾，落 pitfalls 判例；java-coding-style 按此整改。

## 修复轮结果（2026-11-17 当日完成）

- **修复覆盖**：评审清单全部落地。P0 7 项全修（唯一硬门未过 lucide-icons 重写 289→65 行，复评 4.1→7.6 过硬门）；repo 红线全清（refactor-method 反向引用句、java-coding-style 反模式一整改为 Grep 构建+自带兜底、ainmm-observation docs 互引/过时指针/演进史段、归属句 13 处迁各插件 README、品牌名 9 处泛称、悬空/幻影引用 5 处）；architecture 家族 15 个孤儿 references 全接线（去重净 -372 行）；各 skill 补「不要加载」防过载句；新增 references 3 个（vue-standards/lint-baseline、python-observability/observability-templates、mermaid 语法例并入既有 scenarios）；共享门 format-selection.md PlantUML 死路 4 处修复。
- **判例落盘**：「读项目 verification-gates 合规口径」（缺失可退化 + 自述自洽两条件）已落 `.claude/pitfalls/plugin-authoring-pitfalls.md` 反模式一节；判定冲突就此统一。
- **复评抽检 14/14 无回退**：skill-design 8.55→8.5 · skill-judge 8.9→8.8（均持平噪声内）｜java-coding-style 6.65→8.1（D→B）· java-api-design 6.8→8.3（D→B）｜vue-performance 6.95→8.0（D→B）· vue-standards 7.1→7.9（C，+0.8）｜pytest-bdd 8.6 持平 · playwright-ui-autotest 8.8 持平｜secure-coding 6.9→8.2（D→B）· k6 7.8→8.6（C→B）｜flow-mapping 6.6→7.9（D→C 贴 B）· pm-brainstorm 4.95→7.4（F→C）｜lucide-icons 4.1→7.6（F→C）· ainmm-observation 7.25→7.9（C，+0.65）。
- **下线/合并结论**：P1 死刑候选维持零；pm-brainstorm/pm-prioritize 压缩后复评过线，不进下线流；pm-brainstorm 下一轮可再优化教科书框架占比（把篇幅让给「何时选哪个框架」判据）。
- **总检**：`python3 scripts/precommit-check.py` 全绿（清单+docs 索引+docs 规范+repo-lint；32 条 R13 宽词提醒均为存量 W 档，归墓碑句宽词判类专项）。
- **待办**：收官统一 minor bump（改动插件一次性 bump + marketplace 三处逐字同步）待确认后执行；repo-lint 归属句拦截词扩展（「衍生自/重构自/借鉴」变体）走 nexusops-rules-cli 仓流程。

## 优先级

- **P0 硬门未过**（可能永不触发）→ 修 description（WHAT/WHEN/KEYWORDS/边界 + 关键用例前置），改完复查过门
- **P1 观测交叉死刑候选**：ainmm-observation 死 skill / 零触发 × 静态低分 → 提议下线/合并（不优化僵尸；判据同 eval-pilot §三矩阵）
- **P2 分维度修复**：知识密度 <6（删模型已会段）/ 反模式 <6（补 NEVER+why）/ 渐进披露 <6（拆 references+MANDATORY 触发）/ 工作流 <6（补决策树与 fallback）

## 优化动作映射

| 病 | 修法 |
| --- | --- |
| 硬门未过 | 重写 description：三要素 + 两段式边界 + 关键用例前置 |
| 知识密度低 | 删「模型已会」段（R）；把散落专家判断提炼成决策树 / NEVER+why |
| 反模式弱 | 从 correction/refuted 记忆与踩坑提炼具体 NEVER，补非显然理由 |
| 大杂烩 / 孤儿 references | 条件性细节拆 references + 工作流决策点 MANDATORY 触发 + 「不要加载」防过载 |
| 工作流缺口 | 补多路径决策树、fallback 表、输入输出示例 |
| 自由度错配 | 脆弱操作上脚本化纪律，创意段下放自由 |

## 纪律

- 收录插件永不进本计划（upstream 禁改）。
- 零使用 × 低分 → 不优化，走下线/合并提议-确认（优化僵尸是浪费）。
- 优化改动**集中收官统一 bump**：全部批次完成后，改动过的插件一次性 minor bump + marketplace/README 逐字三处同步 + precommit 总检，不逐个发版。
- deep 多视角只留给：P0 争议项 / 高价值 skill 的发版级结论。

## 附加：墓碑句宽词判类收尾（R13/D23 每次 run 输出全清单，不在此重抄）

repo-lint R13 与 `nexusops-rules docs check --rule docs-deprecated-word` 逐 run 输出宽词清单，逐条判类：本仓演进史 → 删句；世界知识/迁移指令 → 保留（配置化豁免见 `20261117-rule-config-unification.md`）。已知候选（2026-11-17 首扫）：agile-dev「技术链已并入 / dev 入口退役」三处、ainmm-knowledge knowledge-methodology ×4、ainmm-norms general.md:34「应急修法已弃用」、component-cli ×11、mysql/vue/wcag 世界知识数条。硬墓碑（（原 X）/原插件已删除）已于 2026-11-17 全部清零（autotest ×5、ainmm-guide ×2、agile-dev director 降 W 随本节处置）。

## 完成标准

- [x] 台账 93 行落定（硬门 / 分数 / 等级 / 处置，一行一 skill——2026-11-17 首轮静态评审完成，待修）
- [x] P0 硬门修复率 100%；P1 下线/合并提议走完提议-确认流（P1 零候选；pm-* 压缩+复评过线，不进下线流）
- [x] 优化后每批抽 2 个复评，分数不回退（14/14 通过）
- [ ] 收官统一 bump + `python3 scripts/precommit-check.py` 全绿

**回退**：全部改动走 git，历史兜底。
