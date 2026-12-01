#!/usr/bin/env node
// provenance.mjs —— 提交溯源：会话键检测与 Provenance-Session trailer 注入。
//
// 配置读 project.yaml 的 nexusops.rules.provenance（enabled / tool_env_map）；
// append 幂等注入一行会话键（commit-msg 接线），detect 输出工具检测行（post-commit 接线）。
// 零依赖：内置最小 YAML 子集解析（只读 provenance 分节），不写任何状态文件。
import { readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'

const DEFAULT_TOOL_ENV_CHAIN = [
  ['zcode', 'ZCODE_SESSION_ID'],
  ['claude-code', 'CLAUDE_CODE_SESSION_ID'],
  ['claude-code', 'CLAUDE_SESSION_ID'],
  ['cursor', 'CURSOR_TRACE_ID'],
]
const SESSION_LINE = /^provenance-session:/i
const TRAILER_LINE = /^[A-Za-z][A-Za-z0-9-]*:(\s|$)/

/** 最小 YAML 子集解析（嵌套 map + 标量/内联数组），足够读 provenance 分节。 */
function parseYamlSubset(text) {
  const root = {}
  const stack = [{ indent: -1, node: root }]
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim()
    if (line === '' || line.startsWith('#')) continue
    const indent = raw.length - raw.trimStart().length
    const index = line.indexOf(':')
    if (index < 0) continue
    const key = line.slice(0, index).trim()
    const rest = line.slice(index + 1).trim()
    while (stack.length > 1 && stack[stack.length - 1].indent >= indent) stack.pop()
    const parent = stack[stack.length - 1].node
    if (rest === '') {
      const child = {}
      parent[key] = child
      stack.push({ indent, node: child })
    } else {
      parent[key] = parseScalar(rest)
    }
  }
  return root
}

/** 标量：引号去壳 / true/false / 数字 / 内联数组。 */
function parseScalar(raw) {
  const value = raw.replace(/\s+#.*$/, '').trim()
  if (value === 'true') return true
  if (value === 'false') return false
  if (value === 'null' || value === '~') return null
  if (/^\[.*\]$/.test(value)) {
    return value
      .slice(1, -1)
      .split(',')
      .map((item) => item.trim())
      .filter(Boolean)
      .map((item) => item.replace(/^['"]|['"]$/g, ''))
  }
  return value.replace(/^['"]|['"]$/g, '')
}

/** 向上找 project.yaml。 */
function findProjectYaml(start) {
  let dir = start
  for (let depth = 0; depth < 9; depth += 1) {
    const candidate = join(dir, 'project.yaml')
    try {
      readFileSync(candidate)
      return candidate
    } catch {
      // 继续向上
    }
    const parent = dirname(dir)
    if (parent === dir) break
    dir = parent
  }
  return undefined
}

/** 读 provenance 配置（缺失 / 格式错 fail-open 为关闭）。 */
function readSettings() {
  const path = findProjectYaml(process.cwd())
  if (path === undefined) return { enabled: false, chain: DEFAULT_TOOL_ENV_CHAIN }
  let config
  try {
    config = parseYamlSubset(readFileSync(path, 'utf8'))
  } catch {
    return { enabled: false, chain: DEFAULT_TOOL_ENV_CHAIN }
  }
  const prov = config?.nexusops?.rules?.provenance
  if (prov === null || typeof prov !== 'object' || Array.isArray(prov)) {
    return { enabled: false, chain: DEFAULT_TOOL_ENV_CHAIN }
  }
  const map = prov.tool_env_map
  const chain =
    map !== null && typeof map === 'object' && !Array.isArray(map)
      ? Object.entries(map).filter(([, value]) => typeof value === 'string')
      : DEFAULT_TOOL_ENV_CHAIN
  return { enabled: prov.enabled === true, chain }
}

/** 按检测链取工具与会话。 */
function detect(chain) {
  for (const [tool, envVar] of chain) {
    const value = process.env[envVar]
    if (typeof value === 'string' && value.trim() !== '') {
      return { tool, sessionId: value.trim() }
    }
  }
  return { tool: 'human', sessionId: null }
}

/** 幂等注入 Provenance-Session trailer。 */
function appendSessionTrailer(content, sessionId) {
  const eol = content.includes('\r\n') ? '\r\n' : '\n'
  const trailing = content.match(/(?:\r?\n)+$/)?.[0] ?? ''
  const body = content.slice(0, content.length - trailing.length)
  const lines = body === '' ? [] : body.split(/\r?\n/)
  const withoutSession = lines.filter((line) => !SESSION_LINE.test(line))
  let end = withoutSession.length
  while (end > 0 && (withoutSession[end - 1] ?? '').trim() === '') end -= 1
  let start = end
  while (start > 0 && (withoutSession[start - 1] ?? '').trim() !== '') start -= 1
  const lastParagraph = withoutSession.slice(start, end)
  const joinTrailerBlock =
    start > 0 && lastParagraph.length > 0 && lastParagraph.every((line) => TRAILER_LINE.test(line))
  const sessionLine = `Provenance-Session: ${sessionId}`
  let outLines
  if (joinTrailerBlock) {
    outLines = [...withoutSession.slice(0, end), sessionLine]
  } else if (end === 0) {
    outLines = [sessionLine]
  } else {
    outLines = [...withoutSession.slice(0, end), '', sessionLine]
  }
  return outLines.join(eol) + (trailing === '' ? eol : trailing)
}

const argv = process.argv.slice(2)
const command = argv[0]
const settings = readSettings()

if (command === 'detect') {
  if (!settings.enabled) process.exit(0)
  const result = detect(settings.chain)
  if (argv.includes('--format') && argv[argv.indexOf('--format') + 1] === 'json') {
    process.stdout.write(`${JSON.stringify(result)}\n`)
  } else {
    const line =
      result.sessionId === null
        ? `tool=${result.tool}`
        : `tool=${result.tool} session_id=${result.sessionId}`
    process.stdout.write(`${line}\n`)
  }
  process.exit(0)
}

if (command === 'append') {
  const index = argv.indexOf('--message-file')
  const file = index >= 0 ? argv[index + 1] : undefined
  if (!settings.enabled || file === undefined) process.exit(0)
  const result = detect(settings.chain)
  if (result.sessionId === null) process.exit(0)
  try {
    const content = readFileSync(file, 'utf8')
    writeFileSync(file, appendSessionTrailer(content, result.sessionId))
  } catch {
    // 静默：commit-msg 不阻塞提交
  }
  process.exit(0)
}

process.exit(1)
