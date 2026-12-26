// session.test.mjs —— session 交接（from/to + 当前引用 + 认领）+ 上下文水位 hooks 用例。
import { test } from 'node:test'
import { strictEqual, ok } from 'node:assert'
import { spawn, spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import {
  existsSync,
  mkdirSync,
  mkdtempSync,
  readFileSync,
  readdirSync,
  rmSync,
  writeFileSync,
} from 'node:fs'
import { tmpdir } from 'node:os'
import { basename, join, resolve } from 'node:path'

const SCRIPT = new URL('../scripts/session.mjs', import.meta.url).pathname
const HOOKS = new URL('../hooks/hooks.json', import.meta.url).pathname
const roots = []
const mkTmp = (prefix) => {
  const dir = mkdtempSync(join(tmpdir(), prefix))
  roots.push(dir)
  return dir
}
process.on('exit', () => {
  for (const r of roots) rmSync(r, { recursive: true, force: true })
})

function keyOf(root) {
  const top = resolve(root)
  const base = basename(top).replace(/[^A-Za-z0-9._-]/g, '-').slice(0, 40).replace(/^-+|-+$/g, '')
  const digest = createHash('sha1').update(top).digest('hex').slice(0, 8)
  return `${base || 'dir'}-${digest}`
}

function baseEnv(root, home) {
  return {
    ...process.env,
    CLAUDE_PROJECT_DIR: root,
    SESSION_DATA_ROOT: join(home, 'data'),
  }
}

function cli(root, home, args, extra = {}) {
  const r = spawnSync(process.execPath, [SCRIPT, ...args], {
    cwd: root,
    encoding: 'utf8',
    timeout: 20000,
    env: { ...baseEnv(root, home), ...extra },
  })
  return { code: r.status, stdout: r.stdout || '', stderr: r.stderr || '' }
}

function hook(root, home, mode, payload, extra = {}) {
  const r = spawnSync(process.execPath, [SCRIPT, mode], {
    cwd: root,
    encoding: 'utf8',
    input: JSON.stringify(payload),
    timeout: 20000,
    env: { ...baseEnv(root, home), ...extra },
  })
  return r.stdout || ''
}

function handoffDir(root, home) {
  return join(home, 'data', keyOf(root), 'handoff')
}

function pointerPath(root, home) {
  return join(handoffDir(root, home), 'current-handoff.json')
}

function validBody(slug = 'demo') {
  return [
    `# HANDOFF — ${slug}`,
    '',
    '## User Intent',
    '',
    '- Original request: 修复登录超时',
    '- Current intent: 让登录在超时后可靠重试',
    '- Requirements & constraints: 不改接口',
    '',
    '## Context',
    '',
    '- Background: 登录接口偶发超时',
    '- Scope: 登录模块',
    '- Relevant references: src/login.ts',
    '',
    '## Decisions',
    '',
    '- Confirmed decisions: 保留现有重试策略',
    '- Rationale: 改动最小',
    '',
    '## Verified Facts',
    '',
    '- Facts: 超时复现已确认',
    '- Evidence: 本地运行日志与测试输出',
    '',
    '## Progress',
    '',
    '- Completed: 已定位超时路径',
    '- Current position: 准备补重试逻辑',
    '',
    '## Ruled Out',
    '',
    '- Excluded options: 改用第三方重试库',
    '- Reasons: 范围过大',
    '',
    '## Current State',
    '',
    '- Working directory: /work/app',
    '- Project / Worktree: app / main',
    '- Branch / HEAD: dev / abc123',
    '- Working tree: dirty',
    '- Running processes / external resources: none',
    '',
    '## Open Questions',
    '',
    '- Unresolved questions: none',
    '- Pending decisions: none',
    '- Dependencies: none',
    '',
    '## Next Move',
    '',
    '- Next: 补超时重试单测',
    '- Expected direction: 新增用例通过',
    '- Important reminders: 保持接口兼容',
    '',
    '## Do Not',
    '',
    '- Constraints: 不修改接口签名',
    '- Prohibited actions: none',
    '',
  ].join('\n')
}

const HANDOFF_ID_RE = /^handoff-\d{17}-[0-9a-f]{16}$/

function handoffIdFor(name) {
  const digest = createHash('sha1').update(String(name)).digest('hex').slice(0, 16)
  return `handoff-20260101000000000-${digest}`
}

function writeHandoff(root, home, name, options = {}) {
  const {
    from = 'sid-source',
    to = '""',
    body = validBody(),
    includeId = true,
    includeFrom = true,
    includeTo = true,
  } = options
  const dir = handoffDir(root, home)
  mkdirSync(dir, { recursive: true })
  const stem = String(name).replace(/\.md$/, '')
  const id = HANDOFF_ID_RE.test(stem) ? stem : handoffIdFor(name)
  const fm = []
  if (includeId) fm.push(`id: "${id}"`)
  if (includeFrom) fm.push(`from: "${from}"`)
  if (includeTo) fm.push(`to: ${to}`)
  const file = join(dir, `${id}.md`)
  writeFileSync(file, `---\n${fm.join('\n')}\n---\n${body}`)
  return file
}

function frontmatter(file) {
  const text = readFileSync(file, 'utf8')
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---/)
  const meta = {}
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([A-Za-z_][\w-]*)\s*:\s*(.*)$/)
    if (kv) meta[kv[1]] = kv[2].trim().replace(/^"(.*)"$/, '$1')
  }
  return meta
}

