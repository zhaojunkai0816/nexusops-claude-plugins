import type { Engine, On, Timer } from 'claude-code'

// —— 图谱新鲜度守护（code-review-graph 的 mod 组件）——
//
// 三件套：检测（observe）→ 自动追平 → 实时呈现。
//
// 1. 检测：周期（180s）+ HEAD 移动类 git 操作后去抖 3s（等 post-commit hook 跑完），
//    对比 `code-review-graph status` 的 Built at commit 与 HEAD 的 rev-list count。
// 2. 自动追平：落后即自动跑 `update --skip-flows --base <图谱commit>`
//    （base 必须显式给图谱 commit：CLI 默认 HEAD~1，多 commits 落后会漏中间提交）；
//    同一 HEAD 只自动尝试一次；未追平（失败/已变基/`auto_update: false`）落回手动提示。
// 3. 实时呈现：输入框上方**常驻状态行**（健康也显示「图谱新鲜」，不再隐身）+
//    `/crg` 命令开**侧栏面板**（多仓表格：分支@commit/落后/未建图 + 立即检查按钮，
//    开过一次跨会话自动恢复，仅宽终端自动摆位）。
//
// 边界：未配置 → 状态行与面板数据静默清空（结构性问题留给 /code-review-graph:doctor，
// 面板里如实标注「未建图」行）。一切失败静默，不弹错、不阻塞。

/** 周期检查间隔（ms） */
export const CHECK_INTERVAL_MS = 180_000

/** 会话启动后的首查延迟（ms）：不阻塞 session.start */
export const FIRST_DELAY_MS = 100

/** git 操作后的即时刷新去抖（ms）：等 post-commit hook 的增量更新（~0.2s）跑完 */
export const REFRESH_DELAY_MS = 3_000

/** 单仓库自动更新超时（ms）：对齐 post-commit hook 的 60s watchdog，放宽一档 */
export const UPDATE_TIMEOUT_MS = 120_000

/** 项目根配置文件（与 hooks/scripts/install-git-hooks.sh 同一语义） */
export const CONFIG_PATH = '.claude/code-review-graph.yaml'

/** 面板窗格 id（$/crg 命令开） */
const PANE_ID = 'crg-graph'

/** 状态行尾的手动兜底指引 */
const MANUAL_HINT = '手动: /code-review-graph:update'

// python3 + pyyaml 解析配置（仓库规范：复杂配置不做手写 YAML 解析）。
// 配置路径经 argv 传入，python 子进程继承会话 cwd（process.run 默认），
// 相对路径语义与 install-git-hooks.sh 一致；enabled 非 true / 文件缺失 /
// YAML 语法错一律 exit 1，上层按「未配置」静默处理。auto_update 缺省 true。
const PARSE_CONFIG = [
  'import json, sys, yaml',
  'try:',
  '    c = yaml.safe_load(open(sys.argv[1]))',
  'except Exception:',
  '    sys.exit(1)',
  "if not isinstance(c, dict) or c.get('enabled') is not True:",
  '    sys.exit(1)',
  'au = c.get("auto_update", True)',
  'print(json.dumps({',
  "    'mode': c.get('mode') or '',",
  "    'workspace_root': c.get('workspace_root') or '',",
  "    'repo_root': c.get('repo_root') or '',",
  "    'repos': list(c.get('repos') or []),",
  "    'auto_update': au if isinstance(au, bool) else True,",
  '}))',
].join('\n')

/** 配置解析结果（PARSE_CONFIG 的 JSON 输出） */
export type Config = {
  mode: string
  workspace_root: string
  repo_root: string
  repos: readonly string[]
  /** 自动追平落后图谱（缺省 true；false 时状态行只给手动提示） */
  auto_update: boolean
}

/** 面板/状态行的单仓呈现状态 */
export type RepoView = {
  name: string
  repo: string
  branch?: string
  commit?: string
  /** 落后 HEAD 的 commit 数；'diverged'=图谱 commit 已不可达；'unbuilt'=未建图 */
  behind: number | 'diverged' | 'unbuilt'
  /** status 输出的 Last updated（未建图无） */
  updated?: string
}

