export const meta = {
  name: 'feature-e2e-dev',
  description: '功能开发端到端流水线：需求对齐→需求质检→技术方案→编码→编码后自检→测试覆盖。6 工位，阶段门控，产物落盘。--to design|code|test 控终点，--tier standard|simple|trivial 控深度。',
  whenToUse: '需求要从产品对齐一路送到代码+自检+测试时；端到端交付 2.0 完整链路。--to test 全链路，--to code 跑到编码，--to design 跑到技术方案。--tier standard 完整质检，simple 简化质检，trivial 仅对齐+编码。',
  phases: [
    { title: '需求对齐', detail: 'product-owner 产产品视角 spec.md（返回内容）' },
    { title: '需求质检', detail: 'business-analyst 独立会话质检业务规则（门控）' },
    { title: '技术方案', detail: 'tech-lead 把 spec 转为 plan.md（返回内容）' },
    { title: '编码', detail: 'backend-developer 把 plan 转 tasks.md + 代码改动（返回内容）' },
    { title: '编码后自检', detail: 'code-reviewer 独立会话多角色审查（门控）' },
    { title: '测试覆盖', detail: 'qa-engineer 基于 AC 核对测试覆盖（返回内容）' },
    { title: '汇总', detail: '汇总各阶段产出，主会话落盘' },
  ],
}

/**
 * feature-e2e-dev 端到端流水线（端到端交付 2.0 · 6 工位）
 *
 * 编排：product-owner → business-analyst（独立质检，FAIL 止）→ tech-lead →
 *       backend-developer → code-reviewer（独立自检，block 返工）→ qa-engineer
 *
 * 关键设计（避免 workflow 权限坑，与 nexusops 既有 workflow 一致）：
 *  - subagent 不调 Write——workflow 子 agent 在后台跑，Write 权限提示无法交互确认会被拒。
 *    改为 subagent 经 schema 返回内容，workflow 把内容 return 给主会话，由主会话统一落盘。
 *  - business-analyst / code-reviewer 是独立会话——不共享上游上下文，只看传入的内容字符串 +
 *    项目 rules，做"局外人"判定（对抗确认偏差）。
 *  - workflow 脚本无文件系统访问，不能在脚本里 Write。
 *
 * 参数（args）：
 *  - specId：需求标识（用于落盘路径 .claude/specs/<specId>/）。必填。
 *  - to：终点。design=跑到技术方案；code=跑到编码；test=全链路（默认）。
 *  - tier：深度。standard=完整质检+自检+测试（默认）；simple=简化质检（仅需求质检，跳编码后自检的
 *    多角色展开，测试简化）；trivial=仅需求对齐+编码（跳质检、自检、测试）。
 *
 * 通用化：agent prompt 只给方法论框架 + 引用我们自己的 skill（`plugin:skill-name`，调用 Skill 工具加载）。
 * 不读项目本地 .claude/rules/（那是项目特化，公共插件不绑），不硬编码任何具体项目业务名
 * （epic/feature/story 文件由主会话或用户在 specId 上下文提供，agent 用 Grep/Read 按需找）。
 *
 * 用法：/feature-e2e-dev <需求标识> [--to design|code|test] [--tier standard|simple|trivial]
 * 返回 landing：各阶段产出路径 + 内容，主会话统一落盘到 .claude/specs/<specId>/。
 */

// ── 解析 args ────────────────────────────────────────────────────
const ARGS = (typeof args === 'string' ? (() => { try { return JSON.parse(args) } catch (e) { return args } })() : args) || {}
const specId = (ARGS.specId && String(ARGS.specId).trim()) || 'untitled-feature'
const to = (ARGS.to && String(ARGS.to).trim()) || 'test'          // design | code | test
const tier = (ARGS.tier && String(ARGS.tier).trim()) || 'standard' // standard | simple | trivial

// tier=trivial 跳过质检、自检、测试；tier=simple 跳过编码后自检的多角色、测试简化
const skipReview = tier === 'trivial'
const skipSelfCheck = tier === 'trivial' || tier === 'simple'
const skipTest = tier === 'trivial'

