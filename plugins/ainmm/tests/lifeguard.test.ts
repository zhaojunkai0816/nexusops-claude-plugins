import type { On } from 'claude-code'
import { describe, expect, test, tier } from 'claude-code/testing'

import {
  allHighlights,
  applyOptions,
  avgIncrementOf,
  budgetStateOf,
  completedTodoCount,
  curveTextOf,
  draftPoolOf,
  estimateTurnsLeft,
  escortInstructionsOf,
  filePathOf,
  fmtTokens,
  fullWarningText,
  highlightsOf,
  isEditTool,
  isEnabled,
  isSemanticEnabled,
  isTestCommand,
  meterLineOf,
  parseBudgetArgs,
  parseDraftReply,
  parseSemanticReply,
  parseTokenCount,
  percentOf,
  rateLimitsText,
  recentHighlights,
  semanticFrequencyAllows,
  seriesSinceCompact,
  testVerdictOf,
  tierOf,
  tokensConsumedOf,
  wrapupDetailLineOf,
  wrapupLineOf,
  wrapupSnapshotOf,
  AVG_WINDOW_DIFFS,
  BUDGET_PRESETS,
  CRITICAL_PERCENT,
  CURVE_MAX_POINTS,
  DETAIL_LIST_CAP,
  ESTIMATE_MIN_DIFFS,
  FALLBACK_POINTS,
  SEMANTIC_MAX_PER_SESSION,
  WARN_PERCENT,
  type DraftItem,
  type Highlight,
} from '../hooks/lifeguard'

tier('user')

/** 冲刷 fire-and-forget 语义打标的微任务链（turn.complete 里 void 异步，不占事件链延迟） */
const flush = async () => {
  for (let i = 0; i < 5; i++) await new Promise<void>(resolve => setTimeout(resolve, 0))
}

/**
 * 接一个模拟会话：两个 hooks 模块（register.ts + lifeguard.ts）都会加载，桩要喂饱两者——
 * register.ts 的采集链需要 session.id/cwd、command.register、process.run 等，lifeguard
 * 需要 tool.call / turn.complete / model.complete 的底层自答；F1 仪表另需 session.usage、
 * store.*、ui.status/toast、session.measure/compact。桩全部在首调 $ 前注册；
 * 运行中翻转用闭包状态（on 不能在首调 $ 后再注册）。
 * 开头 applyOptions(undefined) 把开关复位到默认——上一条测试翻转的开关不外溢。
 * sid 每条测试唯一：lifeguard 的会话哨兵对表发现 sid 变化即清零状态——测试隔离与
 * 哨兵行为同点验证。
 */
let wireSeq = 0
function wire(on: On) {
  const sidRef = { value: `lg-sess-${++wireSeq}` }
  const toolDeny = { deny: false }
  const model = { reply: '', fail: false }
  const modelCalls: unknown[] = []
  const askAnswers: Record<string, string> = {}
  const bashExit: { code?: number } = {}
  const appends: string[][] = []
  const statuses: (string | undefined)[] = []
  const toasts: string[] = []
  const paneOpens: { id: string; focus?: boolean }[] = []
  const commands: string[] = []
  const storeMap = new Map<string, unknown>()
  const storeSets: { key: string; value: unknown }[] = []
  const storeDeletes: string[] = []
  // usage 桩：普通读数（turn 兜底驱动）与 summary 读数（压缩线）分开给值；
  // 默认无 tokens（等价新会话首轮前）——既有用例零水位零预算路径。
  const usageRef = { value: { context: { window: 200_000 }, rateLimits: [] as unknown[], cost: { usd: 0 } } }
  const usageSummaryRef = {
    value: { context: { window: 200_000 }, rateLimits: [] as unknown[], cost: { usd: 0 } },
  }
  // F2 入册桩：捕获 memory-candidate.py 调用（argv/init），memFail 翻转模拟写入失败
  const memRuns: { argv: readonly string[]; init: unknown }[] = []
  const memFail = { on: false }
  // S8/F3 桩：压缩 hook 传给 next 的 e（捕获随行注入改写）与会话结束事件
  const compactSeen: unknown[] = []
  const endSeen: unknown[] = []
  applyOptions(undefined)
  on('session.id', () => ({ value: sidRef.value }))
  on('session.cwd', () => ({ value: '/work/app' }))
  on('session.start', () => ({ cwd: '/work/app' })) // register.ts 的 session.start hook 底层自答
  on('command.register', (_$, e) => {
    commands.push((e as { name?: string }).name ?? '')
    return { value: undefined }
  })
  on('command.run', () => ({ text: '' }))
  on('ui.open', (_$, e) => {
    paneOpens.push({ id: e.id, focus: e.focus })
    return { value: { isPlaced: true } }
  })
  on('ui.invalidate', () => ({ value: undefined }))
  on('ui.status', (_$, e) => {
    statuses.push(e.text)
    return { value: undefined }
  })
  on('ui.toast', (_$, e) => {
    toasts.push(e.text)
    return { value: undefined }
  })
  on('store.get', (_$, e) => ({ value: storeMap.get(e.key) }))
  on('store.set', (_$, e) => {
    storeMap.set(e.key, e.value)
    storeSets.push({ key: e.key, value: e.value })
    return { value: undefined }
  })
  on('store.delete', (_$, e) => {
    storeMap.delete(e.key)
    storeDeletes.push(e.key)
    return { value: undefined }
  })
  on('session.usage', (_$, e) => ({
    value: (e as { breakdown?: string }).breakdown === 'summary' ? usageSummaryRef.value : usageRef.value,
  }))
  on('session.measure', (_$, e) => ({ changed: [...((e as { changed?: string[] }).changed ?? [])] }))
  on('session.compact', (_$, e) => {
    compactSeen.push(e) // 捕获 hook 传给 next 的载荷（S8 注入改写后）
    return { skip: 'stub' }
  })
  on('session.end', (_$, e) => {
    endSeen.push(e)
    return { sessionId: (e as { sessionId?: string }).sessionId ?? '' }
  })
  on('process.run', (_$, e) => {
    const argv = (e as { argv: readonly string[] }).argv
    const init = (e as { init?: unknown }).init
    const [program, script, flag, ...rest] = argv
    if (String(script) === '--version') {
      // 解释器探测桩:仅 python3 应答可用 → resolvePython 跨平台稳定解析出 python3
      return { value: { exitCode: program === 'python3' ? 0 : 1, stdout: '', stderr: '' } }
    }
    if (program === 'python3' && String(script).endsWith('obs-capture.py') && flag === '--append') {
      appends.push(rest)
    }
    if (program === 'python3' && String(script).endsWith('memory-candidate.py')) {
      memRuns.push({ argv, init })
      if (memFail.on) return { value: { exitCode: 1, stdout: '', stderr: '' } }
      return { value: { exitCode: 0, stdout: JSON.stringify({ written: 2, skipped: 0 }), stderr: '' } }
    }
    return { value: { exitCode: 0, stdout: '', stderr: '' } }
  })
  on('skill.prompt', (_$, e) => ({ text: e.text }))
  on('agent.offer', () => ({ isOffered: true }))
  on('agent.spawn', () => ({ model: 'claude-opus-5', agentId: 'agent-1' }))
  on('turn.complete', () => ({ text: '' }))
  on('model.complete', (_$, e) => {
    modelCalls.push(e)
    if (model.fail) return { deny: 'model unavailable' } // 语义调用失败 → mod 侧拒绝路径
    return { value: model.reply }
  })
  on('tool.call', (_$, e) => {
    const t = (e as { tool?: unknown }).tool
    if (t === 'AskUserQuestion') return { result: { answers: { ...askAnswers } } }
    if (toolDeny.deny) return { deny: 'refused' }
    if (t === 'Bash' && typeof bashExit.code === 'number') return { result: { exitCode: bashExit.code } }
    return { result: 'ran' }
  })
  return {
    sidRef, toolDeny, model, modelCalls, askAnswers, bashExit, appends,
    statuses, toasts, paneOpens, commands, storeMap, storeSets, storeDeletes,
    usageRef, usageSummaryRef, memRuns, memFail, compactSeen, endSeen,
  }
}

/** 200k 窗口下按百分比造 usage 读数（tokens = pct × 2000） */
const usageAt = (pct: number) => ({
  context: { tokens: Math.round(pct * 2000), window: 200_000, percent: pct },
  rateLimits: [] as unknown[],
  cost: { usd: 0 },
})

/** summary 读数（refreshCompactLine 走 breakdown:summary 时回答） */
const summaryAt = (compactLine: number) => ({
  context: { window: 200_000, breakdown: { autoCompactThreshold: compactLine } },
  rateLimits: [] as unknown[],
  cost: { usd: 0 },
})