/** 状态行的四种形态：手动提示 / 自动更新中 / 自动未追平落回手动 / 未建图 */
export type StatusMode = 'manual' | 'updating' | 'fallback'

// —— 实时视图（模块级状态：refresh 填、状态行与面板读）——
let view: RepoView[] = []
let configured = false
let checkedAt = 0

/** 从 `code-review-graph status` 输出取图谱元数据；无图谱（空图/报错）返回 undefined */
export function graphMetaOf(statusOut: string): { commit: string; branch?: string; updated?: string } | undefined {
  const commit = /Built at commit:\s*([0-9a-f]{7,40})/.exec(statusOut)?.[1]
  if (commit === undefined) return undefined
  return {
    commit,
    branch: /Built on branch:\s*(\S+)/.exec(statusOut)?.[1],
    updated: /Last updated:\s*(.+)/.exec(statusOut)?.[1]?.trim(),
  }
}

/** Bash 命令是否会移动 git HEAD（提交/拉取/变基/回退/切分支）——触发即时刷新 */
export function movesHead(command: string): boolean {
  return (
    /\bgit\b/.test(command) &&
    /\b(commit|pull|rebase|merge|reset|revert|cherry-pick|checkout|switch)\b/.test(command)
  )
}

/** 配置 → 要检查的仓库路径列表（single: repo_root；multi: workspace_root/<name>） */
export function targetsOf(config: Config): string[] {
  if (config.mode === 'single') {
    return config.repo_root === '' ? [] : [config.repo_root.replace(/\/+$/, '')]
  }
  if (config.mode === 'multi' && config.workspace_root !== '') {
    const root = config.workspace_root.replace(/\/+$/, '')
    return config.repos.map(name => `${root}/${name}`)
  }
  return []
}

/** 组常驻状态行：未配置清行；未建图给接入指引；落后按模式；健康常亮（单仓带分支@commit） */
export function statusLineOf(
  v: readonly RepoView[],
  mode: StatusMode | undefined,
  isConfigured: boolean,
): string | undefined {
  if (!isConfigured || v.length === 0) return undefined
  const stale = v.filter(s => s.behind !== 'unbuilt' && s.behind !== 0)
  if (stale.length > 0) {
    const part = (s: RepoView) =>
      s.behind === 'diverged' ? `${s.name} 在旧提交` : `${s.name} 落后 ${s.behind} commits`
    const [first] = stale
    const body =
      stale.length === 1 && first !== undefined
        ? first.behind === 'diverged'
          ? '图谱在旧提交（已变基）'
          : `图谱落后 ${first.behind} commits`
        : `图谱落后： ${stale.map(part).join('、')}`
    const tail =
      mode === 'updating'
        ? '自动更新中'
        : mode === 'fallback'
          ? `自动更新未追平，${MANUAL_HINT}`
          : MANUAL_HINT.replace('手动: ', '更新: ')
    return `${body} · ${tail}`
  }
  if (v.every(s => s.behind === 'unbuilt')) return `图谱未建 · 接入: /code-review-graph:setup`
  const fresh = v.filter(s => s.behind === 0).length
  if (v.length === 1) {
    const only = v[0]
    const at = only !== undefined && only.commit !== undefined ? ` · ${only.branch ?? '—'}@${only.commit.slice(0, 9)}` : ''
    return `图谱新鲜${at}`
  }
  return `图谱新鲜 ${fresh}/${v.length}`
}

/** 相对时间（面板呈现）：刚刚 / N 分钟前 / N 小时前 / N 天前；解析不了返回 undefined */
export function relativeOf(iso?: string): string | undefined {
  if (iso === undefined) return undefined
  const t = Date.parse(iso)
  if (Number.isNaN(t)) return undefined
  const mins = Math.max(0, Math.round((Date.now() - t) / 60_000))
  if (mins < 1) return '刚刚'
  if (mins < 60) return `${mins} 分钟前`
  const hours = Math.round(mins / 60)
  if (hours < 24) return `${hours} 小时前`
  return `${Math.round(hours / 24)} 天前`
}

