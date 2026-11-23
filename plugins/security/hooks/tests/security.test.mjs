// security.test.mjs —— security Git 门禁适配器测试（deny 协议 / commit·push 分流 / 策略域 / 留痕掩码）。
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

const ADAPTER = new URL('../scripts/security-git-gate.mjs', import.meta.url).pathname
const STUB = new URL('./fixtures/stub-rules.mjs', import.meta.url).pathname
const dirs = []
const setup = () => {
  const dir = watch(freshLogDir())
  dirs.push(dir)
  return dir
}
after(() => assertNoEngineErrors())

const BIN = { NEXUSOPS_RULES_BIN: STUB }
// 提交命令带引号包裹的提交信息——断言留痕掩码不得泄漏其内容
const SECRET = 'sk-live-should-not-leak-abc123'
const payload = (command, extra = {}) => ({
  hook_event_name: 'PreToolUse',
  session_id: `sid-${Date.now()}`,
  cwd: process.cwd(),
  tool_name: 'Bash',
  tool_input: { command },
  ...extra,
})

test('非 git commit/push 命令静默放行', () => {
  const r = runHook(ADAPTER, [], payload('ls -la'), BIN)
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
test('git commit 命中凭据红线：deny + reason', () => {
  const r = runHook(ADAPTER, [], payload(`git commit -m "feat: add login ${SECRET}"`), {
    ...BIN,
    STUB_RULES: 'red',
    STUB_RULE_ID: 'security-credential-private-key',
  })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  strictEqual(out.hookSpecificOutput.permissionDecision, 'deny')
  ok(
    out.hookSpecificOutput.permissionDecisionReason.includes('security-credential-private-key'),
    out.hookSpecificOutput.permissionDecisionReason,
  )
})
test('git commit 提醒档：additionalContext 不 deny', () => {
  const r = runHook(ADAPTER, [], payload('git commit -m "docs: update"'), {
    ...BIN,
    STUB_RULES: 'warn',
  })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  ok(!out.hookSpecificOutput.permissionDecision)
  ok(out.hookSpecificOutput.additionalContext.includes('stub 提醒'))
})
test('git push 分流到凭据域复查：红线照样 deny', () => {
  const r = runHook(ADAPTER, [], payload('git push origin dev'), {
    ...BIN,
    STUB_RULES: 'red',
    STUB_RULE_ID: 'security-credential-credential-assign',
  })
  const out = JSON.parse(r.stdout)
  strictEqual(out.hookSpecificOutput.permissionDecision, 'deny')
  ok(
    out.hookSpecificOutput.permissionDecisionReason.includes(
      'security-credential-credential-assign',
    ),
  )
})
test('git push 受保护分支：策略域 deny（push-protected-branch）', () => {
  const r = runHook(ADAPTER, [], payload('git push origin main'), { ...BIN, STUB_RULES: 'pushred' })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  strictEqual(out.hookSpecificOutput.permissionDecision, 'deny')
  const reason = out.hookSpecificOutput.permissionDecisionReason
  ok(reason.includes('push-protected-branch'), reason)
  ok(reason.includes('目标分支受保护'), reason)
})
test('git push 非受保护分支：策略域空命中静默放行', () => {
  const r = runHook(ADAPTER, [], payload('git push origin dev'), { ...BIN, STUB_RULES: 'pushred' })
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
test('push 策略域异常：open 模式仍用凭据域命中拦截', () => {
  const r = runHook(ADAPTER, [], payload('git push origin dev'), {
    ...BIN,
    STUB_RULES: 'pushcrash',
  })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  strictEqual(out.hookSpecificOutput.permissionDecision, 'deny')
  ok(
    out.hookSpecificOutput.permissionDecisionReason.includes(
      'security-credential-credential-assign',
    ),
  )
})
test('git commit 不触发推送策略域', () => {
  const r = runHook(ADAPTER, [], payload('git commit -m "feat: x"'), {
    ...BIN,
    STUB_RULES: 'pushred',
  })
  strictEqual(r.code, 0)
  strictEqual(r.stdout, '')
})
test('基础设施异常：open 静默 / strict deny', () => {
  const open = runHook(ADAPTER, [], payload('git commit -m x'), { ...BIN, STUB_RULES: 'crash' })
  strictEqual(open.code, 0)
  strictEqual(open.stdout, '')
  const strict = runHook(ADAPTER, [], payload('git commit -m x'), {
    ...BIN,
    STUB_RULES: 'crash',
    SECURITY_GIT_GATE_FAILURE_MODE: 'strict',
  })
  strictEqual(JSON.parse(strict.stdout).hookSpecificOutput.permissionDecision, 'deny')
})
test('留痕：deny 记录规则与掩码命令，提交信息内容不泄漏', () => {
  const dir = setup()
  runHook(ADAPTER, [], payload(`git commit -m "feat: add login ${SECRET}"`), {
    ...BIN,
    STUB_RULES: 'red',
    STUB_RULE_ID: 'security-credential-private-key',
    GUARDIAN_LOG_DIR: dir,
  })
  const line = JSON.parse(logLines(dir).pop())
  strictEqual(line.plugin, 'security')
  strictEqual(line.hook, 'git-gate')
  strictEqual(line.action, 'deny')
  ok(!logLines(dir).join('\n').includes(SECRET), '留痕不得含提交信息原文（mask 折叠引号串）')
  ok(!line.cmd.includes(SECRET), 'cmd 字段应已掩码')
})
test('GUARDIAN_LOG=off 不落盘', () => {
  const dir = setup()
  runHook(ADAPTER, [], payload('git commit -m x'), {
    ...BIN,
    STUB_RULES: 'red',
    GUARDIAN_LOG_DIR: dir,
    GUARDIAN_LOG: 'off',
  })
  ok(!existsSync(join(dir, 'sessions')))
})

test('复合提交（add 与 commit 同车）：--source 被旧 CLI 拒识时回退暂存面重试，凭据红线仍拦', () => {
  const r = runHook(ADAPTER, [], payload('git add src/a.ts && git commit -m "feat: x"'), {
    ...BIN,
    STUB_RULES: 'reject-source',
    STUB_RULE_ID: 'security-credential-credential-assign',
  })
  strictEqual(r.code, 0)
  const out = JSON.parse(r.stdout)
  strictEqual(out.hookSpecificOutput.permissionDecision, 'deny')
  ok(out.hookSpecificOutput.permissionDecisionReason.includes('疑似真实凭据'))
})
test('普通 commit 不带 --source：reject-source 模式下直接命中（无多余重试）', () => {
  const r = runHook(ADAPTER, [], payload('git commit -m "feat: x"'), {
    ...BIN,
    STUB_RULES: 'reject-source',
    STUB_RULE_ID: 'security-credential-credential-assign',
  })
  strictEqual(JSON.parse(r.stdout).hookSpecificOutput.permissionDecision, 'deny')
})
