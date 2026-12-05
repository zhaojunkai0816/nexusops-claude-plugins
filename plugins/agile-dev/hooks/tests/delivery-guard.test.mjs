// delivery-guard.test.mjs —— delivery-guard 守卫的单元测试与包装器端到端测试。
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'
import {
  INTENT_ADVISORY,
  STATUS_VALUES,
  checkCommit,
  checkDeliveryFile,
  checkDocsFile,
  checkSpecsFile,
} from '../scripts/delivery-guard.mjs'

const CARD = '20261202153000-demo'

function makeProject() {
  const root = mkdtempSync(join(tmpdir(), 'delivery-guard-'))
  mkdirSync(join(root, '.claude', 'delivery', CARD), { recursive: true })
  writeFileSync(
    join(root, '.claude', 'delivery', CARD, 'INTENT.md'),
    '---\ntitle: Demo\nstatus: active\nepic: demo\nfeature: demo\nrisk: low\ntask: demo\nrefs:\n---\n\n# INTENT\n',
  )
  return root
}

function cleanup(root) {
  rmSync(root, { recursive: true, force: true })
}

function hasGit() {
  try {
    return spawnSync('git', ['--version'], { encoding: 'utf8' }).status === 0
  } catch {
    return false
  }
}

function git(root, args) {
  const result = spawnSync('git', ['-C', root, ...args], { encoding: 'utf8' })
  assert.equal(result.status, 0, result.stderr)
  return result.stdout
}

test('合法交付卡与 INTENT 文头通过', () => {
  const root = makeProject()
  try {
    assert.deepEqual(
      checkDeliveryFile(join(root, '.claude', 'delivery', CARD, 'INTENT.md'), root),
      [],
    )
  } finally {
    cleanup(root)
  }
})

test('目录名必须是 14 位时间戳', () => {
  const root = makeProject()
  const bad = join(root, '.claude', 'delivery', '20261202-demo', 'INTENT.md')
  mkdirSync(join(root, '.claude', 'delivery', '20261202-demo'), { recursive: true })
  writeFileSync(bad, '---\ntitle: Demo\nstatus: active\n---\n')
  try {
    assert.match(checkDeliveryFile(bad, root).join('\n'), /14 位时间戳/)
  } finally {
    cleanup(root)
  }
})

test('没有 INTENT.md 时不能写其他状态文件', () => {
  const root = makeProject()
  const noIntent = join(root, '.claude', 'delivery', '20261202153001-no-intent')
  mkdirSync(noIntent, { recursive: true })
  try {
    const issues = checkDeliveryFile(join(noIntent, 'PLAN.md'), root)
    assert.match(issues.join('\n'), /缺少 INTENT\.md/)
  } finally {
    cleanup(root)
  }
})

test('INTENT 文头缺 status 会提示', () => {
  const root = makeProject()
  const card = join(root, '.claude', 'delivery', CARD, 'INTENT.md')
  writeFileSync(card, '---\ntitle: Demo\n---\n')
  try {
    assert.match(checkDeliveryFile(card, root).join('\n'), /status 缺失或无效/)
  } finally {
    cleanup(root)
  }
})

test('交付卡根目录拒绝额外文件', () => {
  const root = makeProject()
  try {
    const issues = checkDeliveryFile(
      join(root, '.claude', 'delivery', CARD, 'ui-states.json'),
      root,
    )
    assert.match(issues.join('\n'), /根目录只放/)
  } finally {
    cleanup(root)
  }
})

test('PRODUCT 与 TEST-DESIGN 允许在卡根目录', () => {
  const root = makeProject()
  try {
    for (const name of ['PRODUCT.md', 'TEST-DESIGN.md']) {
      assert.deepEqual(checkDeliveryFile(join(root, '.claude', 'delivery', CARD, name), root), [])
    }
    mkdirSync(join(root, '.claude', 'delivery', CARD, 'design'), { recursive: true })
    assert.deepEqual(
      checkDeliveryFile(join(root, '.claude', 'delivery', CARD, 'design', 'ui-states.json'), root),
      [],
    )
  } finally {
    cleanup(root)
  }
})

test('写入 specs 会提示只读旧兼容', () => {
  const root = makeProject()
  try {
    const file = join(root, '.claude', 'specs', 'demo', 'PLAN.md')
    mkdirSync(join(root, '.claude', 'specs', 'demo'), { recursive: true })
    writeFileSync(file, '# PLAN\n')
    assert.match(checkSpecsFile(file).join('\n'), /只读/)
    assert.deepEqual(checkSpecsFile(join(root, '.claude', 'delivery', CARD, 'PLAN.md')), [])
  } finally {
    cleanup(root)
  }
})

test('写 SUMMARY 前必须有 PLAN', () => {
  const root = makeProject()
  try {
    const issues = checkDeliveryFile(join(root, '.claude', 'delivery', CARD, 'SUMMARY.md'), root)
    assert.match(issues.join('\n'), /必须先有 PLAN\.md/)
  } finally {
    cleanup(root)
  }
})

test('attachments 需要项目 .gitignore 排除', () => {
  const root = makeProject()
  mkdirSync(join(root, '.git'))
  try {
    const file = join(root, '.claude', 'delivery', CARD, 'attachments', 'run.log')
    mkdirSync(join(root, '.claude', 'delivery', CARD, 'attachments'), { recursive: true })
    writeFileSync(file, 'log\n')
    assert.match(checkDeliveryFile(file, root).join('\n'), /\.gitignore/)
    writeFileSync(join(root, '.gitignore'), '.claude/delivery/**/attachments/\n')
    assert.deepEqual(checkDeliveryFile(file, root), [])
  } finally {
    cleanup(root)
  }
})