/** 严重度排序：落后（降序）→ 变基 → 未建 → 新鲜（同名稳定）；问题仓置顶扫视即达 */
export function sortRows(rows: readonly RepoView[]): RepoView[] {
  const rank = (v: RepoView) =>
    v.behind === 0 ? 3 : v.behind === 'unbuilt' ? 2 : v.behind === 'diverged' ? 1 : 0
  return [...rows].sort((a, b) => rank(a) - rank(b) || (typeof b.behind === 'number' && typeof a.behind === 'number' ? b.behind - a.behind : 0) || a.name.localeCompare(b.name))
}

/** 总览条的分段计数（只取非零段，渲染时过滤） */
export function summaryParts(v: readonly RepoView[]): { label: string; count: number; color?: string }[] {
  const of = (pred: (s: RepoView) => boolean) => v.filter(pred).length
  return [
    { label: '新鲜', count: of(s => s.behind === 0), color: 'green' },
    { label: '落后', count: of(s => typeof s.behind === 'number' && s.behind > 0), color: 'yellow' },
    { label: '变基', count: of(s => s.behind === 'diverged'), color: 'red' },
    { label: '未建', count: of(s => s.behind === 'unbuilt') },
  ]
}

/** 状态三重编码的图标与颜色（图标+颜色+文字，不只靠颜色——a11y） */
function markOf(v: RepoView): { mark: string; color: string | undefined } {
  if (v.behind === 0) return { mark: '●', color: 'green' }
  if (v.behind === 'unbuilt') return { mark: '○', color: undefined }
  if (v.behind === 'diverged') return { mark: '✕', color: 'red' }
  return { mark: '▲', color: 'yellow' }
}

/** 仓库行（纯函数）：健康单行收起、问题两行卡（行 1 图标+名+徽标，行 2 dim 详情） */
export function rowTextsOf(v: RepoView): string[] {
  const { mark } = markOf(v)
  const at = v.commit !== undefined ? `${v.branch ?? '—'} @ ${v.commit.slice(0, 9)}` : undefined
  const rel = relativeOf(v.updated)
  if (v.behind === 0) return [`${mark} ${v.name}  ${at ?? ''}${rel !== undefined ? ` · ${rel}` : ''}`.trimEnd()]
  const badge = v.behind === 'unbuilt' ? '未建图' : v.behind === 'diverged' ? '已变基' : `落后 ${v.behind}`
  const detail =
    v.behind === 'unbuilt'
      ? '接入: /code-review-graph:setup'
      : v.behind === 'diverged'
        ? `在旧提交 · ${MANUAL_HINT}`
        : `${at ?? ''}${rel !== undefined ? ` · ${rel}` : ''}`.replace(/^ · /, '').trim()
  return [`${mark} ${v.name}  ${badge}`, detail === '' ? ' ' : `  ${detail}`]
}

function nameOf(path: string): string {
  return path.replace(/\/+$/, '').split('/').at(-1) ?? path
}

/** 跑一个命令拿结果；起不来/超时按 undefined 处理（静默） */
function runOf($: Engine, argv: readonly string[], timeoutMs: number) {
  return $.process.run(argv, { timeoutMs }).catch(() => undefined)
}

/** 查一个仓库的呈现状态（面板行数据源） */
async function viewOf($: Engine, repo: string): Promise<RepoView> {
  const status = await runOf($, ['code-review-graph', 'status', '--repo', repo], 15_000)
  const meta =
    status !== undefined && status.exitCode === 0 ? graphMetaOf(status.stdout) : undefined
  const name = nameOf(repo)
  if (meta === undefined) return { name, repo, behind: 'unbuilt' }

  const count = await runOf(
    $,
    ['git', '-C', repo, 'rev-list', '--count', `${meta.commit}..HEAD`],
    10_000,
  )
  const behind =
    count !== undefined && count.exitCode === 0 ? Number(count.stdout.trim()) : 'diverged'
  return { name, repo, branch: meta.branch, commit: meta.commit, behind, updated: meta.updated }
}

/** 判断要不要自动更新（落后且已建图） */
function behindOf(v: RepoView): number | 'diverged' | undefined {
  return v.behind === 'unbuilt' || v.behind === 0 ? undefined : v.behind
}