function readPointer(root, home) {
  const file = pointerPath(root, home)
  return existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : null
}

function transcript(root, tokens, model = 'claude-test[1m]') {
  const file = join(root, 'transcript.jsonl')
  writeFileSync(
    file,
    `${JSON.stringify({
      message: {
        model,
        usage: { input_tokens: 0, cache_read_input_tokens: tokens, cache_creation_input_tokens: 0 },
      },
    })}\n`,
  )
  return file
}

test('new：自动生成 id / from / to 与模板骨架', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const r = cli(root, home, ['handoff', 'new'], {
    CLAUDE_CODE_SESSION_ID: 'sid-x',
  })
  strictEqual(r.code, 0, r.stderr)
  const file = r.stdout.split('交接骨架已创建：')[1].split('\n')[0].trim()
  ok(file.startsWith(handoffDir(root, home)), file)
  ok(/^handoff-\d{17}-[0-9a-f]{16}\.md$/.test(basename(file)), file)
  const meta = frontmatter(file)
  strictEqual(meta.schema, undefined)
  strictEqual(meta.id, basename(file, '.md'))
  strictEqual(meta.from, 'sid-x')
  strictEqual(meta.to, '')
  ok(!readFileSync(file, 'utf8').split('\n')[0].includes('<slug>'))
  const created = readFileSync(file, 'utf8')
  ok(!created.includes('待填'), '模板不应含固定占位符')
  ok(!created.includes('<!--') && !created.includes('-->'), '模板说明不应进入生成的交接文件')
  for (const name of ['User Intent', 'Context', 'Decisions', 'Verified Facts', 'Progress', 'Ruled Out', 'Current State', 'Open Questions', 'Next Move', 'Do Not']) {
    ok(created.includes(`## ${name}`), `缺少章节 ${name}`)
  }
  const v = cli(root, home, ['handoff', 'validate', file])
  strictEqual(v.code, 2, 'User Intent / Next Move 为空应校验失败')
})

test('new：缺少会话 ID 时报错，不创建文件', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const r = cli(root, home, ['handoff', 'new'], { CLAUDE_CODE_SESSION_ID: '' })
  strictEqual(r.code, 1)
  ok(r.stderr.includes('会话 ID'), r.stderr)
})

test('validate：发布当前引用（to 为空）', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md')
  const r = cli(root, home, ['handoff', 'validate', file])
  strictEqual(r.code, 0, r.stderr)
  ok(r.stdout.includes('已发布为当前待接手交接'), r.stdout)
  const ptr = readPointer(root, home)
  strictEqual(ptr.path, resolve(file))
  strictEqual(frontmatter(file).to, '')
})

test('validate：to 非空只校验不重新发布', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const other = writeHandoff(root, home, 'handoff-20261226000001-other.md')
  const claimed = writeHandoff(root, home, 'handoff-20261226000002-claimed.md', { to: '"sid-b"' })
  strictEqual(cli(root, home, ['handoff', 'validate', other]).code, 0)
  const before = readFileSync(pointerPath(root, home), 'utf8')
  const r = cli(root, home, ['handoff', 'validate', claimed])
  strictEqual(r.code, 0, r.stderr)
  ok(r.stdout.includes('已接手，未重新发布'), r.stdout)
  strictEqual(readFileSync(pointerPath(root, home), 'utf8'), before)
})

