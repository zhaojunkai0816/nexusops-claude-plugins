#!/usr/bin/env node
// stub-rules.mjs —— nexusops-rules CLI 测试替身（按 STUB_RULES 模式输出 canned findings）。
//
// 测试经 NEXUSOPS_RULES_BIN 指向本文件，模拟 CLI 的各形态输出：
//   red/warn/two/empty → 合法 JSON findings（STUB_RULE_ID 定制规则 ID，默认 X01）
//   pushred → 仅 `push` 子命令返回 push-protected-branch 受保护分支红线，其余子命令空（验证策略域独立调用）
//   pushcrash → 仅 `push` 子命令崩溃，凭据域返回 security-credential-credential-assign 红线（验证单域失败不吞另一域命中）
//   crash → 非零退出 + stderr（基础设施异常）
//   garbage → stdout 非 JSON（输出损坏）
const mode = process.env.STUB_RULES || 'empty'
if (mode === 'pushcrash') {
  if (process.argv.includes('push')) {
    process.stderr.write('push stub crash')
    process.exit(3)
  }
  process.stdout.write(
    JSON.stringify([
      {
        file: 'src/Demo.ext',
        line: 1,
        ruleId: 'security-credential-credential-assign',
        message: 'stub 凭据红线',
        severity: 'ERROR',
      },
    ]),
  )
  process.exit(0)
}
if (mode === 'crash') {
  process.stderr.write('stub crash')
  process.exit(3)
}
if (mode === 'garbage') {
  process.stdout.write('not-json')
  process.exit(0)
}
if (mode === 'pushred') {
  const isPush = process.argv.includes('push')
  const commandIndex = process.argv.indexOf('--command')
  const command = commandIndex >= 0 ? process.argv[commandIndex + 1] || '' : ''
  const findings =
    isPush && /\b(?:main|master)\b/.test(command)
      ? [
          {
            file: '<git-push>',
            line: 1,
            ruleId: 'push-protected-branch',
            message: '目标分支 main 受保护，禁止直接推送；请走合并请求',
            severity: 'ERROR',
          },
        ]
      : []
  process.stdout.write(JSON.stringify(findings))
  process.exit(0)
}
const ruleId = process.env.STUB_RULE_ID || 'X01'
const map = {
  red: [{ file: 'src/Demo.ext', line: 1, ruleId, message: 'stub 红线', severity: 'ERROR' }],
  warn: [{ file: 'src/Demo.ext', line: 2, ruleId, message: 'stub 提醒', severity: 'WARN' }],
  two: [
    {
      file: 'src/Demo.ext',
      line: 1,
      ruleId: `${ruleId}A`,
      message: 'stub 红线',
      severity: 'ERROR',
    },
    { file: 'src/Demo.ext', line: 2, ruleId: `${ruleId}B`, message: 'stub 提醒', severity: 'WARN' },
  ],
  empty: [],
}
process.stdout.write(JSON.stringify(map[mode] || []))