// to 控制终点
const stopAfterDesign = to === 'design'
const stopAfterCode = to === 'code'

// 公共：各阶段失败时的 landing 收集器（已完成的阶段产出都带上，主会话能落已完成的）
const landing = {
  specPath: `.claude/specs/${specId}/spec.md`,
  reportPath: `.claude/specs/${specId}/check_reports/check.summary.md`,
  planPath: `.claude/specs/${specId}/plan.md`,
  tasksPath: `.claude/specs/${specId}/tasks.md`,
  reviewPath: `.claude/specs/${specId}/check_reports/code-review.md`,
  testReportPath: `.claude/specs/${specId}/test-coverage.md`,
}

phase('需求对齐')
log(`feature-e2e-dev 流水线启动 · specId=${specId} · to=${to} · tier=${tier}`)

// ── 阶段 1：product-owner 产产品视角 spec.md ──────────────────────
const ANALYST_SCHEMA = {
  type: 'object',
  required: ['spec_content', 'stripped_technical_details', 'pending_questions', 'confidence'],
  properties: {
    spec_content: { type: 'string', description: 'spec.md 完整 markdown（产品视角）' },
    stripped_technical_details: { type: 'array', items: { type: 'string' }, description: '从需求剥离的技术细节清单' },
    pending_questions: { type: 'array', items: { type: 'string' }, description: '待确认点' },
    confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
  },
}

const analystResult = await agent(
  [
    `你是 product-owner。对需求「${specId}」做产品需求对齐，产出纯产品视角 spec.md。`,
    '',
    '工作：',
    '1. 加载规则 skill：调 Skill 工具加载 product-design:product-design-method（含 requirements-lifecycle/cases-e2e）+ ainmm:project-rules（含 known-bad-patterns 的 requirements 禁掺技术条目）',
    '2. 状态恢复（AINMM SOP ②，读项目上下文层）：若项目根有 AGENTS.md 则读之拿项目概览/禁止事项（存在则读、缺失跳过不臆测）；若有 MEMORY.md 或 .claude/memory/ 则扫相关踩坑经验（存在则读、缺失跳过）。两者皆无=项目尚未初始化 AINMM 上下文，按既有流程跑，不阻塞。不读 .claude/rules/（规则在上一步已加载）',
    '3. 按 specId 找项目本地需求源（用 Grep/Read 找 backlog/requirements/ 下与 specId 相关的文档；若用户在主会话已说明需求，按说明做）',
    '4. 产纯产品视角 spec.md（内容放 spec_content 字段，不调 Write）：',
    '   - 用户故事主语是真实用户（禁"系统/平台/后端"）',
    '   - AC 用 Given-When-Then 业务行为（禁接口动词、禁字段清单当 AC）',
    '   - 业务规则写产品级行为约束（不写实现手段）',
    '   - 含非目标划边界',
    '   - 技术细节标"归 spec/ 详细设计"移出',
    '5. 按 schema 返回',
    '',
    '重要：不调 Write。spec 内容经 spec_content 返回。',
  ].join('\n'),
  { label: 'product-owner: 拆 Story+AC', phase: '需求对齐', schema: ANALYST_SCHEMA, agentType: 'feature-e2e-dev:product-owner' },
)

if (!analystResult) {
  log('product-owner 未返回，流水线终止。')
  return { ok: false, reason: 'analyst null', specId, to, tier }
}
landing.specContent = analystResult.spec_content
landing.reportContent = null
log(`product-owner 完成：置信度=${analystResult.confidence}，spec ${analystResult.spec_content.length} 字符`)