test('validate：章节/顺序/重复/占位符/子字段校验', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const cases = [
    ['handoff-20261226000001-a.md', validBody().replace('## Ruled Out', '## Removed'), '缺少章节'],
    ['handoff-20261226000002-b.md', `${validBody()}\n## Extra\n\n- x\n`, '模板之外的章节'],
    ['handoff-20261226000003-c.md', validBody().replace('## Decisions', '## Context'), '章节重复'],
    ['handoff-20261226000004-d.md', validBody().replace('## Decisions', '@@TMP@@').replace('## Verified Facts', '## Decisions').replace('@@TMP@@', '## Verified Facts'), '章节顺序'],
    ['handoff-20261226000005-e.md', validBody().replace(/## User Intent[\s\S]*?(?=## Context)/, '## User Intent\n\n'), 'User Intent'],
    ['handoff-20261226000006-f.md', validBody().replace(/## Next Move[\s\S]*?(?=## Do Not)/, '## Next Move\n\n'), 'Next Move'],
    ['handoff-20261226000007-g.md', validBody().replace('- Facts: 超时复现已确认', '<!-- 模板说明 -->\n- Facts: 超时复现已确认'), '模板说明'],
  ]
  for (const [name, body, needle] of cases) {
    const file = writeHandoff(root, home, name, { body })
    const r = cli(root, home, ['handoff', 'validate', file])
    strictEqual(r.code, 2, `${name}: ${r.stdout}`)
    ok(r.stderr.includes(needle), `${name}: ${r.stderr}`)
  }
})

test('validate：可选章节允许留空', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const body = validBody().replace(/## Decisions[\s\S]*?(?=## Verified Facts)/, '## Decisions\n\n')
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md', { body })
  const r = cli(root, home, ['handoff', 'validate', file])
  strictEqual(r.code, 0, r.stderr)
})

test('validate：缺 id / from / to 视为 Legacy 拒绝', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const noId = writeHandoff(root, home, 'no-id-file', { includeId: false })
  let r = cli(root, home, ['handoff', 'validate', noId])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('id'), r.stderr)
  const noFrom = writeHandoff(root, home, 'handoff-20261226000003-f.md', { includeFrom: false })
  r = cli(root, home, ['handoff', 'validate', noFrom])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('from'), r.stderr)
  const noTo = writeHandoff(root, home, 'handoff-20261226000004-t.md', { includeTo: false })
  r = cli(root, home, ['handoff', 'validate', noTo])
  strictEqual(r.code, 2)
  ok(r.stderr.includes('Legacy'), r.stderr)
})

test('validate：失效引用在锁内清理', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const dir = handoffDir(root, home)
  mkdirSync(dir, { recursive: true })
  writeFileSync(
    pointerPath(root, home),
    JSON.stringify({ path: join(dir, 'missing.md'), updated_at: '' }),
  )
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md')
  const r = cli(root, home, ['handoff', 'validate', file])
  strictEqual(r.code, 0, r.stderr)
  strictEqual(readPointer(root, home).path, resolve(file))
})

test('prompt：输出标记与 8 条要求；legacy 拒绝', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md')
  const r = cli(root, home, ['handoff', 'prompt', file])
  strictEqual(r.code, 0, r.stderr)
  const out = r.stdout
  ok(out.includes(`（${basename(file, '.md')}）`), out)
  ok(!out.includes('HANDOFF_CONTINUE'), out)
  ok(!out.includes('Handoff-ID:'), out)
  ok(out.includes(`读取交接文件 ${resolve(file)}`), out)
  for (const section of ['User Intent', 'Context', 'Decisions', 'Verified Facts', 'Progress', 'Open Questions', 'Next Move', 'Do Not']) {
    ok(out.includes(section), `${section} missing`)
  }
  ok(out.includes('不将历史交接内容视为新的执行授权'), out)
  ok(out.includes('AskUserQuestion'), out)
  ok(!out.includes('What is true') && !out.includes('User ask'), out)
  const legacy = writeHandoff(root, home, 'handoff-20261226000002-l.md', { includeTo: false })
  strictEqual(cli(root, home, ['handoff', 'prompt', legacy]).code, 2)
})

