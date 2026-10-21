import type { On } from 'claude-code'
import { describe, expect, test, tier } from 'claude-code/testing'

import {
  agentTypeOf,
  isEnabled,
  offerFirstTime,
  skillNameOf,
  skillSourceOf,
  turnPartsOf,
  APPEND_TIMEOUT_MS,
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
 */
function wire(on: On, sid = 'sess-0001', spawnDeny = { deny: false }) {
  const appends: string[][] = []
  const runs: string[][] = []
  on('session.id', () => ({ value: sid }))
  on('session.cwd', () => ({ value: '/work/app' }))
  on('process.run', (_$, e) => {
    const [program, script, flag, ...rest] = e.argv
    runs.push(e.argv)
    expect(e.init?.timeoutMs, 'append 带超时兜底').toBe(APPEND_TIMEOUT_MS)
    if (program === 'python3' && String(script).endsWith('obs-capture.py') && flag === '--append') {
      appends.push(rest)
      return { value: { exitCode: 0, stdout: '', stderr: '' } }
    }
    return { value: { exitCode: 1, stdout: '', stderr: '' } }
  })
  on('skill.prompt', (_$, e) => ({ text: e.text }))
  on('agent.offer', () => ({ isOffered: true }))
  on('agent.spawn', () =>
    spawnDeny.deny ? { deny: 'refused' } : { model: 'claude-opus-5', agentId: 'agent-1' },
  )
  on('turn.complete', () => ({ text: '' }))
  return { appends, runs }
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
