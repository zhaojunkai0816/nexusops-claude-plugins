// handoff.test.mjs —— 交接脚本用例（临时 git 仓 + stub claude，断言校验、止损、参数与审计）。
import { test, after } from 'node:test'
import { strictEqual, ok } from 'node:assert'
import { spawnSync } from 'node:child_process'
import {
  chmodSync,
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  rmSync,
  writeFileSync,
} from 'node:fs'
import { join } from 'node:path'
import { tmpdir } from 'node:os'

const HANDOFF = new URL('../scripts/handoff.mjs', import.meta.url).pathname
const roots = []
after(() => {
  for (const r of roots) rmSync(r, { recursive: true, force: true })
})

function git(root, args) {
  const r = spawnSync('git', args, { cwd: root, encoding: 'utf8' })
  return { code: r.status, out: (r.stdout || '').trim() }
}

function mkProject() {
  const root = mkdtempSync(join(tmpdir(), 'handoff-test-'))
  roots.push(root)
  git(root, ['init', '-q'])
  const cfg = ['-c', 'user.email=t@t', '-c', 'user.name=t']
  writeFileSync(join(root, '.gitignore'), '.claude/\n')
  writeFileSync(join(root, 'tracked.txt'), 'a\n')
  git(root, ['add', '.gitignore', 'tracked.txt'])
  git(root, [...cfg, 'commit', '-q', '-m', 'init'])
  return { root, sha: git(root, ['rev-parse', 'HEAD']).out }
}

function writeHandoff(root, name, overrides = {}) {
  const ws = join(root, '.claude', 'specs', 't1')
  mkdirSync(ws, { recursive: true })
  const meta = {
    id: 'h1',
    from: 's1',
    to: 'pending',
    type: 'continue',
    generation: '1',
    commit: 'none',
    dirty: 'false',
    created: '2026-11-19T00:00:00Z',
    status: 'active',
    delivery: 'd1',
    unit: 'none',
    ...overrides,
  }
  const fm = Object.entries(meta)
    .map(([k, v]) => `${k}: ${v}`)
    .join('\n')
  const body = [
    '# HANDOFF — x',
    '',
    '## What is true',
    'ok',
    '',
    '## What is done',
    'ok',
    '',
    '## What is ruled out',
    'none',
    '',
    '## Where it broke',
    'none',
    '',
    '## Agents',
    'none',
    '',
    '## Next move',
    'do it',
    '',
    '## Do not',
    'that',
    '',
  ].join('\n')
  const file = join(ws, name)
  writeFileSync(file, `---\n${fm}\n---\n\n${body}`)
  return file
}

function run(root, args, env = {}) {
  const r = spawnSync(process.execPath, [HANDOFF, ...args], {
    cwd: root,
    encoding: 'utf8',
    timeout: 15000,
    env: {
      ...process.env,
      CLAUDE_PROJECT_DIR: root,
      HANDOFF_AUTOSPAWN: '0',
      HANDOFF_CLAUDE_BIN: '',
      ...env,
    },
  })
  return { code: r.status, stdout: r.stdout || '', stderr: r.stderr || '' }
}

function waitFor(file, ms = 3000) {
  const end = Date.now() + ms
  while (Date.now() < end) {
    if (existsSync(file)) return true
    spawnSync(process.execPath, ['-e', 'setTimeout(() => {}, 20)'])
  }
  return existsSync(file)
}

test('validate：合法交接通过', () => {
  const { root, sha } = mkProject()
  const file = writeHandoff(root, 'handoff-261119000001-a.md', { commit: sha })
  const r = run(root, ['validate', file])
  strictEqual(r.code, 0, r.stderr)
  ok(r.stdout.includes('校验通过'), r.stdout)
})