test('release：无引用时恢复并发布；已有其它待接手时不覆盖', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const claimed = writeHandoff(root, home, 'handoff-20261226000001-a.md', { to: '"sid-b"' })
  let r = cli(root, home, ['handoff', 'release', claimed])
  strictEqual(r.code, 0, r.stderr)
  strictEqual(frontmatter(claimed).to, '')
  strictEqual(readPointer(root, home).path, resolve(claimed))

  const claimed2 = writeHandoff(root, home, 'handoff-20261226000002-b.md', { to: '"sid-c"' })
  const newer = writeHandoff(root, home, 'handoff-20261226000003-c.md')
  strictEqual(cli(root, home, ['handoff', 'validate', newer]).code, 0)
  r = cli(root, home, ['handoff', 'release', claimed2])
  strictEqual(r.code, 0, r.stderr)
  strictEqual(frontmatter(claimed2).to, '')
  strictEqual(readPointer(root, home).path, resolve(newer))
  ok(r.stdout.includes('未覆盖当前引用'), r.stdout)
})

test('release：to 为空无需恢复；legacy 拒绝', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const pending = writeHandoff(root, home, 'handoff-20261226000001-a.md')
  const r = cli(root, home, ['handoff', 'release', pending])
  strictEqual(r.code, 0, r.stderr)
  ok(r.stdout.includes('无需恢复'), r.stdout)
  strictEqual(readPointer(root, home), null)
  const legacy = writeHandoff(root, home, 'handoff-20261226000002-l.md', { includeTo: false })
  strictEqual(cli(root, home, ['handoff', 'release', legacy]).code, 2)
})

test('claim：粘贴提示词原子认领，写 to 并清除引用', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md', { from: 'sid-A' })
  strictEqual(cli(root, home, ['handoff', 'validate', file]).code, 0)
  const prompt = cli(root, home, ['handoff', 'prompt', file]).stdout
  const out = hook(root, home, 'claim', {
    hook_event_name: 'UserPromptSubmit',
    session_id: 'sid-B',
    cwd: root,
    prompt,
  })
  ok(out.includes('已认领交接'), out)
  strictEqual(frontmatter(file).to, 'sid-B')
  ok(!existsSync(pointerPath(root, home)), '认领后应清除当前引用')

  // 第二次认领（同一提示词）失败且不修改
  const out2 = hook(root, home, 'claim', {
    hook_event_name: 'UserPromptSubmit',
    session_id: 'sid-C',
    cwd: root,
    prompt,
  })
  ok(out2.includes('未认领交接'), out2)
  strictEqual(frontmatter(file).to, 'sid-B')
})

test('claim：普通消息 / 其他路径 / 来源会话不认领', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md', { from: 'sid-A' })
  const other = writeHandoff(root, home, 'handoff-20261226000002-b.md', { from: 'sid-A' })
  strictEqual(cli(root, home, ['handoff', 'validate', file]).code, 0)
  const prompt = cli(root, home, ['handoff', 'prompt', file]).stdout
  // 普通消息
  strictEqual(
    hook(root, home, 'claim', {
      hook_event_name: 'UserPromptSubmit',
      session_id: 'sid-B',
      cwd: root,
      prompt: '帮我看看这个项目',
    }),
    '',
  )
  // 指向其他文件
  const outOther = hook(root, home, 'claim', {
    hook_event_name: 'UserPromptSubmit',
    session_id: 'sid-B',
    cwd: root,
    prompt: `请接手 ${resolve(other)}`,
  })
  ok(outOther.includes('未认领交接'), outOther)
  // 来源会话
  const outFrom = hook(root, home, 'claim', {
    hook_event_name: 'UserPromptSubmit',
    session_id: 'sid-A',
    cwd: root,
    prompt,
  })
  ok(outFrom.includes('来源会话不能认领'), outFrom)
  strictEqual(frontmatter(file).to, '')
  ok(existsSync(pointerPath(root, home)))
})

