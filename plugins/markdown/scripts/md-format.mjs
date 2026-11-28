#!/usr/bin/env node
/**
 * md-format.mjs —— Markdown 语法层格式化门禁（本仓排版口径的确定性 safe-fix）。
 *
 * 规则思路借鉴 markdownpreview.org lib/formatter 的 safe-fix 口径（代码块占位保护、
 * fence 先行、段落空行最后收口），实现按本仓约定重写：默认规则集只含无风格争议的
 * 修复；列表符号 / 缩进归一是风格偏好，默认关（--only 显式开）；lint 只报不修。
 * 代码块（``` / ~~~ 包裹）内文本任何规则都不动；幂等，重跑无变化。
 *
 * 用法：node md-format.mjs [--fix] [--lint] [--exclude <路径前缀,..>]
 *        [--only <规则,..>] [--skip <规则,..>] [-h] <文件或目录...>
 * 出参：逐文件一行（✅ 达标 / 🔧 已修复 / ❌ 待修复，附规则计数）+ 末尾汇总。
 * 退出码：0 全部达标；1 check 模式存在待修复文件；2 用法错误。
 * 目录递归收集 *.md；node_modules / 点开头目录 / 收录插件（upstream.json）自动跳过。
 */

import fs from 'node:fs'
import path from 'node:path'

// ============================================================================
// 阈值（本仓排版口径；改这里即可全局调整）
// ============================================================================

const MAX_BLANK_LINES = 1 // 段落间空行上限
const MAX_HEADING_DEPTH = 4 // 标题层级上限（lint）
const MAX_PARAGRAPH_CHARS = 500 // 段落字符上限（lint，WARN）

// ============================================================================
// 代码块占位保护：把 ``` / ~~~ 块换成 NUL 哨兵，规则跑完再还原
// ============================================================================

const CODE_BLOCK_RE = /(```[\s\S]*?```|~~~[\s\S]*?~~~)/g

/**
 * 用占位符替换全部代码块。
 * @param {string} content 原文
 * @returns {{text: string, blocks: string[]}} 占位后文本与按序代码块
 */
function protectCodeBlocks(content) {
  const blocks = []
  const text = content.replace(CODE_BLOCK_RE, (match) => {
    blocks.push(match)
    return `\u0000MD${blocks.length - 1}\u0000`
  })
  return { text, blocks }
}

/**
 * 还原代码块（split/join，避开 String.replace 的 $ 模式副作用）。
 * @param {string} text 含占位符文本
 * @param {string[]} blocks 按序代码块
 * @returns {string} 还原后文本
 */
function restoreCodeBlocks(text, blocks) {
  let out = text
  for (let i = 0; i < blocks.length; i++) {
    out = out.split(`\u0000MD${i}\u0000`).join(blocks[i])
  }
  return out
}

// ============================================================================
// fix 规则（确定性、幂等；数组顺序 = 执行顺序：fence 先保护，空行最后收口）
// ============================================================================