const TURN = (over: Record<string, unknown> = {}) => ({
  answer: 'done',
  durationMs: 5300,
  isAborted: false,
  turnId: 't',
  reason: 'answer',
  ...over,
})

/** 压缩事件驱动入参（引擎约束：压缩至少留一条消息） */
const COMPACT = { trigger: 'auto' as const, messages: [{ role: 'user' as const, text: '压缩前', toolUses: [] }] }

/** 语义打标桩回复：两条有效 + 垃圾行 + 归属不明行（解析防御的正反材料） */
const REPLY = '决定|用户|采用方案A\n结论|Claude|缓存是主要瓶颈\n垃圾行\n决定|机器人|xxx'

/** 临终草稿桩回复：两条候选（与 REPLY 同格式，五类全放行） */
const DRAFT_REPLY = '决定|用户|采用方案A\n结论|Claude|缓存是主要瓶颈'

/** 会话结束事件驱动入参（SessionEndInput；resume 形状 id 一枚） */
const END = { reason: 'clear' as const, sessionId: 'lg-sess-end', resume: { id: 'resume-1' } }

/** 面板渲染入参（形状同官方 diff mod 测试的 PANE fixture；requestId = 本插件面板） */
const PANE = {
  plugin: 'ainmm',
  component: 'Pane',
  surface: 'terminal',
  requestId: 'ainmm-lifeguard',
  viewport: { columns: 160, rows: 40 },
  props: {
    title: '会话仪表',
    isFocused: false,
    bodyColumns: 80,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

const START = { surface: 'terminal' as const, isInteractive: true, cwd: '/work/app' }
const RUN = {
  command: 'ainmm-lifeguard',
  args: '',
  origin: { kind: 'composer' as const },
  presentation: { isFullscreen: true, columns: 160 },
}

/** 渲染树的可见文本（形状同官方 diff mod 测试的 textOf） */
function textOf(tree: unknown): string {
  if (typeof tree === 'string' || typeof tree === 'number') return String(tree)
  if (Array.isArray(tree)) return tree.map(textOf).join('')
  if (typeof tree !== 'object' || !tree) return ''
  const props: unknown = Reflect.get(tree, 'props')
  const lead = (prop: string) => {
    const v = typeof props === 'object' && props ? Reflect.get(props, prop) : undefined
    return typeof v === 'string' ? v : ''
  }
  return `${lead('label')}${lead('source')}${textOf(Reflect.get(tree, 'children') ?? [])}`
}

describe('lifeguard 纯函数', () => {
  test('isEnabled / isSemanticEnabled：缺省开；对应键 false 才关，互不影响', () => {
    expect(isEnabled(undefined)).toBe(true)
    expect(isEnabled({})).toBe(true)
    expect(isEnabled({ AINMM_LIFEGUARD_ENABLED: true })).toBe(true)
    expect(isEnabled({ AINMM_LIFEGUARD_ENABLED: false })).toBe(false)
    expect(isSemanticEnabled(undefined)).toBe(true)
    expect(isSemanticEnabled({ AINMM_LIFEGUARD_SEMANTIC: false })).toBe(false)
    expect(isSemanticEnabled({ AINMM_LIFEGUARD_ENABLED: false })).toBe(true) // 总开关不连坐语义门判定
  })

  test('isTestCommand：各栈测试命令命中；非测试命令/配置文件名不误报', () => {
    expect(isTestCommand('pytest -q tests/')).toBe(true)
    expect(isTestCommand('python3 -m pytest -q')).toBe(true)
    expect(isTestCommand('npm test')).toBe(true)
    expect(isTestCommand('yarn run test')).toBe(true)
    expect(isTestCommand('npx vitest run')).toBe(true)
    expect(isTestCommand('go test ./...')).toBe(true)
    expect(isTestCommand('cargo test --all')).toBe(true)
    expect(isTestCommand('mvn -pl core test')).toBe(true)
    expect(isTestCommand('./gradlew test :app:test')).toBe(true)
    expect(isTestCommand('cd x && make test')).toBe(true)
    expect(isTestCommand('cat pytest.ini')).toBe(false) // 配置文件名不误报
    expect(isTestCommand('ls -la')).toBe(false)
    expect(isTestCommand('git status')).toBe(false)
    expect(isTestCommand('mvn clean install')).toBe(false)
    expect(isTestCommand('npm run build')).toBe(false)
  })

  test('isEditTool / filePathOf：四改动工具各形状取路径，Bash 无路径', () => {
    expect(isEditTool('Edit')).toBe(true)
    expect(isEditTool('Write')).toBe(true)
    expect(isEditTool('MultiEdit')).toBe(true)
    expect(isEditTool('NotebookEdit')).toBe(true)
    expect(isEditTool('Bash')).toBe(false)
    expect(filePathOf({ tool: 'Edit', file_path: 'a.ts' })).toBe('a.ts')
    expect(filePathOf({ tool: 'NotebookEdit', notebook_path: 'n.ipynb' })).toBe('n.ipynb')
    expect(filePathOf({ tool: 'Write', input: { file_path: 'b.ts' } })).toBe('b.ts')
    expect(filePathOf({ tool: 'MultiEdit', tool_input: { file_path: 'c.ts' } })).toBe('c.ts')
    expect(filePathOf({ tool: 'Bash', command: 'ls' })).toBeUndefined()
  })

  test('completedTodoCount：全完成返项数；部分完成/空/畸形一律 0（不误报里程碑）', () => {
    expect(
      completedTodoCount({ todos: [{ content: 'a', status: 'completed' }, { content: 'b', status: 'completed' }] }),
    ).toBe(2)
    expect(
      completedTodoCount({ todos: [{ content: 'a', status: 'completed' }, { content: 'b', status: 'in_progress' }] }),
    ).toBe(0)
    expect(completedTodoCount({ todos: [] })).toBe(0)
    expect(completedTodoCount({})).toBe(0)
    expect(completedTodoCount({ todos: 'junk' })).toBe(0)
    expect(completedTodoCount({ todos: [null, { status: 'completed' }] })).toBe(0)
  })

  test('testVerdictOf：只认结构化退出码；判不了 undefined（不编造）', () => {
    expect(testVerdictOf({ result: 'ran' })).toBeUndefined()
    expect(testVerdictOf('ran')).toBeUndefined()
    expect(testVerdictOf(undefined)).toBeUndefined()
    expect(testVerdictOf({ result: { exitCode: 0 } })).toBe('passed')
    expect(testVerdictOf({ result: { exitCode: 1 } })).toBe('failed')
    expect(testVerdictOf({ exitCode: 0 })).toBe('passed')
    expect(testVerdictOf({ exit_code: 3 })).toBe('failed')
  })

  test('semanticFrequencyAllows：满 N 轮且未超会话上限才放行', () => {
    expect(semanticFrequencyAllows(4, 0)).toBe(false)
    expect(semanticFrequencyAllows(5, 0)).toBe(true)
    expect(semanticFrequencyAllows(9, SEMANTIC_MAX_PER_SESSION - 1)).toBe(true)
    expect(semanticFrequencyAllows(9, SEMANTIC_MAX_PER_SESSION)).toBe(false)
  })

  test('parseSemanticReply：行格式解析 + 归属映射如实；无/垃圾/归属不明行跳过', () => {
    expect(
      parseSemanticReply(
        [
          '决定|用户|采用方案A',
          '结论|Claude|缓存是主要瓶颈',
          '无',
          '',
          '垃圾行',
          '决定|机器人|xxx', // 归属不明：不记（归属如实，不改写）
          '决定|用户|A|B 合并方案', // 内容里的 | 并回内容
          '- 结论|claude|列表符也应解析', // markdown 列表符剥离
        ].join('\n'),
      ),
    ).toEqual([
      { category: '决定', attribution: 'user', text: '采用方案A' },
      { category: '结论', attribution: 'claude', text: '缓存是主要瓶颈' },
      { category: '决定', attribution: 'user', text: 'A|B 合并方案' },
      { category: '结论', attribution: 'claude', text: '列表符也应解析' },
    ])
  })
})

describe('确定性采集（零模型成本）——经语义打标 prompt 的线索行断言（测试引擎双 realm：模块内部状态不可跨实例断言，可见面=打标 prompt，见 wire 注释）', () => {
  test('改动去重：同文件两轮一条目，不同文件各一条（线索行进 prompt 恰各一次）', async ($, on) => {
    const { model, modelCalls } = wire(on)
    model.reply = '无'
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    await $.turn.complete(TURN())
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' }) // 同文件第二轮：不重复
    await $.tool.call({ tool: 'Write', file_path: 'src/b.ts' })
    for (let i = 0; i < 4; i++) await $.turn.complete(TURN())
    await $.turn.complete(TURN({ answer: '收尾' })) // 第 5 轮频控触发打标
    await flush()
    expect(modelCalls).toHaveLength(1)
    const prompt = String((modelCalls[0] as { prompt?: unknown }).prompt ?? '')
    expect(prompt.split('改动 src/a.ts').length - 1).toBe(1) // 同文件恰一次
    expect(prompt).toContain('改动 src/b.ts')
  })

  test('测试状态：跑没跑过没过如实记；判不了记结果未知；非测试命令不记', async ($, on) => {
    const { model, modelCalls, bashExit } = wire(on)
    model.reply = '无'
    await $.tool.call({ tool: 'Bash', command: 'pytest -q tests/' }) // 无退出码信息
    await $.tool.call({ tool: 'Bash', command: 'npm test' })
    bashExit.code = 0
    await $.tool.call({ tool: 'Bash', command: 'go test ./...' }) // 过
    await $.tool.call({ tool: 'Bash', command: 'ls -la' }) // 非测试命令不记
    bashExit.code = 1
    await $.tool.call({ tool: 'Bash', command: 'mvn -pl core test' }) // 败
    for (let i = 0; i < 5; i++) await $.turn.complete(TURN())
    await flush()
    expect(modelCalls).toHaveLength(1)
    const prompt = String((modelCalls[0] as { prompt?: unknown }).prompt ?? '')
    expect(prompt).toContain('跑测试命令「pytest -q tests/」——结果未知')
    expect(prompt).toContain('跑测试命令「npm test」——结果未知')
    expect(prompt).toContain('跑测试命令「go test ./...」——通过')
    expect(prompt).toContain('跑测试命令「mvn -pl core test」——失败')
    expect(prompt).not.toContain('ls -la') // 非测试命令不记
  })

  test('里程碑：TodoWrite 全完成出一条；重复全完成不堆积（单次打标收口：引擎限制，fire 后 tool.call 派发不可靠，全部驱动在前）', async ($, on) => {
    const { model, modelCalls } = wire(on)
    model.reply = '无'
    // 部分完成（不出里程碑）→ 全完成（出）→ 重复全完成（闩锁不堆积），全部驱动发生在打标前
    await $.tool.call({
      tool: 'TodoWrite',
      todos: [{ content: '甲', status: 'completed' }, { content: '乙', status: 'in_progress' }],
    })
    await $.tool.call({
      tool: 'TodoWrite',
      todos: [{ content: '甲', status: 'completed' }, { content: '乙', status: 'completed' }],
    })
    await $.tool.call({
      tool: 'TodoWrite',
      todos: [{ content: '甲', status: 'completed' }, { content: '乙', status: 'completed' }],
    })
    for (let i = 0; i < 5; i++) await $.turn.complete(TURN())
    await flush()
    expect(modelCalls).toHaveLength(1)
    const prompt = String((modelCalls[0] as { prompt?: unknown }).prompt ?? '')
    expect(prompt.split('任务清单全部完成（2 项）——里程碑').length - 1).toBe(1) // 恰一次（部分完成零线索 + 闩锁防堆积）
  })

  test('AskUserQuestion：应答直接记决定（线索=用户拍板），未应答不记；不走模型（单次打标收口）', async ($, on) => {
    const { model, modelCalls, askAnswers } = wire(on)
    model.reply = '无'
    const ask = { tool: 'AskUserQuestion', questions: [{ question: '用哪个方案?', header: '方案' }] }
    await $.tool.call(ask) // 无人应答 → 不编造
    askAnswers['用哪个方案?'] = '方案A'
    await $.tool.call(ask) // 已应答 → 决定线索
    for (let i = 0; i < 5; i++) await $.turn.complete(TURN())
    await flush()
    expect(modelCalls).toHaveLength(1) // 决定线索走确定性通道，不额外烧模型
    const prompt = String((modelCalls[0] as { prompt?: unknown }).prompt ?? '')
    expect(prompt.split('用户拍板：用哪个方案? → 方案A').length - 1).toBe(1) // 已应答恰一条
  })

  test('deny 的编辑零线索；后续轮次照常采集（单轮失败静默，AC4）', async ($, on) => {
    const { model, modelCalls, toolDeny } = wire(on)
    model.reply = '无'
    toolDeny.deny = true
    await $.tool.call({ tool: 'Edit', file_path: 'x.ts' })
    toolDeny.deny = false
    await $.tool.call({ tool: 'Edit', file_path: 'y.ts' })
    for (let i = 0; i < 5; i++) await $.turn.complete(TURN())
    await flush()
    expect(modelCalls).toHaveLength(1)
    const prompt = String((modelCalls[0] as { prompt?: unknown }).prompt ?? '')
    expect(prompt).not.toContain('x.ts') // 被拒的调用没执行：零线索
    expect(prompt).toContain('改动 y.ts') // 后续照常
  })

  test('会话哨兵复位：sid 变化即清零（旧线索不进新会话批次），新会话重新计', async ($, on) => {
    const { model, modelCalls, sidRef } = wire(on)
    model.reply = '无'
    await $.tool.call({ tool: 'Edit', file_path: 'old-session.ts' })
    for (let i = 0; i < 4; i++) await $.turn.complete(TURN()) // 未满频控：未打标
    sidRef.value = 'lg-sess-switched' // 新会话（/clear 或重开）：哨兵对表发现变化
    await $.tool.call({ tool: 'Edit', file_path: 'new-session.ts' }) // 新会话重新计
    for (let i = 0; i < 5; i++) await $.turn.complete(TURN({ answer: `第${i}轮` }))
    await flush()
    expect(modelCalls).toHaveLength(1)
    const prompt = String((modelCalls[0] as { prompt?: unknown }).prompt ?? '')
    expect(prompt).toContain('改动 new-session.ts')
    expect(prompt).not.toContain('old-session.ts') // 旧会话线索已随复位清零
  })
})

describe('语义打标（可关、低成本）', () => {
  test('语义开：满 5 轮频控触发单次打标，回复经解析入流（解析正确性由纯函数 describe 钉住）', async ($, on) => {
    const { model, modelCalls } = wire(on)
    model.reply = REPLY
    for (let i = 1; i <= 4; i++) await $.turn.complete(TURN({ answer: `第${i}轮说明` }))
    expect(modelCalls).toHaveLength(0) // 未满 N 轮不打
    await $.turn.complete(TURN({ answer: '第5轮拍板方案A' }))
    await flush()
    expect(modelCalls).toHaveLength(1)
    const call = modelCalls[0] as { system?: unknown; maxTokens?: unknown }
    expect(String(call.system)).toContain('类别|归属|内容') // 提示约定格式在系统提示里
  })


  test('语义调用失败：该批缺失不补，不报错不阻塞（AC4）；下一批照常', async ($, on) => {
    const { model, modelCalls } = wire(on)
    model.fail = true
    for (let i = 0; i < 5; i++) await $.turn.complete(TURN({ answer: `第${i}轮` }))
    await flush()
    expect(modelCalls).toHaveLength(1) // 调用发生了
    model.fail = false
    model.reply = REPLY
    for (let i = 0; i < 5; i++) await $.turn.complete(TURN({ answer: `第二批${i}` }))
    await flush()
    expect(modelCalls).toHaveLength(2) // 下一批照常
  })

  test('频控：12 轮至多 2 次调用（第 5、10 轮各一次），不随轮数线性增长', async ($, on) => {
    const { model, modelCalls } = wire(on)
    model.reply = REPLY
    for (let i = 1; i <= 12; i++) await $.turn.complete(TURN({ answer: `第${i}轮` }))
    await flush()
    expect(modelCalls).toHaveLength(2)
  })

  test('无线索不打标：空轮不烧模型，材料到了才打', async ($, on) => {
    const { model, modelCalls } = wire(on)
    model.reply = REPLY
    for (let i = 0; i < 5; i++) await $.turn.complete(TURN({ answer: '' })) // 无回答无线索
    await flush()
    expect(modelCalls).toHaveLength(0)
    await $.turn.complete(TURN({ answer: '有内容了' })) // 线索出现且频控已满 → 打
    await flush()
    expect(modelCalls).toHaveLength(1)
  })
})

// —— F1 会话资源仪表（story-water-level / full-warning / budget-line / usage-panel）——

describe('仪表纯函数（F1）', () => {
  test('常量与 tierOf：70/85 档位边界；非法输入 undefined（不猜档）', () => {
    expect(WARN_PERCENT).toBe(70)
    expect(CRITICAL_PERCENT).toBe(85)
    expect(FALLBACK_POINTS).toBe(10)
    expect(ESTIMATE_MIN_DIFFS).toBe(3)
    expect(AVG_WINDOW_DIFFS).toBe(5)
    expect(CURVE_MAX_POINTS).toBe(40)
    expect(tierOf(69.9)).toBe('safe')
    expect(tierOf(70)).toBe('warn')
    expect(tierOf(84.9)).toBe('warn')
    expect(tierOf(85)).toBe('critical')
    expect(tierOf(0)).toBe('safe')
    expect(tierOf(undefined)).toBeUndefined()
    expect(tierOf('高')).toBeUndefined()
  })

  test('fmtTokens / percentOf：k/M 缩写、整数与 .0 剥壳；percentOf 缺窗不猜', () => {
    expect(fmtTokens(0)).toBe('0')
    expect(fmtTokens(999)).toBe('999')
    expect(fmtTokens(1000)).toBe('1k')
    expect(fmtTokens(1234)).toBe('1.2k')
    expect(fmtTokens(9200)).toBe('9.2k')
    expect(fmtTokens(12_400)).toBe('12.4k')
    expect(fmtTokens(150_000)).toBe('150k')
    expect(fmtTokens(2_000_000)).toBe('2.0M')
    expect(fmtTokens('x')).toBe('0')
    expect(percentOf(84_000, 200_000)).toBe(42)
    expect(percentOf(undefined, 200_000)).toBeUndefined()
    expect(percentOf(84_000, undefined)).toBeUndefined()
    expect(percentOf(100, 0)).toBeUndefined()
  })

  test('seriesSinceCompact / avgIncrementOf：压缩后新基线分段；样本不足 undefined', () => {
    expect(seriesSinceCompact([10, 20, 30, 40, 50], [])).toEqual([10, 20, 30, 40, 50])
    expect(seriesSinceCompact([10, 20, 30, 40, 50], [3])).toEqual([40, 50]) // 压缩点后新基线
    expect(avgIncrementOf([10, 20, 30], 1)).toBe(10)
    expect(avgIncrementOf([10, 20, 30], 3)).toBeUndefined() // 只有 2 个增量样本
    expect(avgIncrementOf([1, 2, 3, 4, 5, 6, 7], 1)).toBe(1) // 近 5 轮窗口
    expect(avgIncrementOf([100, 50, 60, 70, 80, 90], 1)).toBe(-2) // 压缩跳负参与均值（估算侧再挡）
    expect(avgIncrementOf([], 1)).toBeUndefined()
  })

  test('estimateTurnsLeft：向下取整；余量尽 0；样本/压缩线缺失不给数字', () => {
    // 近 5 增量 [20k,20k,20k,14k] 均值 18.5k，余量 21k → 1
    expect(estimateTurnsLeft([100_000, 120_000, 140_000, 160_000, 174_000], 195_000)).toBe(1)
    expect(estimateTurnsLeft([100_000, 120_000, 140_000, 160_000, 174_000], 174_000)).toBe(0)
    expect(estimateTurnsLeft([100_000, 120_000, 140_000, 160_000, 174_000], undefined)).toBeUndefined()
    expect(estimateTurnsLeft([10, 20], 100)).toBeUndefined() // 样本不足
    expect(estimateTurnsLeft([10, 10, 10, 10], 100)).toBeUndefined() // 增量为 0 不给数
  })

  test('budgetStateOf：90% 接近 / 100% 达标；预算非正按未设档', () => {
    expect(budgetStateOf(89_999, 100_000)).toBe('under')
    expect(budgetStateOf(90_000, 100_000)).toBe('near')
    expect(budgetStateOf(99_999, 100_000)).toBe('near')
    expect(budgetStateOf(100_000, 100_000)).toBe('over')
    expect(budgetStateOf(110_000, 100_000)).toBe('over')
    expect(budgetStateOf(50_000, 0)).toBe('under')
  })

  test('meterLineOf：三档文案 + 预算段（安全/警示⚠/临终预计轮数；样式缺失 ⚠ 标记兜底）', () => {
    expect(meterLineOf({ percent: 42, avg: 12_400, turnsLeft: undefined, budget: undefined })).toBe(
      '上下文 42% · 12.4k/轮',
    )
    expect(meterLineOf({ percent: 42, avg: undefined, turnsLeft: undefined, budget: undefined })).toBe(
      '上下文 42%',
    )
    expect(meterLineOf({ percent: 72, avg: 13_100, turnsLeft: undefined, budget: undefined })).toBe(
      '⚠ 上下文 72% · 13.1k/轮',
    )
    expect(meterLineOf({ percent: 87.4, avg: 18_500, turnsLeft: 5, budget: undefined })).toBe(
      '上下文 87% · 预计还剩约 5 轮',
    )
    expect(meterLineOf({ percent: 87, avg: undefined, turnsLeft: undefined, budget: undefined })).toBe(
      '上下文 87% · 上下文将满',
    )
    expect(
      meterLineOf({ percent: 42, avg: undefined, turnsLeft: undefined, budget: { used: 9_200, budget: 10_000 } }),
    ).toBe('上下文 42% · 预算 9.2k/10k · 接近预算线')
    expect(
      meterLineOf({ percent: 42, avg: undefined, turnsLeft: undefined, budget: { used: 11_300, budget: 10_000 } }),
    ).toBe('上下文 42% · 预算 11.3k/10k · 已达预算线')
    expect(
      meterLineOf({ percent: 42, avg: undefined, turnsLeft: undefined, budget: { used: 1_000, budget: 10_000 } }),
    ).toBe('上下文 42%') // under 档不占状态行
  })

  test('fullWarningText：估算足/不足两版；行动指引恒在', () => {
    expect(fullWarningText(87, 5)).toBe(
      '上下文将满（87%）——预计还剩约 5 轮。建议让 Claude 先总结关键约束与结论。',
    )
    expect(fullWarningText(87, undefined)).toBe(
      '上下文将满（87%）——建议让 Claude 先总结关键约束与结论。',
    )
  })

  test('parseTokenCount / parseBudgetArgs：面板/预算 set（含 k 后缀）/清除/非法', () => {
    expect(parseTokenCount('10000')).toBe(10_000)
    expect(parseTokenCount('10k')).toBe(10_000)
    expect(parseTokenCount('10K')).toBe(10_000)
    expect(parseTokenCount('1.5k')).toBe(1_500)
    expect(parseTokenCount('0')).toBeUndefined()
    expect(parseTokenCount('-5')).toBeUndefined()
    expect(parseTokenCount('abc')).toBeUndefined()
    expect(parseBudgetArgs('')).toEqual({ action: 'panel' })
    expect(parseBudgetArgs('  ')).toEqual({ action: 'panel' })
    expect(parseBudgetArgs('预算 10000')).toEqual({ action: 'set', budget: 10_000 })
    expect(parseBudgetArgs('预算 10k')).toEqual({ action: 'set', budget: 10_000 })
    expect(parseBudgetArgs('budget 1.5k')).toEqual({ action: 'set', budget: 1_500 })
    expect(parseBudgetArgs('预算 abc')).toEqual({ action: 'invalid' })
    expect(parseBudgetArgs('预算')).toEqual({ action: 'invalid' }) // 缺值不给默认（防误设）
    expect(parseBudgetArgs('清除预算')).toEqual({ action: 'clear' })
    expect(parseBudgetArgs('清除')).toEqual({ action: 'clear' })
    expect(parseBudgetArgs('clear')).toEqual({ action: 'clear' })
    expect(parseBudgetArgs('hello')).toEqual({ action: 'invalid' })
  })

  test('curveTextOf / rateLimitsText：相对峰高条形 + 压缩标记 ▎ + 截尾；无读数如实降级', () => {
    expect(curveTextOf([], [])).toBe('')
    expect(curveTextOf([10, 50, 20], [])).toBe('▂█▃')
    expect(curveTextOf([10, 50, 20], [2])).toBe('▂█▎▃') // 压缩点在第二个读数后
    const long = Array.from({ length: 60 }, (_, i) => i + 1)
    expect(curveTextOf(long, []).length).toBe(CURVE_MAX_POINTS) // 截尾只影响呈现
    expect(rateLimitsText([])).toBe('套餐额度 暂无数据（无读数）')
    expect(rateLimitsText([{ kind: 'five_hour', percentUsed: 23.5 }])).toBe('套餐额度 five_hour 余 77%')
    expect(BUDGET_PRESETS).toEqual([10_000, 50_000, 100_000])
  })
})

describe('水位常亮与档位（story-water-level）', () => {
  test('turn.complete 兜底驱动：三档文案变化（安全→警示→临终）；undefined 清行不出现（AC1/AC2/AC4）', async ($, on) => {
    const { statuses, toasts, usageRef, usageSummaryRef } = wire(on)
    usageSummaryRef.value = summaryAt(195_000)
    for (const p of [50, 55, 60, 65]) {
      usageRef.value = usageAt(p)
      await $.turn.complete(TURN())
      await flush() // 冲净 fire-and-forget 仪表刷新，防下一轮覆盖 usage 桩
    }
    expect(statuses.at(-1)).toBe('上下文 65% · 10k/轮') // 安全档：水位 + 每轮均耗
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    expect(statuses.at(-1)).toBe('上下文 87% · 预计还剩约 1 轮') // 临终档（压缩线 195k 余 21k ÷ 均增 18.5k）
    expect(toasts).toEqual(['上下文将满（87%）——预计还剩约 1 轮。建议让 Claude 先总结关键约束与结论。'])
    expect(statuses.every(s => s !== undefined)).toBe(true) // 常亮语义：从不传 undefined 清行
  })

  test('session.measure 免轮询驱动：警示档即时呈现；额度变化推送也照常走表', async ($, on) => {
    const { statuses } = wire(on)
    await $.session.measure({
      context: { tokens: 150_000, window: 200_000, percent: 75 },
      rateLimits: [],
      changed: ['context'],
    })
    expect(statuses.at(-1)).toBe('⚠ 上下文 75%') // measure-only：尚无逐轮序列，不给均耗
    await $.session.measure({
      context: { tokens: 150_000, window: 200_000, percent: 75 },
      rateLimits: [{ kind: 'five_hour', percentUsed: 40 }],
      changed: ['rateLimits'],
    })
    expect(statuses.at(-1)).toBe('⚠ 上下文 75%')
  })

  test('数据缺失：保持上一已知状态，不弹错（AC3）', async ($, on) => {
    const { statuses, usageRef } = wire(on)
    usageRef.value = usageAt(40)
    await $.turn.complete(TURN())
    await flush()
    expect(statuses.at(-1)).toBe('上下文 40%')
    usageRef.value = { context: { window: 200_000 }, rateLimits: [], cost: { usd: 0 } } // tokens/percent 缺失
    await $.turn.complete(TURN())
    await flush()
    expect(statuses.at(-1)).toBe('上下文 40%') // 保持上一已知（undefined 才清行）
  })
})

describe('将满预警（story-full-warning）', () => {
  test('85% 跨越 toast 恰一次；继续上升不重复（AC2/AC4）', async ($, on) => {
    const { toasts, statuses, usageRef, usageSummaryRef } = wire(on)
    usageSummaryRef.value = summaryAt(195_000)
    usageRef.value = usageAt(50)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toEqual([]) // 未过线零打扰
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toHaveLength(1)
    expect(toasts[0]).toContain('上下文将满（87%）')
    usageRef.value = usageAt(92)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toHaveLength(1) // 同激活周期不重弹
    expect(statuses.at(-1)).toBe('上下文 92% · 上下文将满') // 增量样本被压缩线分段后不足，不给数字
  })

  test('回落超 10 点再升：可再警（激活周期迟滞）', async ($, on) => {
    const { toasts, usageRef, usageSummaryRef } = wire(on)
    usageSummaryRef.value = summaryAt(195_000)
    usageRef.value = usageAt(50)
    await $.turn.complete(TURN())
    await flush()
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toHaveLength(1)
    usageRef.value = usageAt(76) // 87-10=77：76 < 77 回落超 10 点 → 周期重置
    await $.turn.complete(TURN())
    await flush()
    usageRef.value = usageAt(88)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toHaveLength(2) // 允许再警
  })

  test('压缩后重置：档位如实跳变新水位，预警周期复位可再警；压缩本身不重弹预警（AC5）', async ($, on) => {
    const { toasts, statuses, usageRef, usageSummaryRef } = wire(on)
    usageSummaryRef.value = summaryAt(195_000)
    usageRef.value = usageAt(50)
    await $.turn.complete(TURN())
    await flush()
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts.filter(t => t.startsWith('上下文将满（'))).toHaveLength(1)
    await $.session.compact(COMPACT) // 压缩本身不弹预警（压缩时刻的收束卡归 F3，另测）
    expect(toasts.filter(t => t.startsWith('上下文将满（'))).toHaveLength(1)
    expect(toasts.some(t => t.startsWith('会话收束：'))).toBe(true) // 收束卡在压缩时刻如实弹出
    usageRef.value = usageAt(40)
    await $.turn.complete(TURN())
    await flush()
    expect(statuses.at(-1)).toBe('上下文 40%') // 压缩后新基线如实跳变
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts.filter(t => t.startsWith('上下文将满（'))).toHaveLength(2) // 重置后再警
  })

  test('增量样本不足 3 轮：预警不给数字，只给行动指引（AC3）', async ($, on) => {
    const { toasts, statuses, usageRef } = wire(on)
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN()) // 单轮：0 个增量样本
    await flush()
    expect(toasts).toHaveLength(1)
    expect(toasts[0]).not.toContain('预计还剩约')
    expect(toasts[0]).toContain('总结关键约束')
    expect(statuses.at(-1)).toBe('上下文 87% · 上下文将满')
  })
})