/** 对一个落后仓库跑增量更新：base 显式给图谱 commit（CLI 默认 HEAD~1 会漏多提交） */
async function updateTo($: Engine, repo: string, commit: string): Promise<boolean> {
  const ran = await runOf(
    $,
    ['code-review-graph', 'update', '--skip-flows', '--repo', repo, '--base', commit],
    UPDATE_TIMEOUT_MS,
  )
  return ran !== undefined && ran.exitCode === 0
}

// 去抖的待触发刷新 + 自动更新重试护栏（模块级：validate 要求 $ 只传给模块顶层函数）
let pending: Timer | undefined

/** 上次自动更新失败时该仓库的 HEAD：同一 HEAD 不再重试（等下一次提交/切分支） */
const attempted = new Map<string, string>()

/** 安排一次延迟刷新，覆盖上一次未触发的（去抖） */
function scheduleRefresh($: Engine, delayMs: number) {
  pending?.cancel()
  pending = $.clock.after(delayMs, () => {
    pending = undefined
    void refresh($)
  })
}

/** 检查一轮：读配置 → 逐仓库查状态 → 视图落模块状态 → 自动追平 → 状态行+面板刷新。 */
async function refresh($: Engine): Promise<void> {
  let line: string | undefined
  try {
    const parsed = await $.process.run(['python3', '-c', PARSE_CONFIG, CONFIG_PATH], {
      timeoutMs: 15_000,
    })
    if (parsed.exitCode === 0) {
      const config = JSON.parse(parsed.stdout) as Config
      const targets = targetsOf(config)

      // 第一遍：查状态填视图
      const first: RepoView[] = []
      for (const repo of targets) first.push(await viewOf($, repo))
      view = first
      configured = true

      const stale = first.filter(v => behindOf(v) !== undefined)
      if (stale.length > 0 && config.auto_update) {
        $.ui.status(statusLineOf(first, 'updating', true))
        for (const v of stale) {
          const head = await runOf($, ['git', '-C', v.repo, 'rev-parse', 'HEAD'], 10_000)
          if (head === undefined || head.exitCode !== 0) continue
          const headSha = head.stdout.trim()
          if (attempted.get(v.repo) === headSha) continue // 同一 HEAD 已试过失败，不重试
          attempted.set(v.repo, headSha)
          await updateTo($, v.repo, v.commit ?? '')
        }
        // 第二遍：复查（追平的清、没追平的落回手动提示）
        const second: RepoView[] = []
        for (const repo of targets) second.push(await viewOf($, repo))
        view = second
        const still = second.filter(v => behindOf(v) !== undefined)
        if (still.length === 0) {
          attempted.clear()
          line = undefined // 走「健康常亮」分支
        } else {
          line = statusLineOf(second, 'fallback', true)
        }
      } else if (stale.length > 0) {
        line = statusLineOf(first, 'manual', true) // 关了自动：只提示
      } else {
        attempted.clear() // 全部新鲜，清重试护栏
      }
      if (line === undefined) line = statusLineOf(view, undefined, true)
    } else {
      configured = false // 未配置/未启用：清行清视图
      view = []
    }
  } catch {
    configured = false // 任何失败静默：清行，不报错
    view = []
  }
  checkedAt = Date.now()
  try {
    $.ui.status(line ?? statusLineOf(view, undefined, configured))
  } catch {
    // 绘制面不可用（claude -p 等无 UI 会话）时忽略
  }
  try {
    $.ui.invalidate('ui.render') // 面板跟着新数据重绘
  } catch {
    // 同上
  }
}

/** 面板单仓行文案（rowTextsOf 取代）：健康单行收起、问题两行卡 */

/**
 * 注册 mod 的 hook：session.start 起周期检查 + 首查 + /crg 面板命令与自动恢复；
 * Bash 跑完后若命令移动了 git HEAD，去抖即时刷新；ui.render 画面板仪表盘。
 */
