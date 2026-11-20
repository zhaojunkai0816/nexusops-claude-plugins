import type { Engine, On, Timer } from 'claude-code'

// —— 图谱新鲜度守护（code-review-graph 的 mod 组件）——
//
// 三件套：检测（observe）→ 自动追平 → 实时呈现；1.4.0 起加面板交互操作；1.6.0 起
// 加带状区自适应工具栏与 CRG 查询结果附着标注。
//
// 1. 检测：周期（180s）+ HEAD 移动类 git 操作后去抖 3s（等 post-commit hook 跑完），
//    对比 `code-review-graph status` 的 Built at commit 与 HEAD 的 rev-list count。
// 2. 自动追平：落后即自动跑 `update --skip-flows --base <图谱commit>`
//    （base 必须显式给图谱 commit：CLI 默认 HEAD~1，多 commits 落后会漏中间提交）；
//    同一 HEAD 只自动尝试一次；未追平（失败/已变基/`auto_update: false`）落回手动提示。
// 3. 实时呈现（健康也常亮，不再隐身）：带状区自适应工具栏（状态文本按健康度着色 +
//    行尾按钮——落后仓存在时多一枚 [更新落后] 一键修，平时只有 [面板]；带状区渲染时
//    清纯文本行防双行，不渲染的 surface 留纯状态行）。`/crg` 命令开**侧栏面板**（开过
//    一次跨会话自动恢复）。
// 4. 面板操作（交互操作台，1.4.0；1.5.0 起反馈全在面板内）：仓库行按钮**显式点击**
//    直接干活——[更新]（增量 update --base，幂等，健康仓也可手动刷；未建 [建图]/
//    变基 [重建] 走全量 build，update 建不了空图）、[诊断] 在**面板内**开操作菜单
//    （status 详情 / 全量重建 / 取消——选择留在面板，不弹主会话对话框不进会话流）；
//    multi 工作区还扫出**未接入**的 git 仓，[接入并建图] 一键 register + build +
//    写进 yaml repos（文案即确认）。反馈全在面板：按钮转「…中…」态 + 命令输出落
//    底部输出区（跨刷新留存）+ 操作后视图/状态行联动刷新，不弹 toast。
//    纪律：动作必须显式点击才执行；同仓操作进行中护栏防连点；
//    手动更新是用户意图，不受自动更新的 attempted 护栏限制（护栏只防自动重试烧）。
// 5. 查询结果附着标注（1.6.0）：Claude 调 CRG MCP 工具查图谱时若目标仓落后，在
//    **结果块现场**追加警示行 + [立即更新/建图/重建]（tool.call 记 tool_use_id→repo_root
//    映射，ToolResult 按 id 归仓；原渲染 next(e) 引用原样保留）。目标新鲜/非守护仓 →
//    直通零噪音。防「拿过期图谱结论改代码」的静默错误。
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

// —— python 解释器探测（Windows 无 python3 常名，仅 python/py；解释器解析链 + 进程级缓存）——
/** 候选统一 python3 → python → py：macOS/Linux 首个即中；Windows 上 python3 spawn 失败
 *  （ENOENT，mod 运行时无 process 全局，不判平台）自然落到 python/py。
 *  WindowsApps 的 python 商店 stub --version 退出码非 0，探测同样跳过，无须特判。 */
const PY_CANDIDATES: readonly string[] = ['python3', 'python', 'py']

let pyProbe: Promise<string | null> | undefined

/** 探测 PATH 上可用的 python 解释器（进程级缓存含 in-flight；全缺返回 null，调用方静默跳过——失败静默红线）。
 *  settings hook 侧无 python 依赖；本 mod 的配置解析/接入写 yaml 都经此解析，两端口径一致。 */
export function resolvePython($: Engine): Promise<string | null> {
  pyProbe ??= (async () => {
    for (const cand of PY_CANDIDATES) {
      const ok = await $.process
        .run([cand, '--version'], { timeoutMs: 3_000 })
        .then(r => r.exitCode === 0)
        .catch(() => false)
      if (ok) return cand
    }
    return null
  })()
  return pyProbe
}

/** 状态行尾的手动兜底指引（/crg 面板：仓库行 [更新]/[建图]/[重建] 一键修） */
const MANUAL_HINT = '手动更新：/crg 面板'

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