// ── 阶段 2：business-analyst 独立质检（tier=trivial 跳过）─────────
let reviewerResult = null
if (!skipReview) {
  phase('需求质检')
  log('business-analyst 独立会话质检 spec（对抗确认偏差，不共享 product-owner 上下文）')

  const REVIEWER_SCHEMA = {
    type: 'object',
    required: ['overall_result', 'blocking_issues', 'findings_by_dimension', 'report_content', 'summary'],
    properties: {
      overall_result: { type: 'string', enum: ['PASS', 'CONDITIONAL_PASS', 'FAIL'] },
      blocking_issues: { type: 'array', items: { type: 'string' }, description: '阻塞性问题（FAIL 时必填）' },
      findings_by_dimension: {
        type: 'array',
        items: { type: 'object', required: ['dimension', 'violations'], properties: { dimension: { type: 'string' }, violations: { type: 'array', items: { type: 'string' } } } },
      },
      report_content: { type: 'string', description: 'check.summary.md 完整内容（含 overall_result、四维违规清单带位置+证据+改法、阻塞性问题、总结）' },
      summary: { type: 'string' },
    },
  }

  reviewerResult = await agent(
    [
      '你是 business-analyst。独立质检 spec.md 内容（不共享 product-owner 上下文，做局外人判定）。',
      '',
      '1. 加载规则 skill：调 Skill 工具加载 product-design:product-design-method（含 requirements-lifecycle §二§三 + cases-e2e）+ ainmm:project-rules（含 known-bad-patterns 的 requirements 禁掺技术条目）',
      '2. 状态恢复（AINMM SOP ②，读项目上下文层做局外人判定）：若项目根有 AGENTS.md 则读之拿项目禁止事项/技术栈（存在则读、缺失跳过不臆测）；缺失则按已加载 skill 的通用规则判。不读 .claude/rules/（规则在上一步已加载）',
      '3. 审视下面传入的 spec 内容（不读文件，内容已传入）：',
      '',
      '===== SPEC CONTENT START =====',
      analystResult.spec_content,
      '===== SPEC CONTENT END =====',
      '',
      '4. 四维检查：技术描述污染 / AC 是否用户行为 / 用户故事主语 / 命名建议',
      '5. 产 check.summary.md 内容放 report_content（不调 Write）',
      '6. 按 schema 返回',
      '',
      '判定标准：PASS=四维全过；CONDITIONAL_PASS=仅命名建议；FAIL=技术污染或 AC 是接口契约',
      '',
      '重要：不调 Write。报告经 report_content 返回。',
    ].join('\n'),
    { label: 'business-analyst: 质检业务规则', phase: '需求质检', schema: REVIEWER_SCHEMA, agentType: 'feature-e2e-dev:business-analyst' },
  )

  if (!reviewerResult) {
    log('business-analyst 未返回，流水线终止。')
    return { ok: false, reason: 'reviewer null', specId, to, tier, analyst: analystResult, landing }
  }
  landing.reportContent = reviewerResult.report_content
  log(`business-analyst 完成：${reviewerResult.overall_result}`)

  // 质检 FAIL 则不进入设计阶段（spec 有问题，方案无意义）
  if (reviewerResult.overall_result === 'FAIL') {
    log('质检 FAIL，spec 有阻塞性问题，不进入后续阶段。修复 spec 后重跑。')
    log(`阻塞：${(reviewerResult.blocking_issues || []).join('; ')}`)
    return { ok: false, reason: 'spec quality check FAIL', specId, to, tier, analyst: analystResult, reviewer: reviewerResult, landing }
  }
} else {
  log('tier=trivial，跳过需求质检。')
}

// ── 阶段 3：tech-lead 把 spec 转 plan ─────────────────────────
phase('技术方案')
log('tech-lead 把 spec 转为技术方案 plan.md')

const DESIGN_SCHEMA = {
  type: 'object',
  required: ['plan_content', 'reused_architecture', 'new_modules', 'pending_questions', 'confidence'],
  properties: {
    plan_content: { type: 'string', description: 'plan.md 完整 markdown' },
    reused_architecture: { type: 'array', items: { type: 'string' }, description: '复用的既有架构清单' },
    new_modules: { type: 'array', items: { type: 'string' }, description: '需新增的模块/组件' },
    pending_questions: { type: 'array', items: { type: 'string' } },
    confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
  },
}