describe('任务预算线（story-budget-line）', () => {
  test('命令设预算：store 持久化 + 反馈在场；90% 状态行提示（AC1）', async ($, on) => {
    const { storeSets, statuses, usageRef } = wire(on)
    const r = await $.command.run({ ...RUN, args: '预算 100000' })
    expect(String(r.text)).toContain('预算线已设')
    expect(storeSets).toContainEqual({ key: 'lifeguard.budget./work/app', value: { budget: 100_000, used: 0 } })
    usageRef.value = usageAt(10) // 20k
    await $.turn.complete(TURN())
    await flush()
    usageRef.value = usageAt(30) // 60k → 累计 80k
    await $.turn.complete(TURN())
    await flush()
    expect(statuses.at(-1)).toBe('上下文 30% · 40k/轮') // 未到 90%：预算不占状态行
    usageRef.value = usageAt(5) // 10k → 累计 90k
    await $.turn.complete(TURN())
    await flush()
    expect(statuses.at(-1)).toContain('预算 90k/100k · 接近预算线')
  })

  test('100% 达标 toast 恰一次，本会话不重复（AC2）', async ($, on) => {
    const { toasts, usageRef } = wire(on)
    await $.command.run({ ...RUN, args: '预算 100000' })
    usageRef.value = usageAt(50) // 100k → 累计 100k
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toEqual(['已达任务预算线：100k / 100k tokens'])
    usageRef.value = usageAt(60)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toHaveLength(1)
  })

  test('开局超线：新会话首刷即超线态 + 一次达标 toast（AC6）', async ($, on) => {
    const { storeMap, toasts, statuses, usageRef } = wire(on)
    storeMap.set('lifeguard.budget./work/app', { budget: 100_000, used: 113_000 }) // 上次会话已超线
    usageRef.value = usageAt(10)
    await $.turn.complete(TURN()) // 会话首次刷新用量
    await flush()
    expect(toasts).toHaveLength(1)
    expect(toasts[0]).toContain('已达任务预算线')
    expect(statuses.at(-1)).toContain('已达预算线') // 状态行直接呈现超线态
    usageRef.value = usageAt(20)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toHaveLength(1) // 本会话不重复
  })

  test('清除预算：store 删除跨会话生效 + 状态行预算段消失，反馈在场（AC4）', async ($, on) => {
    const { storeMap, storeDeletes, statuses, usageRef } = wire(on)
    storeMap.set('lifeguard.budget./work/app', { budget: 100_000, used: 95_000 })
    usageRef.value = usageAt(10) // → 累计 115k 超线
    await $.turn.complete(TURN())
    await flush()
    expect(statuses.at(-1)).toContain('已达预算线')
    const r = await $.command.run({ ...RUN, args: '清除预算' })
    expect(String(r.text)).toContain('预算线已清除')
    expect(storeDeletes).toEqual(['lifeguard.budget./work/app'])
    usageRef.value = usageAt(30)
    await $.turn.complete(TURN())
    await flush()
    expect(statuses.at(-1)).not.toContain('预算') // 提示与进度随之消失
  })

  test('用量数据缺失：不判断不误报，设定保持（AC5）', async ($, on) => {
    const { storeMap, toasts, statuses, usageRef } = wire(on)
    storeMap.set('lifeguard.budget./work/app', { budget: 100_000, used: 99_000 }) // 差 1k 达标
    usageRef.value = { context: { window: 200_000 }, rateLimits: [], cost: { usd: 0 } } // 无 tokens/percent
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toEqual([]) // 不做达标判断
    expect(statuses).toEqual([]) // 无水位也无预算提示（无数据保持无行）
  })

  test('命令参数防呆：非法值给用法提示，不误设', async ($, on) => {
    const { storeSets } = wire(on)
    const r = await $.command.run({ ...RUN, args: '预算 abc' })
    expect(String(r.text)).toContain('用法')
    expect(storeSets).toEqual([])
  })
})