// —— 实时视图（模块级状态：refresh 填、状态行/带状区与面板读）——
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
      s.behind === 'diverged' ? `${s.name} 的图谱基于旧提交` : `${s.name} 落后 ${s.behind} 次提交`
    const [first] = stale
    const body =
      stale.length === 1 && first !== undefined
        ? first.behind === 'diverged'
          ? '提交历史已变，图谱需重建'
          : `图谱落后 ${first.behind} 次提交`
        : `图谱落后： ${stale.map(part).join('、')}`
    const tail =
      mode === 'updating'
        ? '正在更新图谱'
        : mode === 'fallback'
          ? `自动更新未追平，${MANUAL_HINT}`
          : MANUAL_HINT.replace('手动更新：', '更新：')
    return `${body} · ${tail}`
  }
  if (v.every(s => s.behind === 'unbuilt')) return `图谱未建 · 接入方式：/code-review-graph:setup`
  const fresh = v.filter(s => s.behind === 0).length
  if (v.length === 1) {
    const only = v[0]
    const at = only !== undefined && only.commit !== undefined ? ` · ${only.branch ?? '—'}@${only.commit.slice(0, 9)}` : ''
    return `图谱新鲜${at}`
  }
  return `图谱新鲜 ${fresh}/${v.length}`
}

/** 带状区状态行文案 = statusLineOf（bandLabelOf 已并入，未配置返回 undefined 不画） */

/** 立即检查（面板按钮）：点击即转「检查中…」态，完成恢复——反馈可见 */
let checking = false

async function checkNow($: Engine): Promise<void> {
  if (checking) return
  checking = true
  try {
    $.ui.invalidate('ui.render')
  } catch {
    // 无 UI 会话
  }
  try {
    await refresh($)
  } finally {
    checking = false
    try {
      $.ui.invalidate('ui.render')
    } catch {
      // 无 UI 会话
    }
  }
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
  const badge = v.behind === 'unbuilt' ? '未建图' : v.behind === 'diverged' ? '需重建' : `落后 ${v.behind}`
  const detail =
    v.behind === 'unbuilt'
      ? '接入方式：/code-review-graph:setup'
      : v.behind === 'diverged'
        ? `图谱基于旧提交 · ${MANUAL_HINT}`
        : `${at ?? ''}${rel !== undefined ? ` · ${rel}` : ''}`.replace(/^ · /, '').trim()
  return [`${mark} ${v.name}  ${badge}`, detail === '' ? ' ' : `  ${detail}`]
}

function nameOf(path: string): string {
  return path.replace(/[\\/]+$/, '').split(/[\\/]/).at(-1) ?? path
}

// —— 面板交互操作（1.4.0）：$ 只传给模块顶层函数——validate 硬约束 ——

/** 面板底部输出区（点按钮跑命令后填；refresh 不清空——操作结果跨刷新留存） */
export type ActionOutput = {
  repo: string
  label: string
  exitCode: number
  lines: readonly string[]
  /** 非空总行数（> lines.length 时渲染截尾提示） */
  total: number
}

let lastOutput: ActionOutput | undefined

/** 手动操作运行中护栏（同仓连点去重；完成即清） */
const running = new Set<string>()

/** 多仓工作区下发现但未接入守护的 git 仓（面板「未接入」区数据源） */
let outside: { name: string; repo: string }[] = []

/** CRG MCP 查询的 tool_use_id → 目标仓（tool.call 时记，ToolResult 标注时查） */
const queryTargets = new Map<string, string>()

function rememberQuery(toolUseId: string | undefined, repoRoot: string): void {
  if (toolUseId === undefined || toolUseId === '') return
  if (queryTargets.size >= 128) {
    const oldest = queryTargets.keys().next().value
    if (oldest !== undefined) queryTargets.delete(oldest)
  }
  queryTargets.set(toolUseId, repoRoot)
}

/** ToolResult 附着标注（目标仓 + 文案；目标仓新鲜/未知返回 undefined 不标） */
export type StaleNote = { repo: RepoView; text: string }