const designResult = await agent(
  [
    '你是 tech-lead。把产品视角 spec 转为工程化技术方案 plan.md。',
    '',
    '1. 加载规则 skill：调 Skill 工具加载 java:java-coding-style + ainmm:project-rules（含 known-bad-patterns 后端/前端 section + verification-gates）',
    '2. 状态恢复（AINMM SOP ②，读项目上下文层）：若项目根有 AGENTS.md 则读之拿项目概览/技术栈/禁止事项（存在则读、缺失跳过不臆测）；若有 MEMORY.md 或 .claude/memory/ 则扫相关踩坑经验（存在则读、缺失跳过）。两者皆无=项目尚未初始化 AINMM 上下文，按既有流程跑，不阻塞。不读 .claude/rules/（规则在上一步已加载）',
    '3. 读既有代码现状（用 Grep 看相关模块，不空想方案）+ Bash 跑 `git log --oneline -10` 看当前分支近期改动',
    '4. 基于 spec 内容出 plan.md（内容放 plan_content，不调 Write）：',
    '   - 系统结构/主流程/模块划分/组件交互/与现有架构关系',
    '   - 不含伪代码、不写呈现层字段（呈现归 docs/spec/）',
    '   - 复用既有架构，不另起炉灶',
    '5. 按 schema 返回',
    '',
    '===== SPEC CONTENT（你的输入）=====',
    analystResult.spec_content,
    '===== SPEC END =====',
    '',
    '重要：不调 Write。plan 内容经 plan_content 返回。',
  ].join('\n'),
  { label: 'tech-lead: spec 转 plan', phase: '技术方案', schema: DESIGN_SCHEMA, agentType: 'feature-e2e-dev:tech-lead' },
)

if (!designResult) {
  log('tech-lead 未返回，流水线在质检后终止（spec+质检已可用）。')
  return { ok: false, reason: 'design null', specId, to, tier, analyst: analystResult, reviewer: reviewerResult, landing }
}
landing.planContent = designResult.plan_content
log(`tech-lead 完成：置信度=${designResult.confidence}，plan ${designResult.plan_content.length} 字符`)

// to=design：跑到技术方案为止，不进入编码
if (stopAfterDesign) {
  phase('汇总')
  log(`--to design，流水线在技术方案后停止。质检=${reviewerResult ? reviewerResult.overall_result : 'skipped'}，方案置信度=${designResult.confidence}`)
  return {
    ok: true,
    specId, to, tier,
    analyst: analystResult, reviewer: reviewerResult, design: designResult,
    verdict: reviewerResult ? reviewerResult.overall_result : 'skipped',
    landing,
  }
}

// ── 阶段 4：backend-developer 把 plan 转 tasks + 代码 ────────────
phase('编码')
log('backend-developer 把 plan 拆成可执行 tasks.md，按批执行代码改动')

const CODING_SCHEMA = {
  type: 'object',
  required: ['tasks_content', 'code_changes_made', 'gate_results', 'pending_questions', 'confidence'],
  properties: {
    tasks_content: { type: 'string', description: 'tasks.md 完整 markdown（分批次任务分解）' },
    code_changes_made: {
      type: 'array',
      items: { type: 'string' },
      description: '实际执行的代码改动清单（文件+摘要）；无代码改动则空数组 + tasks_content 里说明',
    },
    gate_results: {
      type: 'array',
      items: { type: 'object', required: ['batch', 'gate', 'result'], properties: { batch: { type: 'string' }, gate: { type: 'string' }, result: { type: 'string' } } },
      description: '每批次 Gate 验证结果；无代码改动则空数组',
    },
    pending_questions: { type: 'array', items: { type: 'string' } },
    confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
  },
}

