import type { On } from 'claude-code'
import { describe, expect, test, tier } from 'claude-code/testing'

import {
  agentTypeOf,
  fmtCompact,
  isEnabled,
  offerFirstTime,
  skillNameOf,
  skillSourceOf,
  turnPartsOf,
  APPEND_TIMEOUT_MS,
  DASHBOARD_URL,
  type TurnUsageLike,
} from '../hooks/register'

tier('user')

/** 冲刷 fire-and-forget 记账的微任务链（mod 侧 void 异步，不占事件链延迟） */
const flush = async () => {
  for (let i = 0; i < 5; i++) await new Promise<void>(resolve => setTimeout(resolve, 0))
}

/**
 * 接一个模拟会话：session.id/cwd、process.run 打桩 + 四类事件底层自答（须在首调 $ 前注册）。
 * appends 收集每次 --append 的 [etype, sid, cwd, 载荷...]；runs 收集完整 argv 供形状断言。
 * spawnDeny 置 true 后 agent.spawn 底层改答 deny（on 不能在首调 $ 后再注册，用闭包状态切换）。
 * stats 是 nexusops-obs query 的桩应答（快捷入口概览行），测试中途可翻转。
 */
function wire(on: On, sid = 'sess-0001', spawnDeny = { deny: false }) {
  const appends: string[][] = []
  const runs: string[][] = []
  const commands: string[] = []
  const paneOpens: { id: string; focus?: boolean }[] = []
  const stats = {
    code: 0,
    body: JSON.stringify([{ sessions: 5, skill_prompts: 7, tok_in: 120000, tok_out: 34000 }]),
    err: '',
  }
  /** sh -c 桩的 stdout（打开流程空串=成功；停止流程 STOPPED/NOT_RUNNING） */
  const sh = { stdout: '' }
  on('session.id', () => ({ value: sid }))
  on('session.cwd', () => ({ value: '/work/app' }))
  on('session.start', () => ({ cwd: '/work/app' })) // 测试环境无引擎实现，底层自答
  on('command.register', (_$, e) => {
    commands.push(e.name)
    return { value: undefined }
  })
  on('command.run', () => ({ text: '' }))
  on('ui.open', (_$, e) => {
    paneOpens.push({ id: e.id, focus: e.focus })
    return { value: { isPlaced: true } }
  })
  on('ui.invalidate', () => ({ value: undefined }))
  on('process.run', (_$, e) => {
    const [program, script, flag, ...rest] = e.argv
    runs.push(e.argv)
    if (program === 'python3' && String(script).endsWith('obs-capture.py') && flag === '--append') {
      expect(e.init?.timeoutMs, 'append 带超时兜底').toBe(APPEND_TIMEOUT_MS)
      appends.push(rest)
      return { value: { exitCode: 0, stdout: '', stderr: '' } }
    }
    if (program === 'nexusops-obs' && script === 'query') {
      expect(e.init?.timeoutMs).toBe(APPEND_TIMEOUT_MS)
      return { value: { exitCode: stats.code, stdout: stats.body, stderr: stats.err } }
    }
    if (program === 'sh') return { value: { exitCode: 0, stdout: sh.stdout, stderr: '' } } // 起服/停止 + 开浏览器
    return { value: { exitCode: 1, stdout: '', stderr: '' } }
  })
  on('skill.prompt', (_$, e) => ({ text: e.text }))
  on('agent.offer', () => ({ isOffered: true }))
  on('agent.spawn', () =>
    spawnDeny.deny ? { deny: 'refused' } : { model: 'claude-opus-5', agentId: 'agent-1' },
  )
  on('turn.complete', () => ({ text: '' }))
  return { appends, runs, commands, paneOpens, stats, sh }
}

/** skill.prompt 驱动入参（带 v2.1.299+ 来源字段——本地 d.ts 未收录，断言收窄） */
const skillEvent = (over: Record<string, string>) =>
  ({ skill: 'commit', text: '# commit guide', ...over }) as { skill: string; text: string }

const USAGE: TurnUsageLike = {
  input_tokens: 1200,
  output_tokens: 340,
  cache_read_input_tokens: 45000,
  cache_creation_input_tokens: 800,
  model: 'claude-opus-5',
}

const TURN = (over: Record<string, unknown> = {}) => ({
  answer: 'done',
  durationMs: 5300,
  isAborted: false,
  turnId: 'turn-1',
  reason: 'answer',
  ...over,
})