export function staleNoteOf(
  targets: ReadonlyMap<string, string>,
  v: readonly RepoView[],
  toolUseId: string,
): StaleNote | undefined {
  const noteOf = (r: RepoView): StaleNote | undefined => {
    if (r.behind === 'diverged') return { repo: r, text: `⚠ 图谱基于旧提交（${r.name} 的提交历史已变）· 此查询结果可能过期` }
    if (r.behind === 'unbuilt') return { repo: r, text: `⚠ ${r.name} 图谱未建 · 此查询可能空结果` }
    if (typeof r.behind === 'number' && r.behind > 0) return { repo: r, text: `⚠ 图谱落后 ${r.behind} 次提交（${r.name}）· 此查询结果可能过期` }
    return undefined
  }
  const repo = targets.get(toolUseId)
  if (repo !== undefined) {
    const hit = v.find(r => r.repo === repo)
    return hit === undefined ? undefined : noteOf(hit) // 查的不是守护内仓（别的 repo_root）：不标
  }
  // 没记到目标（工具没带 repo_root / 映射被逐出）：任一守护仓有问题才标，取最差的
  const worst =
    v.find(r => r.behind === 'diverged') ??
    [...v]
      .filter((r): r is RepoView & { behind: number } => typeof r.behind === 'number' && r.behind > 0)
      .sort((a, b) => b.behind - a.behind)[0] ??
    v.find(r => r.behind === 'unbuilt')
  return worst === undefined ? undefined : noteOf(worst)
}

/** 输出截尾（面板输出区最多 max 行，去空行） */
export function tailLinesOf(text: string, max = 12): string[] {
  return text.split('\n').map(l => l.trimEnd()).filter(l => l !== '').slice(-max)
}

/** [更新] 按钮文案（全状态可用）：未建 [建图]、变基 [重建]、其余 [更新]（幂等增量） */
export function healLabelOf(v: Pick<RepoView, 'behind'>): string {
  return v.behind === 'unbuilt' ? '建图' : v.behind === 'diverged' ? '重建' : '更新'
}

// 接入新仓时把仓库名追加进 yaml repos（python+pyyaml，仓库规范；显式点击才动配置。
// safe_dump 会重排格式——配置本由 :setup 生成、无注释，README 已注明）
const APPEND_REPO_PY = [
  'import sys, yaml',
  'p, name = sys.argv[1], sys.argv[2]',
  'try:',
  '    c = yaml.safe_load(open(p)) or {}',
  'except Exception:',
  '    sys.exit(1)',
  'repos = list(c.get("repos") or [])',
  'if name not in repos:',
  '    repos.append(name)',
  'c["repos"] = repos',
  'try:',
  '    with open(p, "w") as f:',
  '        yaml.safe_dump(c, f, allow_unicode=True, sort_keys=False)',
  'except Exception:',
  '    sys.exit(1)',
].join('\n')

/** 跑一个操作命令：点击即反馈（按钮转「更新中…」态，反馈全在面板内不弹 toast）→
 *  输出落面板输出区 → 视图/状态行刷新。 */
async function runAction(
  $: Engine,
  repo: string,
  name: string,
  label: string,
  argv: readonly string[],
): Promise<void> {
  try {
    try {
      $.ui.invalidate('ui.render') // 面板重绘出「更新中…」按钮态
    } catch {
      // 无 UI 会话（claude -p 等）
    }
    const ran = await $.process.run(argv, { timeoutMs: UPDATE_TIMEOUT_MS }).catch(() => undefined)
    const text = `${ran?.stdout ?? ''}\n${ran?.stderr ?? ''}`
    lastOutput = {
      repo: name,
      label,
      exitCode: ran?.exitCode ?? -1,
      lines: tailLinesOf(text),
      total: text.split('\n').filter(l => l.trim() !== '').length,
    }
    await refresh($) // 操作可能改变图谱状态 → 状态行/面板跟着新；输出区呈现结果
  } finally {
    running.delete(repo)
    try {
      $.ui.invalidate('ui.render') // 恢复按钮态
    } catch {
      // 无 UI 会话
    }
  }
}

/** 已在跑 → 跳过（按钮已在面板里转「更新中…」态，不需要额外提示） */
function busyGuard(repo: string): boolean {
  return running.has(repo)
}

/** 手动更新（行按钮，全状态可用）：未建/变基走全量 build（update 建不了空图）；其余走幂等增量 update --base */
async function healRepo($: Engine, v: RepoView): Promise<void> {
  if (busyGuard(v.repo)) return
  running.add(v.repo)
  if (v.behind === 'unbuilt' || v.behind === 'diverged') {
    await runAction($, v.repo, v.name, v.behind === 'unbuilt' ? '建图' : '全量重建', [
      'code-review-graph',
      'build',
      '--repo',
      v.repo,
    ])
  } else {
    await runAction($, v.repo, v.name, '更新', [
      'code-review-graph',
      'update',
      '--skip-flows',
      '--repo',
      v.repo,
      '--base',
      v.commit ?? '',
    ])
  }
}

