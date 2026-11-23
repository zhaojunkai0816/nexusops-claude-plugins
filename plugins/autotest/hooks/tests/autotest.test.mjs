// autotest.test.mjs —— autotest lint 适配器测试（pytest/playwright 双栈装配与留痕）。
import { test, after } from 'node:test'
import { strictEqual, ok } from 'node:assert'
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { freshLogDir, runHook, watch, assertNoEngineErrors } from './harness.mjs'

/** 读本目录全部会话流水（sessions/<sid>/<plugin>-<hook>.jsonl）。 */
function logLines(dir) {
  const sessions = join(dir, 'sessions')
  if (!existsSync(sessions)) return []
  const out = []
  for (const sidDir of readdirSync(sessions)) {
    const sd = join(sessions, sidDir)
    for (const f of readdirSync(sd)) {
      if (f.endsWith('.jsonl'))
        out.push(...readFileSync(join(sd, f), 'utf8').trim().split('\n').filter(Boolean))
    }
  }
  return out
}

const ADAPTER = new URL('../scripts/autotest-cli-hook.mjs', import.meta.url).pathname
const STUB = new URL('./fixtures/stub-rules.mjs', import.meta.url).pathname
const dirs = []
const setup = () => {
  const dir = watch(freshLogDir())
  dirs.push(dir)
  return dir
}
after(() => assertNoEngineErrors())

const BIN = { NEXUSOPS_RULES_BIN: STUB }
const payload = (file, extra = {}) => ({
  hook_event_name: 'PostToolUse',
  session_id: `sid-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
  cwd: process.cwd(),
  tool_name: 'Edit',
  tool_input: { file_path: file },
  ...extra,
})

test('pytest 栈红线：Claude 侧 exit 2', () => {
  const r = runHook(ADAPTER, ['post', 'pytest'], payload('tests/api/test_orders.py'), {
    ...BIN,
    STUB_RULES: 'red',
    STUB_RULE_ID: 'P01',
  })
  strictEqual(r.code, 2)
  ok(r.stderr.includes('P01'))
})
test('playwright 栈红线：ZCode 侧 exit 0 + additionalContext', () => {
  const r = runHook(ADAPTER, ['post', 'playwright'], payload('e2e/login.spec.ts'), {
    ...BIN,
    STUB_RULES: 'red',
    ZCODE_PLUGIN_ID: 't',
  })
  strictEqual(r.code, 0)
  ok(JSON.parse(r.stdout).hookSpecificOutput.additionalContext.includes('必须修复'))
})
test('栈参数缺省回 pytest；未知栈名忽略', () => {
  const d1 = runHook(ADAPTER, ['post'], payload('tests/x_test.py'), { ...BIN, STUB_RULES: 'red' })
  strictEqual(d1.code, 2)
  const d2 = runHook(ADAPTER, ['post', 'unknown-stack'], payload('tests/x_test.py'), {
    ...BIN,
    STUB_RULES: 'red',
  })
  strictEqual(d2.code, 2)
})
test('playwright 栈不启用伴随提醒', () => {
  const r = runHook(ADAPTER, ['post', 'playwright'], payload('src/pages/login.ts'), {
    ...BIN,
    STUB_RULES: 'empty',
  })
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '', 'e2e spec 与实现无伴随关系，不应提醒')
})
test('pytest 伴随提醒照常工作', () => {
  const sid = `sid-${Date.now()}-companion`
  const env = { ...BIN, STUB_RULES: 'empty' }
  const hint = runHook(
    ADAPTER,
    ['post', 'pytest'],
    payload('src/service/orders.py', { session_id: sid }),
    env,
  )
  ok(
    JSON.parse(hint.stdout).hookSpecificOutput.additionalContext.includes('还没有对应的测试'),
    hint.stdout,
  )
})
test('观测留痕带 stack 字段；GUARDIAN_LOG=off 不落盘', () => {
  const dir = setup()
  runHook(ADAPTER, ['post', 'playwright'], payload('e2e/login.spec.ts'), {
    ...BIN,
    STUB_RULES: 'red',
    GUARDIAN_LOG_DIR: dir,
  })
  const line = JSON.parse(logLines(dir).pop())
  strictEqual(line.plugin, 'autotest')
  strictEqual(line.stack, 'playwright')
  strictEqual(line.action, 'red')
  const off = setup()
  runHook(ADAPTER, ['post', 'pytest'], payload('tests/x_test.py'), {
    ...BIN,
    STUB_RULES: 'red',
    GUARDIAN_LOG_DIR: off,
    GUARDIAN_LOG: 'off',
  })
  ok(!existsSync(join(off, 'sessions')))
})
test('stop 红线：decision block JSON', () => {
  const r = runHook(
    ADAPTER,
    ['stop', 'pytest'],
    { hook_event_name: 'Stop', cwd: process.cwd() },
    { ...BIN, STUB_RULES: 'red' },
  )
  strictEqual(r.code, 0)
  strictEqual(JSON.parse(r.stdout).decision, 'block')
})

test('post 报告截断：25 条命中只列前 20 条 + 余量指引（官方 10k 字符上限防降级）', () => {
  const r = runHook(ADAPTER, ['post'], payload('tests/x_test.py'), { ...BIN, STUB_RULES: 'many' })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  const ctx = out.hookSpecificOutput.additionalContext
  ok(ctx.includes('其余 5 条略'), ctx)
  ok(!ctx.includes('File25'), ctx)
})
