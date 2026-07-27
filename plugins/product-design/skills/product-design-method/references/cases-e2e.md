# 端到端交付 2.0 判例库（Cases）

> 文章四层约束（原则→宪法→规则→判例）的第四层：判例。判例成对出现正例与反例，说明"符合规则的正确写法长这样"与"违反规则的常见错误长这样、错在哪、怎么修"。
> 与 [known-bad-patterns.md](known-bad-patterns.md)「端到端交付 2.0」section 互补：known-bad-patterns 是反模式速查（❌→✅ 一句话），本文件是**带真实样本的判例**（正例附完整产物、反例附原文 + 诊断 + 修正）。
> 供 subagent 遇到类似场景时引用：pm-analyst 写 spec 前看判例一正例、pm-reviewer 质检时看反例诊断要点、dev-coder 处理"无改动"看判例二正例。

## 判例一：产品需求文档写成技术设计（spec/story 视角）

**对应规则**：[requirements-lifecycle.md](requirements-lifecycle.md) §三 + [known-bad-patterns.md](known-bad-patterns.md)「需求文档写成技术设计」

### 反例（❌ 原技术 story）

**样本**：项目需求文档目录下的 `epic-<名>/feature-<名>/story-<名>.md`（原样保留，未改；按项目实际路径）

**反例特征**（逐条诊断）：

- **story 名是接口动作名**：`story-fetch-context-permissions`（"拉取上下文权限"是后端接口动作，不是用户目的）。诊断：产品 story 名应是"用户为某目的做某事"，非"接口做什么"。
- **AC 是接口字段契约**：AC1 原文"按作用域类型与作用域标识拉取，返回该用户在该作用域内的权限点列表"——主语是"拉取/返回"（接口动词），结果是"权限点列表"（字段清单）。诊断：AC 主语若是"拉取/返回/调用"等接口动词，或结果是字段清单，就是技术设计不是需求。
- **业务规则夹技术机制**：原文"作用域归属取自可信上下文、不可由用户请求伪造"——这是越权防护机制的实现描述。诊断：业务规则应说产品级行为约束（如"无权范围不向我暴露"），机制归 architecture/。
- **用户故事主语是"系统"**（同 feature 的 `story-unified-authenticate`）："作为系统，我希望提供一个统一的认证入口"——系统不是用户。诊断：用户故事主语必须是真实用户角色，"作为系统/平台/后端"是技术架构决策，不该作为 product story。

### 正例（✅ 产品视角重写）

**样本**：[`.claude/specs/security-current-user/spec.md`](../specs/security-current-user/spec.md)（pm-analyst 产出，pm-reviewer 独立质检 CONDITIONAL_PASS）

**正例特征**（对照反例的修正）：

- **feature/story 名是产品概念**：重写为「登录后认识自己」（spec 标题），副标题「当前用户与上下文权限」。用户视角的"我是谁 + 我能做什么"，非接口动作。
- **AC 是 Given-When-Then 用户行为**：AC-1"Given 我已成功登录，When 我进入工作台，Then 系统呈现我的身份信息...菜单与操作按此呈现"——主语是"我"（用户），结果是用户可感知的可见性（"菜单按此呈现"），非字段清单。
- **业务规则是产品级行为约束**："两层能力分离""切换上下文必重新获取本地能力""身份信息只读呈现"——产品语言，机制（作用域定位/越权校验/缓存策略）显式移到 §7 标注"归 spec/ 详细设计 + architecture"。
- **用户故事主语是真实用户**："作为登录后的平台用户，我希望..."——主语是"我"，非"系统"。
- **技术细节显式移出**：§7「归 spec/ 详细设计」列清单——字段集/作用域定位/拉取时机/越权防护实现/缓存策略/接口形态/术语（权限点→能力），逐项标注归属，不进产品正文。

### 判例边界（什么时候算违规、什么时候不算）