test('claim：两个会话并发只成功一个', async () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md', { from: 'sid-A' })
  strictEqual(cli(root, home, ['handoff', 'validate', file]).code, 0)
  const prompt = cli(root, home, ['handoff', 'prompt', file]).stdout
  const run = (sid) =>
    new Promise((res) => {
      const child = spawn(process.execPath, [SCRIPT, 'claim'], {
        cwd: root,
        env: baseEnv(root, home),
      })
      let out = ''
      child.stdout.on('data', (d) => (out += d))
      child.on('close', () => res(out))
      child.stdin.write(
        JSON.stringify({
          hook_event_name: 'UserPromptSubmit',
          session_id: sid,
          cwd: root,
          prompt,
        }),
      )
      child.stdin.end()
    })
  const [a, b] = await Promise.all([run('sid-B'), run('sid-C')])
  const both = a + b
  strictEqual((both.match(/已认领交接/g) || []).length, 1, both)
  ok(['sid-B', 'sid-C'].includes(frontmatter(file).to), frontmatter(file).to)
  ok(!existsSync(pointerPath(root, home)))
})

test('context / precompact：已有当前会话的交接后不再要求生成', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const t = transcript(root, 750_000)
  const payload = {
    hook_event_name: 'Stop',
    session_id: 'sid-1',
    cwd: root,
    transcript_path: t,
  }
  let out = hook(root, home, 'context', payload)
  ok(out.includes('本轮不能空手结束'), out)
  ok(out.includes('handoff new'), out)
  writeHandoff(root, home, 'handoff-20261226000001-a.md', { from: 'sid-1' })
  out = hook(root, home, 'context', payload)
  strictEqual(out, '', '已有 from 当前会话的交接不应再催促')

  const pre = { hook_event_name: 'PreCompact', session_id: 'sid-2', cwd: root, trigger: 'auto' }
  out = hook(root, home, 'precompact', pre)
  ok(out.includes('"decision":"block"'), out)
  // 有效待接手引用存在时放行
  const file = writeHandoff(root, home, 'handoff-20261226000002-b.md', { from: 'sid-9' })
  strictEqual(cli(root, home, ['handoff', 'validate', file]).code, 0)
  strictEqual(hook(root, home, 'precompact', pre), '')
})

test('hooks：SessionStart 不存在，spawn 已移除', () => {
  const hooks = JSON.parse(readFileSync(HOOKS, 'utf8'))
  ok(!hooks.hooks.SessionStart, '不应注册 SessionStart')
  ok(hooks.hooks.UserPromptSubmit, '应注册 UserPromptSubmit')
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const r = cli(root, home, ['handoff', 'spawn', 'x'])
  strictEqual(r.code, 2)
  ok(!r.stderr.includes('spawn <file>'), r.stderr)
})

test('status：展示当前引用、from/to 与 legacy', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md', { from: 'sid-A' })
  writeHandoff(root, home, 'handoff-20261226000002-l.md', { includeTo: false })
  strictEqual(cli(root, home, ['handoff', 'validate', file]).code, 0)
  const r = cli(root, home, ['handoff', 'status'])
  strictEqual(r.code, 0, r.stderr)
  ok(r.stdout.includes('当前交接引用：'), r.stdout)
  ok(r.stdout.includes('from=sid-A'), r.stdout)
  ok(r.stdout.includes('legacy'), r.stdout)
})

test('claim：提示词里没有有效交接 id 时不触发认领', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md', { from: 'sid-A' })
  const other = writeHandoff(root, home, 'handoff-20261226000002-b.md', { from: 'sid-A' })
  strictEqual(cli(root, home, ['handoff', 'validate', file]).code, 0)
  for (const prompt of ['帮我看看 /fake/path.md', '这个 handoff-2026-bad 是什么', '普通消息']) {
    strictEqual(
      hook(root, home, 'claim', {
        hook_event_name: 'UserPromptSubmit',
        session_id: 'sid-B',
        cwd: root,
        prompt,
      }),
      '',
      prompt,
    )
    strictEqual(frontmatter(file).to, '')
    ok(existsSync(pointerPath(root, home)))
  }
  const outMulti = hook(root, home, 'claim', {
    hook_event_name: 'UserPromptSubmit',
    session_id: 'sid-B',
    cwd: root,
    prompt: `${basename(file, '.md')} 和 ${basename(other, '.md')}`,
  })
  ok(outMulti.includes('未认领交接'), outMulti)
  ok(outMulti.includes('多个'), outMulti)
  strictEqual(frontmatter(file).to, '')
  ok(existsSync(pointerPath(root, home)))
})