const codingResult = await agent(
  [
    '你是 backend-developer。把 plan 拆成可执行 tasks.md，按批执行代码改动。',
    '',
    '1. 加载规则 skill：调 Skill 工具加载 java:java-coding-style + java:java-validation + java:java-logging + ainmm:project-rules（含 known-bad-patterns 全条 + verification-gates）',
    '2. 状态恢复（AINMM SOP ②，读项目上下文层）：若项目根有 AGENTS.md 则读之拿项目概览/技术栈/禁止事项（存在则读、缺失跳过不臆测）；若有 MEMORY.md 或 .claude/memory/ 则扫相关踩坑经验（存在则读、缺失跳过）。两者皆无=项目尚未初始化 AINMM 上下文，按既有流程跑，不阻塞。不读 .claude/rules/（规则在上一步已加载）',
    '3. 基于 plan 出 tasks.md（内容放 tasks_content，不调 Write 写 tasks.md）',
    '   - 分批次，每批独立可验证（编译过/测试绿/风险可接受）',
    '   - 遵循 plan 主导，不引入 plan 没有的模块/接口',
    '   - 若 plan 明确"无代码改动"：tasks 记录"无需编码 + 对齐项留待 spec/"，不强行造改动，code_changes_made 空',
    '4. 若有代码改动：执行前 Bash 跑 `git log --oneline -10` + `git diff --stat` 看当前分支已改了什么（避免冲突）；每批改动后跑 Gate（Gate1 编译/Gate2 风险打分/Gate3 单测），gate_results 记证据',
    '5. 按 schema 返回',
    '',
    '===== PLAN（你的输入）=====',
    designResult.plan_content,
    '===== PLAN END =====',
    '',
    '重要：不调 Write 写 tasks.md。tasks 内容经 tasks_content 返回；代码改动经 code_changes_made 描述（主会话决定落盘执行）。',
  ].join('\n'),
  { label: 'backend-developer: plan 转 code', phase: '编码', schema: CODING_SCHEMA, agentType: 'feature-e2e-dev:backend-developer' },
)

if (!codingResult) {
  log('backend-developer 未返回，流水线终止。')
  return { ok: false, reason: 'coding null', specId, to, tier, analyst: analystResult, reviewer: reviewerResult, design: designResult, landing }
}
landing.tasksContent = codingResult.tasks_content
log(`backend-developer 完成：置信度=${codingResult.confidence}，代码改动 ${(codingResult.code_changes_made || []).length} 项`)

// to=code：跑到编码为止，不进入自检/测试
if (stopAfterCode) {
  phase('汇总')
  log(`--to code，流水线在编码后停止。`)
  return {
    ok: true,
    specId, to, tier,
    analyst: analystResult, reviewer: reviewerResult, design: designResult, coding: codingResult,
    verdict: reviewerResult ? reviewerResult.overall_result : 'skipped',
    landing,
  }
}