- **算违规**：产品 story 正文（§1-5）出现权限码/API 路径/类名/技术机制词/字段契约式 AC
- **不算违规**：§7「移出」段引用技术术语说明"这些已移出"——这是变更说明/迁移日志，非把技术当需求写进正文（pm-reviewer 判 §6.2 复述技术枚举为"非违规提醒点"同此理）
- **不算违规**：依赖段用 markdown 链接指向 architecture 文档（引用归架构的机制，不在产品文档展开）

---

## 判例二：dev-coder 处理"plan 说无代码改动"

**对应规则**：[dev-coder.md](../agents/dev-coder.md)「若 plan 明确"无代码改动"，则只产 tasks 说明不强行造改动」+ 文章「基于模型能力下限设计、稳定安全优先」

### 反例（❌ 强行造改动）

**假设场景**：plan 明确"feature 已实现，无新增工程改动"（new_modules=[]），dev-coder 仍硬造一批代码改动（如"重构 ProfileController""新增 CurrentUserResponse 字段"）。

**反例特征**：

- **为显得干活而瞎改**：plan 说不改，dev-coder 改了——违背"按 plan 主导、不偏离设计"
- **改了就要跑 Gate，瞎改必返工**：造的改动跑 Gate1 编译可能挂（如改了已实现接口的签名），浪费 token
- **违背稳定安全优先**：文章主张"不让 agent 为表现而过度产出"，强行造改动是反例

### 正例（✅ plan 说无改动就只产核对清单）

**样本**：[`.claude/specs/security-current-user/tasks.md`](../specs/security-current-user/tasks.md)（dev-coder 产出，agentId `a23f0720da355725e`，workflow `wf_8bd1908e-d3d`）

**正例特征**：

- **前置断言明确"不新增、不改架构、不动代码"**：tasks.md 开头引用 plan §6/§7，置信度路由判定"高（>90%）——plan 主导、文件已 grep 核对存在"。
- **4 批次全是核对非改动**：批次1后端既有实现核对（grep ProfileController 存在 + AC1/3/7 闭合）/ 批次2前端核对 / 批次3既有测试覆盖核对 / 批次4 spec 移交项定位。`code_changes_made: 0 项`。
- **客观证据**：每批次用文件存在性 grep + AC 逐条闭合做证据，非"我觉得"。
- **Gate 判断正确**：无代码改动 → Gate2 detect_changes N/A，不瞎跑 Gate。
- **文档移交项明确定位**：批次4标 docs/spec/feature-current-user.md 待写，且"非 dev-coder 职责"——不越界。

### 判例边界

- **算违规**：plan 说有代码改动，dev-coder 偷懒只产核对清单不执行——偏离 plan 主导
- **不算违规**：plan 说无改动，dev-coder 产核对清单 + 标注文档移交项——正确行为
- **判定要点**：看 plan 的 new_modules/§9 落地结论，dev-coder 是否与之对齐

---

## 判例三：workflow 子 agent 写文件（方案 B 边界）

**对应规则**：[known-bad-patterns.md](known-bad-patterns.md)「workflow 子 agent 写文件被权限拒（方案 B）」

### 反例（❌ subagent 直接 Write）

**样本**：workflow `wf_8ea89ea0-855`（首次 product-design），pm-analyst 调 `Write` 写 spec.md → `tool_result.is_error=true` "user doesn't want to proceed" → AbortError → 整条 workflow 失败，journal 仅 1 条 started 无 result。

**反例特征**：workflow 子 agent 在后台独立 context 跑，权限提示没有交互终端可确认，被拒即 AbortError。这不是脚本逻辑错——script 没问题、subagent 产出也对，纯粹是权限交互在非交互通道失效。

### 正例（✅ 方案 B：subagent 不碰文件，内容经 schema 返回）

**样本**：workflow `wf_4eced77a-94c` 起的所有 workflow（product-design / product-design-full / product-to-code / product-to-test）

**正例特征**：