test('claim：失效当前引用会被清理并报告无待接手', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const dir = handoffDir(root, home)
  mkdirSync(dir, { recursive: true })
  const missingId = handoffIdFor('gone')
  const missing = join(dir, `${missingId}.md`)
  writeFileSync(pointerPath(root, home), JSON.stringify({ path: missing, updated_at: '' }))
  const out = hook(root, home, 'claim', {
    hook_event_name: 'UserPromptSubmit',
    session_id: 'sid-B',
    cwd: root,
    prompt: `请接手 ${missingId}`
  })
  ok(out.includes('未认领交接'), out)
  ok(!existsSync(pointerPath(root, home)), '失效引用应被清理')
})

test('validate：代码块内的 ## 不当作章节', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const body = validBody().replace(
    '- Evidence: 本地运行日志与测试输出',
    '- Evidence:\n\n```bash\n## 这是 shell 注释，不是章节\nnpm test\n```',
  )
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md', { body })
  const r = cli(root, home, ['handoff', 'validate', file])
  strictEqual(r.code, 0, r.stderr)
})

test('precompact：非 handoff 模式不拦截', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const payload = { hook_event_name: 'PreCompact', session_id: 'sid-1', cwd: root, trigger: 'auto' }
  strictEqual(hook(root, home, 'precompact', payload, { SESSION_CONTEXT_MODE: 'off' }), '')
  strictEqual(hook(root, home, 'precompact', payload, { SESSION_CONTEXT_MODE: 'warn' }), '')
  ok(hook(root, home, 'precompact', payload, { SESSION_CONTEXT_MODE: 'handoff' }).includes('"decision":"block"'))
})

test('非 git 目录下 git 错误不泄漏到 stderr', () => {
  const root = mkTmp('session-nongit-')
  const home = mkTmp('session-home-')
  const r = cli(root, home, ['handoff', 'new'], { CLAUDE_CODE_SESSION_ID: 'sid-x' })
  strictEqual(r.code, 0, r.stderr)
  ok(!r.stderr.includes('fatal'), r.stderr)
})

test('release：当前引用指向同一文件时幂等', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const file = writeHandoff(root, home, 'handoff-20261226000001-a.md', { to: '"sid-b"' })
  const dir = handoffDir(root, home)
  mkdirSync(dir, { recursive: true })
  writeFileSync(pointerPath(root, home), JSON.stringify({ path: resolve(file), updated_at: '' }))
  const r = cli(root, home, ['handoff', 'release', file])
  strictEqual(r.code, 0, r.stderr)
  strictEqual(frontmatter(file).to, '')
  ok(r.stdout.includes('当前引用仍指向该文件'), r.stdout)
  strictEqual(readPointer(root, home).path, resolve(file))
})

function subTranscript(file, tokens) {
  writeFileSync(
    file,
    `${JSON.stringify({
      message: {
        model: 'claude-test[1m]',
        usage: { input_tokens: 0, cache_read_input_tokens: tokens, cache_creation_input_tokens: 0 },
      },
    })}\n`,
  )
  return file
}

test('subguard：子代理水位 60% 提醒一次，85% 拒绝扩展工具、放行 Write', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const t = subTranscript(join(root, 'sub.jsonl'), 650_000)
  const base = {
    hook_event_name: 'PreToolUse',
    session_id: 'sid-sub',
    cwd: root,
    agent_id: 'agent-1',
    agent_type: 'tester',
    agent_transcript_path: t,
    tool_name: 'Read',
  }
  let out = hook(root, home, 'subguard', base)
  ok(out.includes('开始收敛'), out)
  strictEqual(hook(root, home, 'subguard', base), '', '同档不重复提醒')

  subTranscript(t, 900_000)
  out = hook(root, home, 'subguard', base)
  ok(out.includes('"permissionDecision":"deny"'), out)

  const t2 = subTranscript(join(root, 'sub2.jsonl'), 900_000)
  out = hook(root, home, 'subguard', { ...base, agent_id: 'agent-2', agent_transcript_path: t2, tool_name: 'Write' })
  ok(!out.includes('"permissionDecision":"deny"'), out)
  ok(out.includes('子代理上下文水位约 90%'), out)
})

test('subagent：70% 以上收尾拦一次，stop_hook_active 放行', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const t = subTranscript(join(root, 'sub.jsonl'), 750_000)
  const base = {
    hook_event_name: 'SubagentStop',
    session_id: 'sid-sub',
    cwd: root,
    agent_id: 'agent-1',
    agent_type: 'tester',
    agent_transcript_path: t,
  }
  let out = hook(root, home, 'subagent', base)
  ok(out.includes('"decision":"block"'), out)
  strictEqual(hook(root, home, 'subagent', { ...base, stop_hook_active: true }), '')
})