/** 诊断（行按钮）：面板内开该仓的操作菜单（status 详情 / 全量重建 / 取消）——选择留在面板，
 *  不弹主会话对话框（$.ui.ask 会以 AskUserQuestion 出现在会话流里，抢主会话焦点）。 */
let actionMenu: { repo: string; name: string } | undefined

function diagRepo($: Engine, v: RepoView): void {
  actionMenu = { repo: v.repo, name: v.name }
  try {
    $.ui.invalidate('ui.render')
  } catch {
    // 无 UI 会话
  }
}

/** 菜单里点了具体操作：收起菜单跑命令（status 只读 / 全量重建） */
async function menuRun($: Engine, v: RepoView, kind: 'status' | 'rebuild'): Promise<void> {
  actionMenu = undefined
  if (busyGuard(v.repo)) {
    try {
      $.ui.invalidate('ui.render')
    } catch {
      // 无 UI 会话
    }
    return
  }
  running.add(v.repo)
  if (kind === 'rebuild') {
    await runAction($, v.repo, v.name, '全量重建', ['code-review-graph', 'build', '--repo', v.repo])
  } else {
    await runAction($, v.repo, v.name, 'status', ['code-review-graph', 'status', '--repo', v.repo])
  }
}

/** 收起操作菜单（取消） */
function menuClose($: Engine): void {
  actionMenu = undefined
  try {
    $.ui.invalidate('ui.render')
  } catch {
    // 无 UI 会话
  }
}

/** 接入未接仓（[接入并建图] 按钮——文案即确认，选择留在面板不弹主会话窗）：
 *  register（CLI 注册表）→ yaml repos 追加 → build 建图；结果落面板输出区，刷新纳入守护。 */
async function adoptRepo($: Engine, v: { name: string; repo: string }): Promise<void> {
  if (busyGuard(v.repo)) return
  running.add(v.repo)
  try {
    try {
      $.ui.invalidate('ui.render') // 按钮转「接入中…」态
    } catch {
      // 无 UI 会话
    }
    const steps: { label: string; ran: { exitCode: number; stdout: string } | undefined }[] = []
    const py = await resolvePython($)
    steps.push({
      label: 'register',
      ran: await $.process.run(['code-review-graph', 'register', v.repo], { timeoutMs: UPDATE_TIMEOUT_MS }).catch(() => undefined),
    })
    steps.push({
      label: 'config',
      ran:
        py === null
          ? undefined
          : await $.process.run([py, '-c', APPEND_REPO_PY, CONFIG_PATH, v.name], { timeoutMs: 15_000 }).catch(() => undefined),
    })
    steps.push({
      label: 'build',
      ran: await $.process.run(['code-review-graph', 'build', '--repo', v.repo], { timeoutMs: UPDATE_TIMEOUT_MS }).catch(() => undefined),
    })
    const bad = steps.find(s => s.ran === undefined || s.ran.exitCode !== 0)
    const stepText = steps
      .map(s => `${s.label}: ${s.ran === undefined ? (s.label === 'config' && py === null ? '未找到 python（python3/python/py）' : '超时/无法启动') : `exit ${s.ran.exitCode} ${(s.ran.stdout.split('\n')[0] ?? '').trim()}`}`)
      .join('\n')
    lastOutput = {
      repo: v.name,
      label: '接入',
      exitCode: bad === undefined ? 0 : (bad.ran?.exitCode ?? -1),
      lines: tailLinesOf(stepText),
      total: steps.length,
    }
    await refresh($) // 配置已带上 → 状态行/面板纳入守护
  } finally {
    running.delete(v.repo)
    try {
      $.ui.invalidate('ui.render')
    } catch {
      // 无 UI 会话
    }
  }
}

