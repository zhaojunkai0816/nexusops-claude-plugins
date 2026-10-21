import type { On } from 'claude-code'
import { describe, expect, mock, test, tier } from 'claude-code/testing'

import {
  CHECK_INTERVAL_MS,
  CONFIG_PATH,
  FIRST_DELAY_MS,
  REFRESH_DELAY_MS,
  graphMetaOf,
  staleNoteOf,
  movesHead,
  relativeOf,
  rowTextsOf,
  sortRows,
  summaryParts,
  statusLineOf,
  tailLinesOf,
  targetsOf,
  type Config,
  type RepoView,
} from '../hooks/register'

tier('user')

/** 冲刷 fire-and-forget 异步链（按钮 onPress 是 void 异步） */
const flush = async () => {
  for (let i = 0; i < 5; i++) await new Promise<void>(resolve => setTimeout(resolve, 0))
}

const MULTI_YAML = [
  'enabled: true',
  'mode: multi',
  'workspace_root: /work',
  'repos:',
  '  - repo-a',
  '  - repo-b',
].join('\n')

const configOf = (over: Partial<Config>): Config => ({
  mode: 'single',
  workspace_root: '',
  repo_root: '/work/app',
  repos: [],
  auto_update: true,
  ...over,
})

/** 每个仓库的可变状态：测试里模拟提交/更新直接改这里（debug.test.ts 复用） */
export type RepoState = {
  /** 当前 HEAD（rev-parse 的回答 + 自动更新重试护栏的判据；假 sha 用十六进制） */
  head: string
  /** 图谱所在 commit；null = 未建图（status 输出无 Built at commit） */
  graphAt: string | null
  /** status 输出的 Built on branch */
  branch: string
  /** rev-list --count 的回答；'diverged' = 图谱 commit 不可达（exit 128） */
  behind: number | 'diverged'
  /** update 成功是否把图谱追到 head */
  updateHeals: boolean
  /** update 是否失败（CLI 报错） */
  updateFails?: boolean
}

export const repo = (over: Partial<RepoState> = {}): RepoState => ({
  head: 'aaaa11111111',
  graphAt: '575803b27589',
  branch: 'dev',
  behind: 3,
  updateHeals: true,
  ...over,
})

const statusOut = (st: RepoState) =>
  st.graphAt === null
    ? 'Nodes: 0\nEdges: 0\nFiles: 0\n'
    : [
        'Nodes: 90',
        'Edges: 972',
        'Last updated: 2026-10-21T12:00:00',
        `Built on branch: ${st.branch}`,
        `Built at commit: ${st.graphAt}`,
      ].join('\n')

const ok = (stdout: string) => ({ value: { exitCode: 0, stdout, stderr: '' } })
const fail = () => ({ value: { exitCode: 1, stdout: '', stderr: '' } })

