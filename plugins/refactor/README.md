# refactor

存量代码重构的专项交付插件。参考口径：理解先行、计划批准、行为保真证明——新代码会通过别人写的测试，却在没人想过的输入上走样，所以判定由脚本从原始证据重推导，不信口算。全轨新树交付、老代码零改动；编排走 agile-dev 形态（入口 command + 主会话调度角色 agent），不用 workflow。

## 组件

| 类型 | 组件 | 干什么 |
| --- | --- | --- |
| command | [/refactor:init](commands/init.md) | 项目级规范初始化：`.claude/rules/refactoring.md` + `project.local.yaml` 的 `nexusops.refactor` 分节与 `nexusops.env` 老仓 KEY 收口（每项目一次） |
| command | [/refactor:start](commands/start.md) | 主编排：主会话当重构总监，八阶段（意图→前置→盘点→规则→计划→基线→执行→验证→收尾），三道人工门 |
| command | [/refactor:specs](commands/specs.md) | 存量逆向需规：主会话当逆向编排者，盘点→提取（含债与优化收割）→交叉复核→翻译成 as-is 需规→忠实性三查，两道人工门；全程零代码改动，产物接 agile-dev 交付链 |
| command | [/refactor:verify](commands/verify.md) | 独立验证：建议新会话跑——执行者不给自己开证明，重推导证据 + 脚本算判定 |
| command | [/refactor:status](commands/status.md) | 进度查询：纯读状态文件报阶段/单元/判定/下一步命令（断点续跑入口） |
| agent | [@refactor:refactor-analyst](agents/refactor-analyst.md) | 存量分析师：盘点/复杂度/债/风险分级（只读） |
| agent | [@refactor:rule-extractor](agents/rule-extractor.md) | 业务规则提取师：G-W-T 卡片 + file:line 引证 + 交叉复核模式（只读） |
| agent | [@refactor:requirements-writer](agents/requirements-writer.md) | 需规翻译师：把已确认卡片翻译成 as-is 需规三层 + 追溯表（只读） |
| agent | [@refactor:refactor-architect](agents/refactor-architect.md) | 重构架构师：轨策略/分期计划/单元划分/映射表（只读） |
| agent | [@refactor:test-engineer](agents/test-engineer.md) | 测试工程师：特征化测试/金丝雀/比对用例录制/证据账本（只写测试与 evidence） |
| agent | [@refactor:refactor-executor](agents/refactor-executor.md) | 重构执行者：唯一动生产代码的角色，只写新树，逐单元过门最小提交 |
| agent | [@refactor:refactor-verifier](agents/refactor-verifier.md) | 独立验证者：重推导证据、跑脚本、呈现判定原文（只读，不软化不改判） |
| skill | refactor:refactor-method | 证明优先重构方法论（user-invocable: false，agent/流程加载） |
| mod | hooks/register.ts | 重构进度面板（进程内，`/refactor-panel`）：阶段轨道 / 门控状态 / 逐单元判定 / 下一步命令，详见下节 |
| scripts | resolve_legacy.sh / trace_rules.py / proof_pack.py | 确定性工具：老仓路径解析 / 规则↔测试追踪 / 判定计算（见下） |

## 三轨

| 轨 | 场景 | 证明形态 |
| --- | --- | --- |
| uplift | 同栈升版（框架/语言版本升级，代码结构保留） | 同一测试套件新旧两侧跑 + delta catalog 逐行为级变更配测试 |
| transform | 保真重构（同栈结构重写）/ 跨栈重写，按模块推进 | 老侧真实运行 vs 新侧同输入逐字节比对（dev + ≥10 发明输入） |
| reimagine | 新架构重建 | spec 从代码挖 → 目标架构过评审门 → 逐服务脚手架 + 验收测试 + 映射表核对 |

## 编排链（八阶段 + 三道人工门）

```
S0 意图 → S1 前置 → S2 盘点 → S3 规则【门①人工确认 P0】→ S4 计划【门②人工批准，
批准前一行代码不动】→ S5 基线（特征化测试+金丝雀+用例录制）→ S6 逐单元执行
（过门最小提交）→ S7 验证【门③差异接受+签收，脚本判定】→ S8 收尾（知识沉淀）
```

- **老代码零改动三重保障**：基线锚定（逐仓 git HEAD + 脏检查）/ deny 权限兜底（`Edit(legacy/**)`）/ 运行隔离（老侧一律 scratch 副本）。
- **状态在文件**：全部落 `.claude/refactor/<name>/`（INTENT/PLAN/UNITS/BUSINESS_RULES/VERIFICATION/evidence/decisions），换会话换人可续跑（`/refactor:status` 给下一步精确命令）。
- **脚本算判定**：测试计数从 JUnit XML 解析、新旧输出逐字节比对、老侧零改动 git 复核——模型手填的计数与口述改动面不作数。
- **逆向需规链（/refactor:specs）**：盘点 → 提取（含债与优化收割）→ 交叉复核 →【门① 现状确认】→ 翻译成 as-is 需规 → 忠实性三查 →【门② 债与优化处置】→ 落项目文档库（as-is 需规 + 域规则升格 + 债与 backlog 分流，修复项写 delta story 不改写基线）；与 start 共用工作空间断点续跑，后续动代码时 S2/S3 直接复用。

## mod 进度面板（观察台）

进程内 mod：`.claude/refactor/` 下有工作区时，输入框上方常驻一行状态摘要与 [面板] 按钮；`/refactor-panel` 开合侧栏面板。跨会话开过面板自动恢复（不抢焦点）。

面板内容（全部读自状态文件，读不到就显示缺失，不推断）：

