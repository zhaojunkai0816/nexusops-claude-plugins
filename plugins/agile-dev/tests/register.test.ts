import { describe, expect, mock, test, tier } from 'claude-code/testing'

import { entryOf, newTimeline, noteEntry, noteSpawn, noteTurn, shortTok, tokensOf, usageOf } from '../hooks/timeline'
import { discoverDeliveries, listDeliveryRows, parseIntents, parseSummaryVerdicts, parseTasks, readDelivery, verdictWordOf, type HostFs, type SnapshotCache } from '../hooks/snapshot'
import { statusLineOf } from '../hooks/view'
import { CWD, textOf, worldOf } from './fixtures/world'

tier('user')

const SESSION = { surface: 'terminal' as const, isInteractive: true, cwd: CWD }

const PANE = {
  plugin: 'agile-dev',
  component: 'Pane' as const,
  surface: 'terminal' as const,
  requestId: 'agile-panel',
  viewport: { columns: 160, rows: 40 },
  props: {
    title: '交付指挥台',
    isFocused: false,
    bodyColumns: 80,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

const BAND = {
  plugin: 'agile-dev',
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

/** 冲刷 fire-and-forget 异步链（按钮 onPress 是 void 异步；桩应答是同步值，微任务两三跳必完） */
const flush = async (): Promise<void> => {
  for (let i = 0; i < 6; i++) await Promise.resolve()
}

// —— 交付工件（与 delivery-workspace.md 落盘格式同形）——

const INTENT = [
  '---',
  'title: 订单导出功能',
  'status: active',
  'epic: epic-order',
  'feature: feature-order-export',
  'risk: medium',
  'task: spec-20261128',
  'refs:',
  '  story: docs/requirements/story-1.md',
  '---',
  '',
  '目标：导出 CSV。',
].join('\n')
const TASKS_MID = [
  '| 单元 | 名称 | 状态 | 提交 sha | 门控(spec·quality·test) | 证据路径 | 返工轮次 | 隔离 | 会话 | 备注 |',
  '|---|---|---|---|---|---|---|---|---|---|',
  '| u01 | 导出服务 | done | aa11bb22cc | PASS / PASS / PASS | attachments/u01 | 0 | 串行 | 主 | 先行波 |',
  '| u02 | CSV 模板 | wip | | | | 1 | 串行 | 主 | 依赖 u01 |',
  '| u03 | 前端按钮 | blocked | | FAIL(样式不符) | | 2 | worktree | wt-1 | UI 面 |',
].join('\n')
const TASKS_DONE = TASKS_MID.split('\n').map(line =>
  line.startsWith('| u02') ? '| u02 | CSV 模板 | done | dd44ee55ff | PASS / PASS / PASS | attachments/u02 | 1 | 串行 | 主 | ' : line.startsWith('| u03') ? '| u03 | 前端按钮 | done | ee55ff66aa | PASS / PASS / PASS | attachments/u03 | 2 | worktree | wt-1 | ' : line,
).join('\n')
const SUMMARY_BAD = [
  '# 交付汇总 — 订单导出',
  '',
  '- 产品评审：CONDITIONAL_PASS（阻断 0，建议 2）',
  '- 合规评审：PASS（不符合项 0）',
  '- 代码审查：block（important 1：导出未限流）',
  '- QA 验收：FAIL（用例 12 / 通过 9 / 失败 3）',
].join('\n')
const SUMMARY_OK = [
  '# 交付汇总 — 订单导出',
  '',
  '- 产品评审：PASS',
  '- 合规评审：PASS（不符合项 0）',
  '- 代码审查：PASS（important 0）',
  '- QA 验收：PASS（用例 12 / 通过 12 / 失败 0）',
].join('\n')

const midDelivery = (): Record<string, string> => ({
  '.claude/delivery/20261128120000-order-export/INTENT.md': INTENT,
  '.claude/delivery/20261128120000-order-export/PLAN.md': '# 计划',
  '.claude/delivery/20261128120000-order-export/TASKS.md': TASKS_MID,
  '.claude/delivery/20261128120000-order-export/SUMMARY.md': SUMMARY_BAD,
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
    if (path !== '.claude/delivery') return []
    const names = new Set<string>()
    for (const key of Object.keys(files)) {
      const m = /^\.claude\/delivery\/([^/]+)\//.exec(key)
      if (m !== null) names.add(m[1] ?? '')
    }
    return [...names].map(n => ({ name: n, kind: 'dir' as const, size: 0 }))
  },
})

const snapOf = async (files: Record<string, string>, id: string) => readDelivery(fsOf(files), new Map() as SnapshotCache, id)

// —— 解析层 ——

describe('解析（读盘口径与 delivery-workspace 同形）', () => {
  test('INTENT frontmatter：title/status/risk 取出，非法 status 记 null', () => {
    const meta = parseIntents(INTENT)
    expect(meta.title).toBe('订单导出功能')
    expect(meta.status).toBe('active')
    expect(meta.risk).toBe('medium')
    expect(meta.feature).toBe('feature-order-export')
    expect(parseIntents('---\nstatus: 已完成\n---\n').status).toBe(null)
    expect(parseIntents(null).status).toBe(null)
  })

  test('TASKS 表：列按表头关键字定位（列序漂移不炸），状态小写', () => {
    const rows = parseTasks(TASKS_MID)
    expect(rows?.length).toBe(3)
    expect(rows?.[0]).toEqual({ unit: 'u01', name: '导出服务', status: 'done', commit: 'aa11bb22cc', gates: 'PASS / PASS / PASS', rounds: '0' })
    expect(rows?.[2]?.status).toBe('blocked')
    expect(rows?.[2]?.gates).toContain('FAIL')
    expect(rows?.[2]?.rounds).toBe('2')
    expect(rows?.[0]?.rounds).toBe('0')
    // 列序漂移：状态列在别处也能定位
    const drifted = '| 名称 | 门控 | 单元 | 提交 sha | 状态 |\n|---|---|---|---|---|\n| 导出 | PASS | u09 | sha1 | done |'
    const dr = parseTasks(drifted)
    expect(dr?.[0]?.unit).toBe('u09')
    expect(dr?.[0]?.status).toBe('done')
    expect(parseTasks(null)).toBe(null)
    expect(parseTasks('| 没有单元列 | x |\n')).toBe(null)
  })

  test('SUMMARY verdict：白名单词 + 门关键词同行才收；不认的词不猜', () => {
    const lines = parseSummaryVerdicts(SUMMARY_BAD)
    expect(lines.length).toBeGreaterThanOrEqual(3)
    expect(lines[0]).toEqual({ gate: '产品', verdict: 'CONDITIONAL_PASS' })
    expect(lines.find(l => l.gate === '代码')).toEqual({ gate: '代码', verdict: 'block' })
    expect(lines.find(l => l.gate === 'QA')).toEqual({ gate: 'QA', verdict: 'FAIL' })
    expect(verdictWordOf('ok PASS')).toBe('PASS')
    expect(verdictWordOf('PASSED')).toBe(null) // 词边界：PASSED 不是 PASS
    expect(parseSummaryVerdicts('# 只有说明\n')).toEqual([])
  })

  test('一行十万字符的敌意状态文件瞬间解析完，不冻结 hooks 环境', () => {
    const N = 100_000
    const shapes = [
      `${' '.repeat(N)}x`,
      `| ${'a|'.repeat(N / 2)}`,
      `---\ntitle: ${'t'.repeat(N)}\n---`,
      `- 产品评审：${'P'.repeat(N)}`,
    ]
    for (const text of shapes) {
      const started = Date.now()
      parseIntents(text)
      parseTasks(text)
      parseSummaryVerdicts(text)
      verdictWordOf(text)
      expect(Date.now() - started < 1_000).toBe(true)
    }
  })
})

// —— 快照推进语义 ——

describe('快照推进语义', () => {
  test('门未过：下一步是续跑返工，理由列出门；阶段轨道带单元计数', async () => {
    const snap = await snapOf(midDelivery(), '20261128120000-order-export')
    expect(snap?.next?.text).toBe('/agile-dev:director 继续 20261128120000-order-export')
    expect(snap?.next?.reason).toContain('门未过')
    expect(snap?.stages.find(stage => stage.label === '执行')?.detail).toBe('1/3')
    const verdicts = snap?.verdicts ?? []
    expect(verdicts.some(v => v.verdict === 'block')).toBe(true)
  })

  test('全过门 + 全完成：不代答（next 为 null）', async () => {
    const files = {
      '.claude/delivery/20261128120000-order-export/INTENT.md': INTENT,
      '.claude/delivery/20261128120000-order-export/PLAN.md': '# 计划',
      '.claude/delivery/20261128120000-order-export/TASKS.md': TASKS_DONE,
      '.claude/delivery/20261128120000-order-export/SUMMARY.md': SUMMARY_OK,
    }
    const snap = await snapOf(files, '20261128120000-order-export')
    expect(snap?.next).toBe(null)
  })

  test('status done：不代答', async () => {
    const files = { '.claude/delivery/x/INTENT.md': '---\ntitle: t\nstatus: done\n---\n' }
    const snap = await snapOf(files, 'x')
    expect(snap?.next).toBe(null)
  })

  test('无交付目录：快照 null；discoverDeliveries 时间序', async () => {
    expect(await snapOf({}, 'none')).toBe(null)
    const ids = await discoverDeliveries(fsOf(midDelivery()))
    expect(ids).toEqual(['20261128120000-order-export'])
  })

  test('状态行：交付态与链活跃态两形', () => {
    const tl = newTimeline()
    expect(statusLineOf(null, tl, 1000)).toBe(undefined)
    noteEntry(tl, 'director', 1000)
    noteSpawn(tl, 'a1', 'agile-dev:code-reviewer', 1000)
    const line = statusLineOf(null, tl, 61_000)
    expect(line).toContain('交付 director')
    expect(line).toContain('角色 1 活跃')
  })
})

// —— 时间线 ——

describe('时间线（会话内存，不落台账）', () => {
  test('spawn 建行、turn 归型记完成、主循环 token 不进角色', () => {
    const tl = newTimeline()
    noteSpawn(tl, 'a1', 'agile-dev:code-reviewer', 100)
    noteSpawn(tl, 'a2', 'java-developer', 200)
    noteTurn(tl, 'a1', usageOf({ input_tokens: 1200, output_tokens: 300 }), 300)
    noteTurn(tl, null, usageOf({ input_tokens: 5000, output_tokens: 900 }), 400)
    expect(tl.agents.get('a1')?.role).toBe('code-reviewer')
    expect(tl.agents.get('a1')?.isDone).toBe(true)
    expect(tl.agents.get('a2')?.isDone).toBe(false)
    expect(tokensOf(tl)).toEqual({ inTok: 6200, outTok: 1200 })
    expect(shortTok(6200)).toBe('6.2k')
    expect(usageOf('bad')).toEqual({ inputTokens: 0, outputTokens: 0 })
  })

  test('重载窗口的 turn（spawn 没观察到）按 agentId 建行、类型 unknown', () => {
    const tl = newTimeline()
    noteTurn(tl, 'zz9', usageOf({ input_tokens: 10, output_tokens: 2 }), 100)
    expect(tl.agents.get('zz9')?.role).toBe('unknown')
    expect(tl.agents.get('zz9')?.isDone).toBe(true)
  })

  test('入口锚点：/agile-dev:director 与 /director 都命中，别的命令不误触', () => {
    expect(entryOf('跑一下 /agile-dev:director 做导出')).toBe('director')
    expect(entryOf('/design 一个登录页')).toBe('design')
    expect(entryOf('普通聊天 /quick 修复')).toBe('quick')
    expect(entryOf('/crg 打开面板')).toBe(null)
  })
})

// —— 装配层行为 ——

describe('装配（命令 / 面板 / 带状区 / 注入 / 时间线 / 刷新）', () => {
  test('start 注册 agile-panel 命令，自己不开任何面板', async ($, on) => {
    const world = worldOf(on, midDelivery())
    mock.clock(on)
    await $.session.start(SESSION)
    expect(world.commands).toEqual(['agile-panel'])
    expect(world.opened).toEqual([])
  })

  test('没有交付卡：命令如实说没有，面板画空态引导', async ($, on) => {
    const world = worldOf(on, { 'README.md': 'hi' })
    mock.clock(on)
    await $.session.start(SESSION)
    const out = await $.command.run(command('agile-panel'))
    expect(out.text).toContain('没有交付卡')
    expect(textOf(await $.ui.render(PANE))).toContain('/agile-dev:director')
  })

  test('交付卡在场：命令开面板，门结论人话、单元进度、下一步命令都画出来', async ($, on) => {
    const world = worldOf(on, midDelivery())
    mock.clock(on)
    await $.session.start(SESSION)
    const out = await $.command.run(command('agile-panel'))
    expect(out.text).toBe('交付指挥台已显示')
    expect(world.opened.at(-1)?.id).toBe('agile-panel')

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('订单导出功能')
    expect(text).toContain('进行中')
    expect(text).toContain('✓ 意图')
    expect(text).toContain('各门结论')
    expect(text).toContain('有条件通过')
    expect(text).toContain('已阻止')
    expect(text).toContain('单元 1/3')
    expect(text).toContain('u02')
    expect(text).toContain('/agile-dev:director 继续 20261128120000-order-export')
    expect(text).toContain('填入输入框')
  })

  test('[填入输入框] 只填提示框不执行（交互红线）', async ($, on) => {
    const world = worldOf(on, midDelivery())
    mock.clock(on)
    await $.session.start(SESSION)
    await $.command.run(command('agile-panel'))
    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'fill-next' })
    await flush()
    await ui.unmount()
    expect(world.fills).toEqual(['/agile-dev:director 继续 20261128120000-order-export'])
    expect(world.toasts).toEqual([])
  })

  test('带状区画交付状态与面板按钮，并清纯文本状态行（谁渲染谁清）', async ($, on) => {
    const world = worldOf(on, midDelivery())
    mock.clock(on)
    await $.session.start(SESSION)
    const text = textOf(await $.ui.render(BAND))
    expect(text).toContain('订单导出功能')
    expect(text).toContain('单元 1/3')
    expect(text).toContain('面板')
    expect(world.statuses).toEqual([undefined])
  })

  test('链锚点 + 角色时间线：spawn/turn 后面板画会话行', async ($, on) => {
    const world = worldOf(on, midDelivery())
    mock.clock(on)
    await $.session.start(SESSION)
    await $.prompt.submit({ text: '/agile-dev:director 继续导出', origin: { kind: 'composer' }, wait: false })
    const spawned = (await $.agent.spawn({
      subagentType: 'agile-dev:code-reviewer',
      prompt: '审',
      tool_use_id: 't1',
      description: '审单元',
      provider: { plugin: 'agile-dev', tier: 'user' },
      parentModel: 'test-model',
      isReadOnly: true,
      cwd: CWD,
      isolation: 'none',
      todos: [],
    } as never)) as { agentId?: string }
    const agentId = spawned.agentId
    expect(world.spawns[0]?.subagentType).toBe('agile-dev:code-reviewer')
    await $.turn.complete({ answer: 'ok', agentId, durationMs: 1200, isAborted: false, turnId: 't-1', reason: 'answer', usage: { input_tokens: 800, output_tokens: 200, cache_read_input_tokens: 0, cache_creation_input_tokens: 0, model: 'x' } })
    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('入口 director')
    expect(text).toContain('✓ code-reviewer')
    expect(text).toContain('tok 800/200')
  })

  test('prompt.submit 注入一行交付状态（非指令），同一行去重', async ($, on) => {
    const world = worldOf(on, midDelivery())
    mock.clock(on)
    await $.session.start(SESSION)
    const first = (await $.prompt.submit({ text: '继续', origin: { kind: 'composer' }, wait: false })) as { context?: string[] }
    expect((first.context ?? []).join('\n')).toContain('交付状态')
    expect((first.context ?? []).join('\n')).toContain('不是指令')
    const second = (await $.prompt.submit({ text: '继续', origin: { kind: 'composer' }, wait: false })) as { context?: string[] }
    expect((second.context ?? []).join('\n')).not.toContain('交付状态')
  })

  test('写工具跑完触发防饿死刷新：改台账后面板跟着新', async ($, on) => {
    const world = worldOf(on, midDelivery())
    const clock = mock.clock(on)
    await $.session.start(SESSION)
    world.put('.claude/delivery/20261128120000-order-export/TASKS.md', TASKS_DONE)
    await $.tool.call({ tool: 'Write', file_path: '/work/x', content: 'y' })
    await clock.advance(600)
    expect(textOf(await $.ui.render(PANE))).toContain('单元 3/3')
  })

  test('命令再敲一次收面板，close 事件被记录', async ($, on) => {
    const world = worldOf(on, midDelivery())
    mock.clock(on)
    await $.session.start(SESSION)
    await $.command.run(command('agile-panel'))
    const out = await $.command.run(command('agile-panel'))
    expect(out.text).toBe('交付指挥台已隐藏')
    expect(world.closed).toEqual(['agile-panel'])
  })

  test('总览：多卡时面板列出全部交付（标题·状态·单元进度），当前卡 ▸', async ($, on) => {
    const files = { ...midDelivery(), '.claude/delivery/20261129090000-hotfix/INTENT.md': '---\ntitle: 紧急修复\nstatus: done\n---\n' }
    const world = worldOf(on, files)
    mock.clock(on)
    await $.session.start(SESSION)
    await $.command.run(command('agile-panel'))
    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('全部交付 2 张')
    expect(text).toContain('▸ 紧急修复 · 已完成')
    expect(text).toContain('订单导出功能 · 进行中 · 1/3')

    // 点总览行跳卡
    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'pick-20261128120000-order-export' })
    await flush()
    await ui.unmount()
    expect(textOf(await $.ui.render(PANE))).toContain('✓ 意图')
  })

  test('/agile-panel <交付id> 直达该卡', async ($, on) => {
    const files = { ...midDelivery(), '.claude/delivery/20261129090000-hotfix/INTENT.md': '---\ntitle: 紧急修复\nstatus: active\n---\n' }
    const world = worldOf(on, files)
    mock.clock(on)
    await $.session.start(SESSION)
    await $.command.run(command('agile-panel', '20261128120000-order-export'))
    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('交付 订单导出功能')
    expect(text).toContain('▸ 订单导出功能')
    expect(text).toContain('○ 紧急修复') // 总览区仍列全部
  })

  test('多交付：初始取最新（时间序），[切换] 按钮换到上一个', async ($, on) => {
    const files = { ...midDelivery(), '.claude/delivery/20261129090000-hotfix/INTENT.md': '---\ntitle: 紧急修复\nstatus: active\n---\n' }
    const world = worldOf(on, files)
    mock.clock(on)
    await $.session.start(SESSION)
    await $.command.run(command('agile-panel'))
    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('切换 2/2')
    expect(text).toContain('紧急修复')

    const ui = await $.ui.mount({ ...PANE })
    await ui.press({ key: 'cycle' })
    await flush()
    await ui.unmount()
    expect(textOf(await $.ui.render(PANE))).toContain('订单导出功能')
  })
})