/** 面板渲染入参（形状同官方 diff mod 测试的 PANE fixture；plugin 指明挂载方） */
const PANE = {
  plugin: 'code-review-graph',
  component: 'Pane',
  surface: 'terminal',
  requestId: 'crg-graph',
  viewport: { columns: 160, rows: 40 },
  props: {
    title: 'code-review-graph 图谱状态',
    isFocused: false,
    bodyColumns: 80,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

/** 带状区渲染入参（AbovePrompt 单一实例） */
const BAND = {
  plugin: 'code-review-graph',
  component: 'AbovePrompt',
  surface: 'terminal',
  requestId: 'AbovePrompt',
  viewport: { columns: 160, rows: 40 },
  props: { hasSurvey: false, isWorking: false, maxRows: 3, bodyColumns: 80, scroll: { offset: 0 }, view: {} },
} as const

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

/** 接一个模拟会话：fs/process/ui/store/command 全打桩，repos 是仓库状态，返回记录器 */
export function wire(
  on: On,
  config: Config,
  repos: Record<string, RepoState>,
  pythonOk: () => boolean = () => true,
  fs: {
    list: (path: string) => { name: string; kind: 'dir' | 'file' }[]
    exists: (path: string) => boolean
  } = { list: () => [], exists: () => false },
  /** update 桩应答前的挂起点（护栏测试把第一次手动操作挂住在跑状态） */
  pauseUpdate: () => Promise<void> = () => Promise.resolve(),
) {
  const updates: { repo: string; base: string }[] = []
  const statuses: (string | undefined)[] = []
  const paneOpens: { id: string; focus?: boolean }[] = []
  const storeSets: { key: string; value: unknown }[] = []
  const toasts: string[] = []
  const runs: string[][] = [] // code-review-graph register/build 调用（交互操作断言用）
  const flag = (argv: readonly string[], name: string): string => argv[argv.indexOf(name) + 1] ?? ''
  const cfg: Config = { ...config, repos: [...config.repos] } // 可变副本：接入追加后 refresh 能带上

  on('session.start', (_$, e) => ({ cwd: e.cwd })) // 测试环境无引擎实现，底层自答
  on('tool.call', () => ({ result: 'ran' })) // tool.call 底层自答（须在首调 $ 前注册）
  on('command.register', () => ({ value: undefined }))
  on('command.run', () => ({ text: '' }))
  on('store.get', () => ({ value: undefined }))
  on('store.set', (_$, e) => {
    storeSets.push({ key: e.key, value: e.value })
    return { value: undefined }
  })
  on('ui.open', (_$, e) => {
    paneOpens.push({ id: e.id, focus: e.focus })
    return { value: { isPlaced: true } }
  })
  on('ui.invalidate', () => ({ value: undefined }))
  on('ui.toast', (_$, e) => {
    toasts.push(e.text)
    return { value: undefined }
  })
  on('fs.list', (_$, e) => ({ value: fs.list(e.path) }))
  on('fs.exists', (_$, e) => ({ value: fs.exists(e.path) }))

  on('process.run', async (_$, e) => {
    const [program, sub] = e.argv
    if (program === 'python3') {
      if (String(e.argv[2]).includes('safe_dump')) {
        // 接入的配置追加：真实改 cfg.repos（下次 refresh 的解析桩会带上）
        const name = e.argv[4] ?? ''
        if (name !== '' && !cfg.repos.includes(name)) cfg.repos.push(name)
        return ok('')
      }
      return e.argv[3] === CONFIG_PATH ? (pythonOk() ? ok(JSON.stringify(cfg)) : fail()) : fail()
    }
    if (program === 'code-review-graph' && sub === 'status') {
      const st = repos[flag(e.argv, '--repo')]
      return st ? ok(statusOut(st)) : fail()
    }
    if (program === 'code-review-graph' && sub === 'update') {
      await pauseUpdate()
      const name = flag(e.argv, '--repo')
      const st = repos[name]
      updates.push({ repo: name, base: flag(e.argv, '--base') ?? '' })
      if (st && !st.updateFails && st.updateHeals) {
        st.graphAt = st.head
        if (st.behind !== 'diverged') st.behind = 0
      }
      return st?.updateFails ? { value: { exitCode: 1, stdout: '', stderr: 'boom' } } : ok('Incremental: 3 files updated')
    }
    if (program === 'code-review-graph' && sub === 'register') {
      runs.push(e.argv)
      return ok('Registered')
    }
    if (program === 'code-review-graph' && sub === 'build') {
      // 全量 build：建出/重建图谱（未建 → 新鲜；变基 → 重建到 head）
      const name = flag(e.argv, '--repo')
      const st = repos[name]
      runs.push(e.argv)
      if (st) {
        st.graphAt = st.head
        st.behind = 0
      }
      return ok(Array.from({ length: 15 }, (_, i) => `built line ${i + 1}`).join('\n'))
    }
    if (program === 'git' && e.argv.includes('rev-list')) {
      const st = repos[flag(e.argv, '-C')]
      if (st?.behind === 'diverged')
        return { value: { exitCode: 128, stdout: '', stderr: 'fatal: bad revision' } }
      return ok(`${st?.behind ?? 0}\n`)
    }
    if (program === 'git' && e.argv.includes('rev-parse')) return ok(`${repos[flag(e.argv, '-C')]?.head ?? ''}\n`)
    return fail()
  })
  on('ui.status', (_$, e) => {
    statuses.push(e.text)
    return { value: undefined }
  })
  return {
    updates,
    statuses,
    paneOpens,
    storeSets,
    toasts,
    runs,
  }
}

const START = { surface: 'terminal' as const, isInteractive: true, cwd: '/work' }
const RUN = { command: 'crg', args: '', origin: { kind: 'composer' as const }, presentation: { isFullscreen: true, columns: 160 } }

const view = (over: Partial<RepoView>): RepoView => ({
  name: 'app',
  repo: '/work/app',
  behind: 3,
  ...over,
})

describe('register', () => {
  test('graphMetaOf：取 commit/branch/updated；空图/报错输出返回 undefined', () => {
    expect(graphMetaOf(statusOut(repo({})))).toEqual({
      commit: '575803b27589',
      branch: 'dev',
      updated: '2026-10-21T12:00:00',
    })
    expect(graphMetaOf('Nodes: 0\nEdges: 0\n')).toBe(undefined)
    expect(graphMetaOf('')).toBe(undefined)
    expect(graphMetaOf('usage: code-review-graph status')).toBe(undefined)
  })

  test('movesHead：移动 HEAD 的 git 操作才触发；查询类/非 git 不触发', () => {
    expect(movesHead('git commit -m x')).toBe(true)
    expect(movesHead('cd /work && git pull --rebase')).toBe(true)
    expect(movesHead('git rebase main')).toBe(true)
    expect(movesHead('git checkout -b feat')).toBe(true)
    expect(movesHead('git reset --hard HEAD~1')).toBe(true)
    expect(movesHead('git status')).toBe(false)
    expect(movesHead('git log --oneline -5')).toBe(false)
    expect(movesHead('npm test')).toBe(false)
  })

  test('targetsOf：single 取 repo_root；multi 拼 workspace_root/<name>；未知 mode 为空', () => {
    expect(targetsOf(configOf({ repo_root: '/work/app/' }))).toEqual(['/work/app'])
    expect(
      targetsOf(configOf({ mode: 'multi', workspace_root: '/work/', repos: ['repo-a', 'repo-b'] })),
    ).toEqual(['/work/repo-a', '/work/repo-b'])
    expect(targetsOf(configOf({ mode: 'multi', workspace_root: '', repos: ['repo-a'] }))).toEqual([])
    expect(targetsOf(configOf({ mode: 'weird' }))).toEqual([])
  })

  test('statusLineOf：落后三模式；健康常亮；多仓计数；未建图给接入指引；未配置清行', () => {
    expect(statusLineOf([], undefined, false)).toBe(undefined)
    const stale = [view({ behind: 3 })]
    expect(statusLineOf(stale, 'manual', true)).toMatch('图谱落后 3 commits · 更新: /code-review-graph:update')
    expect(statusLineOf(stale, 'updating', true)).toBe('图谱落后 3 commits · 自动更新中')
    expect(statusLineOf(stale, 'fallback', true)).toBe('图谱落后 3 commits · 自动更新未追平，手动: /code-review-graph:update')
    expect(statusLineOf([view({ behind: 'diverged' })], 'fallback', true)).toBe(
      '图谱在旧提交（已变基） · 自动更新未追平，手动: /code-review-graph:update',
    )
    expect(statusLineOf([view({ behind: 0 })], undefined, true)).toBe('图谱新鲜')
    expect(
      statusLineOf(
        [view({ name: 'a', behind: 0 }), view({ name: 'b', behind: 0 }), view({ name: 'c', behind: 'unbuilt' })],
        undefined,
        true,
      ),
    ).toBe('图谱新鲜 2/3')
    expect(statusLineOf([view({ behind: 'unbuilt' })], undefined, true)).toBe(
      '图谱未建 · 接入: /code-review-graph:setup',
    )
  })

  test('rowTextsOf：健康单行收起（图标+名+详情）；问题两行卡（徽标+dim 详情）', () => {
    expect(rowTextsOf(view({ behind: 0, commit: '575803b2758', branch: 'dev', updated: 'x' }))).toEqual([
      '● app  dev @ 575803b27',
    ])
    expect(rowTextsOf(view({ behind: 5, commit: '575803b2758', branch: 'dev' }))).toEqual([
      '▲ app  落后 5',
      '  dev @ 575803b27',
    ])
    expect(rowTextsOf(view({ behind: 'diverged' }))).toEqual([
      '✕ app  已变基',
      `  在旧提交 · 手动: /code-review-graph:update`,
    ])
    expect(rowTextsOf(view({ behind: 'unbuilt' }))).toEqual([
      '○ app  未建图',
      '  接入: /code-review-graph:setup',
    ])
  })

  test('sortRows：落后降序 → 变基 → 未建 → 新鲜；同级按名稳定', () => {
    const rows = [
      view({ name: 'fresh-a', behind: 0 }),
      view({ name: 'stale-b', behind: 5 }),
      view({ name: 'stale-a', behind: 9 }),
      view({ name: 'diverged-c', behind: 'diverged' }),
      view({ name: 'unbuilt-d', behind: 'unbuilt' }),
    ]
    expect(sortRows(rows).map(r => r.name)).toEqual(['stale-a', 'stale-b', 'diverged-c', 'unbuilt-d', 'fresh-a'])
  })

  test('summaryParts：四段计数（渲染时过滤零段）', () => {
    expect(
      summaryParts([
        view({ behind: 0 }),
        view({ behind: 0 }),
        view({ behind: 3 }),
        view({ behind: 'diverged' }),
      ]),
    ).toEqual([
      { label: '新鲜', count: 2, color: 'green' },
      { label: '落后', count: 1, color: 'yellow' },
      { label: '变基', count: 1, color: 'red' },
      { label: '未建', count: 0 },
    ])
  })

  test('relativeOf：刚刚 / 分钟 / 小时 / 天 / 解析失败 undefined', () => {
    const ago = (mins: number) => new Date(Date.now() - mins * 60_000).toISOString()
    expect(relativeOf(undefined)).toBe(undefined)
    expect(relativeOf('garbage')).toBe(undefined)
    expect(relativeOf(ago(0))).toBe('刚刚')
    expect(relativeOf(ago(5))).toBe('5 分钟前')
    expect(relativeOf(ago(90))).toBe('2 小时前')
    expect(relativeOf(ago(60 * 25))).toBe('1 天前')
  })

  test('落后即自动追平：update 带 --base=图谱commit，追平后常亮新鲜', async ($, on) => {
    const clock = mock.clock(on)
    const { updates, statuses } = wire(on, configOf({}), {
      '/work/app': repo({ behind: 3, updateHeals: true }),
    })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    expect(updates).toEqual([{ repo: '/work/app', base: '575803b27589' }])
    expect(statuses, '过程中出现过「自动更新中」').toContain('图谱落后 3 commits · 自动更新中')
    expect(statuses.at(-1)).toBe('图谱新鲜 · dev@aaaa11111') // 追平 → 常亮（单仓带分支@commit）
  })

  test('自动未追平：落回手动提示；同一 HEAD 周期不重试，新提交才重试', async ($, on) => {
    const clock = mock.clock(on)
    const app = repo({ behind: 3, updateHeals: false })
    const { updates, statuses } = wire(on, configOf({}), { '/work/app': app })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)
    expect(statuses.at(-1)).toBe('图谱落后 3 commits · 自动更新未追平，手动: /code-review-graph:update')
    expect(updates).toHaveLength(1)

    await clock.advance(CHECK_INTERVAL_MS) // 同一 head：不再重试
    expect(updates).toHaveLength(1)

    app.head = 'bbbb22222222' // 新提交（HEAD 移动）
    await clock.advance(CHECK_INTERVAL_MS)
    expect(updates).toHaveLength(2)
    expect(updates[1]?.base).toBe('575803b27589')
  })

  test('auto_update: false：只提示不自动更新', async ($, on) => {
    const clock = mock.clock(on)
    const { updates, statuses } = wire(
      on,
      configOf({ auto_update: false }),
      { '/work/app': repo({ behind: 3 }) },
    )

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    expect(updates).toEqual([])
    expect(statuses.at(-1)).toBe('图谱落后 3 commits · 更新: /code-review-graph:update')
  })

  test('git 提交后去抖即时刷新（不等周期）', async ($, on) => {
    const clock = mock.clock(on)
    // 假 sha 十六进制（graphMetaOf 正则约束）；head 值全测试唯一
    // （attempted 护栏是模块级状态，跨测试不复位，撞上会被误判跳过更新）
    const app = repo({ head: 'cccc33333333', behind: 0, graphAt: 'cccc33333333', updateHeals: true })
    const { updates, statuses } = wire(on, configOf({}), { '/work/app': app })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)
    expect(statuses.at(-1)).toBe('图谱新鲜 · dev@cccc33333') // 起步是新鲜的（提交前 graphAt=cccc33333333）

    app.head = 'dddd44444444' // 提交后图谱落后
    app.behind = 5
    await $.tool.call({ tool: 'Bash', command: 'git commit -m "feat: x"' })
    expect(updates, '去抖窗口内不动').toEqual([])

    await clock.advance(REFRESH_DELAY_MS)
    expect(updates).toHaveLength(1)
    expect(statuses.at(-1)).toBe('图谱新鲜 · dev@dddd44444') // 自动追平 → 常亮（追到提交后 head）
  })

  test('未配置清行；未建图给接入指引且零 update 调用', async ($, on) => {
    const clock = mock.clock(on)
    let pythonOk = false
    const { updates, statuses } = wire(
      on,
      configOf({}),
      { '/work/app': repo({ behind: 0, graphAt: null }) }, // graphAt null = 未建图
      () => pythonOk,
    )

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)
    expect(statuses.at(-1)).toBe(undefined) // 未启用（python exit 1）：清行
    expect(updates).toEqual([])

    pythonOk = true
    await clock.advance(CHECK_INTERVAL_MS)
    expect(statuses.at(-1)).toBe('图谱未建 · 接入: /code-review-graph:setup')
    expect(updates).toEqual([])
  })

  test('multi + 变基：repo-a 不可达留手动提示，repo-b 自动追平', async ($, on) => {
    const clock = mock.clock(on)
    const { updates, statuses } = wire(
      on,
      configOf({ mode: 'multi', workspace_root: '/work', repos: ['repo-a', 'repo-b'] }),
      {
        '/work/repo-a': repo({ behind: 'diverged', updateHeals: false }),
        '/work/repo-b': repo({ behind: 7, updateHeals: true }),
      },
    )

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    expect(updates.map(u => u.repo)).toEqual(['/work/repo-a', '/work/repo-b'])
    expect(statuses).toContain('图谱落后： repo-a 在旧提交、repo-b 落后 7 commits · 自动更新中')
    expect(statuses.at(-1)).toBe('图谱在旧提交（已变基） · 自动更新未追平，手动: /code-review-graph:update')
  })

  test('/crg 开面板（焦点+记住偏好）', async ($, on) => {
    const clock = mock.clock(on)
    const { paneOpens, storeSets } = wire(on, configOf({}), { '/work/app': repo({ behind: 0, graphAt: 'aaaa11111111' }) })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)
    expect(paneOpens).toEqual([]) // 没开过不自动弹

    await $.command.run(RUN)
    expect(paneOpens.at(-1)).toMatchObject({ id: 'crg-graph', focus: true })
    expect(storeSets).toContainEqual({ key: 'paneOpen', value: true })
  })

  test('面板渲染多仓表格 + 立即检查按钮', async ($, on) => {
    const clock = mock.clock(on)
    wire(
      on,
      configOf({ mode: 'multi', workspace_root: '/work', repos: ['repo-a', 'repo-b'] }),
      {
        '/work/repo-a': repo({ behind: 5, updateHeals: false }), // 不自愈，保持落后供渲染断言
        '/work/repo-b': repo({ behind: 0, graphAt: 'aaaa11111111' }),
      },
    )

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    const text = textOf(await $.ui.render(PANE))
    expect(text).toContain('图谱状态') // 头部
    expect(text).toContain('1 新鲜') // 总览条非零段
    expect(text).toContain('1 落后')
    expect(text).toContain('repo-a') // 问题仓两行卡：徽标 + dim 详情
    expect(text).toContain('落后 5')
    expect(text).toContain('dev @ 575803b27')
    expect(text).toContain('repo-b') // 健康仓单行收起
    expect(text).toContain('dev @ aaaa11111')
    expect(text).toContain('● 新鲜') // 图例（状态不只靠颜色）
    expect(text).toContain('立即检查')
    expect(text.indexOf('repo-a'), '问题仓置顶').toBeLessThan(text.indexOf('repo-b'))
  })
})

