import type { On, PluginOptions } from 'claude-code'

/** 命令返回结构（与 `$.process.run` 的结果同形）。 */
export interface ProcessResult {
  exitCode: number
  stdout: string
  stderr: string
}

/** 子进程流（`$.process.spawn` 的返回面）。 */
export interface SpawnStream {
  [Symbol.asyncIterator](): AsyncIterator<unknown>
}

/** openDashboard 只依赖引擎的进程与时钟两个面。 */
export interface DashboardEngine {
  process: {
    run: (argv: readonly string[], init?: { timeoutMs?: number }) => Promise<ProcessResult>
    spawn: (request: { argv: readonly string[] }) => SpawnStream
  }
  clock: {
    sleep: (ms: number) => Promise<void>
  }
}

/**
 * `/dashboard` 入口：启动（或复用）NexusOps 项目驾驶舱服务，并用系统浏览器打开。
 *
 * - 服务由 mod 会话托管：`$.process.spawn` 的子进程随模块卸载结束，不留守后台。
 * - 已在该端口运行时直接复用（多会话 / 重复执行不打架）。
 * - 浏览器拉起交给 `nexusops-dashboard open`（CLI 侧按平台处理 open / start / xdg-open）。
 * - 失败不阻塞会话：命令返回一句人话结论与下一步。
 */

/** 默认驾驶舱命令。 */
const DEFAULT_BIN = 'nexusops-dashboard'

/** 默认监听端口。 */
const DEFAULT_PORT = 7319

/** 启动后轮询就绪的间隔与次数。 */
const READY_POLL_MS = 250
const READY_POLL_COUNT = 24

/** 单次命令超时（open/status 只做本机探测，留足冷启动余量）。 */
const PROCESS_TIMEOUT_MS = 3_000

/** 命令返回结构（与 `$.process.run` 的结果同形）。 */
export interface ProcessResult {
  exitCode: number
  stdout: string
  stderr: string
}

/**
 * 驾驶舱命令：userConfig 覆盖优先，缺省从 PATH 找 `nexusops-dashboard`。
 *
 * @param options 插件选项
 * @returns 可执行文件或命令名
 */
export function binOf(options?: PluginOptions): string {
  const value = options?.DASHBOARD_BIN
  return typeof value === 'string' && value.trim() !== '' ? value.trim() : DEFAULT_BIN
}

/**
 * 驾驶舱端口：userConfig 覆盖优先，非法值回落默认。
 *
 * @param options 插件选项
 * @returns 1-65535 的整数端口
 */
export function portOf(options?: PluginOptions): number {
  const raw = options?.DASHBOARD_PORT
  const value = typeof raw === 'number' ? raw : typeof raw === 'string' ? Number(raw) : NaN
  return Number.isInteger(value) && value >= 1 && value <= 65535 ? value : DEFAULT_PORT
}

/**
 * 注册 `/dashboard` 命令（与引擎自带命令同名时静默让位）。
 *
 * @param command 命令名
 * @param description 命令描述
 * @returns 命令规格
 */
export function commandSpec(): { name: string; description: string } {
  return {
    name: 'dashboard',
    description: '启动并打开 NexusOps 项目驾驶舱（总览 / 覆盖率 / Hooks 门禁 / 观测台账）',
  }
}

/**
 * 跑一次驾驶舱子命令；无法启动返回 null（调用方给安装指引）。
 *
 * @param $ 引擎接口
 * @param bin 可执行文件
 * @param args 参数
 * @returns 进程结果或 null
 */
async function runDashboard(
  $: DashboardEngine,
  bin: string,
  args: readonly string[],
): Promise<ProcessResult | null> {
  try {
    return await $.process.run([bin, ...args], { timeoutMs: PROCESS_TIMEOUT_MS })
  } catch {
    return null
  }
}