- **阶段轨道**：意图 / 盘点 / 规则 / 计划 / 基线 / 执行（n/m）/ 验证——产物文件在即算该阶段有产出，与 `/refactor:status` 同口径
- **门控**：门① 规则确认完整呈现（已确认 / 待确认 / P0 待确认 / 已否决，来自 BUSINESS_RULES.md 卡片状态字段）；门②计划批准与门③证明签收是人手勾的动作，面板只指路 PLAN.md 与 VERIFICATION.md 签收块，不代判
- **单元判定**：真相源是 `scripts/proof_pack.py` 写的 VERIFICATION.json（脚本算判定，不信台账口算）；其缺失时回退 UNITS.md 判定列并如实呈现。未证明单元附脚本给出的首条原因；老仓脏 / HEAD 变化等工作区级原因单独列「需要处理」
- **下一步**：按 `/refactor:status` 的推进语义给一条可粘贴命令。[填入输入框] 只填入提示框、不执行——人按 Enter 才跑；面板不代答任何人工决策
- **多工作区**：并存多个 `<name>` 时 [切换] 按钮轮换

数据刷新：会话启动、写类工具跑完（去抖，忙碌时自动放宽）、turn 结束与每 20 秒轮询；mtime 缓存避免重复解析。

**版本基线**：Claude Code CLI v2.1.287+ / Desktop v2.1.286+ / VS Code 扩展 v2.1.299+；旧版本忽略 `modules` 键静默降级（command / agent / skill / scripts 不受影响）。VS Code 系 fork 的扩展市场版本可能滞后于基线，面板不出现即扩展版本不足。**ZCode 无进程内 mod 能力**，面板不可用，其余组件照常。

## 项目级配置（/refactor:init 产）

| 文件 | 进 git | 内容 |
| --- | --- | --- |
| `.claude/rules/refactoring.md` | ✅ | 行为保真红线/老仓只读/基线协议/提交纪律（值引 yaml，rule 只放语义） |
| `project.local.yaml` 的 `nexusops.refactor` | ❌ | `enabled` / `scope.include` / `scope.protected` / `commands.build\|test\|coverage` / `baseline.strategy` / `p0_domains` |
| `project.local.yaml`（+模板 `project.example.yaml`） | 模板✅本体❌ | 老仓路径 KEY：`REPO_<仓库名大写>`（如 `REPO_PTY_PCX`），未配置回退 `../<仓库名>`，全链路经解析器取值 |

老代码路径是机器私有信息（每人电脑目录不同），按 `project.local.yaml` 的 KEY 收口——提交产物（INTENT/PLAN/UNITS 等）老仓一律写「仓库名 + KEY 引用 + 回退」，零绝对路径。

## scripts（调用方式 + 出参 + 退出码）

```
resolve_legacy.sh <KEY> <fallback仓库名> [项目根]
  出参: 老仓绝对路径一行（stdout）；失败 stderr 一行原因
  退出码: 0 解析成功 / 1 解析不到 / 2 用法错
  约定: `project.local.yaml` 的 `KEY=path` 非空且目录存在即用（脚本先读环境变量，再逐行解析），
        否则回退 <项目根>/../<fallback>

trace_rules.py <工作区根> <name> [--junit <xml>...] [--out <json>]
  出参: evidence/rule-trace.json（规则↔测试覆盖：tested / named-not-run / claimed）+ stdout 摘要
  退出码: 0 正常（缺口也是 0，判定归 proof_pack）/ 1 解析失败

proof_pack.py <工作区根> <name>
  出参: VERIFICATION.md + VERIFICATION.json（逐单元判定 + 原因 + P0 覆盖 + 不覆盖清单）
  退出码: 0 全部 PROVEN / 1 存在未 PROVEN / 2 输入缺失
  输入 schema 与判定规则（固定）见脚本头注释
```

纯 stdlib / bash，无第三方依赖。脚本是工具（主动调用、按结果决策），失败如实报错——不适用 hook 的静默红线（本插件无 hook 组件）。

## 产物载体原则

插件产物只有两类：项目级规范载体（rules/refactoring.md + `project.local.yaml` 的 `nexusops.refactor` 分节与 `nexusops.env` 老仓 KEY，全是既有机制载体）与过程产物（`.claude/refactor/<name>/`）。**不建根级事实文件**——基线提交等团队长期事实并入项目既有载体（README 原始仓段 / docs/ 主题文档），插件引用不重建；存量散落文件只出合并建议不代做；随提交即过时的活数据快照（图谱规模等）不落盘，现场查 CRG。

## 分工边界

- **与 agile-dev**：agile-dev 管「需求→交付」通用链（正向 to-be 设计走 /agile-dev:design）；refactor 管「存量专项链」——逆向需规（specs，as-is 现状冻结）、规则提取、基线钉行为、证明协议是通用链没有的。存量演进先 specs 冻结现状再进交付链，动结构走 start。两插件独立，零代码接线（specs 产物落项目文档库，agile-dev 直接消费）。
- **与 ainmm**：`project.local.yaml` 机器私有信息收口机制本体归 `/project:new`，refactor:init 只增量补 KEY；项目机制 rules（verification-gates 等）真相源在项目 `.claude/rules/`，agent 运行时只读项目版。
- **与 code-review-graph**：结构与影响面查询（盘点/计划/验证）CRG 图谱优先，`repo_root` 经解析器取值；未装回退 Grep/Read。
- **可选增强**：`jacoco:jacoco`（Java 覆盖率证据）、`performance:performance-testing`（热点单元性能口径）——装了用，没装按通用方法并如实标注。
