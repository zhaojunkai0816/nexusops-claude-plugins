import type { On } from 'claude-code'
import { describe, expect, mock, test, tier } from 'claude-code/testing'

import {
  CHECK_INTERVAL_MS,
  CONFIG_PATH,
  FIRST_DELAY_MS,
  REFRESH_DELAY_MS,
  graphCommitOf,
  movesHead,
  statusTextOf,
  targetsOf,
  type Config,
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
  /** 当前 HEAD（rev-parse 的回答 + 自动更新重试护栏的判据） */
  head: string
  /** 图谱所在 commit；null = 未建图（status 输出无 Built at commit） */
  graphAt: string | null
  /** rev-list --count 的回答；'diverged' = 图谱 commit 不可达（exit 128） */
  behind: number | 'diverged'
  /** update 成功是否把图谱追到 head */
  updateHeals: boolean
  /** update 是否失败（CLI 报错） */
  updateFails?: boolean
}

export const repo = (over: Partial<RepoState> = {}): RepoState => ({
  head: 'head1',
  graphAt: '575803b2758',
  behind: 3,
  updateHeals: true,
  ...over,
})

const statusOut = (graphAt: string) =>
  ['Nodes: 90', 'Edges: 972', `Built at commit: ${graphAt}`].join('\n')

const ok = (stdout: string) => ({ value: { exitCode: 0, stdout, stderr: '' } })
const fail = () => ({ value: { exitCode: 1, stdout: '', stderr: '' } })

/** 接一个模拟会话：fs/process/ui 全打桩，repos 是仓库状态，返回可断言的记录器 */
export function wire(
  on: On,
  config: Config,
  repos: Record<string, RepoState>,
  pythonOk: () => boolean = () => true,
) {
  const updates: { repo: string; base: string }[] = []
  const statuses: (string | undefined)[] = []
  const flag = (argv: readonly string[], name: string): string => argv[argv.indexOf(name) + 1] ?? ''

  on('session.start', ($, e) => ({ cwd: e.cwd })) // 测试环境无引擎实现，底层自答
  on('tool.call', () => ({ result: 'ran' })) // tool.call 底层自答（须在首调 $ 前注册）

  on('process.run', (_$, e) => {
    const [program, sub] = e.argv
    if (program === 'python3')
      return e.argv[3] === CONFIG_PATH ? (pythonOk() ? ok(JSON.stringify(config)) : fail()) : fail()
    if (program === 'code-review-graph' && sub === 'status') {
      const st = repos[flag(e.argv, '--repo')]
      return st?.graphAt ? ok(statusOut(st.graphAt)) : ok('Nodes: 0\n')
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
  const logs: string[] = []
  on('ui.log', (_$, e) => {
    logs.push(e.text)
    return { value: undefined }
  })
  return { updates, statuses, logs }
}

const START = { surface: 'terminal' as const, isInteractive: true, cwd: '/work' }

describe('register', () => {
  test('graphCommitOf：取 Built at commit；空图/报错输出返回 undefined', () => {
    expect(graphCommitOf(statusOut('575803b2758'))).toBe('575803b2758')
    expect(graphCommitOf('Nodes: 0\nEdges: 0\n')).toBe(undefined)
    expect(graphCommitOf('')).toBe(undefined)
    expect(graphCommitOf('usage: code-review-graph status')).toBe(undefined)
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

  test('statusTextOf：三种模式文案；追平返回 undefined', () => {
    expect(statusTextOf([], 'manual')).toBe(undefined)
    const stale = [{ name: 'app', repo: '/work/app', commit: 'abc', behind: 3 }]
    expect(statusTextOf(stale, 'manual')).toBe('图谱落后 3 commits · 更新: /code-review-graph:update')
    expect(statusTextOf(stale, 'updating')).toBe('图谱落后 3 commits · 自动更新中')
    expect(statusTextOf(stale, 'fallback')).toBe(
      '图谱落后 3 commits · 自动更新未追平，手动: /code-review-graph:update',
    )
    expect(statusTextOf([{ name: 'app', repo: '/work/app', commit: 'abc', behind: 'diverged' }], 'fallback')).toBe(
      '图谱在旧提交（已变基） · 自动更新未追平，手动: /code-review-graph:update',
    )
  })

  test('落后即自动追平：update 带 --base=图谱commit，追平后清行', async ($, on) => {
    const clock = mock.clock(on)
    const { updates, statuses } = wire(on, configOf({}), {
      '/work/app': repo({ behind: 3, updateHeals: true }),
    })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)

    expect(updates).toEqual([{ repo: '/work/app', base: '575803b2758' }])
    expect(statuses, '过程中出现过「自动更新中」').toContain('图谱落后 3 commits · 自动更新中')
    expect(statuses.at(-1)).toBe(undefined) // 追平 → 清行
  })

  test('自动未追平：落回手动提示；同一 HEAD 周期不重试，新提交才重试', async ($, on) => {
    const clock = mock.clock(on)
    const app = repo({ behind: 3, updateHeals: false })
    const { updates, statuses } = wire(on, configOf({}), { '/work/app': app })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)
    expect(statuses.at(-1)).toBe('图谱落后 3 commits · 自动更新未追平，手动: /code-review-graph:update')
    expect(updates).toHaveLength(1)

    await clock.advance(CHECK_INTERVAL_MS) // 同一 head1：不再重试
    expect(updates).toHaveLength(1)

    app.head = 'head2' // 新提交（HEAD 移动）
    await clock.advance(CHECK_INTERVAL_MS)
    expect(updates).toHaveLength(2)
    expect(updates[1]?.base).toBe('575803b2758')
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
    // 假 sha 必须是十六进制（graphCommitOf 的正则约束）；head 值全测试唯一
    // （attempted 护栏是模块级状态，跨测试不复位，撞上会被误判跳过）
    const app = repo({ head: 'cccc33333333', behind: 0, graphAt: 'cccc33333333', updateHeals: true })
    const { updates, statuses } = wire(on, configOf({}), { '/work/app': app })

    await $.session.start(START)
    await clock.advance(FIRST_DELAY_MS)
    expect(statuses.at(-1)).toBe(undefined) // 起步是新鲜的

    app.head = 'dddd44444444' // 提交后图谱落后
    app.behind = 5
    await $.tool.call({ tool: 'Bash', command: 'git commit -m "feat: x"' })
    expect(updates, '去抖窗口内不动').toEqual([])

    await clock.advance(REFRESH_DELAY_MS)
    expect(updates).toHaveLength(1)
    expect(statuses.at(-1)).toBe(undefined) // 自动追平 → 清行
  })

  test('未配置 / 未启用 / 未建图：清行静默、零 update 调用', async ($, on) => {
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
    expect(statuses.at(-1)).toBe(undefined) // 未建图（无 Built at commit）：留给 doctor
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
    expect(statuses).toContain(
      '图谱落后： repo-a 在旧提交、repo-b 落后 7 commits · 自动更新中',
    )
    expect(statuses.at(-1)).toBe(
      '图谱在旧提交（已变基） · 自动更新未追平，手动: /code-review-graph:update',
    )
  })
})
