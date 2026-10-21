import type { On } from 'claude-code'
import { describe, expect, mock, test, tier } from 'claude-code/testing'

import {
  CHECK_INTERVAL_MS,
  CONFIG_PATH,
  FIRST_DELAY_MS,
  REFRESH_DELAY_MS,
  graphMetaOf,
  movesHead,
  relativeOf,
  rowTextsOf,
  sortRows,
  summaryParts,
  statusLineOf,
  targetsOf,
  type Config,
  type RepoView,
} from '../hooks/register'

tier('user')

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

/** 面板渲染入参（形状同官方 diff mod 测试的 PANE fixture） */
const PANE = {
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
) {
  const updates: { repo: string; base: string }[] = []
  const statuses: (string | undefined)[] = []
  const paneOpens: { id: string; focus?: boolean }[] = []
  const storeSets: { key: string; value: unknown }[] = []
  const flag = (argv: readonly string[], name: string): string => argv[argv.indexOf(name) + 1] ?? ''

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

  on('process.run', (_$, e) => {
    const [program, sub] = e.argv
    if (program === 'python3')
      return e.argv[3] === CONFIG_PATH ? (pythonOk() ? ok(JSON.stringify(config)) : fail()) : fail()
    if (program === 'code-review-graph' && sub === 'status') {
      const st = repos[flag(e.argv, '--repo')]
      return st ? ok(statusOut(st)) : fail()
    }
    if (program === 'code-review-graph' && sub === 'update') {
      const name = flag(e.argv, '--repo')
      const st = repos[name]
      updates.push({ repo: name, base: flag(e.argv, '--base') ?? '' })
      if (st && !st.updateFails && st.updateHeals) {
        st.graphAt = st.head
        if (st.behind !== 'diverged') st.behind = 0
      }
      return st?.updateFails ? { value: { exitCode: 1, stdout: '', stderr: 'boom' } } : ok('Incremental: 3 files updated')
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
  return { updates, statuses, paneOpens, storeSets }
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