const FIX_RULES = [
  {
    id: 'code-fence-style',
    summary: '~~~ fence 统一为三个反引号',
    fix(content) {
      return content.replace(/^~~~(\w*)\n([\s\S]*?)\n~~~$/gm, '```$1\n$2\n```')
    },
  },
  {
    id: 'code-fence-spacing',
    summary: 'fence 前后补空行',
    fix(content) {
      const lines = content.split('\n')
      const out = []
      let inBlock = false
      let fence = ''
      for (let i = 0; i < lines.length; i++) {
        const line = lines[i]
        const start = line.match(/^(```|~~~)(\w*)$/)
        const end = line.match(/^(```|~~~)$/)
        if (!inBlock && start) {
          inBlock = true
          fence = start[1]
          const prev = out[out.length - 1]
          if (i !== 0 && prev !== undefined && prev.trim() !== '') out.push('')
          out.push(line)
        } else if (inBlock && end && end[1] === fence) {
          inBlock = false
          out.push(line)
          const next = lines[i + 1]
          if (i !== lines.length - 1 && next !== undefined && next.trim() !== '') out.push('')
        } else {
          out.push(line)
        }
      }
      return out.join('\n')
    },
  },
  {
    id: 'trailing-spaces',
    summary: '去行尾空格',
    fix(content) {
      const { text, blocks } = protectCodeBlocks(content)
      return restoreCodeBlocks(text.replace(/[ \t]+$/gm, ''), blocks)
    },
  },
  {
    id: 'heading-space',
    summary: '# 后补空格',
    fix(content) {
      return content.replace(/^(#{1,6})([^\s#])/gm, '$1 $2')
    },
  },
  {
    id: 'heading-blank-lines',
    summary: '标题前后各留一个空行',
    fix(content) {
      const { text, blocks } = protectCodeBlocks(content)
      const lines = text.split('\n')
      const out = []
      for (let i = 0; i < lines.length; i++) {
        const line = lines[i]
        if (/^#{1,6}\s/.test(line)) {
          if (i !== 0) {
            while (out.length > 0 && out[out.length - 1].trim() === '') out.pop()
            out.push('')
          }
          out.push(line)
          const next = lines[i + 1]
          if (next !== undefined && next.trim() !== '' && !/^#{1,6}\s/.test(next)) out.push('')
        } else {
          out.push(line)
        }
      }
      return restoreCodeBlocks(out.join('\n'), blocks)
    },
  },
  {
    id: 'list-marker-style',
    summary: '无序列表符号统一（风格偏好，默认关）',
    fix(content) {
      const { text, blocks } = protectCodeBlocks(content)
      const out = text.replace(
        /^(\s*)([*+-])(\s+)/gm,
        (_m, indent, _old, space) => `${indent}-${space}`,
      )
      return restoreCodeBlocks(out, blocks)
    },
  },
  {
    id: 'list-indent',
    summary: '列表缩进按层归一（风格偏好，默认关）',
    fix(content) {
      const { text, blocks } = protectCodeBlocks(content)
      const lines = text.split('\n')
      const out = []
      let inList = false
      let baseIndent = 0
      for (const line of lines) {
        const match = line.match(/^(\s*)([-*+]|\d+\.)\s/)
        if (match) {
          const indent = match[1].length
          if (!inList) {
            inList = true
            baseIndent = indent
          }
          const level = Math.round((indent - baseIndent) / 2)
          out.push(
            line.replace(/^(\s*)([-*+]|\d+\.)(\s)/, `${' '.repeat(baseIndent + level * 2)}$2 `),
          )
        } else {
          if (line.trim() !== '' && !/^\s+/.test(line)) inList = false
          out.push(line)
        }
      }
      return restoreCodeBlocks(out.join('\n'), blocks)
    },
  },
  {
    id: 'blockquote-space',
    summary: '> 后补空格、同行连续 > 压紧',
    fix(content) {
      const { text, blocks } = protectCodeBlocks(content)
      // 第二条限同行空格（[ \t]+）：\s 会跨行吞掉空引用行，破坏 GitHub alert 块
      let out = text.replace(/^(>+)([^\s>])/gm, '$1 $2')
      out = out.replace(/^(>)[ \t]+(?=>)/gm, '$1')
      return restoreCodeBlocks(out, blocks)
    },
  },
  {
    id: 'consecutive-blanks',
    summary: '段落间连续空行压到上限',
    fix(content) {
      const { text, blocks } = protectCodeBlocks(content)
      return restoreCodeBlocks(
        text.replace(/\n([ \t]*\n){2,}/g, `\n${'\n'.repeat(MAX_BLANK_LINES)}`),
        blocks,
      )
    },
  },
  {
    id: 'eof-newline',
    summary: '文件末尾补一个换行',
    fix(content) {
      return content ? `${content.trimEnd()}\n` : '\n'
    },
  },
]

// ============================================================================
// lint 规则（只报不修，WARN 不计败）
// ============================================================================

const LINT_RULES = [
  {
    id: 'heading-depth',
    summary: `标题层级超 ${MAX_HEADING_DEPTH} 级`,
    /**
     * @param {string} content 文本
     * @returns {Array<{line: number, message: string}>} 违规列表
     */
    lint(content) {
      const hits = []
      let inFence = false
      content.split('\n').forEach((line, i) => {
        const fence = line.match(/^(```|~~~)/)
        if (fence) inFence = !inFence
        if (inFence || !line.startsWith('#')) return
        const m = line.match(/^(#+)\s+/)
        if (m && m[1].length > MAX_HEADING_DEPTH) {
          hits.push({ line: i + 1, message: `标题 ${m[1].length} 级 > ${MAX_HEADING_DEPTH}` })
        }
      })
      return hits
    },
  },
  {
    id: 'long-paragraph',
    summary: `段落超 ${MAX_PARAGRAPH_CHARS} 字`,
    /**
     * @param {string} content 文本
     * @returns {Array<{line: number, message: string}>} 违规列表
     */
    lint(content) {
      const hits = []
      let inFence = false
      let buffer = []
      let startLine = 1
      const flush = (endLine) => {
        const paragraph = buffer.join(' ').trim()
        buffer = []
        if (paragraph && paragraph.length > MAX_PARAGRAPH_CHARS) {
          hits.push({
            line: startLine,
            message: `段落 ${paragraph.length} 字 > ${MAX_PARAGRAPH_CHARS}，起于第 ${startLine} 行`,
          })
        }
        startLine = endLine + 1
      }
      content.split('\n').forEach((line, i) => {
        const n = i + 1
        const fence = line.match(/^(```|~~~)/)
        if (fence) inFence = !inFence
        if (inFence) {
          flush(n - 1)
          return
        }
        if (line.trim() === '' || /^#{1,6}\s/.test(line)) {
          flush(n - 1)
          return
        }
        if (buffer.length === 0) startLine = n
        buffer.push(line.trim())
      })
      flush(content.split('\n').length)
      return hits
    },
  },
]

/** 默认启用的 fix 规则（风格类两条默认关）。 */
const DEFAULT_ENABLED = FIX_RULES.map((r) => r.id).filter(
  (id) => id !== 'list-marker-style' && id !== 'list-indent',
)

// ============================================================================
// CLI
// ============================================================================

/**
 * 解析命令行参数；-h 或无路径时打印用法并退出。
 * @param {string[]} argv process.argv 尾部
 * @returns {{paths: string[], fix: boolean, lint: boolean, exclude: string, only: string, skip: string}} 参数
 */
function parseArgs(argv) {
  const args = { paths: [], fix: false, lint: false, exclude: '', only: '', skip: '' }
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]
    if (a === '-h' || a === '--help') {
      printUsage()
      process.exit(0)
    } else if (a === '--fix') args.fix = true
    else if (a === '--check') args.fix = false
    else if (a === '--lint') args.lint = true
    else if (a === '--exclude') args.exclude = argv[++i] ?? ''
    else if (a === '--only') args.only = argv[++i] ?? ''
    else if (a === '--skip') args.skip = argv[++i] ?? ''
    else if (a.startsWith('--')) {
      console.error(`未知参数：${a}`)
      process.exit(2)
    } else args.paths.push(a)
  }
  if (args.paths.length === 0) {
    printUsage()
    process.exit(2)
  }
  return args
}

/** 打印用法说明（stdout）。 */
function printUsage() {
  console.log(`md-format —— Markdown 语法层格式化门禁（确定性 safe-fix，代码块保护）

用法：node md-format.mjs [选项] <文件或目录...>

选项：
  --fix                修复写入（默认 --check 只查不改）
  --check              门禁模式：有待修复文件则退出码 1
  --lint               追加写作质量 lint（标题层级/段落长度，WARN 不计败）
  --exclude <前缀,..>  跳过命中前缀的文件（如第三方快照 docs/references）
  --only <规则,..>     只启用指定 fix 规则（含默认关的风格规则）
  --skip <规则,..>     在默认集上禁用指定规则
  -h, --help           本说明

退出码：0 全部达标；1 存在待修复文件；2 用法错误`)
}

/**
 * 递归收集 .md 文件；跳过 node_modules / 点开头目录 / 收录插件（upstream.json）与 --exclude 前缀。
 * @param {string[]} inputs 文件/目录列表
 * @param {string[]} excludes 排除前缀（相对 cwd，/ 分隔）
 * @returns {string[]} 去重排序后的绝对路径列表
 */
function collectFiles(inputs, excludes) {
  const files = []
  const excluded = (abs) => {
    const rel = path.relative(process.cwd(), abs).split(path.sep).join('/')
    return excludes.some((p) => rel === p || rel.startsWith(`${p}/`))
  }
  const walk = (dir) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      if (entry.name === 'node_modules' || entry.name.startsWith('.')) continue
      const full = path.join(dir, entry.name)
      if (excluded(full)) continue
      if (entry.isDirectory()) {
        if (fs.existsSync(path.join(full, 'upstream.json'))) continue
        walk(full)
      } else if (entry.name.endsWith('.md')) {
        files.push(full)
      }
    }
  }
  for (const input of inputs) {
    const abs = path.resolve(input)
    if (!fs.existsSync(abs)) {
      console.error(`路径不存在：${input}`)
      process.exit(2)
    }
    if (excluded(abs)) continue
    if (fs.statSync(abs).isDirectory()) walk(abs)
    else if (abs.endsWith('.md')) files.push(abs)
    else {
      console.error(`非 .md 文件：${input}`)
      process.exit(2)
    }
  }
  return [...new Set(files)].sort()
}