/**
 * 后台消费子进程输出（保持子进程存活；会话结束随模块卸载终止）。
 * 收集 stderr 与退出码，供启动失败时回报一句可排查的原因。
 *
 * @param stream `$.process.spawn` 返回的流
 * @returns `{ stderr, state }`：stderr 累积器与进程终态
 */
function drain(stream: AsyncIterable<unknown>): {
  stderr: () => string
  state: () => { finished: boolean; exitCode: number | null }
} {
  let stderr = ''
  let finished = false
  let exitCode: number | null = null
  void (async () => {
    try {
      const iterator = stream[Symbol.asyncIterator]()
      for (;;) {
        const step = await iterator.next()
        if (step.done === true) {
          const result = step.value as { code?: unknown } | undefined
          exitCode = typeof result?.code === 'number' ? result.code : 0
          break
        }
        const chunk = step.value as { stream?: unknown; text?: unknown } | undefined
        if (chunk?.stream === 'stderr' && typeof chunk.text === 'string') {
          stderr += chunk.text
        }
      }
    } catch {
      exitCode = exitCode ?? 1
    } finally {
      finished = true
    }
  })()
  return {
    stderr: () => stderr,
    state: () => ({ finished, exitCode }),
  }
}

/**
 * 打开驾驶舱：已运行则复用并打开，未运行则启动后打开。
 *
 * @param $ 引擎接口
 * @param bin 可执行文件
 * @param port 监听端口
 * @returns 面向用户的一句话结论
 */
export async function openDashboard($: DashboardEngine, bin: string, port: number): Promise<string> {
  const url = `http://127.0.0.1:${port}`
  const opened = await runDashboard($, bin, ['open', '--port', String(port)])

  if (opened === null) {
    return `没找到驾驶舱命令「${bin}」：先在 CLI 仓执行 npm link，或全局安装 @nexusops/dashboard，再试 /dashboard。`
  }
  if (opened.exitCode === 0) {
    return `驾驶舱已打开：${url}`
  }
  if (opened.exitCode !== 3) {
    const detail = opened.stderr.trim()
    return detail !== '' ? detail : `驾驶舱打开失败（退出码 ${opened.exitCode}）。`
  }

  // 未运行：启动服务（--open 由 CLI 在监听成功后拉浏览器）
  let child: ReturnType<typeof drain>
  try {
    const stream = $.process.spawn({
      argv: [bin, 'serve', '--open', '--port', String(port)],
    })
    child = drain(stream)
  } catch {
    return `驾驶舱启动失败：${bin} serve 无法运行。先手动执行 nexusops-dashboard serve 查看原因。`
  }

  for (let i = 0; i < READY_POLL_COUNT; i += 1) {
    await $.clock.sleep(READY_POLL_MS)
    const status = await runDashboard($, bin, ['status', '--port', String(port)])
    if (status !== null && status.exitCode === 0) {
      return `驾驶舱已打开：${url}`
    }
    const state = child.state()
    if (state.finished && state.exitCode !== null && state.exitCode !== 0) {
      const detail = child.stderr().trim()
      return detail !== ''
        ? detail
        : `驾驶舱启动失败（退出码 ${state.exitCode}）：先手动执行 ${bin} serve 查看原因。`
    }
  }

  return `驾驶舱正在启动：${url}（首次加载可能稍慢，稍后刷新页面）。`
}

/**
 * mod 注册入口。
 *
 * @param on 事件注册
 * @param options 插件选项
 */
export function register(on: On, options?: PluginOptions): void {
  const bin = binOf(options)
  const port = portOf(options)

  on('session.start', ($, e, next) => {
    const spec = commandSpec()
    return $.command
      .register(spec)
      .then(() => next(e))
      .catch(() => next(e))
  })

  on('command.run', { command: 'dashboard' }, async ($) => {
    try {
      return { text: await openDashboard($ as unknown as DashboardEngine, bin, port) }
    } catch {
      return { text: '驾驶舱启动失败：请先手动执行 nexusops-dashboard serve 查看原因。' }
    }
  })
}