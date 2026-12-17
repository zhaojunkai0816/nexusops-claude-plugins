// requirement-guard.test.mjs —— requirement-guard 守卫的单元测试与包装器端到端测试。
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { chmodSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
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

function fakeFeaturesProject(exitCode, output) {
  const root = mkdtempSync(join(tmpdir(), 'features-guard-'))
  const featureDir = join(root, 'features', 'epic-a', 'feature-b')
  mkdirSync(featureDir, { recursive: true })
  writeFileSync(join(root, 'features', 'features.json'), '{}\n')
  const story = join(featureDir, 'story-x.md')
  writeFileSync(story, '# story\n')
  mkdirSync(join(root, 'scripts'), { recursive: true })
  writeFileSync(
    join(root, 'scripts', 'features.py'),
    `import sys\nprint(${JSON.stringify(output)})\nsys.exit(${exitCode})\n`,
  )
  return { root, story }
}

test('只认 docs/requirements、docs/spec 与 features 新契约', () => {
  assert.equal(isTargetFile('/tmp/proj/docs/requirements/epic-a/story-x.md'), true)
  assert.equal(isTargetFile('C:\\proj\\docs\\spec\\epic-a\\story-x.md'), true)
  assert.equal(isTargetFile('/tmp/proj/features/epic-a/feature-b/story-x.md'), true)
  assert.equal(isTargetFile('/tmp/proj/features/epic-a/feature-b/contract.json'), true)
  assert.equal(isTargetFile('/tmp/proj/features/features.json'), true)
  assert.equal(isTargetFile('/tmp/proj/src/main.ts'), false)
  assert.equal(isTargetFile('/tmp/proj/features/epic-a/feature-b/spec.md'), false)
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

test('features 新契约：项目 features.py check 失败时输出上下文，通过静默', () => {
  const failing = fakeFeaturesProject(1, '[ERROR] fake features check failed')
  try {
    const result = checkDocsFile(failing.story)
    assert.match(result.context, /fake features check failed/)
    assert.ok(result.context.split('\n').length <= 9)
  } finally {
    rmSync(failing.root, { recursive: true, force: true })
  }

  const passing = fakeFeaturesProject(0, '[PASS] ok')
  try {
    const result = checkDocsFile(passing.story)
    assert.equal(result.context, '')
  } finally {
    rmSync(passing.root, { recursive: true, force: true })
  }
})

test('features 新契约：项目无 features.py 或不在 features 项目内时静默', () => {
  const root = mkdtempSync(join(tmpdir(), 'features-guard-'))
  try {
    mkdirSync(join(root, 'features', 'epic-a', 'feature-b'), { recursive: true })
    writeFileSync(join(root, 'features', 'features.json'), '{}\n')
    const story = join(root, 'features', 'epic-a', 'feature-b', 'story-x.md')
    writeFileSync(story, '# story\n')
    assert.equal(checkDocsFile(story).context, '')
    assert.equal(checkDocsFile('/tmp/proj/features/epic-a/feature-b/story-y.md').context, '')
  } finally {
    rmSync(root, { recursive: true, force: true })
  }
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

test('包装器对 features 新契约路径同样生效', () => {
  const project = fakeFeaturesProject(1, '[ERROR] fake features check failed')
  try {
    const payload = JSON.stringify({ tool_input: { file_path: project.story } })
    const result = spawnSync('bash', [join(HERE, '..', 'scripts', 'requirement-guard.sh')], {
      input: payload,
      encoding: 'utf8',
    })
    assert.equal(result.status, 0)
    assert.match(result.stdout, /additionalContext/)
    assert.match(result.stdout, /fake features check failed/)
  } finally {
    rmSync(project.root, { recursive: true, force: true })
  }
})
