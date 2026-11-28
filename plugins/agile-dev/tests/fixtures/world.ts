import type { On, RenderElement, RenderNode } from 'claude-code'

// —— 内存世界：mod 之下的引擎替身——文件树答 $.fs，请求记录进 World 供断言（refactor mod 同款）——

export const CWD = '/work'

export type World = {
  files: Map<string, string>
  mtimes: Map<string, number>
  writes: string[]
  opened: { id: string; focus: boolean }[]
  closed: string[]
  toasts: string[]
  statuses: (string | undefined)[]
  fills: string[]
  commands: string[]
  invalidated: number
  /** mod 问过引擎的每个 fs 请求（排查「问了什么」用） */
  asked: string[]
  /** agent.spawn 观察到的 {agentId, subagentType} 序列 */
  spawns: { agentId: string; subagentType: string | null }[]
  /** 替引擎改一个文件（外部世界写入），mtime 前进 */
  put: (path: string, text: string) => void
}

const relOf = (path: string): string => (path.startsWith(`${CWD}/`) ? path.slice(CWD.length + 1) : path)

/** 座好内存世界并返回记录器。store 用真 Map（面板偏好跨「会话」恢复要测）。 */
export function worldOf(on: On, files: Readonly<Record<string, string>>): World {
  let tick = 1_000
  let spawnSeq = 0
  const store = new Map<string, unknown>()

  const world: World = {
    files: new Map(Object.entries(files)),
    mtimes: new Map(Object.keys(files).map(path => [path, 1_000])),
    writes: [],
    opened: [],
    closed: [],
    toasts: [],
    statuses: [],
    fills: [],
    commands: [],
    invalidated: 0,
    asked: [],
    spawns: [],
    put: (path, text) => {
      tick += 1_000
      world.files.set(path, text)
      world.mtimes.set(path, tick)
    },
  }

  const isDir = (path: string): boolean => [...world.files.keys()].some(file => file.startsWith(`${path}/`))

  on('fs.read', ($, e) => {
    world.asked.push(`read ${e.path}`)
    const text = world.files.get(relOf(e.path))
    return text === undefined ? { deny: `ENOENT: ${e.path}` } : { value: text }
  })

  on('fs.exists', ($, e) => {
    world.asked.push(`exists ${e.path}`)
    return { value: world.files.has(relOf(e.path)) || isDir(relOf(e.path)) }
  })

  on('fs.stat', ($, e) => {
    world.asked.push(`stat ${e.path}`)
    const path = relOf(e.path)
    const text = world.files.get(path)
    if (text !== undefined)
      return { value: { kind: 'file' as const, size: text.length, mtimeMs: world.mtimes.get(path) ?? 0, isLink: false } }
    return isDir(path)
      ? { value: { kind: 'dir' as const, size: 0, mtimeMs: 0, isLink: false } }
      : { deny: `ENOENT: ${e.path}` }
  })

  on('fs.list', ($, e) => {
    world.asked.push(`list ${e.path}`)
    const dir = relOf(e.path)
    const names = new Map<string, 'file' | 'dir'>()
    for (const file of world.files.keys()) {
      if (!file.startsWith(`${dir}/`)) continue
      const rest = file.slice(dir.length + 1)
      names.set(rest.split('/')[0] ?? '', rest.includes('/') ? 'dir' : 'file')
    }
    return {
      value: [...names.entries()].sort().map(([name, kind]) => ({ name, kind, size: 0, isLink: false })),
    }
  })

  on('fs.write', ($, e) => {
    world.writes.push(e.path)
    world.put(e.path, e.text)
    return { value: undefined }
  })

  on('store.get', ($, e) => ({ value: store.get(e.key) }))
  on('store.set', ($, e) => {
    store.set(e.key, e.value)
    return { value: undefined }
  })

  on('command.register', ($, e) => {
    world.commands.push(e.name)
    return { value: { command: e.name } }
  })

  on('ui.open', ($, e) => {
    world.opened.push({ id: e.id, focus: e.focus === true })
    return { value: undefined }
  })

  on('ui.close', ($, e) => {
    world.closed.push(e.id)
    return { value: undefined }
  })

  on('ui.toast', ($, e) => {
    world.toasts.push(e.text)
    return { value: undefined }
  })

  on('ui.status', ($, e) => {
    world.statuses.push(e.text)
    return { value: undefined }
  })

  on('ui.invalidate', () => {
    world.invalidated += 1
    return { value: undefined }
  })

  on('prompt.fill', ($, e) => {
    world.fills.push(e.text)
    return { isFilled: true }
  })

  on('session.start', ($, e) => ({ cwd: e.cwd }))
  on('tool.call', () => ({ result: 'ran' })) // tool.call 底层自答（须在首调 $ 前注册）
  on('command.run', () => ({ text: '' }))
  on('prompt.submit', ($, e) => ({ text: e.text, ...(e.context !== undefined ? { context: e.context } : {}) }))
  on('turn.complete', ($, e) => ({ text: e.answer }))
  on('agent.spawn', ($, e) => {
    // ainmm ②同口径：spawn 的 next 结果带回 agentId
    const type = typeof (e as { subagentType?: unknown }).subagentType === 'string' ? (e as { subagentType: string }).subagentType : null
    spawnSeq += 1
    const agentId = `agent-${spawnSeq}`
    world.spawns.push({ agentId, subagentType: type })
    // agent.spawn 应答由引擎校验：直答 { model, agentId }（不是事件信封）
    return { model: 'test-model', agentId }
  })

  return world
}

// —— 渲染树断言帮手 ——

/** 树里所有字符串（绘制顺序） */
export function stringsOf(node: RenderNode | RenderElement | null | undefined): string[] {
  if (node === null || node === undefined) return []
  if (typeof node === 'string') return [node]
  const props = (node as { props?: Record<string, unknown> }).props
  const own: string[] = []
  if (node.type === 'Button' && typeof props?.label === 'string') own.push(props.label)
  const children = (node as { children?: readonly RenderNode[] }).children ?? []
  return [...own, ...children.flatMap(child => stringsOf(child))]
}

/** 树拼成一个字符串 */
export const textOf = (node: RenderNode | RenderElement | null | undefined): string => stringsOf(node).join('')