const SPAWN = (over: Record<string, unknown> = {}) => ({
  tool_use_id: 'tu-1',
  prompt: '审查这段代码',
  description: '代码审查',
  subagentType: 'agile-dev:code-reviewer',
  provider: { plugin: 'engine', tier: 'core' },
  parentModel: 'claude-opus-5',
  background: false,
  fork: false,
  ...over,
})

describe('register 纯函数', () => {
  test('isEnabled：缺省开；AINMM_OBS_ENABLED=false 关', () => {
    expect(isEnabled(undefined)).toBe(true)
    expect(isEnabled({})).toBe(true)
    expect(isEnabled({ AINMM_OBS_ENABLED: true })).toBe(true)
    expect(isEnabled({ AINMM_OBS_ENABLED: false })).toBe(false)
  })

  test('skillNameOf：裸名+插件名拼 plugin:skill；已带命名空间/无插件名原样', () => {
    expect(skillNameOf('commit', 'plugin-dev')).toBe('plugin-dev:commit')
    expect(skillNameOf('ainmm:ainmm-norms', 'ainmm')).toBe('ainmm:ainmm-norms')
    expect(skillNameOf('commit', undefined)).toBe('commit')
    expect(skillNameOf('commit', '')).toBe('commit')
  })

  test('skillSourceOf：字符串字段取出；非字符串/缺失 → undefined（旧版运行时）', () => {
    expect(skillSourceOf(skillEvent({ source: 'plugin', pluginName: 'plugin-dev' }))).toEqual({
      source: 'plugin',
      pluginName: 'plugin-dev',
    })
    expect(skillSourceOf({ skill: 'commit' })).toEqual({})
    expect(
      skillSourceOf(skillEvent({ source: 'plugin', pluginName: 42 as unknown as string })),
    ).toEqual({ source: 'plugin' })
  })

  test('turnPartsOf：dur/in/out/cache_r/cache_w/model/agent 七段', () => {
    expect(turnPartsOf(5300, USAGE, '-')).toEqual([
      'dur=5300',
      'in=1200',
      'out=340',
      'cache_r=45000',
      'cache_w=800',
      'model=claude-opus-5',
      'agent=-',
    ])
    expect(turnPartsOf(99.6, USAGE, 'x')).toContain('dur=100')
  })

  test('agentTypeOf：主循环 -；已知映射取名；未知 ?', () => {
    const types = new Map([['agent-1', 'Explore']])
    expect(agentTypeOf(types, undefined)).toBe('-')
    expect(agentTypeOf(types, 'agent-1')).toBe('Explore')
    expect(agentTypeOf(types, 'agent-9')).toBe('?')
  })

  test('offerFirstTime：同会话同类型只记一次，不同类型/不同会话各记一次', () => {
    const offered = new Map<string, Set<string>>()
    expect(offerFirstTime(offered, 's1', 'Explore')).toBe(true)
    expect(offerFirstTime(offered, 's1', 'Explore')).toBe(false)
    expect(offerFirstTime(offered, 's1', 'Plan')).toBe(true)
    expect(offerFirstTime(offered, 's2', 'Explore')).toBe(true)
  })
})

