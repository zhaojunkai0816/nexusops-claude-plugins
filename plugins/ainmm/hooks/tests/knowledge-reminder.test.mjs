// knowledge-reminder.test.mjs —— 知识沉淀候选提醒测试（候选变化提醒、同内容去重）。
import { test, after } from 'node:test'
import { strictEqual, ok } from 'node:assert'
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { spawnSync } from 'node:child_process'

const SCRIPT = new URL('../scripts/knowledge-reminder.mjs', import.meta.url).pathname
const homes = []
function setup() {
  const home = mkdtempSync(join(tmpdir(), 'knowledge-reminder-'))
  homes.push(home)
  const dir = join(home, '.claude', 'observation')
  mkdirSync(dir, { recursive: true })
  return { home, dir }
}
after(() => {
  for (const home of homes) rmSync(home, { recursive: true, force: true })
})

function today() {
  const d = new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

function run(home) {
  return spawnSync(process.execPath, [SCRIPT], {
    input: JSON.stringify({ hook_event_name: 'Stop', session_id: 'sid', cwd: process.cwd() }),
    encoding: 'utf8',
    env: { ...process.env, HOME: home },
  })
}

test('有候选时提醒一次，内容不变不重复', () => {
  const { home, dir } = setup()
  const file = join(dir, `distill-${today()}.md`)
  writeFileSync(file, '- [反复失败] x\n- [固化线索] y\n')
  const first = run(home)
  ok(JSON.parse(first.stdout).hookSpecificOutput.additionalContext.includes('2 条经验'))
  const second = run(home)
  strictEqual(second.stdout, '', '同内容不应重复提醒')
  writeFileSync(file, '- [反复失败] x\n- [固化线索] y\n- [新候选] z\n')
  const third = run(home)
  ok(JSON.parse(third.stdout).hookSpecificOutput.additionalContext.includes('3 条经验'))
})
test('无候选文件静默', () => {
  const { home } = setup()
  const r = run(home)
  strictEqual(r.status, 0)
  strictEqual(r.stdout, '')
})
