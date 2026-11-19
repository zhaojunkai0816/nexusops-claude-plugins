// guardian.test.mjs —— guardian 哨兵引擎测试（stdin 模拟 + 协议断言 + errors.jsonl 元检查）。
import { test, after } from 'node:test'
import { strictEqual, ok, doesNotThrow } from 'node:assert'
import { existsSync, mkdirSync, readFileSync, rmSync, utimesSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { mkdtempSync } from 'node:fs'
import { freshLogDir, runHook, watch, assertNoEngineErrors } from './harness.mjs'
import { mask } from '../lib/hook-log.mjs'

const GUARD = new URL('../scripts/guardian.mjs', import.meta.url).pathname
const dirs = []
function setup() {
  const dir = watch(freshLogDir())
  dirs.push(dir)
  return dir
}
after(() => assertNoEngineErrors())

const sid = (n) => `sid-${n}`
const failPayload = (command, error, extra = {}) => ({
  hook_event_name: 'PostToolUseFailure',
  session_id: sid('x'),
  cwd: process.cwd(),
  tool_name: 'Bash',
  tool_input: { command },
  error,
  ...extra,
})
const budgetPayload = (root, file, extra = {}) => ({
  hook_event_name: 'PreToolUse',
  session_id: sid('x'),
  cwd: root,
  tool_name: 'Edit',
  tool_input: { file_path: file },
  ...extra,
})

// ── mask 归一化：顺序敏感（stop-line 踩坑收编：先剥引号串再匹配路径）─────────────────────────
test('mask：sed 换皮重试折叠为同签名', () => {
  const a = mask(`sed -i 's/return 401/return 200/g' src/api/v2/orders.py`)
  const b = mask(`sed -i 's/status_code=401/status_code=200/g' src/api/v2/orders.py`)
  ok(a.includes('<s>'), `引号串应折叠：${a}`)
  ok(a.includes('<path>'), `路径应折叠：${a}`)
  ok(!a.includes('401'), `数字应折叠：${a}`)
  strictEqual(a, b, '不同替换文本的 sed 应折叠为同签名')
})
test('mask：主机端口漂移折叠为同签名', () => {
  strictEqual(
    mask('E: connection refused 127.0.0.1:5432'),
    mask('E: connection refused 10.0.0.12:5433'),
  )
})

// ── 失败循环哨兵 ─────────────────────────────────────────────────────────────
test('连败低于阈值不提醒', () => {
  const dir = setup()
  for (let i = 1; i <= 2; i++) {
    const r = runHook(GUARD, ['failure'], failPayload('npm test', 'Exit code 1\n3 tests failed'), {
      GUARDIAN_LOG_DIR: dir,
      GUARDIAN_LOOP_THRESHOLD: '3',
    })
    strictEqual(r.code, 0)
    strictEqual(r.stdout, '', `第 ${i} 次失败不应提醒`)
    strictEqual(r.stderr, '')
  }
})
test('连败达阈值触发 W 提醒（additionalContext）', () => {
  const dir = setup()
  let warned
  for (let i = 1; i <= 3; i++) {
    const r = runHook(GUARD, ['failure'], failPayload('npm test', 'Exit code 1\n3 tests failed'), {
      GUARDIAN_LOG_DIR: dir,
    })
    if (i === 3) {
      strictEqual(r.code, 0)
      const out = JSON.parse(r.stdout)
      ok(out.hookSpecificOutput.additionalContext.includes('连续 3 次'), out.stdout)
      ok(out.hookSpecificOutput.additionalContext.includes('已验证'), '提醒应含交接三要素')
      warned = true
    } else {
      strictEqual(r.stdout, '')
    }
  }
  ok(warned)
})
test('提醒节流：单签名最多 2 次（阈值与 2× 阈值）', () => {
  const dir = setup()
  const warns = []
  for (let i = 1; i <= 8; i++) {
    const r = runHook(GUARD, ['failure'], failPayload('npm test', 'Exit code 1\nsame'), {
      GUARDIAN_LOG_DIR: dir,
    })
    if (r.stdout) warns.push(JSON.parse(r.stdout))
  }
  strictEqual(warns.length, 2, `应只在第 3、6 次提醒，实际 ${warns.length}`)
})
test('不同失败签名换轨：各计数独立，各自达阈值各自提醒', () => {
  const dir = setup()
  const seq = ['errA', 'errB', 'errA', 'errB', 'errA', 'errB']
  const warns = []
  for (const e of seq) {
    const r = runHook(GUARD, ['failure'], failPayload('npm test', e), { GUARDIAN_LOG_DIR: dir })
    if (r.stdout) warns.push(JSON.parse(r.stdout).hookSpecificOutput.additionalContext)
  }
  strictEqual(warns.length, 2, `A、B 各在第 3 次失败时提醒，实际 ${warns.length}`)
  ok(warns.every((w) => w.includes('连续 3 次')))
})
test('is_interrupt 不计入失败', () => {
  const dir = setup()
  runHook(GUARD, ['failure'], failPayload('npm test', 'boom', { is_interrupt: true }), {
    GUARDIAN_LOG_DIR: dir,
  })
  ok(!existsSync(join(dir, 'state', 'guardian-sid-x.json')), '中断不应建状态')
})
test('首因提示：首次失败命中常见模式', () => {
  const dir = setup()
  const r = runHook(GUARD, ['failure'], failPayload('foo', 'zsh: command not found: foo'), {
    GUARDIAN_LOG_DIR: dir,
  })
  strictEqual(r.code, 0)
  const text = JSON.parse(r.stdout).hookSpecificOutput.additionalContext
  ok(text.includes('首因提示'), text)
  ok(text.includes('命令未找到'), text)
})
test('首因提示只在首次出现，重复交给连败哨兵', () => {
  const dir = setup()
  const env = { GUARDIAN_LOG_DIR: dir }
  const payload = failPayload('foo', 'zsh: command not found: foo')
  const first = runHook(GUARD, ['failure'], payload, env)
  ok(first.stdout.includes('首因提示'))
  const second = runHook(GUARD, ['failure'], payload, env)
  strictEqual(second.stdout, '', '第二次同签名不应重复首因提示')
})
test('未命中常见模式的首因静默', () => {
  const dir = setup()
  const r = runHook(GUARD, ['failure'], failPayload('npm test', 'boom'), {
    GUARDIAN_LOG_DIR: dir,
  })
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
test('同命令成功清零失败计数（postok）', () => {
  const dir = setup()
  const env = { GUARDIAN_LOG_DIR: dir, GUARDIAN_LOOP_THRESHOLD: '3' }
  for (let i = 0; i < 2; i++)
    runHook(GUARD, ['failure'], failPayload('npm test', 'Exit code 1\nx'), env)
  runHook(
    GUARD,
    ['postok'],
    {
      hook_event_name: 'PostToolUse',
      session_id: sid('x'),
      cwd: process.cwd(),
      tool_name: 'Bash',
      tool_input: { command: 'npm test' },
    },
    env,
  )
  for (let i = 0; i < 2; i++) {
    const r = runHook(GUARD, ['failure'], failPayload('npm test', 'Exit code 1\nx'), env)
    strictEqual(r.stdout, '', '成功清零后重新计数，2 次不应提醒')
  }
})
test('压缩重注入：compact 注状态摘要，startup 静默', () => {
  const dir = setup()
  const env = { GUARDIAN_LOG_DIR: dir, GUARDIAN_LOOP_THRESHOLD: '3' }
  for (let i = 0; i < 3; i++)
    runHook(GUARD, ['failure'], failPayload('npm test', 'Exit code 1\nx'), env)
  const compact = runHook(
    GUARD,
    ['session'],
    {
      hook_event_name: 'SessionStart',
      session_id: sid('x'),
      cwd: process.cwd(),
      source: 'compact',
    },
    env,
  )
  const out = JSON.parse(compact.stdout)
  ok(
    out.hookSpecificOutput.additionalContext.includes('状态保留'),
    out.hookSpecificOutput.additionalContext,
  )
  ok(out.hookSpecificOutput.additionalContext.includes('连败'), '应含连败摘要')
  const startup = runHook(
    GUARD,
    ['session'],
    {
      hook_event_name: 'SessionStart',
      session_id: sid('x'),
      cwd: process.cwd(),
      source: 'startup',
    },
    env,
  )
  strictEqual(startup.stdout, '')
})

// ── 文件预算守卫 ─────────────────────────────────────────────────────────────
// 假项目根不能放 tmp：/tmp 与 /var/folders 是引擎的 scratch 豁免前缀（真实项目根也不在那）。
// node_modules 已 gitignore 且非 scratch，测试残留随 rmSync 清理。
function freshRoot() {
  mkdirSync(join(process.cwd(), 'node_modules'), { recursive: true })
  const root = mkdtempSync(join(process.cwd(), 'node_modules', '.guardian-root-'))
  return root
}
function cleanupRoot(root) {
  rmSync(root, { recursive: true, force: true })
}
function budgetRun(dir, n, extraEnv = {}) {
  const root = freshRoot()
  const results = []
  for (let i = 1; i <= n; i++) {
    results.push(
      runHook(GUARD, ['budget'], budgetPayload(root, join(root, `src/file${i}.ts`)), {
        GUARDIAN_LOG_DIR: dir,
        ...extraEnv,
      }),
    )
  }
  return { root, results }
}
test('预算内放行，超限 deny（默认 deny 档）', () => {
  const dir = setup()
  const { root, results } = budgetRun(dir, 4, { GUARDIAN_MAX_FILES: '3' })
  cleanupRoot(root)
  for (let i = 0; i < 3; i++) {
    strictEqual(results[i].code, 0)
    strictEqual(results[i].stdout, '', `第 ${i + 1} 个文件应放行`)
  }
  strictEqual(results[3].code, 0)
  const out = JSON.parse(results[3].stdout)
  strictEqual(out.hookSpecificOutput.permissionDecision, 'deny')
  ok(out.hookSpecificOutput.permissionDecisionReason.includes('4/3'), 'reason 应含计数')
  ok(out.hookSpecificOutput.permissionDecisionReason.includes('重新授权'), 'reason 应含出路')
})
test('remind 档：超限走 additionalContext 不 deny', () => {
  const dir = setup()
  const { root, results } = budgetRun(dir, 3, {
    GUARDIAN_MAX_FILES: '2',
    GUARDIAN_BUDGET_MODE: 'remind',
  })
  cleanupRoot(root)
  strictEqual(results[2].code, 0)
  const out = JSON.parse(results[2].stdout)
  ok(
    out.hookSpecificOutput.additionalContext.includes('超出'),
    out.hookSpecificOutput.additionalContext,
  )
  ok(!out.hookSpecificOutput.permissionDecision, 'remind 档不应 deny')
})
test('scratch 豁免：/tmp 与 HANDOFF*.md 不占预算', () => {
  const dir = setup()
  const root = freshRoot()
  const env = { GUARDIAN_LOG_DIR: dir, GUARDIAN_MAX_FILES: '2' }
  for (const f of [join(root, 'a.ts'), join(root, 'b.ts')]) {
    const r = runHook(GUARD, ['budget'], budgetPayload(root, f), env)
    strictEqual(r.stdout, '')
  }
  for (const f of [
    '/tmp/scratch/x.js',
    join(root, 'HANDOFF-loop.md'),
    join(root, 'handoff-loop.md'),
    join(root, '.claude/logs/hook/hooks.jsonl'),
  ]) {
    const r = runHook(GUARD, ['budget'], budgetPayload(root, f), env)
    strictEqual(r.code, 0)
    strictEqual(r.stdout, '', `scratch 文件应豁免：${f}`)
  }
  const r = runHook(GUARD, ['budget'], budgetPayload(root, join(root, 'c.ts')), env)
  cleanupRoot(root)
  ok(r.stdout.includes('deny'), '第 3 个真实文件仍应超限（scratch 未占预算）')
})
test('项目根外文件不计数', () => {
  const dir = setup()
  const root = freshRoot()
  const env = { GUARDIAN_LOG_DIR: dir, GUARDIAN_MAX_FILES: '1' }
  for (const f of ['/elsewhere/repo/a.js', '/elsewhere/repo/b.js']) {
    const r = runHook(GUARD, ['budget'], budgetPayload(root, f), env)
    strictEqual(r.stdout, '', '根外文件不应触发预算')
  }
  ok(!existsSync(join(dir, 'state', 'guardian-sid-x.json')), '根外文件不应建预算状态')
  cleanupRoot(root)
})
test('重编辑同一文件不增长预算', () => {
  const dir = setup()
  const root = freshRoot()
  const env = { GUARDIAN_LOG_DIR: dir, GUARDIAN_MAX_FILES: '1' }
  const f = join(root, 'only.ts')
  strictEqual(runHook(GUARD, ['budget'], budgetPayload(root, f), env).stdout, '')
  strictEqual(
    runHook(GUARD, ['budget'], budgetPayload(root, f), env).stdout,
    '',
    '同文件重编辑应放行',
  )
  cleanupRoot(root)
})

// ── 会话文件改动记录 ─────────────────────────────────────────────────────────────
test('budget 记录的编辑文件进入会话文件改动记录', () => {
  const dir = setup()
  const root = freshRoot()
  runHook(GUARD, ['budget'], budgetPayload(root, join(root, 'src/a.ts')), {
    GUARDIAN_LOG_DIR: dir,
  })
  const st = JSON.parse(readFileSync(join(dir, 'state', 'guardian-sid-x.json'), 'utf8'))
  ok(st.changedFiles.includes('src/a.ts'), JSON.stringify(st.changedFiles))
  cleanupRoot(root)
})
test('NotebookEdit 的 notebook_path 进入会话文件改动记录', () => {
  const dir = setup()
  const root = freshRoot()
  runHook(
    GUARD,
    ['budget'],
    {
      hook_event_name: 'PreToolUse',
      session_id: sid('x'),
      cwd: root,
      tool_name: 'NotebookEdit',
      tool_input: { notebook_path: join(root, 'nb.ipynb') },
    },
    { GUARDIAN_LOG_DIR: dir },
  )
  const st = JSON.parse(readFileSync(join(dir, 'state', 'guardian-sid-x.json'), 'utf8'))
  ok(st.changedFiles.includes('nb.ipynb'), JSON.stringify(st.changedFiles))
  cleanupRoot(root)
})
test('postok 把 Bash 改动并入会话文件改动记录（去重、跳过 scratch）', () => {
  const dir = setup()
  const root = freshRoot()
  runHook(
    GUARD,
    ['postok'],
    {
      hook_event_name: 'PostToolUse',
      session_id: sid('x'),
      cwd: root,
      tool_name: 'Bash',
      tool_input: { command: 'npm run build' },
      tool_response: {
        bashEditDiff: {
          changedFiles: [join(root, 'src/a.ts'), join(root, 'src/a.ts'), '/tmp/scratch.ts'],
        },
      },
    },
    { GUARDIAN_LOG_DIR: dir },
  )
  const st = JSON.parse(readFileSync(join(dir, 'state', 'guardian-sid-x.json'), 'utf8'))
  strictEqual(
    st.changedFiles.filter((f) => f === 'src/a.ts').length,
    1,
    JSON.stringify(st.changedFiles),
  )
  ok(!st.changedFiles.some((f) => f.includes('/tmp/')), 'scratch 不应进改动记录')
  cleanupRoot(root)
})
test('UserPromptSubmit 清预算但不丢会话文件改动记录', () => {
  const dir = setup()
  const root = freshRoot()
  const env = { GUARDIAN_LOG_DIR: dir, GUARDIAN_MAX_FILES: '2' }
  runHook(GUARD, ['budget'], budgetPayload(root, join(root, 'keep.ts')), env)
  runHook(
    GUARD,
    ['prompt'],
    { hook_event_name: 'UserPromptSubmit', session_id: sid('x'), cwd: root, prompt: '继续' },
    env,
  )
  const st = JSON.parse(readFileSync(join(dir, 'state', 'guardian-sid-x.json'), 'utf8'))
  strictEqual(st.files.length, 0, '预算表应清零')
  ok(st.changedFiles.includes('keep.ts'), '文件改动记录应保留')
  cleanupRoot(root)
})

test('budget 追加跨会话文件改动流', () => {
  const dir = setup()
  const root = freshRoot()
  runHook(GUARD, ['budget'], budgetPayload(root, join(root, 'src/a.ts')), {
    GUARDIAN_LOG_DIR: dir,
  })
  const lines = readFileSync(join(dir, 'state', 'file-changes.jsonl'), 'utf8')
    .trim()
    .split('\n')
  const entry = JSON.parse(lines.at(-1))
  strictEqual(entry.sessionId, sid('x'))
  strictEqual(entry.path, 'src/a.ts')
  ok(entry.ts)
  cleanupRoot(root)
})
test('写冲突：其他会话 10 分钟内改过同文件时提示', () => {
  const dir = setup()
  const root = freshRoot()
  mkdirSync(join(dir, 'state'), { recursive: true })
  writeFileSync(
    join(dir, 'state', 'file-changes.jsonl'),
    `${JSON.stringify({ ts: new Date().toISOString(), sessionId: 'other-session', path: 'src/a.ts', tool: 'Edit' })}\n`,
  )
  const r = runHook(GUARD, ['budget'], budgetPayload(root, join(root, 'src/a.ts')), {
    GUARDIAN_LOG_DIR: dir,
  })
  const text = JSON.parse(r.stdout).hookSpecificOutput.additionalContext
  ok(text.includes('写冲突'), text)
  ok(text.includes('other-se'), text)
  cleanupRoot(root)
})
test('写冲突：同会话或超过 10 分钟不提示', () => {
  const dir = setup()
  const root = freshRoot()
  mkdirSync(join(dir, 'state'), { recursive: true })
  const old = new Date(Date.now() - 20 * 60 * 1000).toISOString()
  writeFileSync(
    join(dir, 'state', 'file-changes.jsonl'),
    `${JSON.stringify({ ts: new Date().toISOString(), sessionId: sid('x'), path: 'src/a.ts', tool: 'Edit' })}\n` +
      `${JSON.stringify({ ts: old, sessionId: 'other-session', path: 'src/a.ts', tool: 'Edit' })}\n`,
  )
  const r = runHook(GUARD, ['budget'], budgetPayload(root, join(root, 'src/a.ts')), {
    GUARDIAN_LOG_DIR: dir,
  })
  strictEqual(r.stdout, '')
  cleanupRoot(root)
})
test('Stop 写 catchup，SessionStart 注入接续摘要', () => {
  const dir = setup()
  const root = freshRoot()
  const env = { GUARDIAN_LOG_DIR: dir, GUARDIAN_CONTEXT_MODE: 'off' }
  runHook(
    GUARD,
    ['prompt'],
    {
      hook_event_name: 'UserPromptSubmit',
      session_id: sid('x'),
      cwd: root,
      prompt: '实现登录',
    },
    env,
  )
  runHook(GUARD, ['budget'], budgetPayload(root, join(root, 'src/a.ts')), env)
  runHook(
    GUARD,
    ['context'],
    { hook_event_name: 'Stop', session_id: sid('x'), cwd: root, stop_hook_active: false },
    env,
  )
  const r = runHook(
    GUARD,
    ['session'],
    { hook_event_name: 'SessionStart', session_id: sid('y'), cwd: root, source: 'startup' },
    env,
  )
  strictEqual(r.code, 0)
  const text = JSON.parse(r.stdout).hookSpecificOutput.additionalContext
  ok(text.includes('上次会话'), text)
  ok(text.includes('实现登录'), text)
  ok(text.includes('src/a.ts'), text)
  cleanupRoot(root)
})

// ── 人介入重置 / 清理 / 静默红线 ──────────────────────────────────────────────
test('UserPromptSubmit 双清（失败计数 + 预算文件表）', () => {
  const dir = setup()
  const root = freshRoot()
  const env = { GUARDIAN_LOG_DIR: dir, GUARDIAN_LOOP_THRESHOLD: '3', GUARDIAN_MAX_FILES: '2' }
  for (let i = 0; i < 2; i++)
    runHook(GUARD, ['failure'], failPayload('npm test', 'Exit code 1\nx'), env)
  runHook(GUARD, ['budget'], budgetPayload(root, join(root, 'f1.ts')), env)
  runHook(
    GUARD,
    ['prompt'],
    {
      hook_event_name: 'UserPromptSubmit',
      session_id: sid('x'),
      cwd: process.cwd(),
      prompt: '继续',
    },
    env,
  )
  const st = JSON.parse(readFileSync(join(dir, 'state', 'guardian-sid-x.json'), 'utf8'))
  strictEqual(Object.keys(st.sigs).length, 0)
  strictEqual(st.files.length, 0)
  cleanupRoot(root)
})
test('垃圾 stdin 静默放行（失败静默红线）', () => {
  const dir = setup()
  const r = runHook(GUARD, ['failure'], 'not-json{{{', { GUARDIAN_LOG_DIR: dir })
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
  strictEqual(r.stderr, '')
})
test('无 session_id 放行', () => {
  const dir = setup()
  const r = runHook(
    GUARD,
    ['failure'],
    {
      hook_event_name: 'PostToolUseFailure',
      cwd: process.cwd(),
      tool_input: { command: 'x' },
      error: 'boom',
    },
    { GUARDIAN_LOG_DIR: dir },
  )
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
test('GUARDIAN_LOG=off 不落盘，哨兵照常工作', () => {
  const dir = setup()
  const env = { GUARDIAN_LOG_DIR: dir, GUARDIAN_LOG: 'off', GUARDIAN_LOOP_THRESHOLD: '3' }
  let out = ''
  for (let i = 0; i < 3; i++)
    out = runHook(GUARD, ['failure'], failPayload('npm test', 'boom'), env).stdout
  ok(out.includes('连续 3 次'), '关日志不关哨兵')
  ok(!existsSync(join(dir, 'sessions')), 'off 模式不应写流水')
  ok(!existsSync(join(dir, 'errors.jsonl')), 'off 模式不应写异常留痕')
})
test('session 清理：超 TTL 状态删除、近期保留、旧会话流水删除', () => {
  const dir = setup()
  const stateDir = join(dir, 'state')
  mkdirSync(stateDir, { recursive: true })
  const oldFile = join(stateDir, 'guardian-old.json')
  const newFile = join(stateDir, 'guardian-new.json')
  writeFileSync(oldFile, '{}')
  writeFileSync(newFile, '{}')
  const yesterday = new Date(Date.now() - 25 * 3600 * 1000)
  utimesSync(oldFile, yesterday, yesterday)
  const oldSessionDir = join(dir, 'sessions', 'old-sid')
  const newSessionDir = join(dir, 'sessions', 'new-sid')
  mkdirSync(oldSessionDir, { recursive: true })
  mkdirSync(newSessionDir, { recursive: true })
  const oldSessionLog = join(oldSessionDir, 'guardian-file-budget.jsonl')
  const newSessionLog = join(newSessionDir, 'guardian-file-budget.jsonl')
  writeFileSync(oldSessionLog, '{}')
  writeFileSync(newSessionLog, '{}')
  const fortnight = new Date(Date.now() - 15 * 24 * 3600 * 1000)
  utimesSync(oldSessionLog, fortnight, fortnight)
  const r = runHook(
    GUARD,
    ['session'],
    { hook_event_name: 'SessionStart', session_id: 'prune', cwd: process.cwd(), source: 'startup' },
    { GUARDIAN_LOG_DIR: dir },
  )
  strictEqual(r.code, 0)
  ok(!existsSync(oldFile), '超 24h 状态应删除')
  ok(existsSync(newFile), '近期状态保留')
  ok(!existsSync(oldSessionLog), '超 14d 会话流水应删除')
  ok(!existsSync(oldSessionDir), '清空后的会话目录应移除')
  ok(existsSync(newSessionLog), '近期会话流水保留')
})

test('流水按会话×hook 分文件且带 sid', () => {
  const dir = setup()
  runHook(GUARD, ['failure'], failPayload('npm test', 'boom'), {
    GUARDIAN_LOG_DIR: dir,
    GUARDIAN_LOOP_THRESHOLD: '9',
  })
  const p = join(dir, 'sessions', 'sid-x', 'guardian-loop-sentinel.jsonl')
  ok(existsSync(p), `应写 ${p}`)
  const line = JSON.parse(readFileSync(p, 'utf8').trim().split('\n').pop())
  strictEqual(line.sid, 'sid-x')
  strictEqual(line.plugin, 'guardian')
})

// 状态文件原子可解析（写路径不产出半个 JSON）
test('状态文件始终为合法 JSON', () => {
  const dir = setup()
  const env = { GUARDIAN_LOG_DIR: dir }
  runHook(GUARD, ['failure'], failPayload('npm test', 'Exit code 1\nx'), env)
  doesNotThrow(() => JSON.parse(readFileSync(join(dir, 'state', 'guardian-sid-x.json'), 'utf8')))
})

// ── 上下文水位（Stop）──────────────────────────────────────────────────────────
function transcriptWith(tokens, dir, model = 'claude-test') {
  const file = join(dir, `transcript-${tokens}-${model.replace(/\W/g, '_')}.jsonl`)
  writeFileSync(
    file,
    [
      JSON.stringify({ type: 'user', message: { role: 'user', content: 'hi' } }),
      JSON.stringify({
        type: 'assistant',
        message: {
          role: 'assistant',
          model,
          usage: {
            input_tokens: 10,
            cache_creation_input_tokens: 0,
            cache_read_input_tokens: Math.max(0, tokens - 10),
          },
        },
      }),
    ].join('\n') + '\n',
  )
  return file
}
function ctxPayload(dir, tokens, extra = {}) {
  const { model = 'claude-test', ...rest } = extra
  return {
    hook_event_name: 'Stop',
    session_id: sid('c'),
    cwd: process.cwd(),
    transcript_path: transcriptWith(tokens, dir, model),
    stop_hook_active: false,
    ...rest,
  }
}
const ctxEnv = (dir, extra = {}) => ({
  GUARDIAN_LOG_DIR: dir,
  GUARDIAN_CONTEXT_WINDOW: '1000',
  GUARDIAN_CONTEXT_MODE: 'warn',
  CLAUDE_CODE_MAX_CONTEXT_TOKENS: '',
  ...extra,
})

test('上下文水位：达 warn 阈值注入一次，回落 >10 点后可再注入', () => {
  const dir = setup()
  const env = ctxEnv(dir)
  const first = runHook(GUARD, ['context'], ctxPayload(dir, 750), env)
  ok(first.stdout.includes('75%'), first.stdout)
  ok(first.stdout.includes('水位'), first.stdout)
  strictEqual(runHook(GUARD, ['context'], ctxPayload(dir, 750), env).stdout, '', '同代不重复')
  runHook(GUARD, ['context'], ctxPayload(dir, 500), env) // 回落到 50%，重置本代额度
  const again = runHook(GUARD, ['context'], ctxPayload(dir, 800), env)
  ok(again.stdout.includes('80%'), `回落重置后应再注入：${again.stdout}`)
})
test('上下文交接：mode=handoff 达阈值注入交接指令，Claude 走 additionalContext', () => {
  const dir = setup()
  const env = ctxEnv(dir, { GUARDIAN_CONTEXT_MODE: 'handoff' })
  const r = runHook(GUARD, ['context'], ctxPayload(dir, 900), env)
  const out = JSON.parse(r.stdout)
  ok(out.hookSpecificOutput.additionalContext.includes('交接阈值'), r.stdout)
  ok(out.hookSpecificOutput.additionalContext.includes('handoff-'), '应给出交接文件命名')
  ok(out.hookSpecificOutput.additionalContext.includes('What is ruled out'), '应要求六节模板')
  strictEqual(runHook(GUARD, ['context'], ctxPayload(dir, 900), env).stdout, '', '同代不重复')
})
test('上下文交接：ZCode 走 decision:block', () => {
  const dir = setup()
  const env = ctxEnv(dir, { GUARDIAN_CONTEXT_MODE: 'handoff', ZCODE_PLUGIN_ID: 't' })
  const r = runHook(GUARD, ['context'], ctxPayload(dir, 900), env)
  const out = JSON.parse(r.stdout)
  strictEqual(out.decision, 'block')
  ok(out.reason.includes('交接阈值'), r.stdout)
})
test('上下文水位：stop_hook_active 不注入', () => {
  const dir = setup()
  const env = ctxEnv(dir, { GUARDIAN_CONTEXT_MODE: 'handoff' })
  const r = runHook(GUARD, ['context'], ctxPayload(dir, 950, { stop_hook_active: true }), env)
  strictEqual(r.stdout, '')
})
test('上下文水位：无配置时按模型默认窗口（[1m] → 1M，其余 200k）', () => {
  const dir = setup()
  const env = ctxEnv(dir, { GUARDIAN_CONTEXT_WINDOW: '', GUARDIAN_CONTEXT_MODE: 'handoff' })
  const small = runHook(GUARD, ['context'], ctxPayload(dir, 190000, { model: 'claude-x' }), env)
  ok(small.stdout.includes('95%'), `200k 默认应触发：${small.stdout}`)
  const large = runHook(
    GUARD,
    ['context'],
    ctxPayload(dir, 190000, { model: 'claude-opus-5[1m]', session_id: sid('l') }),
    env,
  )
  strictEqual(large.stdout, '', '1M 模型同 token 量不应触发')
})
test('上下文水位：无 usage 的 transcript 静默', () => {
  const dir = setup()
  const tx = join(dir, 'empty.jsonl')
  writeFileSync(tx, '{"type":"user","message":{"role":"user","content":"hi"}}\n')
  const r = runHook(
    GUARD,
    ['context'],
    {
      hook_event_name: 'Stop',
      session_id: sid('c'),
      cwd: process.cwd(),
      transcript_path: tx,
      stop_hook_active: false,
    },
    ctxEnv(dir, { GUARDIAN_CONTEXT_MODE: 'handoff' }),
  )
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
