// java.test.mjs —— java lint 适配器测试（stdin 模拟 + 协议断言 + errors.jsonl 元检查）。
// CLI 经 NEXUSOPS_RULES_BIN 指向 stub-rules.mjs，不依赖真实 nexusops-plugins。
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

const ADAPTER = new URL('../scripts/java-cli-hook.mjs', import.meta.url).pathname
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
  const r = runHook(ADAPTER, ['post'], payload('src/A.java'), {
    ...BIN,
    STUB_RULES: 'red',
    STUB_RULE_ID: 'J01',
  })
  strictEqual(r.code, 2)
  ok(r.stderr.includes('J01'), r.stderr)
  ok(r.stderr.includes('必须修复'), r.stderr)
  strictEqual(r.stdout, '')
})
test('post 红线：ZCode 侧 exit 0 + additionalContext', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/A.java'), {
    ...BIN,
    STUB_RULES: 'red',
    STUB_RULE_ID: 'J01',
    ZCODE_PLUGIN_ID: 'test',
  })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  strictEqual(out.hookSpecificOutput.hookEventName, 'PostToolUse')
  ok(out.hookSpecificOutput.additionalContext.includes('J01'))
})
test('post 提醒档：exit 0 + additionalContext', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/A.java'), { ...BIN, STUB_RULES: 'warn' })
  strictEqual(r.code, 0)
  ok(JSON.parse(r.stdout).hookSpecificOutput.additionalContext.includes('stub 提醒'))
})
test('post 干净：无提醒无输出（伴随标记未建时不 hint）', () => {
  const r = runHook(ADAPTER, ['post'], payload('README.md'), { ...BIN, STUB_RULES: 'empty' })
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
test('测试伴随提醒：实现文件首编提示、TTL 内不重复', () => {
  const env = { ...BIN, STUB_RULES: 'empty' }
  const sid = `sid-${Date.now()}-companion`
  const first = runHook(ADAPTER, ['post'], payload('src/Demo.java', { session_id: sid }), env)
  ok(
    JSON.parse(first.stdout).hookSpecificOutput.additionalContext.includes('还没有对应的测试'),
    first.stdout,
  )
  const second = runHook(ADAPTER, ['post'], payload('src/Demo2.java', { session_id: sid }), env)
  strictEqual(second.stdout, '', '同会话 TTL 内不应重复提醒')
})
test('无 file_path 静默放行', () => {
  const r = runHook(
    ADAPTER,
    ['post'],
    { hook_event_name: 'PostToolUse', cwd: process.cwd(), tool_input: {} },
    BIN,
  )
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
test('基础设施异常 open 档：静默 exit 0', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/A.java'), { ...BIN, STUB_RULES: 'crash' })
  strictEqual(r.code, 0)
  strictEqual(r.stderr, '')
  strictEqual(r.stdout, '')
})
test('基础设施异常 strict 档：exit 2 + 明确原因', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/A.java'), {
    ...BIN,
    STUB_RULES: 'crash',
    JAVA_LINT_FAILURE_MODE: 'strict',
  })
  strictEqual(r.code, 2)
  ok(r.stderr.includes('严格模式'), r.stderr)
})
test('CLI 输出损坏按基础设施异常处理（open 静默）', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/A.java'), { ...BIN, STUB_RULES: 'garbage' })
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
test('stop 红线：decision block JSON', () => {
  const r = runHook(
    ADAPTER,
    ['stop'],
    { hook_event_name: 'Stop', cwd: process.cwd() },
    { ...BIN, STUB_RULES: 'red', STUB_RULE_ID: 'J02' },
  )
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  strictEqual(out.decision, 'block')
  ok(out.reason.includes('J02'), out.reason)
})
test('stop 干净与 stop_hook_active：均静默', () => {
  const clean = runHook(
    ADAPTER,
    ['stop'],
    { hook_event_name: 'Stop', cwd: process.cwd() },
    { ...BIN, STUB_RULES: 'empty' },
  )
  strictEqual(clean.stdout, '')
  const active = runHook(
    ADAPTER,
    ['stop'],
    { hook_event_name: 'Stop', stop_hook_active: true, cwd: process.cwd() },
    { ...BIN, STUB_RULES: 'crash' },
  )
  strictEqual(active.code, 0)
  strictEqual(active.stdout, '')
})
test('观测留痕：决策点写会话流水（GUARDIAN_LOG=off 可关）', () => {
  const dir = setup()
  runHook(ADAPTER, ['post'], payload('src/A.java'), {
    ...BIN,
    STUB_RULES: 'red',
    GUARDIAN_LOG_DIR: dir,
  })
  const line = JSON.parse(logLines(dir).pop())
  strictEqual(line.plugin, 'java')
  strictEqual(line.hook, 'lint-post')
  strictEqual(line.action, 'red')
  ok(line.rules.includes('X01'), JSON.stringify(line))
  const offDir = setup()
  runHook(ADAPTER, ['post'], payload('src/A.java'), {
    ...BIN,
    STUB_RULES: 'red',
    GUARDIAN_LOG_DIR: offDir,
    GUARDIAN_LOG: 'off',
  })
  ok(!existsSync(join(offDir, 'sessions')), 'off 模式不应写流水')
})

test('post 报告截断：25 条命中只列前 20 条 + 余量指引（官方 10k 字符上限防降级）', () => {
  const r = runHook(ADAPTER, ['post'], payload('src/A.java'), { ...BIN, STUB_RULES: 'many' })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  const ctx = out.hookSpecificOutput.additionalContext
  ok(ctx.includes('其余 5 条略'), ctx)
  ok(!ctx.includes('File25'), ctx)
})