// ── 阶段 5：code-reviewer 编码后自检（tier=trivial/simple 跳过）───
let selfCheckResult = null
if (!skipSelfCheck) {
  phase('编码后自检')
  log('code-reviewer 独立会话多角色审查代码改动（对抗确认偏差，不共享 backend-developer 上下文）')

  const SELFCHECK_SCHEMA = {
    type: 'object',
    required: ['verdict', 'findings_by_severity', 'review_content', 'confidence'],
    properties: {
      verdict: { type: 'string', enum: ['approve', 'request_changes', 'block'], description: '总体结论' },
      findings_by_severity: {
        type: 'object',
        properties: {
          critical: { type: 'array', items: { type: 'string' }, description: '严重（必须修）' },
          important: { type: 'array', items: { type: 'string' }, description: '重要（应修）' },
          suggestion: { type: 'array', items: { type: 'string' }, description: '建议（可选）' },
        },
      },
      review_content: {
        type: 'string',
        description: 'code-review.md 完整内容：多角色（产品视角/研发视角/SRE视角）检查报告，每问题带 文件:行 + 证据 + 改法',
      },
      confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
    },
  }

  selfCheckResult = await agent(
    [
      '你是 code-reviewer。独立会话对抗性审查本次代码改动（不共享 backend-developer 上下文，做局外人第二双眼）。',
      '',
      '1. 加载规则 skill：调 Skill 工具加载 code-review:code-review-method + ainmm:project-rules（含 known-bad-patterns + verification-gates）',
      '2. 状态恢复（AINMM SOP ②，读项目上下文层做局外人判定）：若项目根有 AGENTS.md 则读之拿项目禁止事项/技术栈（存在则读、缺失跳过不臆测）；缺失则按已加载 skill 的通用规则判。不读 .claude/rules/（规则在上一步已加载）',
      '3. 审视下面传入的 spec + plan + tasks + 代码改动清单（不读文件，内容已传入）：',
      '',
      '===== SPEC =====', analystResult.spec_content, '===== END =====',
      '===== PLAN =====', designResult.plan_content, '===== END =====',
      '===== TASKS & CODE CHANGES =====', codingResult.tasks_content,
      '代码改动清单：', (codingResult.code_changes_made || []).join('\n'),
      '===== END =====',
      '',
      '4. 多角色审查（对应端到端 2.0 的多视角检查报告）：',
      '   - 产品视角：实现是否覆盖 spec 所有需求点？AC 的 Given-When-Then 都实现了？',
      '   - 研发视角：架构合规（分层/依赖）+ 代码质量（逻辑/边界/空值）+ 变更完整性（TODO/注释代码清理）',
      '   - SRE视角：上下游影响 + 参数校验 + DB 变更向后兼容 + 日志规范 + 可运维性（监控/回滚）',
      '5. 每问题带证据（文件:行 + 违规内容 + 为什么错 + 怎么改），不空泛',
      '6. 产 code-review.md 内容放 review_content（不调 Write），含三视角分节 + 汇总判定',
      '7. 按 schema 返回。verdict：approve=无阻塞；request_changes=有需修但不阻塞；block=严重安全/正确性缺陷必须修',
      '',
      '重要：不调 Write。报告经 review_content 返回。',
    ].join('\n'),
    { label: 'code-reviewer: 编码后自检', phase: '编码后自检', schema: SELFCHECK_SCHEMA, agentType: 'feature-e2e-dev:code-reviewer' },
  )

  if (!selfCheckResult) {
    log('code-reviewer 未返回，流水线终止。')
    return { ok: false, reason: 'selfcheck null', specId, to, tier, analyst: analystResult, reviewer: reviewerResult, design: designResult, coding: codingResult, landing }
  }
  landing.reviewContent = selfCheckResult.review_content
  log(`code-reviewer 完成：${selfCheckResult.verdict}`)

  // block 则不进入测试（必须修后重跑）
  if (selfCheckResult.verdict === 'block') {
    log('自检 block，代码有严重缺陷，不进入测试。修复后重跑。')
    return { ok: false, reason: 'self-check block', specId, to, tier, analyst: analystResult, reviewer: reviewerResult, design: designResult, coding: codingResult, selfCheck: selfCheckResult, landing }
  }
} else {
  log(`tier=${tier}，跳过编码后自检。`)
}