describe('水位详情面板（story-usage-panel）', () => {
  test('session.start 注册 ainmm-lifeguard；命令开面板（等价入口，AC1/AC3 前半）', async ($, on) => {
    const { commands, paneOpens } = wire(on)
    await $.session.start(START)
    expect(commands).toContain('ainmm-lifeguard')
    const r = await $.command.run(RUN)
    expect(String(r.text)).toContain('会话仪表')
    expect(paneOpens.at(-1)).toMatchObject({ id: 'ainmm-lifeguard', focus: true })
  })

  test('面板呈现水位/逐轮曲线/流速/额度/预算（AC1）', async ($, on) => {
    const { usageRef } = wire(on)
    await $.command.run({ ...RUN, args: '预算 100000' })
    for (const p of [40, 50, 60]) {
      usageRef.value = usageAt(p)
      await $.turn.complete(TURN())
      await flush()
    }
    const text = textOf(await $.ui.render({ ...PANE }))
    expect(text).toContain('会话仪表')
    expect(text).toContain('上下文 60%')
    expect(text).toContain('逐轮消耗 ▅▆█') // 相对峰高条形
    expect(text).toContain('近 5 轮平均增量 20k/轮')
    expect(text).toContain('套餐额度 暂无数据（无读数）') // 无订阅读数：区块降级
    expect(text).toContain('预算 300k/100k · 已达预算线')
    expect(text).toContain('刷新')
  })

  test('压缩标记：曲线上 ▎ 分界，压缩前后分段可读（AC2）', async ($, on) => {
    const { usageRef } = wire(on)
    for (const p of [40, 50]) {
      usageRef.value = usageAt(p)
      await $.turn.complete(TURN())
      await flush()
    }
    await $.session.compact(COMPACT)
    usageRef.value = usageAt(20)
    await $.turn.complete(TURN())
    await flush()
    const text = textOf(await $.ui.render({ ...PANE }))
    expect(text).toContain('▆█▎▃') // 压缩点落在第二个读数后
    expect(text).toContain('▎ = 压缩点')
  })

  test('面板内按钮：预设预算入 store、清除；不要求手敲命令（AC3）', async ($, on) => {
    const { storeSets, storeDeletes } = wire(on)
    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'lg-budget-set' }) // 展开预设行
    await ui.unmount()
    expect(textOf(await $.ui.render({ ...PANE }))).toContain('预算设为') // 重绘后的新树含预设按钮
    const ui2 = await $.ui.mount({ ...PANE })
    await ui2.press({ key: 'lg-budget-50000' })
    await flush()
    await ui2.unmount()
    expect(storeSets).toContainEqual({ key: 'lifeguard.budget./work/app', value: { budget: 50_000, used: 0 } })
    const ui3 = await $.ui.mount({ ...PANE })
    await ui3.press({ key: 'lg-budget-clear' })
    await flush()
    await ui3.unmount()
    expect(storeDeletes).toContain('lifeguard.budget./work/app')
  })

  test('暂无数据降级：各区块如实缺失，面板整体可用（AC4）', async ($, on) => {
    wire(on)
    await $.session.measure({ context: { window: 200_000 }, rateLimits: [], changed: ['context'] }) // 无读数，仅会话对表
    const text = textOf(await $.ui.render({ ...PANE }))
    expect(text).toContain('上下文 · 暂无数据（等待第一轮用量）')
    expect(text).toContain('逐轮消耗 暂无数据（本轮结束后出现）')
    expect(text).toContain('近 5 轮平均增量 暂无数据（样本不足）')
    expect(text).toContain('套餐额度 暂无数据（无读数）')
    expect(text).toContain('预算线未设')
    expect(text).not.toContain('▎') // 无曲线也无压缩标记
    expect(text).not.toContain('临终托管') // 无草稿不渲染托管区块
    expect(text).not.toContain('最近收束') // 未收束不渲染收束区块（新会话如实空白）
  })
})

