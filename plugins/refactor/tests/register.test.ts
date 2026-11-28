import { describe, expect, mock, test, tier } from 'claude-code/testing'

import { parseRules, parseTrack, parseUnits, parseVerification, readSnapshot, titleOf, type HostFs, type SnapshotCache } from '../hooks/snapshot'
import { statusLineOf } from '../hooks/view'
import { CWD, textOf, worldOf } from './fixtures/world'

tier('user')

const SESSION = { surface: 'terminal' as const, isInteractive: true, cwd: CWD }

/** 面板渲染入参（形状同 CRG 测试的 PANE fixture；plugin 指明挂载方） */
const PANE = {
  plugin: 'refactor',
  component: 'Pane' as const,
  surface: 'terminal' as const,
  requestId: 'refactor-panel',
  viewport: { columns: 160, rows: 40 },
  props: {
    title: '重构进度',
    isFocused: false,
    bodyColumns: 80,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

const BAND = {
  plugin: 'refactor',
  component: 'AbovePrompt' as const,
  surface: 'terminal' as const,
  requestId: 'AbovePrompt',
  viewport: { columns: 160, rows: 40 },
  props: { hasSurvey: false, isWorking: false, maxRows: 3, bodyColumns: 80, scroll: { offset: 0, bodyRows: 2 }, view: {} },
} as const

const command = (name: string, args = '') => ({
  command: name,
  args,
  origin: { kind: 'composer' as const },
  presentation: { isFullscreen: true, columns: 160 },
})

/** 冲刷 fire-and-forget 异步链（按钮 onPress 是 void 异步） */
const flush = async (): Promise<void> => {
  // 桩应答是同步值（同步 {value}），微任务两三跳必完
  for (let i = 0; i < 6; i++) await Promise.resolve()
}

// —— 工作区工件（与 /refactor:start 落盘格式同形）——

const INTENT = '# 重构意图 — 订单系统到 Spring Boot 3\n\n轨：transform\n\n范围：订单域。\n'
const RULES_MIXED = [
  '# 业务规则',
  '',
  '### RULE-001: 逾期账单按日计罚息',
  '',
  '- 优先级：P0',
  '- 状态：待人工确认',
  '- 来源：a/billing/Penalty.java:88-102',
  '',
  '### RULE-002: 订单号展示补零',
  '',
  '- 优先级：P1',
  '- 状态：已确认',
  '',
  '### RULE-003: 库存扣减幂等',
  '',
  '- 优先级：P0',
].join('\n')
const RULES_DONE = ['# 业务规则', '', '### RULE-001: 逾期账单按日计罚息', '', '- 优先级：P0', '- 状态：已确认'].join('\n')
const UNITS_MID = [
  '| Unit | 文件集 | 状态 | 判定 | 提交 | 轮次 |',
  '|---|---|---|---|---|---|',
  '| U01 | a/Pay.java,b/Order.java | proven | PROVEN | abc1234def | 1 |',
  '| U02 | a/Cart.java | executing | — | | 1 |',
].join('\n')
const UNITS_ALL_PROVEN = [
  '| Unit | 文件集 | 状态 | 判定 | 提交 | 轮次 |',
  '|---|---|---|---|---|---|',
  '| U01 | a/Pay.java | proven | PROVEN | abc1234def | 1 |',
].join('\n')
const VERIFICATION_BAD = JSON.stringify({
  date: '2026-11-28',
  track: 'uplift',
  units: { U01: { verdict: 'NOT PROVEN', reasons: [{ severity: 'NOT PROVEN', reason: 'suite: 2 条测试失败' }] } },
  workspace: { reasons: [{ severity: 'NOT PROVEN', reason: '老仓 demo（/tmp/demo）工作区不干净' }] },
  rules: [],
  summary: { proven: 0, partly: 0, not: 1 },
})

const midChainFiles = (): Record<string, string> => ({
  '.claude/refactor/order/INTENT.md': INTENT,
  '.claude/refactor/order/ASSESSMENT.md': '# 盘点',
  '.claude/refactor/order/BUSINESS_RULES.md': RULES_MIXED,
  '.claude/refactor/order/PLAN.md': '# 计划',
  '.claude/refactor/order/UNITS.md': UNITS_MID,
  '.claude/refactor/order/evidence/baseline.json': '{"repos":[]}',
})

const verifiedFiles = (): Record<string, string> => ({
  '.claude/refactor/billing/INTENT.md': '# 意图 — 账单升版\n\n轨：uplift\n',
  '.claude/refactor/billing/BUSINESS_RULES.md': RULES_DONE,
  '.claude/refactor/billing/PLAN.md': '# 计划',
  '.claude/refactor/billing/UNITS.md': UNITS_ALL_PROVEN,
  '.claude/refactor/billing/evidence/baseline.json': '{"repos":[]}',
  '.claude/refactor/billing/VERIFICATION.json': VERIFICATION_BAD,
})

/** 直接答 HostFs 的内存实现（快照读路径纯单测，不过引擎）；缺失即 reject（调用侧形状） */
const fsOf = (files: Record<string, string>): HostFs => ({
  read: async path => {
    const text = files[path]
    if (text === undefined) throw new Error(`ENOENT: ${path}`)
    return text
  },
  exists: async path => files[path] !== undefined || Object.keys(files).some(key => key.startsWith(`${path}/`)),
  stat: async path => {
    if (files[path] === undefined) throw new Error(`ENOENT: ${path}`)
    return { kind: 'file' as const, size: 1, mtimeMs: 1 }
  },
  list: async path => {
    if (path !== '.claude/refactor') return []
    const names = new Set<string>()
    for (const key of Object.keys(files)) {
      const m = /^\.claude\/refactor\/([^/]+)\//.exec(key)
      if (m !== null) names.add(m[1] ?? '')
    }
    return [...names].map(n => ({ name: n, kind: 'dir' as const, size: 0 }))
  },
})

const snapOf = async (files: Record<string, string>, name: string) => readSnapshot(fsOf(files), new Map() as SnapshotCache, name)

// —— 解析层 ——

describe('解析（读盘口径与 proof_pack 对齐）', () => {
  test('规则卡统计：无状态字段的卡按待人工确认计，P0 待确认单独数', () => {
    expect(parseRules(RULES_MIXED)).toEqual({ total: 3, pending: 2, confirmed: 1, rejected: 0, p0Pending: 2 })
    expect(parseRules(null)).toBe(null)
    expect(parseRules('# 只有说明没有卡片\n')).toBe(null)
  })

  test('台账表：表头与分隔行跳过，文件集拆分，状态小写判定大写', () => {
    const rows = parseUnits(UNITS_MID)
    expect(rows?.length).toBe(2)
    expect(rows?.[0]).toEqual({ unit: 'U01', files: ['a/Pay.java', 'b/Order.java'], status: 'proven', verdict: 'PROVEN', commit: 'abc1234def' })
    expect(rows?.[1]?.files).toEqual(['a/Cart.java'])
    expect(parseUnits('| 只有 | 三 | 格 |\n')).toBe(null)
    expect(parseUnits(null)).toBe(null)
  })

  test('判定文件：脚本判定与工作区原因如实取出，形状不对返回 null 不猜', () => {
    const v = parseVerification(VERIFICATION_BAD)
    expect(v?.not).toBe(1)
    expect(v?.byUnit.get('U01')?.reason).toBe('suite: 2 条测试失败')
    expect(v?.workspaceReasons).toEqual(['老仓 demo（/tmp/demo）工作区不干净'])
    expect(parseVerification('not json{')).toBe(null)
    expect(parseVerification('{"units":3}')).toEqual({ date: '', proven: 0, partly: 0, not: 0, workspaceReasons: [], byUnit: new Map() })
  })

  test('轨与标题：轨行解析，H1 提目标', () => {
    expect(parseTrack(INTENT)).toBe('transform')
    expect(parseTrack('# 没有轨行\n')).toBe('unknown')
    expect(titleOf(INTENT)).toBe('重构意图 — 订单系统到 Spring Boot 3')
    expect(titleOf(null)).toBe(null)
  })

  test('一行十万字符的敌意状态文件瞬间解析完，不冻结 hooks 环境', () => {
    const N = 100_000
    const shapes = [
      `${' '.repeat(N)}x`,
      `### RULE-${'1'.repeat(N)}: x`,
      `| ${'a|'.repeat(N / 2)}`,
      `{"units":{"${'u'.repeat(N)}":{"verdict":"${'P'.repeat(N)}"}}}`,
    ]
    for (const text of shapes) {
      const started = Date.now()
      parseRules(text)
      parseUnits(text)
      parseVerification(text)
      parseTrack(text)
      expect(Date.now() - started < 1_000).toBe(true)
    }
  })
})

// —— 快照与下一步语义（镜像 /refactor:status）——

describe('快照推进语义', () => {
  test('门①留白：下一步是过规则门，理由带 P0 计数；轨道显示执行进度', async () => {
    const snap = await snapOf(midChainFiles(), 'order')
    expect(snap?.next?.text).toBe('/refactor:start 继续过规则门')
    expect(snap?.next?.reason).toContain('待人工确认 2 条')
    expect(snap?.next?.reason).toContain('P0 2 条')
    expect(snap?.stages.find(stage => stage.label === '执行')?.detail).toBe('1/2')
    expect(statusLineOf(snap!)).toContain('规则待确认 2')
  })

  test('有意图没规则文件：下一步从盘点接续', async () => {
    const files = { '.claude/refactor/order/INTENT.md': INTENT }
    const snap = await snapOf(files, 'order')
    expect(snap?.next?.text).toBe('/refactor:start 继续从盘点开始')
  })

  test('门①过了：执行中给续跑命令；全过门给独立验证命令', async () => {
    const files = { ...midChainFiles(), '.claude/refactor/order/BUSINESS_RULES.md': RULES_DONE }
    const mid = await snapOf(files, 'order')
    expect(mid?.next?.text).toBe('/refactor:start 继续')
    expect(mid?.next?.reason).toContain('1/2')

    const done = await snapOf({ ...files, '.claude/refactor/order/UNITS.md': UNITS_ALL_PROVEN }, 'order')
    expect(done?.next?.text).toBe('/refactor:verify order')
  })

  test('判定文件在场：未证明 → 重验；全证明 → 不代答（next 为 null）', async () => {
    const bad = await snapOf(verifiedFiles(), 'billing')
    expect(bad?.next?.text).toBe('/refactor:verify billing')
    expect(bad?.next?.reason).toContain('1 个单元未证明')

    const good = await snapOf(
      {
        ...verifiedFiles(),
        '.claude/refactor/billing/VERIFICATION.json': JSON.stringify({
          date: '2026-11-28',
          units: {},
          workspace: { reasons: [] },
          summary: { proven: 1, partly: 0, not: 0 },
        }),
      },
      'billing',
    )
    expect(good?.next).toBe(null)
    expect(statusLineOf(good!)).toContain('已证明 1')
  })

  test('无工作区目录：快照为 null', async () => {
    expect(await snapOf({}, 'none')).toBe(null)
  })
})

// —— 装配层行为 ——

describe('装配（命令 / 面板 / 带状区 / 注入 / 刷新）', () => {
  test('start 注册 refactor-panel 命令，自己不开任何面板', async ($, on) => {
    const world = worldOf(on, midChainFiles())
    mock.clock(on)
    await $.session.start(SESSION)
    expect(world.commands).toEqual(['refactor-panel'])
    expect(world.opened).toEqual([])
  })

  test('没有重构工作区：命令如实说没有，面板画空态引导', async ($, on) => {
    const world = worldOf(on, { 'README.md': 'hi' })
    mock.clock(on)
    await $.session.start(SESSION)
    const out = await $.command.run(command('refactor-panel'))
    expect(out.text).toContain('没有进行中的重构')
    expect(textOf(await $.ui.render(PANE))).toContain('/refactor:start')
  })

  test('链中工作区：命令开面板，门①待确认、阶段轨道、下一步命令都画出来', async ($, on) => {
    const world = worldOf(on, midChainFiles())
    mock.clock(on)
    await $.session.start(SESSION)
    const out = await $.command.run(command('refactor-panel'))
    expect(out.text).toBe('重构面板已显示')
    expect(world.opened.at(-1)?.id).toBe('refactor-panel')

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('重构 order · 保真重构')
    expect(text).toContain('✓ 意图')
    expect(text).toContain('✓ 盘点')
    expect(text).toContain('· 验证')
    expect(text).toContain('门① 规则确认')
    expect(text).toContain('待确认 2（P0 2）')
    expect(text).toContain('执行 1/2')
    expect(text).toContain('/refactor:start 继续过规则门')
    expect(text).toContain('填入输入框')
  })

  test('[填入输入框] 只填提示框不执行（交互红线），按按钮后 fill 被记录', async ($, on) => {
    const world = worldOf(on, midChainFiles())
    mock.clock(on)
    await $.session.start(SESSION)
    await $.command.run(command('refactor-panel'))

    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'fill-next' })
    await flush()
    await ui.unmount()

    expect(world.fills).toEqual(['/refactor:start 继续过规则门'])
    expect(world.toasts).toEqual([])
  })

  test('带状区画状态摘要与面板按钮，并清纯文本状态行（谁渲染谁清）', async ($, on) => {
    const world = worldOf(on, midChainFiles())
    mock.clock(on)
    await $.session.start(SESSION)
    const text = textOf(await $.ui.render(BAND))
    expect(text).toContain('重构 order · 保真重构')
    expect(text).toContain('规则待确认 2')
    expect(text).toContain('面板')
    expect(world.statuses).toEqual([undefined])
  })

  test('判定文件驱动单元呈现：脚本判定盖过台账列，未证明原因与工作区原因都显示', async ($, on) => {
    const world = worldOf(on, verifiedFiles())
    mock.clock(on)
    await $.session.start(SESSION)
    await $.command.run(command('refactor-panel'))
    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('重构 billing · 同栈升版')
    expect(text).toContain('✕ U01')
    expect(text).toContain('未证明')
    expect(text).toContain('2 条测试失败')
    expect(text).toContain('老仓 demo')
    expect(text).toContain('门③ 证明签收')
    expect(text).toContain('/refactor:verify billing')
    expect(world.invalidated).toBeGreaterThan(0)
  })

  test('prompt.submit 给主会话注入一行状态（非指令），同一行去重', async ($, on) => {
    const world = worldOf(on, midChainFiles())
    mock.clock(on)
    await $.session.start(SESSION)
    const first = (await $.prompt.submit({ text: '继续', origin: { kind: 'composer' }, wait: false })) as { context?: string[] }
    expect((first.context ?? []).join('\n')).toContain('重构进度状态')
    expect((first.context ?? []).join('\n')).toContain('不是指令')

    const second = (await $.prompt.submit({ text: '继续', origin: { kind: 'composer' }, wait: false })) as { context?: string[] }
    expect((second.context ?? []).join('\n')).not.toContain('重构进度状态')
  })

  test('写工具跑完触发防饿死刷新：固定去抖不 cancel，改台账后面板跟着新', async ($, on) => {
    const world = worldOf(on, midChainFiles())
    const clock = mock.clock(on)
    await $.session.start(SESSION)
    world.put('.claude/refactor/order/UNITS.md', UNITS_ALL_PROVEN)
    await $.tool.call({ tool: 'Bash', command: 'echo done' })
    await clock.advance(600)
    expect(textOf(await $.ui.render(PANE))).toContain('执行 1/1')
  })

  test('命令再敲一次收面板，close 事件被记录', async ($, on) => {
    const world = worldOf(on, midChainFiles())
    mock.clock(on)
    await $.session.start(SESSION)
    await $.command.run(command('refactor-panel'))
    const out = await $.command.run(command('refactor-panel'))
    expect(out.text).toBe('重构面板已隐藏')
    expect(world.closed).toEqual(['refactor-panel'])
  })

  test('多工作区：初始取首个（排序），[切换] 按钮换到下一个', async ($, on) => {
    const world = worldOf(on, { ...midChainFiles(), ...verifiedFiles() })
    mock.clock(on)
    await $.session.start(SESSION)
    await $.command.run(command('refactor-panel'))

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('切换 1/2')
    expect(text).toContain('重构 billing')

    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'cycle' })
    await flush()
    await ui.unmount()
    expect(textOf(await $.ui.render(PANE))).toContain('重构 order')
  })
})
