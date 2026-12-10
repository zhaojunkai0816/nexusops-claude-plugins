// requirement-guard.test.mjs —— requirement-guard 守卫的单元测试与包装器端到端测试。
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { chmodSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'
import { checkDocsFile, isTargetFile } from '../scripts/requirement-guard.mjs'

const HERE = dirname(fileURLToPath(import.meta.url))

function fakeBin(exitCode, output) {
  const root = mkdtempSync(join(tmpdir(), 'docs-guard-'))
  const path = join(root, 'fake-cli.sh')
  writeFileSync(path, `#!/usr/bin/env bash\necho '${output}'\nexit ${exitCode}\n`)
  chmodSync(path, 0o755)
  return { root, path }
}

test('只认 docs/requirements 与 docs/spec', () => {
  assert.equal(isTargetFile('/tmp/proj/docs/requirements/epic-a/story-x.md'), true)
  assert.equal(isTargetFile('C:\\proj\\docs\\spec\\epic-a\\story-x.md'), true)
  assert.equal(isTargetFile('/tmp/proj/src/main.ts'), false)
  assert.equal(isTargetFile(''), false)
})

test('CLI 通过时静默', () => {
  const fake = fakeBin(0, '')
  try {
    const result = checkDocsFile('/tmp/proj/docs/requirements/story-x.md', { bin: fake.path })
    assert.equal(result.context, '')
  } finally {
    rmSync(fake.root, { recursive: true, force: true })
  }
})

test('CLI 失败时输出不超过 8 行上下文', () => {
  const fake = fakeBin(1, '[ERROR] fake check failed')
  try {
    const result = checkDocsFile('/tmp/proj/docs/requirements/story-x.md', { bin: fake.path })
    assert.match(result.context, /fake check failed/)
    assert.ok(result.context.split('\n').length <= 9)
  } finally {
    rmSync(fake.root, { recursive: true, force: true })
  }
})

test('包装器对非目标路径直接放行', () => {
  const payload = JSON.stringify({ tool_input: { file_path: '/tmp/proj/src/main.ts' } })
  const result = spawnSync('bash', [join(HERE, '..', 'scripts', 'requirement-guard.sh')], {
    input: payload,
    encoding: 'utf8',
  })
  assert.equal(result.status, 0)
  assert.equal(result.stdout.trim(), '')
})

test('包装器在目标路径失败时 exit 0 并输出 additionalContext', () => {
  const fake = fakeBin(1, '[ERROR] fake check failed')
  try {
    const payload = JSON.stringify({
      tool_input: { file_path: '/tmp/proj/docs/requirements/story-x.md' },
    })
    const result = spawnSync('bash', [join(HERE, '..', 'scripts', 'requirement-guard.sh')], {
      input: payload,
      encoding: 'utf8',
      env: { ...process.env, NEXUSOPS_KNOWLEDGE_BIN: fake.path },
    })
    assert.equal(result.status, 0)
    assert.match(result.stdout, /additionalContext/)
    assert.match(result.stdout, /fake check failed/)
  } finally {
    rmSync(fake.root, { recursive: true, force: true })
  }
})