// —— F2 临终记忆托管 / F3 收束战绩卡 / S8 压缩随行（最后一批 feature，同模块同版）——

describe('F2/F3/S8 纯函数（草稿池 · 随行注入 · 收束快照）', () => {
  const H = (over: Partial<Highlight>): Highlight => ({
    turn: 1,
    category: '决定',
    text: 'x',
    attribution: 'user',
    source: 'deterministic',
    ...over,
  })

  test('draftPoolOf：confirmed 排除；语义关剔语义条目；决定/结论/里程碑优先、改动/测试殿后（deathbed AC3）', () => {
    const entries = [
      H({ text: '改动 a', category: '改动' }),
      H({ text: '决定甲', category: '决定' }),
      H({ text: '语义结论', category: '结论', source: 'semantic' }),
      H({ text: '测试乙', category: '测试状态' }),
      H({ text: '里程碑丙', category: '里程碑' }),
    ]
    expect(draftPoolOf(entries, new Set(), true).map(h => h.text)).toEqual([
      '决定甲', '语义结论', '里程碑丙', '改动 a', '测试乙',
    ])
    expect(draftPoolOf(entries, new Set(['决定甲']), true).map(h => h.text)).not.toContain('决定甲')
    expect(draftPoolOf(entries, new Set(), false).map(h => h.text)).toEqual([
      '决定甲', '里程碑丙', '改动 a', '测试乙',
    ])
  })

  test('parseDraftReply：五类全放行（同 parseSemanticReply 防御：无/垃圾/归属不明行跳过）', () => {
    expect(parseDraftReply('改动|Claude|改了 a.ts\n里程碑|Claude|清单全完成\n决定|用户|方案A\n无\n垃圾\n结论|机器人|x')).toEqual([
      { category: '改动', attribution: 'claude', text: '改了 a.ts' },
      { category: '里程碑', attribution: 'claude', text: '清单全完成' },
      { category: '决定', attribution: 'user', text: '方案A' },
    ])
  })

  test('escortInstructionsOf：草稿空 undefined（fallback AC4）；原指令在前、保留块在后、逐条带类别归属标注', () => {
    expect(escortInstructionsOf(undefined, [])).toBeUndefined()
    const draft: DraftItem[] = [
      { category: '决定', attribution: 'user', text: '采用方案A', checked: false },
      { category: '结论', attribution: 'claude', text: '缓存是瓶颈', checked: true },
    ]
    expect(escortInstructionsOf(undefined, draft)).toBe(
      '以下为本会话未沉淀要点，请在压缩摘要中完整保留（要点条目，非对话原文）：\n' +
        '1. [决定·用户拍板] 采用方案A\n2. [结论·Claude 代做] 缓存是瓶颈',
    )
    expect(escortInstructionsOf('keep the plan', draft)?.startsWith('keep the plan\n')).toBe(true)
  })

  test('tokensConsumedOf：首读数 + 正增量累计（压缩跳负不计消耗）；空序列 undefined', () => {
    expect(tokensConsumedOf([])).toBeUndefined()
    expect(tokensConsumedOf([100_000])).toBe(100_000)
    expect(tokensConsumedOf([100_000, 156_000])).toBe(156_000)
    expect(tokensConsumedOf([100_000, 156_000, 40_000, 50_000])).toBe(166_000) // 压缩跳负 -116k 不计
    expect(tokensConsumedOf([10, 5, 3])).toBe(10)
  })

  test('wrapupLineOf / wrapupDetailLineOf：缺失项标「-」不编造（toast AC2 / detail AC3）', () => {
    expect(wrapupLineOf({ minutes: 42, turns: 38, tokens: 156_000, files: 9 })).toBe(
      '会话收束：42 分钟 · 38 轮 · 156k tokens · 改动 9 文件',
    )
    expect(wrapupLineOf({ minutes: undefined, turns: 1, tokens: undefined, files: 0 })).toBe(
      '会话收束：- · 1 轮 · - · 改动 0 文件',
    )
    expect(DETAIL_LIST_CAP).toBe(4)
    expect(wrapupDetailLineOf('里程碑', undefined)).toBe('里程碑 -')
    expect(wrapupDetailLineOf('里程碑', [])).toBe('里程碑 无')
    expect(wrapupDetailLineOf('决定', ['a', 'b', 'c', 'd', 'e'])).toBe('决定：a · b · c · d…等 5 条')
  })

  test('wrapupSnapshotOf：一行与详单同源同刻；乙侧聚合失败卡照出、乙侧字段「-」（detail AC4）；用量侧全缺 undefined（toast AC3）', () => {
    const entries = [
      H({ text: '改动 a', category: '改动' }),
      H({ text: '决定甲', category: '决定' }),
      H({ text: '里程碑丙', category: '里程碑' }),
      H({ text: 'pytest 过', category: '测试状态' }),
    ]
    const snap = wrapupSnapshotOf({
      startedAt: 0,
      now: 120_000,
      turnNo: 3,
      series: [10, 20],
      readEntries: () => entries,
    })
    expect(snap).toEqual({
      minutes: 2,
      turns: 3,
      tokens: 20,
      files: 1,
      milestones: ['里程碑丙'],
      decisions: ['[用户拍板] 决定甲'],
      tests: ['pytest 过'],
      counts: [['改动', 1], ['决定', 1], ['里程碑', 1], ['测试状态', 1]],
    })
    const degraded = wrapupSnapshotOf({
      startedAt: 0,
      now: 120_000,
      turnNo: 3,
      series: [10, 20],
      readEntries: () => {
        throw new Error('乙侧炸了')
      },
    })
    expect(degraded).toBeDefined() // 卡照出
    expect(degraded?.files).toBeUndefined()
    expect(degraded?.counts).toBeUndefined()
    expect(wrapupLineOf({ ...degraded, minutes: 1, turns: 2, tokens: 100 })).toBe(
      '会话收束：1 分钟 · 2 轮 · 100 tokens · -',
    )
    expect(
      wrapupSnapshotOf({ startedAt: undefined, now: 61_000, turnNo: 0, series: [], readEntries: () => [] }),
    ).toBeUndefined() // 用量侧全缺：不弹卡
  })
})