test('validate：缺必填字段与正文节被拦', () => {
  const { root } = mkProject()
  const file = writeHandoff(root, 'handoff-261119000001-a.md', { id: '' })
  const r = run(root, ['validate', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('缺 id'), r.stderr)

  const bad = writeHandoff(root, 'handoff-261119000002-b.md', { generation: '2' })
  writeFileSync(bad, readFileSync(bad, 'utf8').replace('## Do not', '## 随便'))
  const r2 = run(root, ['validate', bad])
  strictEqual(r2.code, 2)
  ok(r2.stderr.includes('Do not'), r2.stderr)
})

test('validate：commit 不可解析被拦', () => {
  const { root } = mkProject()
  const file = writeHandoff(root, 'handoff-261119000001-a.md', { commit: 'deadbeef' })
  const r = run(root, ['validate', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('不可解析'), r.stderr)
})

test('validate：脏工作树需声明 dirty: true', () => {
  const { root, sha } = mkProject()
  writeFileSync(join(root, 'tracked.txt'), 'changed\n')
  const file = writeHandoff(root, 'handoff-261119000001-a.md', { commit: sha })
  const r = run(root, ['validate', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('dirty'), r.stderr)

  const declared = writeHandoff(root, 'handoff-261119000002-b.md', {
    generation: '2',
    commit: sha,
    dirty: 'true',
  })
  strictEqual(run(root, ['validate', declared]).code, 0)
})

test('validate：文件名缺时间戳前缀被拦', () => {
  const { root } = mkProject()
  const file = writeHandoff(root, 'handoff-no-stamp.md')
  const r = run(root, ['validate', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('yymmddhhmmss'), r.stderr)
})

test('validate：代数必须递增', () => {
  const { root } = mkProject()
  writeHandoff(root, 'handoff-261119000001-a.md', { generation: '1' })
  const dup = writeHandoff(root, 'handoff-261119000002-b.md', { generation: '1' })
  const r = run(root, ['validate', dup])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('generation 须为 2'), r.stderr)
})

function stubClaude() {
  const stubDir = mkdtempSync(join(tmpdir(), 'handoff-stub-'))
  roots.push(stubDir)
  const stub = join(stubDir, 'claude-stub.sh')
  const out = join(stubDir, 'args.txt')
  writeFileSync(
    stub,
    [
      '#!/usr/bin/env bash',
      '{',
      '  printf "%s\\n" "$@"',
      '  echo "---ENV---"',
      '  env | grep -E "CLAUDE_CODE_(CHILD_SESSION|FORCE_SESSION_PERSISTENCE|MESSAGING)" || true',
      '} > "$HANDOFF_STUB_OUT"',
      '',
    ].join('\n'),
  )
  chmodSync(stub, 0o755)
  return { stub, out }
}

test('spawn：拉起参数、环境清理、审计与 run card', () => {
  const { root, sha } = mkProject()
  const { stub, out } = stubClaude()
  const file = writeHandoff(root, 'handoff-261119000001-a.md', { commit: sha })
  const r = run(root, ['spawn', file], {
    HANDOFF_AUTOSPAWN: '1',
    HANDOFF_CLAUDE_BIN: stub,
    HANDOFF_STUB_OUT: out,
    CLAUDE_CODE_CHILD_SESSION: '1',
    HANDOFF_MAX_BUDGET_USD: '2',
  })
  strictEqual(r.code, 0, r.stderr)
  ok(r.stdout.includes('已拉起'), r.stdout)
  ok(waitFor(out), 'stub 应被执行')

  const captured = readFileSync(out, 'utf8')
  ok(captured.includes('-p'), captured)
  ok(captured.includes('--session-id'), captured)
  ok(captured.includes('--permission-mode\nacceptEdits'), captured)
  ok(captured.includes('--output-format\nstream-json'), captured)
  ok(captured.includes('--verbose'), captured)
  ok(captured.includes('--max-budget-usd\n2'), captured)
  ok(captured.includes('CLAUDE_CODE_FORCE_SESSION_PERSISTENCE=1'), captured)
  ok(!captured.includes('CLAUDE_CODE_CHILD_SESSION=1'), '子会话标记应清理')

  const events = readFileSync(join(root, '.claude/logs/handoff/d1/events.jsonl'), 'utf8')
  ok(events.includes('"event":"spawn"'), events)
  const sessions = readdirSync(join(root, '.claude/logs/handoff/d1/sessions'))
  strictEqual(sessions.length, 1)
})

test('spawn：未开 HANDOFF_AUTOSPAWN 被拦', () => {
  const { root, sha } = mkProject()
  const file = writeHandoff(root, 'handoff-261119000001-a.md', { commit: sha })
  const r = run(root, ['spawn', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('HANDOFF_AUTOSPAWN'), r.stderr)
})

test('spawn：两代 commit 无变化判空转', () => {
  const { root, sha } = mkProject()
  writeHandoff(root, 'handoff-261119000001-a.md', { commit: sha })
  const second = writeHandoff(root, 'handoff-261119000002-b.md', { generation: '2', commit: sha })
  const r = run(root, ['spawn', second], { HANDOFF_AUTOSPAWN: '1' })
  strictEqual(r.code, 2)
  ok(r.stderr.includes('空转'), r.stderr)
})

test('spawn：超过代数上限停止', () => {
  const { root, sha } = mkProject()
  writeHandoff(root, 'handoff-261119000001-a.md', { commit: sha })
  const second = writeHandoff(root, 'handoff-261119000002-b.md', {
    generation: '2',
    commit: 'none',
  })
  const r = run(root, ['spawn', second], { HANDOFF_AUTOSPAWN: '1', HANDOFF_MAX_GENERATIONS: '1' })
  strictEqual(r.code, 2)
  ok(r.stderr.includes('代数上限'), r.stderr)
})

test('status：按代际倒序列出', () => {
  const { root, sha } = mkProject()
  writeHandoff(root, 'handoff-261119000001-a.md', { id: 'one', commit: sha })
  writeHandoff(root, 'handoff-261119000002-b.md', { id: 'two', generation: '2' })
  const r = run(root, ['status', join(root, '.claude', 'specs', 't1')])
  strictEqual(r.code, 0)
  const lines = r.stdout.trim().split('\n')
  strictEqual(lines.length, 2)
  ok(lines[0].includes('two'), r.stdout)
  ok(lines[1].includes('one'), r.stdout)
})