// ── 阶段 6：qa-engineer 测试覆盖核对（tier=trivial 跳过）─────────
let testResult = null
if (!skipTest) {
  phase('测试覆盖')
  log('qa-engineer 基于 spec 的 AC 核对既有测试覆盖，产出测试覆盖报告')

  const TEST_SCHEMA = {
    type: 'object',
    required: ['test_report_content', 'ac_coverage', 'new_tests_needed', 'existing_test_files', 'pending_questions', 'confidence'],
    properties: {
      test_report_content: { type: 'string', description: '测试覆盖报告完整 markdown' },
      ac_coverage: {
        type: 'object',
        required: ['total', 'covered', 'gaps', 'redundant'],
        properties: { total: { type: 'integer' }, covered: { type: 'integer' }, gaps: { type: 'integer' }, redundant: { type: 'integer' } },
      },
      new_tests_needed: { type: 'boolean' },
      existing_test_files: { type: 'array', items: { type: 'string' } },
      pending_questions: { type: 'array', items: { type: 'string' } },
      confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
    },
  }

  testResult = await agent(
    [
      '你是 qa-engineer。基于 spec 的 AC 核对既有测试覆盖，产出测试覆盖报告。',
      '',
      '1. 加载规则 skill：调 Skill 工具加载 pytest:api-test-method（含 pytest-ao-layer/assertion/db-assertion/model）+ ainmm:project-rules（含 verification-gates Gate4 + cases-e2e 判例四）',
      '2. 状态恢复（AINMM SOP ②，读项目上下文层）：若项目根有 AGENTS.md 则读之拿项目概览/技术栈/禁止事项（存在则读、缺失跳过不臆测）；若有 MEMORY.md 或 .claude/memory/ 则扫相关踩坑经验（存在则读、缺失跳过）。两者皆无=项目尚未初始化 AINMM 上下文，按既有流程跑，不阻塞。不读 .claude/rules/（规则在上一步已加载）',
      '3. 读下方 spec 的 AC + plan 的验证对齐',
      '4. 用 Grep 找项目里相关 epic/feature 的既有测试用例',
      '5. 逐条 AC 核对覆盖：✅ 有对应用例 / ⚠ 断言不完整 / ❌ 缺口；标注冗余',
      '   - 若 AC 全覆盖：结论"已覆盖，无需新增"，不强行造测试',
      '   - 若有缺口：按业务场景组织新用例设计（含 @allure.id/title/severity/story，若项目有 allure 规则）',
      '6. 产测试覆盖报告放 test_report_content（不调 Write）',
      '7. 按 schema 返回。重要：不调 Write，不跑测试。',
      '',
      '===== SPEC（含 AC）=====',
      analystResult.spec_content,
      '===== SPEC END =====',
      '',
      '===== PLAN（含验证对齐）=====',
      designResult.plan_content,
      '===== PLAN END =====',
    ].join('\n'),
    { label: 'qa-engineer: AC 覆盖核对', phase: '测试覆盖', schema: TEST_SCHEMA, agentType: 'feature-e2e-dev:qa-engineer' },
  )

  if (!testResult) {
    log('qa-engineer 未返回，流水线终止。')
    return { ok: false, reason: 'test null', specId, to, tier, analyst: analystResult, reviewer: reviewerResult, design: designResult, coding: codingResult, selfCheck: selfCheckResult, landing }
  }
  landing.testReportContent = testResult.test_report_content
  log(`qa-engineer 完成：置信度=${testResult.confidence}，AC覆盖 ${testResult.ac_coverage.covered}/${testResult.ac_coverage.total}，需新增 ${testResult.new_tests_needed}`)
} else {
  log('tier=trivial，跳过测试覆盖。')
}

// ── 阶段 7：汇总 ─────────────────────────────────────────────
phase('汇总')
log(`全链路完成：质检=${reviewerResult ? reviewerResult.overall_result : 'skipped'} 设计=${designResult.confidence} 编码=${codingResult.confidence} 自检=${selfCheckResult ? selfCheckResult.verdict : 'skipped'} 测试=${testResult ? testResult.confidence : 'skipped'}`)
if (testResult) {
  log(`AC 覆盖：${testResult.ac_coverage.covered}/${testResult.ac_coverage.total}（缺口 ${testResult.ac_coverage.gaps}，冗余 ${testResult.ac_coverage.redundant}）`)
}
log('产出物由主会话落盘：spec.md / check.summary.md / plan.md / tasks.md / check_reports/code-review.md / test-coverage.md')

return {
  ok: true,
  specId, to, tier,
  analyst: analystResult,
  reviewer: reviewerResult,
  design: designResult,
  coding: codingResult,
  selfCheck: selfCheckResult,
  test: testResult,
  verdict: reviewerResult ? reviewerResult.overall_result : 'skipped',
  acCoverage: testResult ? testResult.ac_coverage : null,
  landing,
}