describe('临终托管触发（story-deathbed-custody）', () => {
  test('85% 跨越触发：草稿生成 + 提示 toast + 自动摆面板；同激活周期不重复（AC1/AC2/AC5）', async ($, on) => {
    const { model, modelCalls, toasts, paneOpens, askAnswers, usageRef } = wire(on)
    model.reply = DRAFT_REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    askAnswers['用哪个方案?'] = '方案A'
    await $.tool.call({ tool: 'AskUserQuestion', questions: [{ question: '用哪个方案?' }] })
    usageRef.value = usageAt(50)
    await $.turn.complete(TURN())
    await flush()
    usageRef.value = usageAt(87) // 跨越 85%
    await $.turn.complete(TURN())
    await flush()
    expect(modelCalls).toHaveLength(1) // 草稿生成（2 轮未满语义频控，此为唯一模型调用）
    const prompt = String((modelCalls[0] as { prompt?: unknown }).prompt ?? '')
    expect(prompt).toContain('改动 src/a.ts')
    expect(prompt).toContain('用哪个方案? → 方案A')
    expect(toasts.filter(t => t.startsWith('上下文将满 · 本会话有 2 条未沉淀结论'))).toHaveLength(1)
    expect(paneOpens.at(-1)).toMatchObject({ id: 'ainmm-lifeguard', focus: true }) // 临终自动摆面板
    usageRef.value = usageAt(92)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts.filter(t => t.startsWith('上下文将满 · 本会话有'))).toHaveLength(1) // 同周期不重复
    expect(modelCalls).toHaveLength(1)
  })

  test('无事可托：85% 跨越只有将满预警，不提示不摆面板不烧模型（AC4）', async ($, on) => {
    const { toasts, paneOpens, modelCalls, usageRef } = wire(on)
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts).toHaveLength(1) // 只有将满预警
    expect(toasts[0]).toContain('上下文将满（87%）')
    expect(paneOpens).toEqual([])
    expect(modelCalls).toHaveLength(0)
  })

  test('草稿池「为主」排序：决定/结论/里程碑在前，改动/测试状态殿后（语义关剔除语义条目的过滤行为由 draftPoolOf 纯函数钉住——开关翻转落 register 时状态，测试引擎双 realm 够不着，见 epic §8 测试工程约束）', async ($, on) => {
    const { model, modelCalls, askAnswers, usageRef } = wire(on)
    model.reply = REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    askAnswers['用哪个方案?'] = '方案A'
    await $.tool.call({ tool: 'AskUserQuestion', questions: [{ question: '用哪个方案?' }] })
    await $.tool.call({ tool: 'TodoWrite', todos: [{ content: '甲', status: 'completed' }] })
    for (let i = 0; i < 5; i++) await $.turn.complete(TURN()) // 第 5 轮语义打标：决定+结论入流
    await flush()
    usageRef.value = usageAt(87) // 跨越触发托管
    await $.turn.complete(TURN())
    await flush()
    expect(modelCalls).toHaveLength(2) // 语义 1 次 + 草稿 1 次
    const prompt = String((modelCalls[1] as { prompt?: unknown }).prompt ?? '')
    const lines = prompt.split('\n').slice(1) // 首行是指示语，其后为条目行
    expect(lines[0]).toContain('用哪个方案? → 方案A') // 稳定排序：同类内保持条目流原序
    expect(lines.map(l => l.slice(0, 2))).toEqual(['决定', '里程', '决定', '结论', '改动']) // 决定/结论/里程碑在前，改动殿后
  })

  test('生成失败：静默放弃本次托管、条目保留；下一激活周期可重新生成（AC6）', async ($, on) => {
    const { model, modelCalls, toasts, paneOpens, usageRef } = wire(on)
    model.fail = true
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    expect(modelCalls).toHaveLength(1) // 调用发生了
    expect(toasts.filter(t => t.startsWith('上下文将满 · 本会话有'))).toHaveLength(0) // 无托管提示
    expect(paneOpens).toEqual([]) // 不摆面板
    model.fail = false
    model.reply = DRAFT_REPLY
    usageRef.value = usageAt(76) // 回落超 10 点开新周期
    await $.turn.complete(TURN())
    await flush()
    usageRef.value = usageAt(88)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts.filter(t => t.startsWith('上下文将满 · 本会话有'))).toHaveLength(1) // 条目仍在池中，成功生成
    expect(modelCalls).toHaveLength(2)
  })

  test('[忽略] 后本周期不再提示；回落超 10 点新周期再提示且复用同一草稿不重烧模型（deathbed 业务规则 + fallback AC3）', async ($, on) => {
    const { model, modelCalls, toasts, usageRef } = wire(on)
    model.reply = DRAFT_REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts.filter(t => t.startsWith('上下文将满 · 本会话有'))).toHaveLength(1)
    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'lg-draft-dismiss' })
    await ui.unmount()
    expect(toasts.filter(t => t.startsWith('上下文将满 · 本会话有'))).toHaveLength(1) // 忽略不再弹
    usageRef.value = usageAt(76) // 87-10=77：回落超 10 点 → 新激活周期
    await $.turn.complete(TURN())
    await flush()
    usageRef.value = usageAt(88)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts.filter(t => t.startsWith('上下文将满 · 本会话有'))).toHaveLength(2) // 新周期再提示
    expect(modelCalls).toHaveLength(1) // 复用同一未入册草稿，不重烧模型
  })
})