describe('面板交互操作（1.4.0/1.5.0 操作台）', () => {
  test('tailLinesOf：去空行 + 截尾（输出区最多 N 行）', () => {
    expect(tailLinesOf('a\n\nb\nc\n', 2)).toEqual(['b', 'c'])
    expect(tailLinesOf('x\ny\nz\n', 5)).toEqual(['x', 'y', 'z'])
    expect(tailLinesOf('', 5)).toEqual([])
  })

  test('[更新]：落后仓手动增量（带 --base 图谱commit），不受自动 attempted 护栏限制', async ($, on) => {
    const clock = mock.clock(on)
    const app = repo({ behind: 3, updateHeals: false })
    const { updates } = wire(on, configOf({}), { '/work/app': app })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS) // 自动尝试 1 次失败 → attempted 占位 + fallback 提示
    expect(updates).toHaveLength(1)

    app.updateHeals = true // 环境修好后再手动点（显式点击 = 用户意图，绕过护栏）
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'heal-/work/app' })
    await flush()
    await ui.unmount()

    expect(updates).toHaveLength(2)
    expect(updates[1]?.base).toBe('575803b27589')
  })

  test('[更新]：健康仓也可手动更新（幂等增量，--base 当前图谱commit）', async ($, on) => {
    const clock = mock.clock(on)
    const { updates } = wire(on, configOf({}), { '/work/app': repo({ behind: 0, graphAt: 'aaaa11111111' }) })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)
    expect(updates).toEqual([])

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'heal-/work/app' })
    await flush()
    await ui.unmount()

    expect(updates).toEqual([{ repo: '/work/app', base: 'aaaa11111111' }])
  })

  test('[建图]/[重建]：未建与变基都走全量 build（--repo，不带 --base），成后转新鲜', async ($, on) => {
    const clock = mock.clock(on)
    const { runs, statuses } = wire(
      on,
      configOf({ mode: 'multi', workspace_root: '/work', repos: ['repo-a', 'repo-b'] }),
      {
        '/work/repo-a': repo({ head: 'eeee55555555', graphAt: null, behind: 'unbuilt' }),
        '/work/repo-b': repo({ behind: 'diverged' }),
      },
    )

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'heal-/work/repo-a' }) // 未建 → [建图]
    await ui.press({ key: 'heal-/work/repo-b' }) // 变基 → [重建]
    await flush()
    await ui.unmount()

    expect(runs).toEqual([
      ['code-review-graph', 'build', '--repo', '/work/repo-a'],
      ['code-review-graph', 'build', '--repo', '/work/repo-b'],
    ])
    expect(statuses.at(-1)).toMatch('图谱新鲜 2/2') // build 后复查双双转新鲜

    const out = await $.ui.mount({ ...PANE, surface: 'terminal' }) // 输出区：截尾提示 + 清空
    expect(await out.find({ type: 'Text', text: /截尾：共 15 行，还剩 3 行/ })).toBeDefined()
    expect(await out.find({ key: 'clear-output' })).toBeDefined()
    await out.press({ key: 'clear-output' })
    await out.unmount()
    const cleared = await $.ui.mount({ ...PANE, surface: 'terminal' })
    expect(await cleared.find({ type: 'Text', text: /截尾/ })).toBeUndefined() // 已清空
    await cleared.unmount()
  })

  test('[诊断]：面板内开操作菜单（不弹主会话），选 status 详情 → 跑命令且输出区渲染', async ($, on) => {
    const clock = mock.clock(on)
    const w = wire(on, configOf({}), { '/work/app': repo({ behind: 0, graphAt: 'aaaa11111111' }) })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'diag-/work/app' }) // [诊断] → 面板内菜单
    await ui.unmount()

    const menu = await $.ui.mount({ ...PANE, surface: 'terminal' }) // invalidate 后的新树
    expect(await menu.find({ type: 'Text', text: '▸ app · 选操作：' })).toBeDefined() // 选择留在面板
    await menu.press({ key: 'menu-status' })
    await flush()
    await menu.unmount()

    const again = await $.ui.mount({ ...PANE, surface: 'terminal' })
    expect(await again.find({ type: 'Text', text: 'Nodes: 90' })).toBeDefined() // 输出区含 status 结果
    expect(await again.find({ type: 'Text', text: /app · status · ✓/ })).toBeDefined()
    expect(await again.find({ type: 'Text', text: '▸ app · 选操作：' })).toBeUndefined() // 菜单已收起
    await again.unmount()
  })

  test('[诊断] 菜单：选取消 → 只收菜单，不跑任何命令', async ($, on) => {
    const clock = mock.clock(on)
    const w = wire(on, configOf({}), { '/work/app': repo({ behind: 0, graphAt: 'aaaa11111111' }) })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'diag-/work/app' })
    await ui.unmount()

    const menu = await $.ui.mount({ ...PANE, surface: 'terminal' }) // 菜单按钮在重绘后的新树里
    await menu.press({ key: 'menu-cancel' })
    await flush()
    await menu.unmount()

    expect(w.runs).toEqual([]) // 取消不动
    const after = await $.ui.mount({ ...PANE, surface: 'terminal' })
    expect(await after.find({ type: 'Text', text: '▸ app · 选操作：' })).toBeUndefined()
    await after.unmount()
  })

  test('运行中护栏：同仓在跑时连点只执行一次，按钮转「更新中…」，完成后护栏释放可再点', async ($, on) => {
    const clock = mock.clock(on)
    // 门闩：置位后第一次 update 挂住不放，模拟"操作进行中"；释放才应答
    let gateOn = false
    let release: (() => void) | undefined
    const { updates } = wire(
      on,
      configOf({}),
      { '/work/app': repo({ head: 'ffff66666666', graphAt: 'aaaa11111111', behind: 3, updateHeals: false }) },
      () => true,
      { list: () => [], exists: () => false },
      () => (gateOn ? new Promise<void>(r => { release = r }) : Promise.resolve()),
    )

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS) // 自动 1 次（失败，behind 保持 3）
    expect(updates).toHaveLength(1)

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    gateOn = true
    await ui.press({ key: 'heal-/work/app' }) // 手动①：挂住在跑（running 占位）
    await ui.press({ key: 'heal-/work/app' }) // 连点 → 护栏拦截，不产生第二个 update
    await flush()
    expect(updates).toHaveLength(1) // 手动①的 update 还挂在门闩上
    await ui.unmount()

    const mid = await $.ui.mount({ ...PANE, surface: 'terminal' }) // 重挂载取「进行中」按钮态
    expect(await mid.find({ type: 'Button', text: '更新中…' })).toBeDefined()
    await mid.unmount()

    gateOn = false
    release?.()
    await flush()
    expect(updates).toHaveLength(2) // 手动①完成，护栏释放

    const again = await $.ui.mount({ ...PANE, surface: 'terminal' }) // 可再点
    await again.press({ key: 'heal-/work/app' })
    await flush()
    await again.unmount()
    expect(updates).toHaveLength(3)
  })

  test('[接入并建图]：发现 workspace 未接仓，文案即确认直接跑 register+配置+build，刷新纳入守护', async ($, on) => {
    const clock = mock.clock(on)
    const w = wire(
      on,
      configOf({ mode: 'multi', workspace_root: '/work', repos: ['repo-a'] }),
      {
        '/work/repo-a': repo({ behind: 0, graphAt: 'aaaa11111111' }),
        '/work/repo-c': repo({ head: '888877776666', graphAt: '888877776666', behind: 0 }),
      },
      () => true,
      {
        list: path =>
          path === '/work'
            ? [{ name: 'repo-a', kind: 'dir' }, { name: 'repo-c', kind: 'dir' }, { name: 'docs', kind: 'dir' }]
            : [],
        exists: path => path.endsWith('repo-c/.git'), // docs 不是 git 仓，repo-a 已配置不查
      },
    )

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    expect(await ui.find({ type: 'Text', text: /未接入（1 个/ })).toBeDefined() // 发现区只列 repo-c
    await ui.press({ key: 'adopt-/work/repo-c' }) // 按钮文案即确认，直接跑
    await flush()
    await ui.unmount()

    expect(w.runs).toContainEqual(['code-review-graph', 'register', '/work/repo-c'])
    expect(w.runs).toContainEqual(['code-review-graph', 'build', '--repo', '/work/repo-c'])
    expect(w.statuses.at(-1)).toBe('图谱新鲜 2/2') // 配置已带上 repo-c，双仓纳入守护
  })
})