- **subagent 不调 Write**：产出内容经 schema 字段返回（`spec_content` / `report_content` / `plan_content` / `tasks_content` / `test_report_content`）
- **workflow 把内容传给下游**：下游 agent 不读文件、读 workflow 传入的字符串（如 pm-reviewer 接收 spec_content 做质检，dev-tech-designer 接收 spec_content 出 plan）——同时保证独立会话质检（reviewer 只看内容，不看 analyst 产出过程）
- **主会话统一落盘**：workflow return 的 `landing` 字段含所有内容 + 路径，主会话（有交互权限）一次性 Write 落盘
- **workflow 脚本本身无文件系统访问**（文档约束），所以也不能在脚本里 Write

### 判例边界

- **算违规**：workflow 子 agent 调 Write/Edit 写产出物 → 权限拒 AbortError
- **不算违规**：subagent 调 Read/Grep/Glob 读文件（只读不需权限交互）
- **不算违规**：主会话起的子 agent（非 workflow 后台）调 Write —— 有交互终端可确认（如本判例库就是主会话子 agent 写的）

---

## 判例四：qa-auditor 客观报 AC 缺口（不强行造测试）

**对应规则**：[qa-auditor.md](../agents/qa-auditor.md)「AC 全覆盖则不强行造新测试」+ 文章「独立视角发现盲区」

### 反例（❌ 强行造测试 / 强行报全过）

**假设场景**：qa-auditor 发现 AC 覆盖 1/7，但为了"显得流水线完整"要么强行报"全部覆盖"、要么硬造一堆无锚点的测试。

**反例特征**：不客观——既不报真实缺口，造的测试也不基于 spec AC。

### 正例（✅ 客观报缺口 + 给落地路径）

**样本**：[`.claude/specs/security-current-user/test-coverage.md`](../specs/security-current-user/test-coverage.md)（qa-auditor 产出，agentId `a52a7e4fb89c1d6e1`，workflow `wf_6bd9802c-141`）

**正例特征**：

- **AC 逐条核对带证据**：7 条 AC 逐条标注状态（✅覆盖/⚠间接/❌缺口/N/A）+ 既有用例定位（文件:类:方法）+ 缺口说明
- **客观报 1/7**：不为流水线好看而虚报，AC-1/4/5/6/7 全缺、AC-3 仅间接、AC-2 接口层 N/A（前端降级归前端）
- **诊断根因**：接口已实现但测试侧基建全缺（端点未注册、无 model、无 AO/Service）——这是真实测试债
- **给完整落地路径**：前置基建 6 项 + 2 测试文件 9 用例（TC-CU-001..009，按业务场景组织、@allure.id 必填）+ 3 待澄清问题
- **不越界**：既有测试技术债（旧 tests/api/platform/）记录但不擅自改

### 判例边界

- **算违规**：AC 全覆盖时硬造缺口 / AC 有缺口时硬报全过 —— 都不客观
- **不算违规**：AC 全覆盖时报"已覆盖无需新增" —— 正确行为（同 dev-coder 判例二逻辑）
- **判定要点**：AC 核对必须有逐条证据（既有用例定位或缺口说明），结论基于证据非"我觉得"

---

## 如何使用本判例库

- **pm-analyst**：写 spec 前看判例一正例（产品视角长这样）+ 反例（技术设计长这样、错在哪）
- **pm-reviewer**：质检时看判例一反例诊断要点 + 边界（§7 移出段不算违规）
- **dev-coder**：处理"无改动"看判例二正例 + 边界（plan 说有改动偷懒才算违规）
- **qa-auditor**：核对覆盖看判例四正例 + 边界（全覆盖不造、有缺口不瞒）
- **workflow 编写者**：看判例三正例（方案 B）+ 反例（subagent 直接 Write 必 AbortError）

判例随流水线试跑持续沉淀——ops-loop-auditor 4+1 扫描发现的新问题，反哺成新判例补进本库（飞轮）。
