#!/usr/bin/env node
// stub-rules.mjs —— nexusops-rules CLI 测试替身（按 STUB_RULES 模式输出 canned findings）。
//
// 测试经 NEXUSOPS_RULES_BIN 指向本文件，模拟 CLI 的各形态输出：
//   red/warn/two/empty → 合法 JSON findings（STUB_RULE_ID 定制规则 ID，默认 X01）
//   crash → 非零退出 + stderr（基础设施异常）
//   garbage → stdout 非 JSON（输出损坏）
const mode = process.env.STUB_RULES || 'empty'
if (mode === 'crash') {
  process.stderr.write('stub crash')
  process.exit(3)
}
if (mode === 'garbage') {
  process.stdout.write('not-json')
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