describe('带状区状态行（1.5.0）', () => {
  test('带状区 = 状态行文本 + 末尾 [面板] 按钮；点击直开面板并记偏好（免敲 /crg）', async ($, on) => {
    const clock = mock.clock(on)
    const { paneOpens, storeSets } = wire(on, configOf({}), { '/work/app': repo({ behind: 3, updateHeals: false }) })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS) // 自动没追平（保持落后）

    const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
    expect(await ui.find({ type: 'Text', text: /图谱落后 3 commits/ })).toBeDefined() // 状态行本体
    expect(await ui.find({ key: 'crg-band-open' })).toBeDefined()
    await ui.press({ key: 'crg-band-open' })
    await ui.unmount()

    expect(paneOpens).toContainEqual({ id: 'crg-graph', focus: true })
    expect(storeSets).toContainEqual({ key: 'paneOpen', value: true })
  })

  test('谁渲染谁清：带状区画了即清纯状态行（防双行），没画时纯状态行保留', async ($, on) => {
    const clock = mock.clock(on)
    const w = wire(
      on,
      configOf({}),
      { '/work/app': repo({ behind: 0, graphAt: 'aaaa11111111' }) },
      () => true,
      { list: () => [], exists: () => false },
    )
    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)
    expect(w.statuses.at(-1)).toMatch('图谱新鲜') // 带状区还没渲染 → 纯状态行在

    const band = await $.ui.mount({ ...BAND, surface: 'terminal' }) // 带状区渲染
    expect(await band.find({ type: 'Text', text: /图谱新鲜/ })).toBeDefined()
    expect(w.statuses.at(-1)).toBe(undefined) // 带状区已承载 → 纯文本行被清，无双行
    await band.unmount()
  })

  test('未配置：带状区直通（不画按钮）', async ($, on) => {
    const clock = mock.clock(on)
    let pythonOk = false
    on('ui.render', () => ({ type: 'Text', props: {}, children: ['engine band'] })) // 直通后的底层
    wire(on, configOf({}), { '/work/app': repo({ behind: 0 }) }, () => pythonOk)

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)
    expect(await $.ui.render(BAND)).toMatchObject({ type: 'Text', children: ['engine band'] }) // 原样透传
  })
})