describe('register 事件流', () => {
  test('skill.prompt：记 skill-prompt 行（缺来源字段记 -），文本原样直通', async ($, on) => {
    const { appends } = wire(on)
    const back = await $.skill.prompt(skillEvent({}))
    expect(back).toEqual({ text: '# commit guide' }) // 纯 observe：底层原样
    await flush()
    // 测试引擎会给驱动事件补 source（本例 built-in）——src= 如实记引擎给的值；
    // pluginName 引擎不补 → 记 -（对应旧版 Claude Code 无来源字段的运行时）
    expect(appends).toEqual([
      ['skill-prompt', 'sess-0001', '/work/app', 'commit', 'src=built-in', 'plugin=-'],
    ])
  })

  test('skill.prompt：裸名 + pluginName 来源 → 拼 plugin:skill 入账', async ($, on) => {
    const { appends } = wire(on)
    await $.skill.prompt(skillEvent({ source: 'plugin', pluginName: 'plugin-dev' }))
    await flush()
    expect(appends[0]?.[3]).toBe('plugin-dev:commit')
    expect(appends[0]?.[4]).toBe('src=plugin')
    expect(appends[0]?.[5]).toBe('plugin=plugin-dev')
  })

  test('agent.spawn：启动成功记 agent-spawn（含模型）；deny 不记', async ($, on) => {
    const spawnDeny = { deny: false }
    const { appends } = wire(on, 'sess-spawn', spawnDeny)
    const started = await $.agent.spawn(SPAWN({ subagentType: 'Explore' }))
    expect(started).toEqual({ model: 'claude-opus-5', agentId: 'agent-1' }) // 结果直通
    spawnDeny.deny = true // 底层改答拒绝启动
    const denied = await $.agent.spawn(SPAWN({ subagentType: 'Plan' }))
    expect(denied).toEqual({ deny: 'refused' })
    await flush()
    expect(appends).toEqual([
      ['agent-spawn', 'sess-spawn', '/work/app', 'Explore', 'model=claude-opus-5'],
    ])
  })

  test('turn.complete：usage 入账且子代理经映射归型；无 usage 的 turn 不记', async ($, on) => {
    const { appends } = wire(on)
    await $.agent.spawn(SPAWN({ subagentType: 'agile-dev:code-reviewer' })) // 建 agent-1 映射
    await $.turn.complete(TURN({ agentId: 'agent-1', usage: USAGE }))
    await $.turn.complete(TURN({ usage: USAGE })) // 主循环 turn
    await $.turn.complete(TURN({ agentId: 'agent-1', usage: undefined })) // 零响应：不落行
    await flush()
    expect(appends).toEqual([
      ['agent-spawn', 'sess-0001', '/work/app', 'agile-dev:code-reviewer', 'model=claude-opus-5'],
      [
        'turn',
        'sess-0001',
        '/work/app',
        'dur=5300',
        'in=1200',
        'out=340',
        'cache_r=45000',
        'cache_w=800',
        'model=claude-opus-5',
        'agent=agile-dev:code-reviewer',
      ],
      [
        'turn',
        'sess-0001',
        '/work/app',
        'dur=5300',
        'in=1200',
        'out=340',
        'cache_r=45000',
        'cache_w=800',
        'model=claude-opus-5',
        'agent=-',
      ],
    ])
  })

  test('agent.offer：同会话同类型去重，跨类型各记一次', async ($, on) => {
    const { appends } = wire(on, 'sess-offer')
    const OFFER = { description: '', source: 'plugin', provider: { plugin: 'engine', tier: 'core' } }
    await $.agent.offer({ agent: 'Explore', ...OFFER })
    await $.agent.offer({ agent: 'Explore', ...OFFER })
    await $.agent.offer({ agent: 'Plan', ...OFFER })
    await flush()
    expect(appends).toEqual([
      ['agent-offer', 'sess-offer', '/work/app', 'Explore', 'src=plugin'],
      ['agent-offer', 'sess-offer', '/work/app', 'Plan', 'src=plugin'],
    ])
  })

  test('append 走单写入口：python3 + 插件内 obs-capture.py --append', async ($, on) => {
    const { runs } = wire(on, 'sess-append')
    await $.skill.prompt(skillEvent({}))
    await flush()
    const argv = runs[0] ?? []
    expect(argv[0]).toBe('python3')
    expect(String(argv[1])).toContain('obs-capture.py')
    expect(argv[2]).toBe('--append')
  })
})