/** 扫 workspace_root 一层子目录里的 git 仓，排除已配置的（上限 8 个防巨工作区刷屏） */
async function discoverOf($: Engine, config: Config): Promise<{ name: string; repo: string }[]> {
  try {
    const root = config.workspace_root.replace(/\/+$/, '')
    const entries = await $.fs.list(root).catch(() => undefined)
    if (entries === undefined) return []
    const known = new Set(targetsOf(config))
    const found: { name: string; repo: string }[] = []
    for (const entry of entries) {
      if (entry.kind !== 'dir' || entry.name.startsWith('.')) continue
      const repo = `${root}/${entry.name}`
      if (known.has(repo)) continue
      if ((await $.fs.exists(`${repo}/.git`).catch(() => false)) !== true) continue
      found.push({ name: entry.name, repo })
      if (found.length >= 8) break
    }
    return found
  } catch {
    return []
  }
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
    const py = await resolvePython($)
    const parsed =
      py === null
        ? undefined
        : await $.process.run([py, '-c', PARSE_CONFIG, CONFIG_PATH], { timeoutMs: 15_000 })
    if (parsed !== undefined && parsed.exitCode === 0) {
      const config = JSON.parse(parsed.stdout) as Config
      const targets = targetsOf(config)

      // 第一遍：查状态填视图
      const first: RepoView[] = []
      for (const repo of targets) first.push(await viewOf($, repo))
      view = first
      configured = true
      // multi：扫 workspace 下未接入的 git 仓（面板「未接入」区；失败静默为空）
      outside = config.mode === 'multi' && config.workspace_root !== '' ? await discoverOf($, config) : []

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
      outside = []
    }
  } catch {
    configured = false // 任何失败静默：清行，不报错
    view = []
    outside = []
  }
  checkedAt = Date.now()
  try {
    $.ui.status(line ?? statusLineOf(view, undefined, configured))
  } catch {
    // 绘制面不可用（claude -p 等无 UI 会话）时忽略
  }
  try {
    $.ui.invalidate('ui.render') // 面板与带状区跟着新数据重绘
  } catch {
    // 同上
  }
}

/** 面板单仓行文案（rowTextsOf 取代）：健康单行收起、问题两行卡 */

/** 开面板（带焦点）并记偏好——带状区按钮与 /crg 命令共用入口 */
async function openPane($: Engine): Promise<void> {
  await $.ui.open({ id: PANE_ID, title: 'code-review-graph 图谱状态', focus: true, closeOnEscape: true })
  await $.store.set('paneOpen', true)
}

/** 带状区快捷动作：更新全部落后仓（每仓走 healRepo——增量快、护栏防重、面板见「更新中…」态） */
function updateStale($: Engine): void {
  for (const v of view) {
    if (typeof v.behind === 'number' && v.behind > 0) void healRepo($, v)
  }
}

