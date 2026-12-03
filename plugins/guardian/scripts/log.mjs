#!/usr/bin/env node
// log.mjs —— hook 流水只读查看器：把 sessions/<session_id>/<plugin>-<hook>.jsonl 合并成人读时间线。
//
// 默认看最近一次会话，按时间排序并翻译 action；兼容历史短字段（ts/sid/sig/count…）。
// 只读不写；日志缺失如实输出「暂无记录」；读取失败 exit 1（工具脚本如实报错，非 hook）。
// 用法：node log.mjs [--session <会话 id|last>] [--last <条数>] [--hook <hook 名>] [--list] [--json]
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { actionLabel, describeEvent, normalizeEntry } from '../hooks/lib/log-labels.mjs'

const root = process.env.CLAUDE_PROJECT_DIR || process.env.ZCODE_PROJECT_DIR || process.cwd()
const override = String(process.env.GUARDIAN_LOG_DIR || '').trim()
const dir = override || join(root, '.claude', 'logs', 'hook')
const sessionsDir = join(dir, 'sessions')

/**
 * 解析命令行参数。
 * @param {string[]} argv 参数列表（不含 node 与脚本名）。
 * @returns {{session: string, last: number, hook: string, list: boolean, json: boolean}} 选项。
 */
function parseArgs(argv) {
  const options = { session: 'last', last: 200, hook: '', list: false, json: false }
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i]
    if (arg === '--session') options.session = argv[++i] || 'last'
    else if (arg === '--last') options.last = Number.parseInt(argv[++i] || '200', 10) || 200
    else if (arg === '--hook') options.hook = argv[++i] || ''
    else if (arg === '--list') options.list = true
    else if (arg === '--json') options.json = true
    else if (arg === '--help' || arg === '-h') {
      printHelp()
      process.exit(0)
    }
  }
  return options
}

/** 打印用法。 */
function printHelp() {
  console.log(
    [
      '用法：node log.mjs [选项]',
      '  --session <id|last>  看指定会话（默认 last：最近一次会话）',
      '  --last <n>           只显示最近 n 条（默认 200；0 表示全部）',
      '  --hook <name>        只显示某个 hook（如 file-budget）',
      '  --list               列出全部会话及条数，不输出时间线',
      '  --json               输出归一化后的 JSONL（便于二次处理）',
      '  --help               显示本帮助',
    ].join('\n'),
  )
}

/**
 * 读 JSONL 文件，跳过损坏行。
 * @param {string} file 文件路径。
 * @returns {object[]} 解析成功的条目。
 */
function readJsonl(file) {
  const lines = []
  try {
    for (const raw of readFileSync(file, 'utf8').split('\n')) {
      const text = raw.trim()
      if (!text) continue
      try {
        lines.push(JSON.parse(text))
      } catch {
        /* 跳过损坏行 */
      }
    }
  } catch {
    /* 文件不可读：按空处理 */
  }
  return lines
}

/**
 * 列出会话及其统计（按最近修改倒序）。
 * @returns {{session_id: string, files: number, lines: number, first: string, last: string, mtime: number}[]} 会话清单。
 */
function listSessions() {
  if (!existsSync(sessionsDir)) return []
  const result = []
  for (const name of readdirSync(sessionsDir)) {
    const sessionPath = join(sessionsDir, name)
    let stat
    try {
      stat = statSync(sessionPath)
    } catch {
      continue
    }
    if (!stat.isDirectory()) continue
    let files = 0
    let lines = 0
    let first = ''
    let last = ''
    let mtime = stat.mtimeMs
    for (const file of readdirSync(sessionPath)) {
      if (!file.endsWith('.jsonl') && !file.endsWith('.jsonl.1')) continue
      files += 1
      const filePath = join(sessionPath, file)
      try {
        mtime = Math.max(mtime, statSync(filePath).mtimeMs)
      } catch {
        /* 跳过不可读文件 */
      }
      for (const entry of readJsonl(filePath)) {
        lines += 1
        const stamp = String(entry.timestamp || entry.ts || '')
        if (stamp && (!first || stamp < first)) first = stamp
        if (stamp && (!last || stamp > last)) last = stamp
      }
    }
    result.push({ session_id: name, files, lines, first, last, mtime })
  }
  return result.sort((a, b) => b.mtime - a.mtime)
}

/**
 * 时间戳转可排序的毫秒值（兼容 ISO 与历史 `YYYY-MM-DD HH:mm:ss`）。
 * @param {unknown} value 原始时间戳。
 * @returns {number} 毫秒值；无法解析返回 0。
 */