/**
 * 解析 --only/--skip 为启用规则 id 集合，并校验 id 合法。
 * @param {object} args 已解析参数
 * @returns {Set<string>} 启用的 fix 规则 id
 */
function resolveEnabled(args) {
  let enabled = new Set(DEFAULT_ENABLED)
  if (args.only) {
    enabled = new Set(
      args.only
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean),
    )
  }
  for (const id of args.skip
    .split(',')
    .map((s) => s.trim())
    .filter(Boolean)) {
    enabled.delete(id)
  }
  const known = new Set(FIX_RULES.map((r) => r.id))
  for (const id of enabled) {
    if (!known.has(id)) {
      console.error(`未知规则：${id}（可选：${FIX_RULES.map((r) => r.id).join(', ')}）`)
      process.exit(2)
    }
  }
  return enabled
}

/**
 * 程序入口：收集文件 → 逐文件 fix（--fix 落盘）→ lint → 汇总。
 * @returns {Promise<void>}
 */
async function main() {
  const args = parseArgs(process.argv.slice(2))
  const enabled = resolveEnabled(args)
  const excludes = args.exclude
    .split(',')
    .map((s) => s.trim().replace(/\/+$/, ''))
    .filter(Boolean)
  const files = collectFiles(args.paths, excludes)
  let dirty = 0
  let lintCount = 0
  for (const file of files) {
    const rel = path.relative(process.cwd(), file)
    const original = fs.readFileSync(file, 'utf8')
    let result = original
    const applied = []
    for (const rule of FIX_RULES) {
      if (!enabled.has(rule.id)) continue
      const before = result
      result = rule.fix(result)
      if (result !== before) applied.push(rule.id)
    }
    const lints = []
    if (args.lint) {
      for (const rule of LINT_RULES) {
        for (const hit of rule.lint(result)) lints.push({ rule: rule.id, ...hit })
      }
    }
    lintCount += lints.length
    if (original === result) {
      console.log(`✅ ${rel}`)
      continue
    }
    dirty++
    if (args.fix) {
      fs.writeFileSync(file, result, 'utf8')
      console.log(`🔧 ${rel}（${applied.join(', ')}）`)
    } else {
      console.log(`❌ ${rel}（待修复：${applied.join(', ')}）`)
    }
    for (const lint of lints) {
      console.log(`    WARN ${lint.rule} 第 ${lint.line} 行：${lint.message}`)
    }
  }
  const marker = dirty === 0 ? (lintCount > 0 ? '⚠️' : '✅') : args.fix ? '🔧' : '❌'
  const mode = args.fix ? '已修复' : '待修复'
  console.log(
    `\n${marker} ${files.length} 个文件，${mode} ${dirty}，lint ${lintCount}（规则明细见 -h）`,
  )
  if (!args.fix && dirty > 0) process.exit(1)
}

main().catch((err) => {
  console.error(`执行失败：${err?.message ?? err}`)
  process.exit(2)
})
