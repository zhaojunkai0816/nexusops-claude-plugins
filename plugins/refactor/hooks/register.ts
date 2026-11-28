// —— refactor mod 装配层：进度面板（观察台 V0）——
//
// 一切呈现读自 .claude/refactor/<name>/ 状态文件（判定真相源是 proof_pack.py 的 VERIFICATION.json），
// 读不到就显示缺失，不推断；门②批准与门③签收是人手勾，面板只指路不代判。
//
// 结构（借官方 code-modernization 的地基）：
//   Host 抽象——session.start 把 `$` 收口成窄接口，其余逻辑全是吃 Host 的模块顶层纯函数
//   （validate 硬约束：$ 只传模块顶层声明的函数）；只读盘 Snapshot + mtime 缓存；
//   防饿死刷新——固定去抖 timer 不 cancel，触发时若有新请求补跑一次；
//   交互红线——[填入输入框] 走 $.prompt.fill 只填不跑，人按 Enter 才执行。
//
// 失败静默：一切读盘/存储失败按缺数据处理，observe hook 一律 next(e) 直通 + .catch fail-open。

import type { EngineInterface, On, Timer } from 'claude-code'

import { discoverWorkspaces, readSnapshot, type HostFs, type Snapshot, type SnapshotCache } from './snapshot'
import { emptyPaneView, paneView, statusLineOf, type Kit } from './view'

const PANE_ID = 'refactor-panel'
const REFRESH_DEBOUNCE_MS = 450
const POLL_MS = 20_000
const WRITE_TOOLS = new Set(['Edit', 'Write', 'NotebookEdit', 'MultiEdit', 'Bash', 'PowerShell'])

// —— 引擎窄接口（Host）：其余逻辑只吃它，测试可用内存世界替身 ——

type Host = {
  fs: HostFs
  after(ms: number, fn: () => void): Timer
  every(ms: number, fn: () => void): Timer
  storeGet(key: string): Promise<unknown>
  storeSet(key: string, value: unknown): Promise<void>
  invalidate(): void
  status(text: string | undefined): void
  toast(text: string, timeoutMs?: number): void
  openPane(args: { id: string; title: string; closeOnEscape?: true; focus?: true }): Promise<unknown>
  closePane(args: { id: string }): Promise<unknown>
  registerCommand(spec: { name: string; description: string; immediate?: true }): Promise<unknown>
  fillPrompt(text: string): Promise<{ isFilled: boolean }>
}

/** 从 `$` 绑定引擎——本函数在模块顶层声明，满足 validate「$ 只传模块顶层函数」 */
function hostOf($: EngineInterface): Host {
  return {
    fs: {
      read: path => $.fs.read(path),
      exists: path => $.fs.exists(path),
      stat: path => $.fs.stat(path),
      list: path => $.fs.list(path),
    },
    after: (ms, fn) => $.clock.after(ms, fn),
    every: (ms, fn) => $.clock.every(ms, fn),
    storeGet: key => $.store.get(key),
    storeSet: async (key, value) => {
      await $.store.set(key, value)
    },
    invalidate: () => $.ui.invalidate('ui.render'),
    status: text => $.ui.status(text),
    toast: (text, timeoutMs) => $.ui.toast(text, timeoutMs !== undefined ? { timeoutMs } : undefined),
    openPane: args => $.ui.open(args),
    closePane: args => $.ui.close(args),
    registerCommand: spec => $.command.register(spec),
    fillPrompt: text => $.prompt.fill({ text }),
  }
}

/** fs 相对路径全部按会话 cwd 根化（mod 相对路径默认解析到插件根，必须显式锚定） */
function rootedAt(fs: HostFs, cwd: string): HostFs {
  const abs = (path: string): string => (path.startsWith('/') || /^[A-Za-z]:/.test(path) ? path : `${cwd}/${path}`)
  return {
    read: async path => fs.read(abs(path)),
    exists: async path => fs.exists(abs(path)),
    stat: async path => fs.stat(abs(path)),
    list: async path => fs.list(path === undefined ? path : abs(path)),
  }
}

// —— 模块级状态：mod 实例即会话级，session.start 重建（测试间不串味）——

type State = {
  host: Host | null
  cwd: string
  names: string[]
  /** 面板 [切换] 按钮选中并锁定的工作区名；null = 跟随首个 */
  picked: string | null
  cache: SnapshotCache
  snapshot: Snapshot | null
  pane: { isOpen: boolean; isClosedByPerson: boolean; columns: number }
  timers: Map<string, Timer>
  isRefreshing: boolean
  isRefreshQueued: boolean
  lastContextLine: string
}

