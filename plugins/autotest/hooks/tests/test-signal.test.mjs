// test-signal.test.mjs —— 测试结果摘要适配器测试（pytest / npm / vitest 输出解析）。
import { test, after } from 'node:test'
import { strictEqual, ok } from 'node:assert'
import { freshLogDir, runHook, watch, assertNoEngineErrors } from './harness.mjs'

const SIGNAL = new URL('../scripts/test-signal.mjs', import.meta.url).pathname
function setup() {
  return watch(freshLogDir())
}
after(() => assertNoEngineErrors())

const payload = (command, stdout, stderr = '') => ({
  hook_event_name: 'PostToolUse',
  session_id: 'sid-signal',
  cwd: process.cwd(),
  tool_name: 'Bash',
  tool_input: { command },
  tool_response: { stdout, stderr, interrupted: false, isImage: false },
})

test('pytest：注入通过/失败摘要与失败用例名', () => {
  const r = runHook(
    SIGNAL,
    [],
    payload('pytest -q', '45 passed, 2 failed in 1.2s\nFAILED tests/test_a.py::test_x'),
    { GUARDIAN_LOG_DIR: setup() },
  )
  strictEqual(r.code, 0)
  const text = JSON.parse(r.stdout).hookSpecificOutput.additionalContext
  ok(text.includes('pytest'), text)
  ok(text.includes('45 passed'), text)
  ok(text.includes('2 failed'), text)
  ok(text.includes('tests/test_a.py::test_x'), text)
})
test('npm test / vitest：解析 Tests 摘要行', () => {
  const r = runHook(
    SIGNAL,
    [],
    payload('npm test', 'Tests  1 failed | 3 passed (4)\n FAIL src/a.test.ts'),
    { GUARDIAN_LOG_DIR: setup() },
  )
  strictEqual(r.code, 0)
  const text = JSON.parse(r.stdout).hookSpecificOutput.additionalContext
  ok(text.includes('3 passed'), text)
  ok(text.includes('1 failed'), text)
  ok(text.includes('src/a.test.ts'), text)
})
test('非测试命令静默', () => {
  const r = runHook(SIGNAL, [], payload('ls -la', 'a b c'), { GUARDIAN_LOG_DIR: setup() })
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
test('解析不到计数静默', () => {
  const r = runHook(SIGNAL, [], payload('pytest', 'no summary here'), {
    GUARDIAN_LOG_DIR: setup(),
  })
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
