// react.test.mjs —— react lint 适配器测试（与 java 同构，覆盖协议映射与留痕关键字段）。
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

const ADAPTER = new URL('../scripts/react-cli-hook.mjs', import.meta.url).pathname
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

test('post 红线：Claude 侧 exit 2 + stderr 带规则 ID', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/a.tsx'), {
    ...BIN,
    STUB_RULES: 'red',
    STUB_RULE_ID: 'R01',
  })
  strictEqual(r.code, 2)
  ok(r.stderr.includes('R01'))
})
test('post 红线：ZCode 侧 exit 0 + additionalContext', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/a.tsx'), {
    ...BIN,
    STUB_RULES: 'red',
    ZCODE_PLUGIN_ID: 't',
  })
  strictEqual(r.code, 0)
  ok(JSON.parse(r.stdout).hookSpecificOutput.additionalContext.includes('必须修复'))
})
test('post 提醒档：exit 0 + additionalContext', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/a.tsx'), { ...BIN, STUB_RULES: 'warn' })
  strictEqual(r.code, 0)
  ok(JSON.parse(r.stdout).hookSpecificOutput.additionalContext.includes('stub 提醒'))
})
test('测试伴随提醒：实现文件首编提示（tests/ 目录即测试文件）', () => {
  const sid = `sid-${Date.now()}-companion`
  const env = { ...BIN, STUB_RULES: 'empty' }
  const hint = runHook(ADAPTER, ['post'], payload('src/foo.tsx', { session_id: sid }), env)
  ok(
    JSON.parse(hint.stdout).hookSpecificOutput.additionalContext.includes('还没有对应的测试'),
    hint.stdout,
  )
  const mark = runHook(ADAPTER, ['post'], payload('tests/foo.test.tsx', { session_id: sid }), env)
  strictEqual(mark.stdout, '', '测试文件落盘只建标记不提醒')
})
test('基础设施异常：open 静默 / strict exit 2', () => {
  const open = runHook(ADAPTER, ['post'], payload('src/a.tsx'), { ...BIN, STUB_RULES: 'crash' })
  strictEqual(open.code, 0)
  strictEqual(open.stderr, '')
  const strict = runHook(ADAPTER, ['post'], payload('src/a.tsx'), {
    ...BIN,
    STUB_RULES: 'crash',
    REACT_LINT_FAILURE_MODE: 'strict',
  })
  strictEqual(strict.code, 2)
})
test('stop 红线：decision block JSON；观测留痕 plugin=react', () => {
  const dir = setup()
  const r = runHook(
    ADAPTER,
    ['stop'],
    { hook_event_name: 'Stop', cwd: process.cwd() },
    { ...BIN, STUB_RULES: 'red', STUB_RULE_ID: 'T02', GUARDIAN_LOG_DIR: dir },
  )
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  strictEqual(out.decision, 'block')
  const line = JSON.parse(logLines(dir).pop())
  strictEqual(line.plugin, 'react')
  strictEqual(line.hook, 'lint-stop')
  strictEqual(line.action, 'block')
})
test('GUARDIAN_LOG=off 不落盘', () => {
  const dir = setup()
  runHook(ADAPTER, ['post'], payload('src/a.tsx'), {
    ...BIN,
    STUB_RULES: 'red',
    GUARDIAN_LOG_DIR: dir,
    GUARDIAN_LOG: 'off',
  })
  ok(!existsSync(join(dir, 'sessions')))
})

test('post 报告截断：25 条命中只列前 20 条 + 余量指引（官方 10k 字符上限防降级）', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/App.tsx'), { ...BIN, STUB_RULES: 'many' })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  const ctx = out.hookSpecificOutput.additionalContext
  ok(ctx.includes('其余 5 条略'), ctx)
  ok(!ctx.includes('File25'), ctx)
})
