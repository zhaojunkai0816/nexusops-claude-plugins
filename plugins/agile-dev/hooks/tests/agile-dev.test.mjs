// agile-dev.test.mjs —— 提交纪律门禁适配器测试（commit 单一分流 / deny 协议 / 留痕）。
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

const ADAPTER = new URL('../scripts/agile-dev-commit-gate.mjs', import.meta.url).pathname
const STUB = new URL('./fixtures/stub-rules.mjs', import.meta.url).pathname
const dirs = []
const setup = () => {
  const dir = watch(freshLogDir())
  dirs.push(dir)
  return dir
}
after(() => assertNoEngineErrors())

const BIN = { NEXUSOPS_RULES_BIN: STUB }
const payload = (command, extra = {}) => ({
  hook_event_name: 'PreToolUse',
  session_id: `sid-${Date.now()}`,
  cwd: process.cwd(),
  tool_name: 'Bash',
  tool_input: { command },
  ...extra,
})

test('非 git commit 命令（含 push）静默放行——纪律类只在 commit 把关', () => {
  for (const cmd of ['git push origin dev', 'ls -la', 'git status']) {
    const r = runHook(ADAPTER, [], payload(cmd), BIN)
    strictEqual(r.code, 0)
    strictEqual(r.stdout, '', cmd)
  }
})
test('git commit 命中纪律红线：deny + 规则 ID', () => {
  const r = runHook(ADAPTER, [], payload('git commit -m "feat: x"'), {
    ...BIN,
    STUB_RULES: 'red',
    STUB_RULE_ID: 'C13',
  })
  const out = JSON.parse(r.stdout)
  strictEqual(out.hookSpecificOutput.permissionDecision, 'deny')
  ok(out.hookSpecificOutput.permissionDecisionReason.includes('C13'))
})
test('git commit 提醒档：additionalContext 不 deny', () => {
  const r = runHook(ADAPTER, [], payload('git commit -m "feat: x"'), { ...BIN, STUB_RULES: 'warn' })
  const out = JSON.parse(r.stdout)
  ok(!out.hookSpecificOutput.permissionDecision)
  ok(out.hookSpecificOutput.additionalContext.includes('不影响提交'))
})
test('-m/--message 提取：等号与紧随形态都送 CLI --text', () => {
  // 经 stub 无法断言 args；此处只验证两种形态走完整流程且干净时静默放行
  for (const cmd of ['git commit -m "a"', 'git commit --message="b"', 'git commit -mc']) {
    const r = runHook(ADAPTER, [], payload(cmd), { ...BIN, STUB_RULES: 'empty' })
    strictEqual(r.code, 0)
    strictEqual(r.stdout, '', cmd)
  }
})
test('基础设施异常：open 静默 / strict deny', () => {
  const open = runHook(ADAPTER, [], payload('git commit -m x'), { ...BIN, STUB_RULES: 'crash' })
  strictEqual(open.code, 0)
  strictEqual(open.stdout, '')
  const strict = runHook(ADAPTER, [], payload('git commit -m x'), {
    ...BIN,
    STUB_RULES: 'crash',
    AGILE_DEV_DEBT_GATE_FAILURE_MODE: 'strict',
  })
  strictEqual(JSON.parse(strict.stdout).hookSpecificOutput.permissionDecision, 'deny')
})
test('留痕：plugin=agile-dev、干净提交记 pass；GUARDIAN_LOG=off 不落盘', () => {
  const dir = setup()
  runHook(ADAPTER, [], payload('git commit -m "feat: ok"'), {
    ...BIN,
    STUB_RULES: 'empty',
    GUARDIAN_LOG_DIR: dir,
  })
  const line = JSON.parse(logLines(dir).pop())
  strictEqual(line.plugin, 'agile-dev')
  strictEqual(line.hook, 'commit-gate')
  strictEqual(line.action, 'pass')
  const off = setup()
  runHook(ADAPTER, [], payload('git commit -m x'), {
    ...BIN,
    STUB_RULES: 'red',
    GUARDIAN_LOG_DIR: off,
    GUARDIAN_LOG: 'off',
  })
  ok(!existsSync(join(off, 'sessions')))
})

test('复合提交（add 与 commit 同车）：--source 被旧 CLI 拒识时回退暂存面重试，红线仍拦', () => {
  const r = runHook(ADAPTER, [], payload('git add src/a.ts && git commit -m "feat: x"'), {
    ...BIN,
    STUB_RULES: 'reject-source',
    STUB_RULE_ID: 'C13',
  })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  strictEqual(out.hookSpecificOutput.permissionDecision, 'deny')
  ok(out.hookSpecificOutput.permissionDecisionReason.includes('C13'))
})
test('普通 commit 不带 --source：reject-source 模式下直接命中（无多余重试）', () => {
  const r = runHook(ADAPTER, [], payload('git commit -m "feat: x"'), {
    ...BIN,
    STUB_RULES: 'reject-source',
    STUB_RULE_ID: 'C13',
  })
  strictEqual(JSON.parse(r.stdout).hookSpecificOutput.permissionDecision, 'deny')
})