describe('/ainmm-report 快捷入口', () => {
  /** 面板渲染入参（形状同 CRG 测试的 PANE fixture；requestId = PANE_ID） */
  const PANE = {
    plugin: 'ainmm',
    component: 'Pane',
    surface: 'terminal',
    requestId: 'ainmm-observation',
    viewport: { columns: 160, rows: 40 },
    props: {
      title: 'ainmm 观测',
      isFocused: false,
      bodyColumns: 80,
      placement: 'dock',
      scroll: { offset: 0, bodyRows: 30 },
      view: {},
    },
  } as const
  const START = { surface: 'terminal' as const, isInteractive: true, cwd: '/work/app' }
  /** 命令输出块（/ainmm-report 返回的一行话是附着宿主；output 为引擎事件顶层字段） */
  const CMDOUT = {
    plugin: 'ainmm',
    component: 'CommandOutput',
    surface: 'terminal',
    requestId: 'cmd-out-1',
    viewport: { columns: 160, rows: 40 },
    props: { command: 'ainmm-report', bodyColumns: 80 },
    output: '观测面板已打开（侧栏）· 可视化报表 http://127.0.0.1:8741',
  } as const
  const RUN = {
    command: 'ainmm-report',
    args: '',
    origin: { kind: 'composer' as const },
    presentation: { isFullscreen: true, columns: 160 },
  }

  /** 渲染树可见文本（形状同 CRG 测试的 textOf） */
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

  test('fmtCompact：K/M 压缩与非法值兜底', () => {
    expect(fmtCompact(42)).toBe('42')
    expect(fmtCompact(1234)).toBe('1.2K')
    expect(fmtCompact(2500000)).toBe('2.5M')
    expect(fmtCompact(undefined)).toBe('0')
    expect(fmtCompact('nan')).toBe('0')
  })

  test('session.start 注册 ainmm-report 命令；命令开面板并渲染概览行', async ($, on) => {
    const { commands, paneOpens } = wire(on)
    await $.session.start(START)
    expect(commands).toContain('ainmm-report')

    await $.command.run(RUN)
    expect(paneOpens.at(-1)).toMatchObject({ id: 'ainmm-observation', focus: true })
    await flush() // 概览 query 是 fire-then-invalidate 异步链

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('观测台账')
    expect(text).toContain('5 会话')
    expect(text).toContain('skill 展开 7 次')
    expect(text).toContain('120.0K') // 120000
    expect(text).toContain(DASHBOARD_URL.replace('http://', ''))
  })

  test('[打开可视化面板] 点击：sh 起服+开浏览器，输出区反馈（显式点击才执行）', async ($, on) => {
    const { runs } = wire(on)
    await $.session.start(START)

    const ui = await $.ui.mount(PANE)
    await ui.press({ key: 'obs-open' })
    await flush()
    await ui.unmount()

    const launch = runs.find(r => r[0] === 'sh' && r[1] === '-c')
    expect(launch, '点击后走 sh -c 起服+开浏览器').toBeDefined()
    expect(String(launch?.[2])).toContain('nexusops-obs dashboard --no-open')
    expect(String(launch?.[2])).toContain(DASHBOARD_URL)

    const after = await $.ui.mount(PANE) // invalidate 后的新树：输出区有成功反馈
    expect(await after.find({ type: 'Text', text: /面板已打开/ })).toBeDefined()
    await after.unmount()
  })

  test('[停止] 点击：pkill 停服；没在跑也如实反馈', async ($, on) => {
    const { runs, sh } = wire(on)
    await $.session.start(START)

    const ui = await $.ui.mount(PANE)
    sh.stdout = 'STOPPED'
    await ui.press({ key: 'obs-stop' })
    await flush()
    await ui.unmount()

    const kill = runs.find(r => r[0] === 'sh' && String(r[2]).includes('pkill'))
    expect(kill, '点击后 pkill dashboard 进程').toBeDefined()
    const stopped = await $.ui.mount(PANE)
    expect(await stopped.find({ type: 'Text', text: '面板服务已停止' })).toBeDefined()
    await stopped.unmount()

    sh.stdout = 'NOT_RUNNING'
    const ui2 = await $.ui.mount(PANE)
    await ui2.press({ key: 'obs-stop' })
    await flush()
    await ui2.unmount()
    const idle = await $.ui.mount(PANE)
    expect(await idle.find({ type: 'Text', text: '面板服务本来就没在跑' })).toBeDefined()
    await idle.unmount()
  })

  test('对话窗附着：/ainmm-report 命令输出块现场附操作按钮（可操作消息块）', async ($, on) => {
    on('ui.render', () => ({ type: 'Text', props: {}, children: ['观测面板已打开（侧栏）· 可视化报表 http://127.0.0.1:8741'] })) // 原渲染底层
    wire(on)

    await $.session.start(START)

    const tree = await $.ui.render(CMDOUT)
    const text = textOf(tree)
    expect(text).toContain('观测面板已打开') // 原渲染保留
    expect(text).toContain('打开可视化面板') // 现场按钮：对话流内可操作
    expect(text).toContain('停止')
    expect(text).toContain('刷新概览')
  })

  test('CLI 未装（query 非 0 退出）：概览行给安装指引，不报错', async ($, on) => {
    const { stats } = wire(on)
    stats.code = 1
    stats.body = ''
    await $.session.start(START)

    await $.command.run(RUN)
    await flush()

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('pipx install')
    expect(text).toContain('打开可视化面板') // 按钮仍在（装好即可用）
  })
})