test('docs 不得引用具体交付卡', () => {
  const root = makeProject()
  mkdirSync(join(root, 'docs', 'debt'), { recursive: true })
  try {
    const doc = join(root, 'docs', 'debt', 'debt-demo.md')
    writeFileSync(doc, `证据见 \`.claude/delivery/${CARD}/SUMMARY.md\`。\n`)
    assert.match(checkDocsFile(doc).join('\n'), /不能反向引用交付卡/)
    writeFileSync(doc, '交付过程产物落 `.claude/delivery/<时间戳>-<短名>/`。\n')
    assert.deepEqual(checkDocsFile(doc), [])
  } finally {
    cleanup(root)
  }
})

const gitReady = hasGit()

test('提交带 Task trailer 与交付卡对应时通过', { skip: !gitReady }, () => {
  const root = makeProject()
  writeFileSync(join(root, '.gitignore'), '.claude/delivery/**/attachments/\n')
  try {
    git(root, ['init'])
    git(root, ['config', 'user.email', 'test@example.com'])
    git(root, ['config', 'user.name', 'Test'])
    git(root, ['add', '.'])
    git(root, ['commit', '-m', `feat: demo\n\nTask: ${CARD}`])
    assert.deepEqual(checkCommit(root), [])
  } finally {
    cleanup(root)
  }
})

test('提交改了交付卡却缺 Task trailer 会提示', { skip: !gitReady }, () => {
  const root = makeProject()
  writeFileSync(join(root, '.gitignore'), '.claude/delivery/**/attachments/\n')
  try {
    git(root, ['init'])
    git(root, ['config', 'user.email', 'test@example.com'])
    git(root, ['config', 'user.name', 'Test'])
    git(root, ['add', '.'])
    git(root, ['commit', '-m', 'feat: demo'])
    assert.match(checkCommit(root).join('\n'), /缺少 Task/)
  } finally {
    cleanup(root)
  }
})

test('Task trailer 指向不存在的交付卡会提示', { skip: !gitReady }, () => {
  const root = makeProject()
  writeFileSync(join(root, '.gitignore'), '.claude/delivery/**/attachments/\n')
  try {
    git(root, ['init'])
    git(root, ['config', 'user.email', 'test@example.com'])
    git(root, ['config', 'user.name', 'Test'])
    writeFileSync(join(root, 'src.txt'), 'x\n')
    git(root, ['add', '.'])
    git(root, ['commit', '-m', 'feat: demo\n\nTask: 20261202153000-missing'])
    assert.match(checkCommit(root).join('\n'), /不存在的交付卡/)
  } finally {
    cleanup(root)
  }
})

// 包装器端到端：预检分支必须覆盖引擎里的每一类检查，否则规则在真实 hook 链路上静默失效。
const bashReady = (() => {
  try {
    return spawnSync('bash', ['--version'], { encoding: 'utf8' }).status === 0
  } catch {
    return false
  }
})()

function runWrapper(mode, payload) {
  const wrapper = fileURLToPath(new URL('../scripts/delivery-guard.sh', import.meta.url))
  const env = { ...process.env }
  delete env.ZCODE_PLUGIN_ID
  delete env.ZCODE_PLUGIN_ROOT
  delete env.ZCODE_PROJECT_DIR
  return spawnSync('bash', [wrapper, mode], {
    input: JSON.stringify(payload),
    encoding: 'utf8',
    env,
  })
}

test('包装器预检放行 specs 写盘，提示只读旧兼容', { skip: !bashReady }, () => {
  const root = makeProject()
  try {
    const result = runWrapper('file', {
      hook_event_name: 'PostToolUse',
      cwd: root,
      tool_name: 'Write',
      tool_input: { file_path: join(root, '.claude', 'specs', 'demo', 'x.md'), content: '' },
    })
    assert.equal(result.status, 2, result.stderr)
    assert.match(result.stderr, /只读/)
  } finally {
    cleanup(root)
  }
})

test('包装器预检对无关路径静默退出', { skip: !bashReady }, () => {
  const root = makeProject()
  try {
    const result = runWrapper('file', {
      hook_event_name: 'PostToolUse',
      cwd: root,
      tool_name: 'Write',
      tool_input: { file_path: join(root, 'src', 'a.js'), content: 'export default 1' },
    })
    assert.equal(result.status, 0)
    assert.equal(result.stderr, '')
  } finally {
    cleanup(root)
  }
})

test('INTENT 文头 schema：hook 校验与模板对账', () => {
  const template = readFileSync(
    join(
      dirname(fileURLToPath(import.meta.url)),
      '../../skills/agile-delivery-flow/references/templates/intent.md',
    ),
    'utf8',
  )
  const block = template.match(/```markdown\n([\s\S]*?)\n```/)
  assert.ok(block, '模板含 frontmatter 代码块')
  const fm = block[1].match(/^---\n([\s\S]*?)\n---/)
  assert.ok(fm, '代码块含 frontmatter')
  const keys = [...fm[1].matchAll(/^([a-z]+):/gm)].map((m) => m[1])
  for (const key of ['title', 'status', ...INTENT_ADVISORY]) {
    assert.ok(keys.includes(key), `模板文头缺键：${key}`)
  }
  const statusLine = template.match(/`status` 取值 ([^。\n]+)。/)
  assert.ok(statusLine, '模板含 status 取值说明')
  const values = (statusLine[1].match(/`([a-z-]+)`/g) || []).map((s) => s.replaceAll('`', ''))
  assert.deepEqual(
    [...values].sort(),
    [...STATUS_VALUES].sort(),
    '模板 status 取值与 hook 校验值不一致',
  )
})
