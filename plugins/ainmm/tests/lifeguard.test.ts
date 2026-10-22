import type { On } from 'claude-code'
import { describe, expect, test, tier } from 'claude-code/testing'

import {
  allHighlights,
  applyOptions,
  completedTodoCount,
  filePathOf,
  highlightsOf,
  isEditTool,
  isEnabled,
  isSemanticEnabled,
  isTestCommand,
  parseSemanticReply,
  recentHighlights,
  semanticFrequencyAllows,
  testVerdictOf,
  SEMANTIC_MAX_PER_SESSION,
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
 * 需要 tool.call / turn.complete / model.complete 的底层自答。桩全部在首调 $ 前注册；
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
  applyOptions(undefined)
  on('session.id', () => ({ value: sidRef.value }))
  on('session.cwd', () => ({ value: '/work/app' }))
  on('session.start', () => ({ cwd: '/work/app' })) // register.ts 的 session.start hook 底层自答
  on('command.register', () => ({ value: undefined }))
  on('command.run', () => ({ text: '' }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.invalidate', () => ({ value: undefined }))
  on('process.run', (_$, e) => {
    const [program, script, flag, ...rest] = (e as { argv: string[] }).argv
    if (program === 'python3' && String(script).endsWith('obs-capture.py') && flag === '--append') {
      appends.push(rest)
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
  return { sidRef, toolDeny, model, modelCalls, askAnswers, bashExit, appends }
}

const TURN = (over: Record<string, unknown> = {}) => ({
  answer: 'done',
  durationMs: 5300,
  isAborted: false,
  turnId: 't',
  reason: 'answer',
  ...over,
})

/** 语义打标桩回复：两条有效 + 垃圾行 + 归属不明行（解析防御的正反材料） */
const REPLY = '决定|用户|采用方案A\n结论|Claude|缓存是主要瓶颈\n垃圾行\n决定|机器人|xxx'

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