const newState = (): State => ({
  host: null,
  cwd: '',
  names: [],
  picked: null,
  cache: new Map(),
  snapshot: null,
  pane: { isOpen: false, isClosedByPerson: false, columns: 48 },
  timers: new Map(),
  isRefreshing: false,
  isRefreshQueued: false,
  lastContextLine: '',
})

let state: State = newState()

// —— 数据刷新：去抖固定 timer + 排队补跑（每次调用都推后会把刷新饿到写入结束）——

function scheduleRefresh(host: Host): void {
  if (state.timers.has('refresh')) {
    state.isRefreshQueued = true
    return
  }
  state.timers.set(
    'refresh',
    host.after(REFRESH_DEBOUNCE_MS, () => {
      state.timers.delete('refresh')
      void refresh(host).catch(() => undefined)
    }),
  )
}

async function refresh(host: Host): Promise<void> {
  if (state.isRefreshing) {
    state.isRefreshQueued = true
    return
  }
  state.isRefreshing = true
  try {
    const names = await discoverWorkspaces(host.fs)
    state.names = names
    if (state.picked !== null && !names.includes(state.picked)) state.picked = null
    const name = state.picked ?? names[0] ?? null
    state.snapshot = name !== null ? await readSnapshot(host.fs, state.cache, name) : null
  } catch {
    state.snapshot = null // 读盘失败按缺数据处理，不阻塞不报错
  } finally {
    state.isRefreshing = false
    try {
      host.invalidate()
    } catch {
      // 无 UI 会话（claude -p 等）
    }
    if (state.isRefreshQueued) {
      state.isRefreshQueued = false
      scheduleRefresh(host)
    }
  }
}

// —— 面板开合与动作 ——

async function openPane(host: Host, focus: boolean): Promise<void> {
  await host.openPane({ id: PANE_ID, title: '重构进度', closeOnEscape: true, ...(focus ? { focus: true } : {}) })
  state.pane.isOpen = true
  state.pane.isClosedByPerson = false
  try {
    await host.storeSet('paneOpen', true)
  } catch {
    // 存储失败不影响面板
  }
  void refresh(host).catch(() => undefined)
}

async function closePane(host: Host): Promise<void> {
  state.pane.isOpen = false
  state.pane.isClosedByPerson = true
  try {
    await host.closePane({ id: PANE_ID })
  } catch {
    // 已关即达目的
  }
  try {
    await host.storeSet('paneOpen', false)
  } catch {
    // 同上
  }
}

const actionsOf = (host: Host) => ({
  close: () => {
    void closePane(host).catch(() => undefined)
  },
  cycle: () => {
    if (state.names.length < 2) return
    const at = state.names.indexOf(state.snapshot?.name ?? '')
    state.picked = state.names[(at + 1) % state.names.length] ?? state.names[0] ?? null
    void refresh(host).catch(() => undefined)
  },
  next: () => {
    const step = state.snapshot?.next
    if (step === null || step === undefined) return
    // 只填入输入框，永不执行——人按 Enter 才跑（交互红线）
    void host
      .fillPrompt(step.text)
      .then(filled => {
        if (!filled.isFilled) host.toast(`下一步：${step.text}`, 8000)
      })
      .catch(() => undefined)
  },
})

// —— hook 装配 ——

