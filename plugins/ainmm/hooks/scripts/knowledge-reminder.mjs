#!/usr/bin/env node
// knowledge-reminder.mjs —— 知识沉淀候选提醒（Stop，Claude Code / ZCode 共用）。
//
// 读 obs-distill 当天候选文件；候选内容变化时注入一行提醒，同一内容只提醒一次。
// 文件不存在、无候选、内容未变或任何异常都静默 exit 0（失败静默红线）。
import { createHash } from 'node:crypto'
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { join } from 'node:path'

function readPayload() {
  try {
    return JSON.parse(readFileSync(0, 'utf8') || '{}')
  } catch {
    return {}
  }
}

function today() {
  const d = new Date()
  const mm = String(d.getMonth() + 1).padStart(2, '0')
  const dd = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${mm}-${dd}`
}

function main() {
  const payload = readPayload()
  const dir = join(homedir(), '.claude', 'observation')
  const date = today()
  const candidates = join(dir, `distill-${date}.md`)
  if (!existsSync(candidates)) return
  const text = readFileSync(candidates, 'utf8')
  const count = text.split('\n').filter((line) => line.startsWith('- ')).length
  if (count === 0) return
  const hash = createHash('sha256').update(text).digest('hex').slice(0, 16)
  const stateFile = join(dir, '.knowledge-reminder-state')
  try {
    const state = JSON.parse(readFileSync(stateFile, 'utf8'))
    if (state.date === date && state.hash === hash) return
  } catch {
    /* 无状态或损坏：继续提醒 */
  }
  try {
    writeFileSync(stateFile, JSON.stringify({ date, hash, ts: new Date().toISOString() }))
  } catch {
    /* 状态写失败仍提醒 */
  }
  const textOut =
    `知识沉淀：今天有 ${count} 条候选（obs-distill）。` +
    `运行 /ainmm:ainmm-self-improving 查看并确认是否入册。`
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: {
        hookEventName: payload.hook_event_name || 'Stop',
        additionalContext: textOut,
      },
    }),
  )
}

try {
  main()
} catch {
  /* hook 红线：任何失败静默退出 */
}
process.exit(0)
