// knowledge-reminder.test.mjs —— 知识沉淀候选提醒测试（项目归属过滤、同日一次去重、静默兜底）。
import { test, after } from 'node:test'
import { strictEqual, ok } from 'node:assert'
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { spawnSync } from 'node:child_process'

const SCRIPT = new URL('../scripts/knowledge-reminder.mjs', import.meta.url).pathname
const OTHER_PROJECT = '/tmp/knowledge-reminder-other-project'
const OURS = process.cwd()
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

function run(home, cwd = OURS) {
  return spawnSync(process.execPath, [SCRIPT], {
    input: JSON.stringify({ hook_event_name: 'Stop', session_id: 'sid', cwd }),
    encoding: 'utf8',
    env: { ...process.env, HOME: home },
  })
}

function writeDistill(dir, lines) {
  writeFileSync(join(dir, `distill-${today()}.md`), `${lines.join('\n')}\n`)
}

test('只提醒当前项目的候选，其他项目候选不计入', () => {
  const { home, dir } = setup()
  writeDistill(dir, [
    `- [固化线索] ${OTHER_PROJECT} · \`cd ${OTHER_PROJECT} && lint\` ×7 次 / 3 会话——固化 hook/skill 候选（按 ≥3 次升维判据确认）`,
    `- [固化线索] ${OURS} · \`git status --short\` ×6 次 / 2 会话——固化 hook/skill 候选（按 ≥3 次升维判据确认）`,
    '- [工具异常率] `mcp__x` err 4/5——使用姿势或环境异常候选',
  ])
  const r = run(home)
  ok(
    JSON.parse(r.stdout).hookSpecificOutput.additionalContext.includes('2 条经验'),
    '本项目 + 全局维度 = 2 条',
  )
})

test('当前项目无候选则静默', () => {
  const { home, dir } = setup()
  writeDistill(dir, [
    `- [固化线索] ${OTHER_PROJECT} · \`cmd\` ×7 次 / 3 会话——固化 hook/skill 候选（按 ≥3 次升维判据确认）`,
  ])
  const r = run(home)
  strictEqual(r.status, 0)
  strictEqual(r.stdout, '', '别家项目的候选不应在本项目提醒')
})

test('仓库根/子包同源候选双向计入', () => {
  const { home, dir } = setup()
  // 当前项目是候选路径的父目录（候选发生在子包）
  writeDistill(dir, [`- [反复失败] ${OURS}/cli · \`lint\` ×3（最近 11-21）——环境/前置问题候选`])
  const parent = run(home)
  ok(
    JSON.parse(parent.stdout).hookSpecificOutput.additionalContext.includes('1 条经验'),
    '父目录视角计入子包候选',
  )
  // 当前项目是候选路径的子目录（候选发生在仓库根）
  const { home: home2, dir: dir2 } = setup()
  writeDistill(dir2, [`- [反复失败] ${OURS} · \`lint\` ×3（最近 11-21）——环境/前置问题候选`])
  const child = run(home2, `${OURS}/cli`)
  ok(
    JSON.parse(child.stdout).hookSpecificOutput.additionalContext.includes('1 条经验'),
    '子目录视角计入仓库根候选',
  )
})

test('同一天最多提醒一次（内容变化不再重发）', () => {
  const { home, dir } = setup()
  writeDistill(dir, ['- [反复失败] x'])
  const first = run(home)
  ok(JSON.parse(first.stdout).hookSpecificOutput.additionalContext.includes('1 条经验'))
  writeDistill(dir, ['- [反复失败] x', '- [固化线索] y'])
  const second = run(home)
  strictEqual(second.stdout, '', '同日提炼内容变化不应重发')
})

test('payload 缺 cwd 时退化全量提醒', () => {
  const { home, dir } = setup()
  writeDistill(dir, [
    `- [固化线索] ${OTHER_PROJECT} · \`cmd\` ×7 次 / 3 会话——固化 hook/skill 候选（按 ≥3 次升维判据确认）`,
  ])
  const r = run(home, '')
  ok(JSON.parse(r.stdout).hookSpecificOutput.additionalContext.includes('1 条经验'))
})

test('无候选文件静默', () => {
  const { home } = setup()
  const r = run(home)
  strictEqual(r.status, 0)
  strictEqual(r.stdout, '')
})