export function register(on: On) {
  on('session.start', async ($, e, next) => {
    $.clock.every(CHECK_INTERVAL_MS, () => void refresh($))
    scheduleRefresh($, FIRST_DELAY_MS)
    // 用户开过面板 → 跨会话自动恢复（mod 自开仅宽终端摆位，不抢焦点）
    if ((await $.store.get('paneOpen')) === true) {
      await $.ui.open({ id: PANE_ID, title: 'code-review-graph 图谱状态', closeOnEscape: true })
    }
    // 命令注册放最后：名字撞车抛错时上面的检查不受影响
    await $.command.register({ name: 'crg', description: '图谱新鲜度面板', immediate: true })
    return next(e)
  })

  on('command.run', { command: 'crg' }, async $ => {
    await $.ui.open({ id: PANE_ID, title: 'code-review-graph 图谱状态', focus: true, closeOnEscape: true })
    await $.store.set('paneOpen', true)
    return {} // 会话记录不打印
  })

  on('ui.close', async ($, e, next) => {
    if (e.id === PANE_ID) await $.store.set('paneOpen', false)
    return next(e)
  })

  // 仪表盘布局（状态页范式：总览条 → 严重度排序的仓库卡 → 图例）。
  // 状态三重编码：图标 + 颜色 + 文字（不只靠颜色）；VS Code 忽略 mono/weight 等
  // prop 时语义不丢（图标与文字承载状态）。
  on('ui.render', { component: 'Pane' }, async ($, e, next) => {
    if (e.requestId !== PANE_ID) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)
    const time = checkedAt === 0 ? '—' : new Date(checkedAt).toLocaleTimeString()
    const rows = sortRows(view)
    const summary = summaryParts(view).filter(s => s.count > 0)

    return Box({
      flexDirection: 'column',
      children: [
        // 头部：标题 + 检查时间
        Box({ flexDirection: 'row', columnGap: 2, children: [
          Text({ children: ['图谱状态'], bold: true }),
          Text({ children: [`检查于 ${time}`], dimColor: true }),
        ]}),
        Text({ children: [' '] }),
        // 总览条（非零段计数）+ 主操作
        Box({ flexDirection: 'row', columnGap: 3, children: [
          ...summary.map(s =>
            Text({ children: [`${s.count} ${s.label}`], color: s.color, bold: true }),
          ),
          Text({ children: ['│'], dimColor: true }),
          Button({ key: 'check', label: '立即检查 (r)', hotkey: 'r', onPress: () => void refresh($) }),
        ]}),
        Text({ children: [' '] }),
        Text({ children: ['─'.repeat(Math.max(8, Math.min(e.props.bodyColumns - 2, 48)))], dimColor: true }),
        Text({ children: [' '] }),
        // 仓库行：问题仓两行卡置顶，健康仓单行收起
        ...rows.flatMap(v => {
          const { color } = markOf(v)
          const [l1, l2] = rowTextsOf(v)
          const line1 = l1 ?? v.name
          const line2 = l2 ?? ''
          const badgeColored = v.behind === 0 || v.behind === 'unbuilt'
          return [
            Box({ flexDirection: 'row', columnGap: 1, children: [
              Text({ children: [line1.slice(0, 1)], color }),
              Text({ children: [v.name], bold: true }),
              Text({ children: [line1.slice(v.name.length + 2)], color: badgeColored ? undefined : color }),
            ]}),
            ...(v.behind === 0
              ? []
              : [Box({ flexDirection: 'row', children: [Text({ children: [line2], dimColor: true })] }), Text({ children: [' '] })]),
          ]
        }),
        ...(rows.length === 0
          ? [Text({ children: ['未配置（.claude/code-review-graph.yaml）——配置后状态行与面板生效'], dimColor: true })]
          : []),
        Text({ children: [' '] }),
        Text({ children: ['● 新鲜   ▲ 落后   ✕ 变基   ○ 未建'], dimColor: true }),
      ],
    })
  })

  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    const result = await next(e)
    if (movesHead(e.command)) scheduleRefresh($, REFRESH_DELAY_MS)
    return result
  }).catch(async (_$, _e, next) => {
    // 纯 observe 的兜底：本 hook 失败不能挡 Bash 执行（fail-open）
    return next(_e)
  })
}
