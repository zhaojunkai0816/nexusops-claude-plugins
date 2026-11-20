#!/usr/bin/env node
// test-signal.mjs —— 测试命令结果摘要（PostToolUse Bash，Claude Code / ZCode 共用）。
//
// 只解析 pytest / npm|pnpm|yarn test / vitest 的输出，注入一行通过/失败摘要；
// 命令不匹配、输出解析不到计数、任何异常都静默 exit 0（失败静默红线）。
import { readFileSync } from 'node:fs'
import { logEvent, mask, rootDirOf } from '../lib/hook-log.mjs'

function readPayload() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

/** 识别测试运行器；非测试命令返回空串。 */
function runnerOf(command) {
  const cmd = String(command || '')
  if (/(^|\s)(pytest|python3?\s+-m\s+pytest|py\s+-m\s+pytest)(\s|$)/.test(cmd)) return 'pytest'
  if (/(^|\s)(vitest|npx\s+vitest)(\s|$)/.test(cmd)) return 'vitest'
  if (/(^|\s)(npm|pnpm|yarn)\s+(run\s+)?test(\s|$)/.test(cmd)) return 'test'
  return ''
}

/** 取输出中某关键词前最后一个整数（pytest / vitest / jest 摘要行）。 */
function lastInt(text, word) {
  const re = new RegExp(`(\\d+)\\s+${word}\\b`, 'g')
  let match
  let value = null
  while ((match = re.exec(text))) value = Number(match[1])
  return value
}

/** 提取失败用例名（最多 3 个）。 */
function failedNames(text) {
  const names = []
  for (const match of text.matchAll(/^\s*(?:FAILED|FAIL)\s+(\S+)/gm)) {
    names.push(match[1])
    if (names.length >= 3) break
  }
  return names
}

function main() {
  const payload = readPayload()
  if (payload.tool_name !== 'Bash') return
  const command = String(payload.tool_input?.command || '')
  const runner = runnerOf(command)
  if (!runner) return
  const response = payload.tool_response || {}
  const text = `${String(response.stdout || '')}\n${String(response.stderr || '')}`.slice(
    0,
    200_000,
  )
  const passed = lastInt(text, 'passed')
  const failed = lastInt(text, 'failed')
  if (passed === null && failed === null) return
  const names = failedNames(text)
  const parts = []
  if (passed !== null) parts.push(`${passed} passed`)
  if (failed !== null) parts.push(`${failed} failed`)
  const detail = names.length > 0 ? `（失败：${names.join(', ')}）` : ''
  const line = `测试结果：${runner}: ${parts.join(' · ')}${detail}`
  logEvent(
    rootDirOf(payload),
    {
      plugin: 'autotest',
      hook: 'test-signal',
      action: 'signal',
      runner,
      passed,
      failed,
      command: mask(command, 120),
    },
    payload,
  )
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: { hookEventName: 'PostToolUse', additionalContext: line },
    }),
  )
}

try {
  main()
} catch {
  /* hook 红线：任何失败静默退出 */
}
process.exit(0)