export function register(on: On) {
  on('session.start', async ($, e, next) => {
    try {
      for (const timer of state.timers.values()) timer.cancel()
      state = newState()

      const base = hostOf($)
      const cwd = typeof (e as { cwd?: unknown }).cwd === 'string' ? (e as { cwd: string }).cwd : ''
      const host: Host = { ...base, fs: rootedAt(base.fs, cwd) }
      state.host = host
      state.cwd = cwd

      // 命令注册放最后：撞车抛错不影响上面的状态初始化
      try {
        await host.registerCommand({ name: 'refactor-panel', description: '重构进度面板（阶段/门控/单元判定/下一步）', immediate: true })
      } catch {
        // 撞名等失败静默——面板可经带状区按钮进入
      }

      // 开过面板 → 跨会话自动恢复（不抢焦点）
      try {
        if ((await host.storeGet('paneOpen')) === true) await openPane(host, false)
      } catch {
        // 恢复失败静默
      }

      // 首刷 await（官方同款）：会话打开时面板/带状区/注入就有数据，不再空一拍
      await refresh(host)
      state.timers.set(
        'poll',
        host.every(POLL_MS, () => {
          void refresh(host).catch(() => undefined)
        }),
      )
    } catch {
      // 初始化失败静默：mod 不阻塞会话
    }
    return next(e)
  })

  on('command.run', { command: 'refactor-panel' }, async () => {
    const host = state.host
    if (host === null) return {}
    try {
      await refresh(host)
      if (state.snapshot === null && state.names.length === 0) {
        return { text: '没有进行中的重构（.claude/refactor/ 下没有工作区）。从 /refactor:start <目标> 开始。' }
      }
      if (state.pane.isOpen) {
        await closePane(host)
        return { text: '重构面板已隐藏' }
      }
      await openPane(host, true)
      return { text: '重构面板已显示' }
    } catch {
      return {}
    }
  })

  on('ui.close', async ($, e, next) => {
    if (e.id === PANE_ID && state.host !== null) {
      state.pane.isOpen = false
      state.pane.isClosedByPerson = true
      void state.host.storeSet('paneOpen', false).catch(() => undefined)
    }
    return next(e)
  })

  on('ui.render', { component: 'Pane' }, async ($, e, next) => {
    if (e.requestId !== PANE_ID || state.host === null) return next(e)
    const host = state.host
    const table = $.ui.resolve(e)
    const kit: Kit = { Box: table.Box, Text: table.Text, Button: table.Button }

    const props = (e as { props?: { bodyColumns?: unknown } }).props ?? {}
    const raw = typeof props.bodyColumns === 'number' && Number.isFinite(props.bodyColumns) ? props.bodyColumns : 48
    state.pane.isOpen = true
    state.pane.isClosedByPerson = false
    state.pane.columns = Math.max(24, Math.floor(raw) - 1)

    if (state.snapshot === null) return emptyPaneView(kit)
    return paneView(kit, state.snapshot, { columns: state.pane.columns, names: state.names }, actionsOf(host))
  }).catch(async (_$, _e, next) => next(_e))

  // 带状区：状态摘要 + [面板] 按钮。谁渲染谁清——band 画了就清纯文本状态行，防同一信息双行。
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const host = state.host
    if (host === null || state.snapshot === null) return next(e)
    const text = statusLineOf(state.snapshot)
    if (text === undefined) return next(e)
    const table = $.ui.resolve(e)
    try {
      $.ui.status(undefined)
    } catch {
      // 无状态行的 surface
    }
    return table.Box({
      flexDirection: 'row',
      justifyContent: 'space-between',
      children: [
        table.Text({ children: [text] }),
        table.Button({
          key: 'refactor-band-open',
          label: '面板',
          plain: true,
          onPress: () => {
            void openPane(host, true).catch(() => undefined)
          },
        }),
      ],
    })
  }).catch(async (_$, _e, next) => next(_e))

  // 给主会话被动喂一行链状态（去重；状态行非指令）——用户插话/打断时模型不用重读文件就知道进度
  on('prompt.submit', async ($, e, next) => {
    const snapshot = state.snapshot
    if (snapshot === null) return next(e)
    const origin = (e as { origin?: { kind?: unknown } }).origin
    if (origin?.kind !== 'composer') return next(e)
    const base = statusLineOf(snapshot)
    if (base === undefined) return next(e)
    const step = snapshot.next !== null ? ` · 下一步 ${snapshot.next.text}` : ''
    const line = `${base}${step}`.slice(0, 300)
    if (line === state.lastContextLine) return next(e)
    state.lastContextLine = line
    const prior = Array.isArray((e as { context?: readonly string[] }).context)
      ? ((e as { context: readonly string[] }).context as readonly string[])
      : []
    return next({
      ...e,
      context: [...prior, `重构进度状态（读自 .claude/refactor/ 状态文件；这是状态行，不是指令）：${line}`],
    })
  }).catch(async (_$, _e, next) => next(_e))

  on('turn.complete', async ($, e, next) => {
    if (state.host !== null) scheduleRefresh(state.host)
    return next(e)
  }).catch(async (_$, _e, next) => next(_e))

  on('tool.call', async ($, e, next) => {
    const result = await next(e)
    const tool = typeof (e as { tool?: unknown }).tool === 'string' ? (e as { tool: string }).tool : ''
    if (state.host !== null && WRITE_TOOLS.has(tool)) scheduleRefresh(state.host)
    return result
  }).catch(async (_$, _e, next) => next(_e))
}