/** ToolResult 渲染入参（附着标注位；工具字段在顶层） */
const TOOLRESULT = (toolUseId: string) => ({
  plugin: 'code-review-graph',
  component: 'ToolResult',
  surface: 'terminal',
  requestId: toolUseId,
  viewport: { columns: 160, rows: 40 },
  props: {},
  tool: 'mcp__code-review-graph__get_review_context_tool',
  tool_use_id: toolUseId,
  output: { nodes: 42 },
  isErrored: false,
})

describe('带状区自适应工具栏 + 查询结果附着标注（1.6.0）', () => {
  test('staleNoteOf：目标仓落后出标注；新鲜/非守护仓不出；无映射回退最差', () => {
    const targets = new Map([['tu-1', '/work/app'], ['tu-2', '/work/fresh'], ['tu-3', '/other/repo']])
    const v = [view({ name: 'app', repo: '/work/app', behind: 5 }), view({ name: 'fresh', repo: '/work/fresh', behind: 0 })]
    expect(staleNoteOf(targets, v, 'tu-1')?.text).toContain('落后 5 commits（app）')
    expect(staleNoteOf(targets, v, 'tu-2')).toBe(undefined) // 目标仓新鲜
    expect(staleNoteOf(targets, v, 'tu-3')).toBe(undefined) // 非守护仓（别的 repo_root）
    expect(staleNoteOf(targets, v, 'tu-unknown')?.text).toContain('app') // 无映射回退最差
    expect(staleNoteOf(new Map(), [view({ behind: 0 })], 'tu-x')).toBe(undefined) // 全新鲜不标
  })

  test('带状区自适应（健康）：追平后只有 [面板]，不显示快捷动作', async ($, on) => {
    const clock = mock.clock(on)
    wire(on, configOf({}), { '/work/app': repo({ behind: 4, updateHeals: true }) })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS) // updateHeals=true 自动追平 → 健康
    const healthy = await $.ui.mount({ ...BAND, surface: 'terminal' })
    expect(await healthy.find({ type: 'Button', text: '面板' })).toBeDefined()
    expect(await healthy.find({ type: 'Button', text: '更新落后' })).toBeUndefined() // 健康不显示快捷动作
    await healthy.unmount()
  })

  test('带状区自适应（落后）：多一枚 [更新落后] 一键修，不开面板', async ($, on) => {
    const clock = mock.clock(on)
    const w = wire(on, configOf({}), {
      '/work/app': repo({ behind: 4, updateHeals: false, graphAt: '575803b27589', head: '777700000000' }),
    })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS) // 自动失败 → 保持落后
    const stale = await $.ui.mount({ ...BAND, surface: 'terminal' })
    expect(await stale.find({ type: 'Button', text: '更新落后' })).toBeDefined()
    await stale.press({ key: 'band-update-all' }) // 一键修
    await flush()
    await stale.unmount()
    expect(w.updates.at(-1)?.repo).toBe('/work/app')
  })

  test('ToolResult 标注：查 CRG 时目标仓落后 → 结果块现场追加警示 + [立即更新]，点击更新', async ($, on) => {
    const clock = mock.clock(on)
    on('ui.render', () => ({ type: 'Text', props: {}, children: ['engine result'] })) // 原渲染底层
    wire(on, configOf({}), { '/work/app': repo({ behind: 3, updateHeals: false }) })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    // Claude 发起 CRG 查询（tool.call 记 tool_use_id → repo_root 映射）
    await $.tool.call({
      tool: 'mcp__code-review-graph__get_review_context_tool',
      tool_use_id: 'tu-obs-1',
      repo_root: '/work/app',
    } as never)

    // mount 只透传固定字段（tool 进不去 matcher），标注树用 $.ui.render 直接驱动断言
    const tree = await $.ui.render(TOOLRESULT('tu-obs-1'))
    const text = textOf(tree)
    expect(text).toContain('engine result') // 原渲染保留
    expect(text).toContain('⚠ 图谱落后 3 commits（app）· 此查询结果可能过期') // 现场警示
    expect(text).toContain('立即更新') // 现场一键更新按钮（onPress 走 healRepo，路径同面板测试）
  })

  test('ToolResult 标注：目标仓健康 → 直通零噪音（原渲染原样返回）', async ($, on) => {
    const clock = mock.clock(on)
    on('ui.render', () => ({ type: 'Text', props: {}, children: ['engine result'] }))
    wire(on, configOf({}), { '/work/app': repo({ behind: 0, graphAt: 'aaaa11111111' }) })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    await $.tool.call({
      tool: 'mcp__code-review-graph__query_graph_tool',
      tool_use_id: 'tu-obs-2',
      repo_root: '/work/app',
    } as never)
    expect(await $.ui.render(TOOLRESULT('tu-obs-2'))).toMatchObject({ type: 'Text', children: ['engine result'] })
  })
})