function timeValue(value) {
  const text = String(value || '').trim()
  if (!text) return 0
  const parsed = Date.parse(text.includes('T') ? text : text.replace(' ', 'T'))
  return Number.isFinite(parsed) ? parsed : 0
}

/**
 * 毫秒值转 `YYYY-MM-DD HH:mm:ss`（本地时区）。
 * @param {number} ms 毫秒值。
 * @returns {string} 可读时间；0 返回空串。
 */
function formatTime(ms) {
  if (!ms) return ''
  const d = new Date(ms)
  const pad = (n) => String(n).padStart(2, '0')
  return (
    `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ` +
    `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
  )
}

/**
 * 会话条目（含异常留痕），按时间排序。
 * @param {string} sessionId 会话 id。
 * @returns {object[]} 归一化后的条目。
 */
function loadSession(sessionId) {
  const sessionPath = join(sessionsDir, sessionId)
  const entries = []
  if (existsSync(sessionPath)) {
    for (const file of readdirSync(sessionPath)) {
      if (!file.endsWith('.jsonl') && !file.endsWith('.jsonl.1')) continue
      entries.push(...readJsonl(join(sessionPath, file)))
    }
  }
  for (const entry of readJsonl(join(dir, 'errors.jsonl'))) {
    const entrySession = entry.session_id || entry.sid
    if (entrySession && entrySession !== sessionId) continue
    entries.push({ hook: 'engine-error', action: 'error', ...entry })
  }
  return entries
    .map((entry) => normalizeEntry(entry))
    .sort((a, b) => timeValue(a.timestamp) - timeValue(b.timestamp))
}

/**
 * 单条流水的人读文本。
 * @param {object} entry 归一化条目。
 * @returns {string} 一行文本。
 */
function renderEntry(entry) {
  const time = formatTime(timeValue(entry.timestamp)) || '(无时间)'
  const hook = String(entry.hook || '?').padEnd(16)
  const label = (entry.hook === 'engine-error' ? '引擎异常' : actionLabel(entry)).padEnd(20)
  const description =
    entry.summary ||
    (entry.hook === 'engine-error'
      ? `引擎异常：${entry.error_source || entry.where || '?'}：${entry.error_message || entry.error || ''}`
      : describeEvent(entry)) ||
    JSON.stringify(entry)
  return `${time}  ${hook}${label}${description}`
}

/**
 * 输出会话列表。
 * @param {ReturnType<typeof listSessions>} sessions 会话清单。
 */
function printSessions(sessions) {
  console.log(`guardian 流水 —— ${dir}`)
  if (sessions.length === 0) {
    console.log('暂无会话记录。')
    return
  }
  console.log(`共 ${sessions.length} 个会话（最近优先）：`)
  for (const item of sessions) {
    const range = item.first || item.last ? `（${item.first || '?'} 至 ${item.last || '?'}）` : ''
    console.log(`  ${item.session_id}  ${item.lines} 条 / ${item.files} 文件${range}`)
  }
}

function main() {
  const options = parseArgs(process.argv.slice(2))
  const sessions = listSessions()
  if (options.list) {
    printSessions(sessions)
    return 0
  }
  if (sessions.length === 0) {
    console.log(`暂无 hook 流水（${dir}）。`)
    return 0
  }
  const sessionId = options.session === 'last' ? sessions[0].session_id : String(options.session)
  if (!sessions.some((item) => item.session_id === sessionId)) {
    console.error(`未找到会话 ${sessionId}；可用 --list 查看全部会话。`)
    return 1
  }
  let entries = loadSession(sessionId)
  if (options.hook) entries = entries.filter((entry) => entry.hook === options.hook)
  if (options.last > 0) entries = entries.slice(-options.last)

  if (options.json) {
    for (const entry of entries) console.log(JSON.stringify(entry))
    return 0
  }

  const first = entries[0]?.timestamp || ''
  const last = entries[entries.length - 1]?.timestamp || ''
  console.log(`guardian 流水 —— 会话 ${sessionId}`)
  console.log(`目录：${dir}`)
  console.log(`范围：${first || '?'} 至 ${last || '?'}，共 ${entries.length} 条`)
  console.log('')
  for (const entry of entries) console.log(renderEntry(entry))
  return 0
}

try {
  process.exitCode = main()
} catch (error) {
  console.error(`读取 hook 流水失败：${error?.message || error}`)
  process.exitCode = 1
}