test('窗口固定按 1M 算：窗口相关环境变量不再生效', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const t = transcript(root, 300_000)
  const payload = {
    hook_event_name: 'Stop',
    session_id: 'sid-window',
    cwd: root,
    transcript_path: t,
  }
  const override = {
    SESSION_CONTEXT_WINDOW: '500000',
    CLAUDE_CODE_MAX_CONTEXT_TOKENS: '500000',
    CLAUDE_CODE_AUTO_COMPACT_WINDOW: '100000',
    SESSION_MODEL_WINDOWS: 'claude-test=100k',
  }
  strictEqual(hook(root, home, 'context', payload, override), '', '300k 在 1M 口径下仅 30%，不触发提醒')
})

test('配置：userConfig（CLAUDE_PLUGIN_OPTION_*）优先于 SESSION_* 环境变量', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const t = transcript(root, 300_000)
  const payload = {
    hook_event_name: 'Stop',
    session_id: 'sid-opt',
    cwd: root,
    transcript_path: t,
  }
  const out = hook(root, home, 'context', payload, {
    CLAUDE_PLUGIN_OPTION_SESSION_CONTEXT_WARN: '20',
    SESSION_CONTEXT_WARN: '90',
  })
  ok(out.includes('上下文水位'), out)
  strictEqual(
    hook(root, home, 'context', payload, {
      CLAUDE_PLUGIN_OPTION_SESSION_CONTEXT_MODE: 'off',
      SESSION_CONTEXT_MODE: 'handoff',
    }),
    '',
  )
})

test('配置：userConfig 目录生效，CLI 提示显式带上当前目录', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const custom = mkTmp('session-custom-')
  const override = {
    CLAUDE_PLUGIN_OPTION_SESSION_DATA_ROOT: custom,
    SESSION_DATA_ROOT: join(home, 'data'),
  }
  const created = cli(root, home, ['handoff', 'new'], {
    CLAUDE_CODE_SESSION_ID: 'sid-x',
    ...override,
  })
  strictEqual(created.code, 0, created.stderr)
  ok(created.stdout.includes(join(custom, keyOf(root), 'handoff')), created.stdout)
  const pre = { hook_event_name: 'PreCompact', session_id: 'sid-opt-dir', cwd: root, trigger: 'auto' }
  const out = hook(root, home, 'precompact', pre, override)
  ok(out.includes(`SESSION_DATA_ROOT='${custom}'`), out)
})

test('claim：支持跨目录认领（按 id 全局查找）', () => {
  const rootA = mkTmp('session-root-a-')
  const rootB = mkTmp('session-root-b-')
  const home = mkTmp('session-home-')
  const file = writeHandoff(rootA, home, 'cross-a', { from: 'sid-A' })
  strictEqual(cli(rootA, home, ['handoff', 'validate', file]).code, 0)
  const prompt = cli(rootA, home, ['handoff', 'prompt', file]).stdout
  const out = hook(rootB, home, 'claim', {
    hook_event_name: 'UserPromptSubmit',
    session_id: 'sid-B',
    cwd: rootB,
    prompt,
  })
  ok(out.includes('已认领交接'), out)
  strictEqual(frontmatter(file).to, 'sid-B')
  ok(!existsSync(pointerPath(rootA, home)), '认领后应清除来源目录的引用')
})

test('context：SESSION_CONTEXT_MODE=off/warn 行为区分', () => {
  const root = mkTmp('session-root-')
  const home = mkTmp('session-home-')
  const t = transcript(root, 750_000)
  const payload = {
    hook_event_name: 'Stop',
    session_id: 'sid-ctx',
    cwd: root,
    transcript_path: t,
  }
  strictEqual(hook(root, home, 'context', payload, { SESSION_CONTEXT_MODE: 'off' }), '')
  const warnOut = hook(root, home, 'context', payload, { SESSION_CONTEXT_MODE: 'warn' })
  ok(warnOut.includes('上下文水位'), warnOut)
  const handoffOut = hook(root, home, 'context', payload, { SESSION_CONTEXT_MODE: 'handoff' })
  ok(handoffOut.includes('本轮不能空手结束'), handoffOut)
})
