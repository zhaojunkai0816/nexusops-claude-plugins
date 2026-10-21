import type { Engine, On, Timer } from 'claude-code'

// —— 图谱新鲜度守护（code-review-graph 的 mod 组件）——
//
// 纯 observe 挂载、带自动修复：不拦截事件、不改行为，只在输入框上方维护一行
// 状态（$.ui.status）。图谱靠 git post-commit hook「提交即增量更新」，hook 未装 /
// CLI 缺失 / 仓外提交都会静默落后。本 mod 周期检查（180s）+ HEAD 移动类 git
// 操作后即时检查（去抖 3s，等 hook 跑完），对比 `code-review-graph status` 的
// Built at commit 与 HEAD：
//
// - 落后 → **自动跑增量更新**（`update --skip-flows --base <图谱commit>`——
//   base 必须显式给图谱 commit：CLI 默认 HEAD~1，多 commits 落后会漏中间提交）
//   → 追平即清行；
// - 自动更新没追平（失败/图谱 commit 已不可达/配置 auto_update: false）→
//   状态行落回**手动提示**（/code-review-graph:update），同一 HEAD 不重试。
//
// 边界（与 /code-review-graph:doctor 分工）：只管「已建图但落后」的追平；
// 未配置 / 未建图 / 未注册等结构性问题不刷存在感，留给 doctor 诊断。
// 一切失败静默（对齐仓库「hook 失败静默」红线），不弹错、不阻塞。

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

/** 状态行尾的手动兜底指引 */
const MANUAL_HINT = '手动: /code-review-graph:update'

// python3 + pyyaml 解析配置（仓库规范：复杂配置不做手写 YAML 解析）。
// 配置路径经 argv 传入，python 子进程继承会话 cwd（process.run 默认），
// 相对路径语义与 install-git-hooks.sh 一致；enabled 非 true / 文件缺失 /
// YAML 语法错一律 exit 1，上层按「未启用」静默处理。auto_update 缺省 true。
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

/** 一个落后中的仓库 */
export type StaleRepo = {
  /** 仓库名（路径尾段，展示用） */
  name: string
  /** 仓库路径 */
  repo: string
  /** 图谱所在 commit（update 的 --base） */
  commit: string
  /** 落后 HEAD 的 commit 数；图谱 commit 已不在当前历史（rebase/squash 后）为 'diverged' */
  behind: number | 'diverged'
}

/** 状态行的三种形态：手动提示 / 自动更新中 / 自动未追平落回手动 */
export type StatusMode = 'manual' | 'updating' | 'fallback'

/** 从 `code-review-graph status` 输出取图谱所在 commit；无图谱（空图/报错）返回 undefined */
export function graphCommitOf(statusOut: string): string | undefined {
  const m = /Built at commit:\s*([0-9a-f]{7,40})/.exec(statusOut)
  return m?.[1]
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

/** 组状态行文案：无落后返回 undefined（清状态行）；有则一行短文案 + 模式对应尾注 */
export function statusTextOf(
  stale: readonly StaleRepo[],
  mode: StatusMode,
): string | undefined {
  if (stale.length === 0) return undefined
  const part = (s: StaleRepo) =>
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

function nameOf(path: string): string {
  return path.replace(/\/+$/, '').split('/').at(-1) ?? path
}

/** 跑一个命令拿结果；起不来/超时按 undefined 处理（静默） */
function runOf($: Engine, argv: readonly string[], timeoutMs: number) {
  return $.process.run(argv, { timeoutMs }).catch(() => undefined)
}

/** 查一个仓库的落后量：无图谱返回 undefined（留给 doctor，不报不修） */
async function stalenessOf(
  $: Engine,
  repo: string,
): Promise<{ name: string; repo: string; commit: string; behind: number | 'diverged' } | undefined> {
  const status = await runOf($, ['code-review-graph', 'status', '--repo', repo], 15_000)
  const commit =
    status !== undefined && status.exitCode === 0 ? graphCommitOf(status.stdout) : undefined
  if (commit === undefined) return undefined

  const count = await runOf($, ['git', '-C', repo, 'rev-list', '--count', `${commit}..HEAD`], 10_000)
  const behind =
    count !== undefined && count.exitCode === 0 ? Number(count.stdout.trim()) : 'diverged'
  if (behind === 0 || Number.isNaN(behind)) return undefined
  return { name: nameOf(repo), repo, commit, behind }
}

/** 对一个落后仓库跑增量更新：base 显式给图谱 commit（CLI 默认 HEAD~1 会漏多提交） */
async function updateTo(
  $: Engine,
  repo: string,
  commit: string,
): Promise<boolean> {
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

/** 检查一轮：读配置 → 逐仓库算落后 → 自动追平 → 仍落后落回手动提示。任何失败静默。 */
async function refresh($: Engine): Promise<void> {
  let text: string | undefined
  try {
    const parsed = await $.process.run(['python3', '-c', PARSE_CONFIG, CONFIG_PATH], {
      timeoutMs: 15_000,
    })
    if (parsed.exitCode === 0) {
      const config = JSON.parse(parsed.stdout) as Config

      const targets = targetsOf(config)
      const stale: NonNullable<Awaited<ReturnType<typeof stalenessOf>>>[] = []
      for (const repo of targets) {
        const s = await stalenessOf($, repo)
        if (s !== undefined) stale.push(s)
      }

      if (stale.length === 0) {
        attempted.clear() // 全部追平，清重试护栏（text 保持 undefined → 清状态行）
      } else if (!config.auto_update) {
        text = statusTextOf(stale, 'manual') // 关了自动：只提示
      } else {
        $.ui.status(statusTextOf(stale, 'updating')) // 过程提示：自动更新中
        for (const s of stale) {
          const head = await runOf($, ['git', '-C', s.repo, 'rev-parse', 'HEAD'], 10_000)
          if (head === undefined || head.exitCode !== 0) continue
          const headSha = head.stdout.trim()
          if (attempted.get(s.repo) === headSha) continue // 同一 HEAD 已试过失败，不重试
          attempted.set(s.repo, headSha)
          await updateTo($, s.repo, s.commit)
        }
        // 复查：追平的清行，没追平的落回手动提示
        const remaining: typeof stale = []
        for (const repo of targets) {
          const s = await stalenessOf($, repo)
          if (s !== undefined) remaining.push(s)
        }
        if (remaining.length === 0) {
          attempted.clear() // text 保持 undefined → 清状态行
        } else {
          text = statusTextOf(remaining, 'fallback')
        }
      }
    }
    // else：未配置 / 未启用 / 语法错 → text 保持 undefined，清状态行
  } catch {
    text = undefined // 任何失败静默：清状态，不报错
  }
  try {
    $.ui.status(text)
  } catch {
    // 绘制面不可用（claude -p 等无 UI 会话）时忽略
  }
}

/**
 * 注册 mod 的 hook：session.start 起周期检查 + 首查；
 * Bash 工具跑完后若命令移动了 git HEAD，去抖即时刷新。
 */
export function register(on: On) {
  on('session.start', ($, e, next) => {
    $.clock.every(CHECK_INTERVAL_MS, () => void refresh($))
    scheduleRefresh($, FIRST_DELAY_MS)
    return next(e)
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