describe('草稿确认入册（story-memory-candidate-intake）', () => {
  test('[入册] 勾选 2 条：memory-candidate.py 调用（argv 含 JSON）+ 面板反馈 + toast；草稿清空（AC2）', async ($, on) => {
    const { model, toasts, memRuns, usageRef } = wire(on)
    model.reply = DRAFT_REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'lg-draft-0' })
    await ui.unmount()
    const ui2 = await $.ui.mount({ ...PANE })
    await ui2.press({ key: 'lg-draft-1' })
    await ui2.unmount()
    const ui3 = await $.ui.mount({ ...PANE })
    await ui3.press({ key: 'lg-draft-confirm' })
    await flush()
    await ui3.unmount()
    expect(memRuns).toHaveLength(1)
    expect(String(memRuns[0]?.argv[1])).toContain('memory-candidate.py')
    const payload = String(memRuns[0]?.argv[3] ?? '')
    expect(payload).toContain('/work/app')
    expect(payload).toContain('采用方案A')
    expect(payload).toContain('缓存是主要瓶颈')
    const text = textOf(await $.ui.render({ ...PANE }))
    expect(text).toContain('已写入 2 条记忆候选，/ainmm:update 时收编')
    expect(text).not.toContain('采用方案A') // 全部入册：草稿清空
    expect(toasts.some(t => t.includes('已入册 2 条记忆候选'))).toBe(true)
  })

  test('[入册] 零勾选：面板内提示，不执行写入（AC6）', async ($, on) => {
    const { model, memRuns, usageRef } = wire(on)
    model.reply = DRAFT_REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'lg-draft-confirm' })
    await flush()
    await ui.unmount()
    expect(memRuns).toHaveLength(0)
    expect(textOf(await $.ui.render({ ...PANE }))).toContain('请先勾选要入册的条目')
  })

  test('[入册] 写入失败：面板内如实反馈、草稿保留可重试；重试成功（AC5）', async ($, on) => {
    const { model, memRuns, memFail, usageRef } = wire(on)
    model.reply = DRAFT_REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    memFail.on = true
    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'lg-draft-0' })
    await ui.unmount()
    const ui2 = await $.ui.mount({ ...PANE })
    await ui2.press({ key: 'lg-draft-confirm' })
    await flush()
    await ui2.unmount()
    expect(memRuns).toHaveLength(1)
    const text = textOf(await $.ui.render({ ...PANE }))
    expect(text).toContain('入册失败（写入异常）——草稿已保留，可重试')
    expect(text).toContain('采用方案A') // 草稿还在
    memFail.on = false
    const ui3 = await $.ui.mount({ ...PANE })
    await ui3.press({ key: 'lg-draft-confirm' }) // 勾选态保留，直接重试
    await flush()
    await ui3.unmount()
    expect(memRuns).toHaveLength(2)
    expect(textOf(await $.ui.render({ ...PANE }))).toContain('已写入 1 条记忆候选')
  })

  test('部分入册：其余留在草稿；新临终窗口复用草稿只剩未入册条目（AC2 后半 + confirmed 不再进草稿）', async ($, on) => {
    const { model, modelCalls, toasts, usageRef } = wire(on)
    model.reply = DRAFT_REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'lg-draft-0' }) // 只勾第 1 条
    await ui.unmount()
    const ui2 = await $.ui.mount({ ...PANE })
    await ui2.press({ key: 'lg-draft-confirm' })
    await flush()
    await ui2.unmount()
    expect(toasts.some(t => t.includes('已入册 1 条记忆候选'))).toBe(true)
    usageRef.value = usageAt(76) // 新激活周期
    await $.turn.complete(TURN())
    await flush()
    usageRef.value = usageAt(88)
    await $.turn.complete(TURN())
    await flush()
    expect(toasts.filter(t => t.startsWith('上下文将满 · 本会话有 1 条'))).toHaveLength(1) // 只剩未入册 1 条
    expect(modelCalls).toHaveLength(1) // 复用草稿不重烧
  })

  test('压缩后草稿保留：面板草稿与三动作仍可用（fallback AC3 + confirmation AC3）', async ($, on) => {
    const { model, usageRef } = wire(on)
    model.reply = DRAFT_REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    await $.session.compact(COMPACT)
    const text = textOf(await $.ui.render({ ...PANE }))
    expect(text).toContain('临终托管 · 2 条未沉淀结论')
    expect(text).toContain('入册')
    expect(text).toContain('忽略')
  })
})

