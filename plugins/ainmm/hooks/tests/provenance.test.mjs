// provenance.test.mjs —— AI 署名注入（AI 会话必带 / 幂等 / 人工提交不注入）。
import { test, after } from 'node:test'
import { strictEqual, match } from 'node:assert'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { spawnSync } from 'node:child_process'

const SCRIPT = new URL('../scripts/provenance.mjs', import.meta.url).pathname
const roots = []
function setup(content) {
  const root = mkdtempSync(join(tmpdir(), 'provenance-'))
  roots.push(root)
  const file = join(root, 'COMMIT_EDITMSG')
  writeFileSync(file, content)
  return file
}
after(() => {
  for (const root of roots) rmSync(root, { recursive: true, force: true })
})

function run(file, extra = {}, unset = []) {
  const env = {
    ...process.env,
    NEXUSOPS_RULES_BIN: '/nonexistent/nexusops-plugins',
    ...extra,
  }
  for (const key of unset) delete env[key]
  return spawnSync(process.execPath, [SCRIPT, 'append', '--message-file', file], {
    encoding: 'utf8',
    env,
  })
}

const SESSION_ENVS = [
  'CLAUDE_CODE_SESSION_ID',
  'CLAUDE_SESSION_ID',
  'ZCODE_SESSION_ID',
  'CURSOR_TRACE_ID',
]

test('AI 会话注入工具署名且幂等', () => {
  const file = setup('feat: demo\n')
  run(file, { CLAUDE_CODE_SESSION_ID: 'sid' })
  const first = readFileSync(file, 'utf8')
  match(first, /^Co-Authored-By: Claude Code <noreply@anthropic\.com>$/m)
  run(file, { CLAUDE_CODE_SESSION_ID: 'sid' })
  strictEqual(readFileSync(file, 'utf8'), first)
  strictEqual(first.match(/^Co-Authored-By:/gm).length, 1)
})

test('已有署名不重复追加', () => {
  const file = setup('fix: demo\n\nCo-Authored-By: Claude Code <noreply@anthropic.com>\n')
  run(file, { CLAUDE_CODE_SESSION_ID: 'sid' })
  const text = readFileSync(file, 'utf8')
  strictEqual(text.match(/^Co-Authored-By:/gm).length, 1)
})

test('人工提交不注入', () => {
  const content = 'chore: human\n'
  const file = setup(content)
  run(file, {}, SESSION_ENVS)
  strictEqual(readFileSync(file, 'utf8'), content)
})
