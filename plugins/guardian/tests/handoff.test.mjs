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
import { basename, dirname, join } from 'node:path'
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

function writeHandoff(root, name, overrides = {}, dirRel = join('.claude', 'specs', 't1')) {
  const ws = join(root, dirRel)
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
    '## Executions',
    '- none',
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
  const merged = {
    ...process.env,
    CLAUDE_PROJECT_DIR: root,
    HANDOFF_AUTOSPAWN: '0',
    HANDOFF_CLAUDE_BIN: '',
    ...env,
  }
  // null / undefined 表示从子进程环境里删掉该键（用于验证插件默认值）
  for (const [k, v] of Object.entries(merged)) {
    if (v === null || v === undefined) delete merged[k]
  }
  const r = spawnSync(process.execPath, [HANDOFF, ...args], {
    cwd: root,
    encoding: 'utf8',
    timeout: 15000,
    env: merged,
  })
  return { code: r.status, stdout: r.stdout || '', stderr: r.stderr || '' }
}

/** 跑 new 并从 stdout 取骨架绝对路径。 */
function newHandoff(root, slug) {
  const r = run(root, ['new', slug])
  strictEqual(r.code, 0, r.stderr)
  const m = r.stdout.match(/交接骨架已创建：(.+)/)
  ok(m, r.stdout)
  return m[1].trim()
}

/** 等 stub 把参数与环境全部写完（出现完成标记）再断言，避免读到写了一半的文件。 */
function waitFor(file, ms = 3000) {
  const end = Date.now() + ms
  while (Date.now() < end) {
    try {
      if (readFileSync(file, 'utf8').includes('---DONE---')) return true
    } catch {
      /* 文件尚未创建 */
    }
    spawnSync(process.execPath, ['-e', 'setTimeout(() => {}, 20)'])
  }
  return false
}

test('validate：合法交接通过', () => {
  const { root, sha } = mkProject()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  const r = run(root, ['validate', file])
  strictEqual(r.code, 0, r.stderr)
  ok(r.stdout.includes('校验通过'), r.stdout)
})

test('validate：缺必填字段与正文节被拦', () => {
  const { root } = mkProject()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { id: '' })
  const r = run(root, ['validate', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('缺 id'), r.stderr)

  const bad = writeHandoff(root, 'handoff-20261119000002-b.md', { generation: '2' })
  writeFileSync(bad, readFileSync(bad, 'utf8').replace('## Do not', '## 随便'))
  const r2 = run(root, ['validate', bad])
  strictEqual(r2.code, 2)
  ok(r2.stderr.includes('Do not'), r2.stderr)
})

test('validate：commit 不可解析被拦', () => {
  const { root } = mkProject()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: 'deadbeef' })
  const r = run(root, ['validate', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('不可解析'), r.stderr)
})