describe('收束战绩卡（story-wrapup-toast / story-wrapup-detail）', () => {
  test('compact 收束：一行战绩 + 面板「最近收束」详单（里程碑/决定归属/测试状态/分类计数）（AC1 + detail AC1）', async ($, on) => {
    const { toasts, askAnswers, usageRef } = wire(on)
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    await $.tool.call({ tool: 'Edit', file_path: 'src/b.ts' })
    askAnswers['用哪个方案?'] = '方案A'
    await $.tool.call({ tool: 'AskUserQuestion', questions: [{ question: '用哪个方案?' }] })
    await $.tool.call({ tool: 'TodoWrite', todos: [{ content: '甲', status: 'completed' }] })
    usageRef.value = usageAt(50) // 100k
    await $.turn.complete(TURN())
    await flush()
    usageRef.value = usageAt(78) // 156k：累计消耗 100k + 56k = 156k
    await $.turn.complete(TURN())
    await flush()
    await $.session.compact(COMPACT)
    expect(toasts.at(-1)).toBe('会话收束：0 分钟 · 2 轮 · 156k tokens · 改动 2 文件')
    const text = textOf(await $.ui.render({ ...PANE }))
    expect(text).toContain('最近收束')
    expect(text).toContain('会话收束：0 分钟 · 2 轮 · 156k tokens · 改动 2 文件')
    expect(text).toContain('里程碑：任务清单全部完成（1 项）——里程碑')
    expect(text).toContain('[用户拍板] 用哪个方案? → 方案A') // 决定含归属标注
    expect(text).toContain('测试状态 无') // 没跑过测试：如实「无」
    expect(text).toContain('分类计数：改动 2 · 决定 1 · 里程碑 1')
  })

  test('session.end 收束：同款一行（如实发，退出场景可见窗口无保证）', async ($, on) => {
    const { toasts, usageRef } = wire(on)
    usageRef.value = usageAt(50)
    await $.turn.complete(TURN())
    await flush()
    await $.session.end(END)
    expect(toasts.at(-1)).toBe('会话收束：0 分钟 · 1 轮 · 100k tokens · 改动 0 文件')
  })

  test('用量侧全缺不弹卡不弹错（AC3）；部分缺失标「-」不编造（AC2）', async ($, on) => {
    const { toasts } = wire(on)
    await $.session.compact(COMPACT) // 零轮次零读数：不弹卡
    expect(toasts.filter(t => t.startsWith('会话收束'))).toHaveLength(0)
    await $.turn.complete(TURN()) // 有轮次、usage 无 tokens：token 位缺
    await flush()
    await $.session.compact(COMPACT)
    expect(toasts.at(-1)).toBe('会话收束：0 分钟 · 1 轮 · - · 改动 0 文件')
  })
})

describe('压缩随行（story-hook-fallback）', () => {
  test('未入册草稿经 instructions 随行注入（桩捕获改写后的 e）；压缩照常返回（AC1）', async ($, on) => {
    const { model, compactSeen, usageRef } = wire(on)
    model.reply = DRAFT_REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    await $.session.compact(COMPACT)
    const instr = String((compactSeen.at(-1) as { instructions?: unknown }).instructions ?? '')
    expect(instr).toContain('完整保留')
    expect(instr).toContain('非对话原文')
    expect(instr).toContain('采用方案A')
    expect(instr).toContain('缓存是主要瓶颈')
  })

  test('原 instructions 保留在前，保留块追加在后', async ($, on) => {
    const { model, compactSeen, usageRef } = wire(on)
    model.reply = DRAFT_REPLY
    await $.tool.call({ tool: 'Edit', file_path: 'src/a.ts' })
    usageRef.value = usageAt(87)
    await $.turn.complete(TURN())
    await flush()
    await $.session.compact({ ...COMPACT, instructions: 'keep the plan' })
    const instr = String((compactSeen.at(-1) as { instructions?: unknown }).instructions ?? '')
    expect(instr.startsWith('keep the plan')).toBe(true)
    expect(instr).toContain('完整保留')
  })

  test('无事随行：无未沉淀条目不注入，压缩原样（AC4）；注入失败静默原样 next（AC5）', async ($, on) => {
    const { compactSeen } = wire(on)
    await $.session.compact(COMPACT)
    expect((compactSeen.at(-1) as { instructions?: unknown }).instructions).toBeUndefined()
    // 故障注入：读草稿即炸。globalThis 符号槽桥接的是「同 realm 内的模块实例」；本测试引擎
    // 的双 realm（entry 装载实例 ≠ 测试 import 实例，epic §8）让 hook 实例的状态够不着——
    // 此注入在共用符号槽的形态下拦 handler 级异常，在本引擎下为防御性回归锚；handler 级
    // fail-open 由 escort 计算外层 try/catch 结构保证（与全文件各 handler 同款静默范式）。
    const SLOT = Symbol.for('ainmm.lifeguard.store')
    const store = (globalThis as { [k: symbol]: { draft?: unknown } | undefined })[SLOT]
    store.draft = [{ get text(): string { throw new Error('boom') } }] as never
    await $.session.compact(COMPACT)
    expect((compactSeen.at(-1) as { instructions?: unknown }).instructions).toBeUndefined()
    store.draft = undefined // 还原（下条测试 sid 不同本就会复位，双保险）
  })
})