/**
 * 注册 mod 的 hook：session.start 起周期检查 + 首查 + /crg 面板命令与自动恢复；
 * Bash 跑完后若命令移动了 git HEAD，去抖即时刷新；ui.render 画面板仪表盘、带状区
 * 工具栏与 CRG 查询结果附着标注；tool.call 记 CRG 查询的 repo 归属。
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
    await openPane($)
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
          Button({ key: 'check', label: checking ? '检查中…' : '立即检查 (r)', hotkey: 'r', onPress: () => void checkNow($) }),
        ]}),
        Text({ children: [' '] }),
        Text({ children: ['─'.repeat(Math.max(8, Math.min(e.props.bodyColumns - 2, 48)))], dimColor: true }),
        Text({ children: [' '] }),
        // 仓库行：问题仓两行卡置顶，健康仓单行收起；行尾操作按钮（[同步/建图/重建]
        // 全状态可用 + [诊]——VS Code 无 hotkey 靠点击，语义不丢）
        ...rows.flatMap(v => {
          const { color } = markOf(v)
          const [l1, l2] = rowTextsOf(v)
          const line1 = l1 ?? v.name
          const line2 = l2 ?? ''
          const badgeColored = v.behind === 0 || v.behind === 'unbuilt'
          const inFlight = running.has(v.repo) // 点击后的「进行中」态（runAction 起/止 invalidate 联动）
          return [
            Box({ flexDirection: 'row', columnGap: 1, children: [
              Text({ children: [line1.slice(0, 1)], color }),
              Text({ children: [v.name], bold: true }),
              Text({ children: [line1.slice(v.name.length + 2)], color: badgeColored ? undefined : color }),
              Button({
                key: `heal-${v.repo}`,
                label: inFlight ? `${healLabelOf(v)}中…` : healLabelOf(v),
                plain: true,
                dimColor: inFlight,
                onPress: () => void healRepo($, v),
              }),
              Button({ key: `diag-${v.repo}`, label: '诊断', plain: true, dimColor: inFlight, onPress: () => diagRepo($, v) }),
            ]}),
            ...(v.behind === 0
              ? []
              : [Box({ flexDirection: 'row', children: [Text({ children: [line2], dimColor: true })] }), Text({ children: [' '] })]),
          ]
        }),
        // 操作菜单（[诊断] 打开——选择留在面板内，不弹主会话对话框）
        ...(actionMenu !== undefined
          ? [
              Text({ children: [' '] }),
              Box({ flexDirection: 'row', columnGap: 1, children: [
                Text({ children: [`▸ ${actionMenu.name} · 选操作：`], dimColor: true }),
                Button({
                  key: 'menu-status',
                  label: 'status 详情',
                  plain: true,
                  onPress: () => {
                    const target = view.find(r => r.repo === actionMenu?.repo)
                    if (target !== undefined) void menuRun($, target, 'status')
                  },
                }),
                Button({
                  key: 'menu-rebuild',
                  label: '全量重建',
                  plain: true,
                  onPress: () => {
                    const target = view.find(r => r.repo === actionMenu?.repo)
                    if (target !== undefined) void menuRun($, target, 'rebuild')
                  },
                }),
                Button({ key: 'menu-cancel', label: '取消', plain: true, onPress: () => menuClose($) }),
              ]}),
            ]
          : []),
        // 未接入区：workspace 下发现但不在配置里的 git 仓，[接入] 一键 register+build+进配置
        ...(outside.length > 0
          ? [
              Text({ children: [' '] }),
              Text({ children: [`＋ 未接入（${outside.length} 个，workspace 下发现）`], dimColor: true }),
              ...outside.map(o =>
                Box({ flexDirection: 'row', columnGap: 1, children: [
                  Text({ children: ['＋'], dimColor: true }),
                  Text({ children: [o.name], bold: true }),
                  Button({
                    key: `adopt-${o.repo}`,
                    label: running.has(o.repo) ? '接入中…' : '接入并建图',
                    plain: true,
                    dimColor: running.has(o.repo),
                    onPress: () => void adoptRepo($, o),
                  }),
                ]}),
              ),
            ]
          : []),
        ...(rows.length === 0
          ? [Text({ children: ['未配置（.claude/code-review-graph.yaml）——配置后状态行与面板生效'], dimColor: true })]
          : []),
        Text({ children: [' '] }),
        // 图例（与仓库行同色编码：绿/黄/红/灰）
        Box({ flexDirection: 'row', columnGap: 2, children: [
          Text({ children: ['● 新鲜'], color: 'green' }),
          Text({ children: ['▲ 落后'], color: 'yellow' }),
          Text({ children: ['✕ 需重建'], color: 'red' }),
          Text({ children: ['○ 未建'], dimColor: true }),
        ]}),
        // 操作输出区（最近一次按钮命令的结果，跨刷新留存；✓ 绿 / exit 红，可清空）
        ...(lastOutput !== undefined
          ? [
              Text({ children: [' '] }),
              Box({ flexDirection: 'row', justifyContent: 'space-between', children: [
                Text({
                  children: [`▸ ${lastOutput.repo} · ${lastOutput.label} · ${lastOutput.exitCode === 0 ? '✓' : `exit ${lastOutput.exitCode}`}`],
                  color: lastOutput.exitCode === 0 ? 'green' : 'red',
                }),
                Button({
                  key: 'clear-output',
                  label: '清空',
                  plain: true,
                  onPress: () => {
                    lastOutput = undefined
                    try {
                      $.ui.invalidate('ui.render')
                    } catch {
                      // 无 UI 会话
                    }
                  },
                }),
              ]}),
              ...lastOutput.lines.map(l =>
                Text({ children: [l.slice(0, Math.max(20, Math.min(e.props.bodyColumns - 2, 100)))], dimColor: true }),
              ),
              ...(lastOutput.total > lastOutput.lines.length
                ? [Text({ children: [`（截尾：共 ${lastOutput.total} 行，还剩 ${lastOutput.total - lastOutput.lines.length} 行）`], dimColor: true })]
                : []),
            ]
          : []),
      ],
    })
  })

  // 输入框上方带状区：**自适应迷你工具栏**——状态文本按健康度着色（变基红/落后黄/未建
  // dim），右侧按钮随状态自适应（落后仓存在 → [更新落后] 一键修，平时只有 [面板]）。
  // 谁渲染谁负责清：带状区画了就把纯文本 $.ui.status 清掉（防同一信息双行）。
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const text = statusLineOf(view, undefined, configured)
    if (text === undefined) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)
    try {
      $.ui.status(undefined) // 带状区承载状态行：清纯文本行
    } catch {
      // 无 UI 会话
    }
    const stale = view.filter(s => typeof s.behind === 'number' && s.behind > 0)
    const color = view.some(s => s.behind === 'diverged') ? 'red' : stale.length > 0 ? 'yellow' : undefined
    const allUnbuilt = view.length > 0 && view.every(s => s.behind === 'unbuilt')
    return Box({
      flexDirection: 'row',
      justifyContent: 'space-between',
      children: [
        Text({ children: [text], color, dimColor: allUnbuilt }),
        Box({ flexDirection: 'row', columnGap: 1, children: [
          ...(stale.length > 0
            ? [
                Button({
                  key: 'band-update-all',
                  label: running.size > 0 ? '更新中…' : '更新落后',
                  plain: true,
                  onPress: () => updateStale($),
                }),
              ]
            : []),
          Button({ key: 'crg-band-open', label: '面板', plain: true, onPress: () => void openPane($) }),
        ]}),
      ],
    })
  })

  // CRG MCP 查询的 repo 归属（observe）：tool.call 带 repo_root 入参，记 tool_use_id → 仓
  // （ToolResult 不带入参，标注靠这张映射查目标仓）
  on('tool.call', { tool: /^mcp__code-review-graph__/ }, ($, e, next) => {
    try {
      const input = e as {
        tool_use_id?: unknown
        repo_root?: unknown
        input?: { repo_root?: unknown }
        args?: { repo_root?: unknown }
      }
      const rr =
        typeof input.repo_root === 'string'
          ? input.repo_root
          : typeof input.input?.repo_root === 'string'
            ? input.input.repo_root
            : typeof input.args?.repo_root === 'string'
              ? input.args.repo_root
              : undefined
      if (rr !== undefined) rememberQuery(input.tool_use_id as string | undefined, rr)
    } catch {
      // 静默
    }
    return next(e)
  }).catch(async (_$, _e, next) => next(_e))

  // CRG 查询结果的附着标注：Claude 拿到的图谱结果若是过期时点产的，在**结果块现场**
  // 追加警示行 + [立即更新]——面板/带状区给不了的位置价值（信息被消费的地方提醒）。
  // 目标仓新鲜/不是守护内仓 → next(e) 直通一个像素不多画（零噪音）。
  on('ui.render', { component: 'ToolResult', tool: /^mcp__code-review-graph__/ }, async ($, e, next) => {
    const note = staleNoteOf(queryTargets, view, e.tool_use_id)
    if (note === undefined || !configured) return next(e)
    const original = await next(e) // 引擎（或后续 mod）的原渲染引用，原样保留
    try {
      const { Box, Text, Button } = $.ui.resolve(e)
      return Box({
        flexDirection: 'column',
        children: [
          original as never,
          Box({ flexDirection: 'row', columnGap: 1, children: [
            Text({ children: [note.text], color: 'yellow' }),
            Button({
              key: `stale-heal-${e.tool_use_id}`,
              label: note.repo.behind === 'unbuilt' ? '建图' : note.repo.behind === 'diverged' ? '重建' : '立即更新',
              plain: true,
              onPress: () => {
                // 按下去时取最新视图里的该仓（渲染快照可能已过期），查不到再用快照
                void healRepo($, view.find(r => r.repo === note.repo.repo) ?? note.repo)
              },
            }),
          ]}),
        ],
      })
    } catch {
      return original // 包不上就原样返回，绝不破坏原渲染
    }
  }).catch(async (_$, _e, next) => next(_e))

  on('tool.call', { tool: 'Bash' }, async ($, e, next) => {
    const result = await next(e)
    if (movesHead(e.command)) scheduleRefresh($, REFRESH_DELAY_MS)
    return result
  }).catch(async (_$, _e, next) => {
    // 纯 observe 的兜底：本 hook 失败不能挡 Bash 执行（fail-open）
    return next(_e)
  })
}