test('validate：脏工作树需声明 dirty: true', () => {
  const { root, sha } = mkProject()
  writeFileSync(join(root, 'tracked.txt'), 'changed\n')
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  const r = run(root, ['validate', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('dirty'), r.stderr)

  const declared = writeHandoff(root, 'handoff-20261119000002-b.md', {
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
  ok(r.stderr.includes('yyyyMMddHHmmss'), r.stderr)
})

test('validate：代数必须递增', () => {
  const { root } = mkProject()
  writeHandoff(root, 'handoff-20261119000001-a.md', { generation: '1' })
  const dup = writeHandoff(root, 'handoff-20261119000002-b.md', { generation: '1' })
  const r = run(root, ['validate', dup])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('generation 须为 2'), r.stderr)
})

test('new：生成可直接校验的交接骨架', () => {
  const { root, sha } = mkProject()
  const r = run(root, ['new', 'Fix Login Timeout'], { CLAUDE_CODE_SESSION_ID: 'sid-x' })
  strictEqual(r.code, 0, r.stderr)
  const dir = join(root, '.claude', 'handoff')
  const names = readdirSync(dir).filter((n) => n.endsWith('.md'))
  strictEqual(names.length, 1)
  ok(/^handoff-\d{14}-fix-login-timeout\.md$/.test(names[0]), names[0])
  const text = readFileSync(join(dir, names[0]), 'utf8')
  ok(text.includes('generation: 1'), text)
  ok(text.includes('from: sid-x'), text)
  ok(text.includes(`commit: ${sha}`), text)
  ok(text.includes('dirty: false'), text)
  ok(text.includes('status: active'), text)
  ok(text.includes('User ask (verbatim)'), text)
  ok(r.stdout.includes(join(dir, names[0])), r.stdout)
  const v = run(root, ['validate', join(dir, names[0])])
  strictEqual(v.code, 0, v.stderr)
})

test('new：已有交接时代数递增，脏工作树声明 dirty', () => {
  const { root } = mkProject()
  writeHandoff(root, 'handoff-20261119000001-a.md', { generation: '1' }, join('.claude', 'handoff'))
  writeFileSync(join(root, 'tracked.txt'), 'changed\n')
  const r = run(root, ['new', 'next'])
  strictEqual(r.code, 0, r.stderr)
  const dir = join(root, '.claude', 'handoff')
  const name = readdirSync(dir).find((n) => n.includes('-next.md'))
  const text = readFileSync(join(dir, name), 'utf8')
  ok(text.includes('generation: 2'), text)
  ok(text.includes('dirty: true'), text)
  strictEqual(run(root, ['validate', join(dir, name)]).code, 0)
})

test('prompt：校验通过后输出可直接粘贴的续做提示词', () => {
  const { root, sha } = mkProject()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  const r = run(root, ['prompt', file])
  strictEqual(r.code, 0, r.stderr)
  ok(r.stdout.includes(file), r.stdout)
  ok(r.stdout.includes('Next move'), r.stdout)
  ok(r.stdout.includes('status: blocked'), r.stdout)
})

test('prompt：交接不合规时拒绝输出提示词', () => {
  const { root, sha } = mkProject()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  writeFileSync(file, readFileSync(file, 'utf8').replace('## Do not', '## 随便'))
  const r = run(root, ['prompt', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('Do not'), r.stderr)
  strictEqual(r.stdout, '')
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
      '  env | grep -E "CLAUDE_CODE_(CHILD_SESSION|FORCE_SESSION_PERSISTENCE|MESSAGING)|NEXUSOPS_HANDOFF" || true',
      '  echo "---DONE---"',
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
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  const r = run(root, ['spawn', file], {
    HANDOFF_AUTOSPAWN: '1',
    HANDOFF_CLAUDE_BIN: stub,
    HANDOFF_STUB_OUT: out,
    CLAUDE_CODE_CHILD_SESSION: '1',
    CLAUDE_CODE_SESSION_ID: 'sid-parent',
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
  ok(captured.includes('NEXUSOPS_HANDOFF_PARENT_SESSION=sid-parent'), captured)

  const events = readFileSync(join(root, '.claude/logs/handoff/d1/events.jsonl'), 'utf8')
  ok(events.includes('"event":"spawn"'), events)
  ok(events.includes('"parent_session_id":"sid-parent"'), events)
  ok(events.includes('"child_session_id":"'), events)
  const claim = readClaimFile(file)
  strictEqual(claim.parent_session_id, 'sid-parent')
  strictEqual(claim.claim_source, 'spawn')
  const sessions = readdirSync(join(root, '.claude/logs/handoff/d1/sessions'))
  strictEqual(sessions.length, 1)
})

test('spawn：未开 HANDOFF_AUTOSPAWN 被拦', () => {
  const { root, sha } = mkProject()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  const r = run(root, ['spawn', file])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('HANDOFF_AUTOSPAWN'), r.stderr)
})

test('spawn：两代 commit 无变化判空转', () => {
  const { root, sha } = mkProject()
  writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  const second = writeHandoff(root, 'handoff-20261119000002-b.md', { generation: '2', commit: sha })
  const r = run(root, ['spawn', second], { HANDOFF_AUTOSPAWN: '1' })
  strictEqual(r.code, 2)
  ok(r.stderr.includes('空转'), r.stderr)
})

test('spawn：超过代数上限停止', () => {
  const { root, sha } = mkProject()
  writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  const second = writeHandoff(root, 'handoff-20261119000002-b.md', {
    generation: '2',
    commit: 'none',
  })
  const r = run(root, ['spawn', second], { HANDOFF_AUTOSPAWN: '1', HANDOFF_MAX_GENERATIONS: '1' })
  strictEqual(r.code, 2)
  ok(r.stderr.includes('代数上限'), r.stderr)
})

test('status：按代际倒序列出', () => {
  const { root, sha } = mkProject()
  writeHandoff(root, 'handoff-20261119000001-a.md', { id: 'one', commit: sha })
  writeHandoff(root, 'handoff-20261119000002-b.md', { id: 'two', generation: '2' })
  const r = run(root, ['status', join(root, '.claude', 'specs', 't1')])
  strictEqual(r.code, 0)
  const lines = r.stdout.trim().split('\n')
  strictEqual(lines.length, 2)
  ok(lines[0].includes('two'), r.stdout)
  ok(lines[1].includes('one'), r.stdout)
})

function writeClaim(file, by, at = new Date().toISOString(), extra = {}) {
  const dir = join(dirname(file), '.claims')
  mkdirSync(dir, { recursive: true })
  writeFileSync(
    join(dir, `${basename(file)}.json`),
    JSON.stringify({
      handoff: basename(file),
      by,
      at,
      generation: '1',
      source: 'session',
      ...extra,
    }),
  )
}

function readClaimFile(file) {
  return JSON.parse(readFileSync(join(dirname(file), '.claims', `${basename(file)}.json`), 'utf8'))
}

function setExecutions(file, line) {
  writeFileSync(file, readFileSync(file, 'utf8').replace('- none', line))
}

test('validate：Executions 与 delivery/unit 不再强制', () => {
  const { root, sha } = mkProject()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', {
    commit: sha,
    delivery: '',
    unit: '',
  })
  setExecutions(file, '- e1 | pytest tests | running | none') // 旧五字段写一半也不拦
  const r = run(root, ['validate', file])
  strictEqual(r.code, 0, r.stderr)

  const noExec = writeHandoff(root, 'handoff-20261119000002-b.md', { generation: '2', commit: sha })
  writeFileSync(noExec, readFileSync(noExec, 'utf8').replace(/## Executions\n- none\n\n/, ''))
  const r2 = run(root, ['validate', noExec])
  strictEqual(r2.code, 0, r2.stderr)
})

test('spawn：默认自动拉起且不设预算上限', () => {
  const { root, sha } = mkProject()
  const { stub, out } = stubClaude()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  const r = run(root, ['spawn', file], {
    HANDOFF_AUTOSPAWN: null, // 删掉环境键，验证插件默认开启
    HANDOFF_CLAUDE_BIN: stub,
    HANDOFF_STUB_OUT: out,
  })
  strictEqual(r.code, 0, r.stderr)
  ok(waitFor(out), 'stub 应被执行')
  const captured = readFileSync(out, 'utf8')
  ok(!captured.includes('--max-budget-usd'), '默认不传预算上限，大任务不会被截断')
})

test('spawn：被他会话认领时拒绝', () => {
  const { root, sha } = mkProject()
  const { stub, out } = stubClaude()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  writeClaim(file, 'sid-a')
  const r = run(root, ['spawn', file], {
    HANDOFF_AUTOSPAWN: '1',
    HANDOFF_CLAUDE_BIN: stub,
    HANDOFF_STUB_OUT: out,
  })
  strictEqual(r.code, 2)
  ok(r.stderr.includes('认领'), r.stderr)
  ok(!existsSync(out), '被认领时不应拉起子进程')
})

test('spawn：过期认领可接管', () => {
  const { root, sha } = mkProject()
  const { stub, out } = stubClaude()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  writeClaim(file, 'sid-old', new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString())
  const r = run(root, ['spawn', file], {
    HANDOFF_AUTOSPAWN: '1',
    HANDOFF_CLAUDE_BIN: stub,
    HANDOFF_STUB_OUT: out,
  })
  strictEqual(r.code, 0, r.stderr)
  strictEqual(readClaimFile(file).claim_source, 'spawn')
})

test('spawn --force：接管已认领交接', () => {
  const { root, sha } = mkProject()
  const { stub, out } = stubClaude()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  writeClaim(file, 'sid-a')
  const r = run(root, ['spawn', file, '--force'], {
    HANDOFF_AUTOSPAWN: '1',
    HANDOFF_CLAUDE_BIN: stub,
    HANDOFF_STUB_OUT: out,
  })
  strictEqual(r.code, 0, r.stderr)
  const claim = readClaimFile(file)
  ok(claim.claimed_by_session_id !== 'sid-a', JSON.stringify(claim))
  strictEqual(claim.claim_source, 'spawn')
})

test('release：释放认领后可拉起', () => {
  const { root, sha } = mkProject()
  const { stub, out } = stubClaude()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  writeClaim(file, 'sid-a')
  const rel = run(root, ['release', file])
  strictEqual(rel.code, 0, rel.stderr)
  ok(rel.stdout.includes('认领已释放'), rel.stdout)
  const r = run(root, ['spawn', file], {
    HANDOFF_AUTOSPAWN: '1',
    HANDOFF_CLAUDE_BIN: stub,
    HANDOFF_STUB_OUT: out,
  })
  strictEqual(r.code, 0, r.stderr)
})

test('status：展示认领', () => {
  const { root, sha } = mkProject()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  writeClaim(file, 'sid-a')
  setExecutions(file, '- e1 | cmd | done | /tmp/o.txt | pending')
  const r = run(root, ['status', join(root, '.claude', 'specs', 't1')])
  strictEqual(r.code, 0)
  ok(r.stdout.includes('claim=sid-a@'), r.stdout)
  ok(!r.stdout.includes('exec='), '执行台账计数已移除')
})

test('lineage：输出原会话 → 交接 → 接手会话血缘', () => {
  const { root, sha } = mkProject()
  const file = writeHandoff(root, 'handoff-20261119000001-a.md', { commit: sha })
  writeClaim(file, 'sid-b', new Date().toISOString(), { source: 'spawn', parent: 'sid-a' })
  const r = run(root, ['lineage', join(root, '.claude', 'specs', 't1')])
  strictEqual(r.code, 0)
  ok(r.stdout.includes('s1 → handoff-20261119000001-a.md → sid-b'), r.stdout)
  ok(r.stdout.includes('由 sid-a 拉起'), r.stdout)
})

test('validate：三代链逐代收口，只有链头 active，更早代不再被改写', () => {
  const { root } = mkProject()
  const f1 = newHandoff(root, 'gen-one')
  strictEqual(run(root, ['validate', f1]).code, 0)
  const t1 = readFileSync(f1, 'utf8')
  ok(/^chain: .+$/m.test(t1), t1)
  ok(t1.includes('supersedes: none'), t1)

  const f2 = newHandoff(root, 'gen-two')
  const t2 = readFileSync(f2, 'utf8')
  ok(t2.includes('generation: 2'), t2)
  ok(/^chain: /m.test(t2), t2)
  ok(t2.includes(`supersedes: ${basename(f1)}`), t2)
  strictEqual(run(root, ['validate', f2]).code, 0)
  const t1b = readFileSync(f1, 'utf8')
  ok(t1b.includes('status: superseded'), t1b)
  ok(t1b.includes('superseded_by: '), t1b)
  ok(!readFileSync(f2, 'utf8').includes('status: superseded'), '链头应保持 active')

  const f3 = newHandoff(root, 'gen-three')
  strictEqual(run(root, ['validate', f3]).code, 0)
  ok(readFileSync(f2, 'utf8').includes('status: superseded'), '第三代落地应收口第二代')
  ok(!readFileSync(f3, 'utf8').includes('status: superseded'), '第三代应是链头')
  strictEqual(readFileSync(f1, 'utf8'), t1b, '更早的代在后续落地时不应再被改写')
})

test('validate：存量多个 active 一次收口为 superseded', () => {
  const { root } = mkProject()
  const dir = join('.claude', 'handoff')
  const a = writeHandoff(root, 'handoff-20261119000001-a.md', { generation: '1' }, dir)
  const b = writeHandoff(root, 'handoff-20261119000002-b.md', { generation: '2' }, dir)
  const f3 = newHandoff(root, 'legacy-heal')
  strictEqual(run(root, ['validate', f3]).code, 0)
  ok(readFileSync(a, 'utf8').includes('status: superseded'), readFileSync(a, 'utf8'))
  ok(readFileSync(b, 'utf8').includes('status: superseded'), readFileSync(b, 'utf8'))
  ok(!readFileSync(f3, 'utf8').includes('status: superseded'), '新代应是唯一链头')
})
