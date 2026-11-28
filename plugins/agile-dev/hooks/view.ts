// —— agile-dev mod 视图层：纯渲染函数，吃 Snapshot/Timeline + actions，不碰引擎 ——
//
// verdict 翻人话（通过 / 有条件通过 / 不通过 / 已阻止 / 已跳过），图标 + 颜色 + 文字三重编码。
// 本文件不 import 引擎运行时，只有类型。

import type { Elements, RenderElement } from 'claude-code'

import { STATUS_WORDS, unitVerdictOf, type DeliveryRow, type DeliverySnapshot, type GateVerdict } from './snapshot'
import { activeCountOf, recentDoneOf, shortTok, tokensOf, type Timeline } from './timeline'

export type Kit = Pick<Elements['terminal'], 'Box' | 'Text' | 'Button'>

export type PaneActions = {
  close: () => void
  cycle: () => void
  next: () => void
  /** 从总览区选中一张交付卡 */
  pick: (id: string) => void
}

const clip = (text: string, width: number): string =>
  text.length <= width ? text : `${text.slice(0, Math.max(1, width - 1))}…`

const VERDICT_VIEWS: { key: GateVerdict; word: string; mark: string; color: string | undefined }[] = [
  { key: 'PASS', word: '通过', mark: '●', color: 'green' },
  { key: 'CONDITIONAL_PASS', word: '有条件通过', mark: '▲', color: 'yellow' },
  { key: 'FAIL', word: '不通过', mark: '✕', color: 'red' },
  { key: 'block', word: '已阻止', mark: '✕', color: 'red' },
  { key: 'SKIP', word: '已跳过', mark: '○', color: undefined },
]

const verdictViewOf = (verdict: GateVerdict): { word: string; mark: string; color: string | undefined } => {
  const hit = VERDICT_VIEWS.find(v => v.key === verdict)
  return hit !== undefined ? hit : { word: '未记录', mark: '○', color: undefined }
}

const agoOf = (ms: number, nowMs: number): string => {
  const s = Math.max(0, Math.round((nowMs - ms) / 1000))
  if (s < 60) return `${s}s`
  if (s < 3600) return `${Math.floor(s / 60)}m${String(s % 60).padStart(2, '0')}s`
  return `${Math.floor(s / 3600)}h${String(Math.floor((s % 3600) / 60)).padStart(2, '0')}m`
}

/**
 * 一行状态摘要（带状区与注入共用）。链活跃 → 链态；否则最新交付态；两者皆无 → undefined 不画。
 */
export function statusLineOf(delivery: DeliverySnapshot | null, timeline: Timeline | null, nowMs: number): string | undefined {
  if (timeline !== null && timeline.entry !== null) {
    const parts = [`交付 ${timeline.entry}`, `角色 ${activeCountOf(timeline)} 活跃`]
    const tok = tokensOf(timeline)
    if (tok.inTok + tok.outTok > 0) parts.push(`tok ${shortTok(tok.inTok)}/${shortTok(tok.outTok)}`)
    const ago = agoOf(timeline.entryMs, nowMs)
    if (ago !== '') parts.push(ago)
    return clip(parts.join(' · '), 80)
  }
  if (delivery !== null) {
    const parts = [`交付 ${delivery.intent.title ?? delivery.id}`]
    const word = delivery.intent.status !== null ? STATUS_WORDS[delivery.intent.status] : undefined
    if (word !== undefined) parts.push(word)
    if (delivery.tasks.length > 0) {
      const done = delivery.tasks.filter(row => row.status === 'done').length
      parts.push(`单元 ${done}/${delivery.tasks.length}`)
    }
    const bad = delivery.verdicts.filter(v => v.verdict === 'FAIL' || v.verdict === 'block')
    if (bad.length > 0) parts.push(`${bad.length} 门未过`)
    return clip(parts.join(' · '), 80)
  }
  return undefined
}

/** 没有任何交付卡时的空态 */
export function emptyPaneView(kit: Kit): RenderElement {
  const { Box, Text } = kit
  return Box({
    flexDirection: 'column',
    children: [
      Text({ children: ['没有交付卡'], bold: true }),
      Text({ children: ['从 /agile-dev:director <需求> 开始。跑起来后这里显示交付状态、角色时间线与各门 verdict。'], dimColor: true }),
    ],
  })
}

/** 主面板：头部 → 阶段 → 各门 verdict → 单元进度 → 会话角色时间线 → 下一步 */
export function paneView(
  kit: Kit,
  delivery: DeliverySnapshot | null,
  timeline: Timeline,
  ctx: { columns: number; ids: string[]; nowMs: number; overview: { rows: DeliveryRow[]; more: number } },
  actions: PaneActions,
): RenderElement {
  const { Box, Text, Button } = kit
  const width = Math.max(24, ctx.columns)
  const rows: RenderElement[] = []
  const tailButtons = ctx.ids.length > 1 ? 16 : 9

  if (delivery !== null) {
    const word = delivery.intent.status !== null ? STATUS_WORDS[delivery.intent.status] : '状态未记'
    const head = clip(
      `交付 ${delivery.intent.title ?? delivery.id} · ${word}${delivery.intent.risk !== null ? ` · 风险 ${delivery.intent.risk}` : ''}`,
      Math.max(12, width - tailButtons),
    )
    rows.push(
      Box({
        flexDirection: 'row',
        justifyContent: 'space-between',
        children: [
          Text({ children: [head], bold: true }),
          Box({
            flexDirection: 'row',
            columnGap: 1,
            children: [
              ...(ctx.ids.length > 1
                ? [
                    Button({
                      key: 'cycle',
                      label: `切换 ${ctx.ids.indexOf(delivery.id) + 1}/${ctx.ids.length}`,
                      plain: true,
                      onPress: actions.cycle,
                    }),
                  ]
                : []),
              Button({ key: 'hide', label: '隐藏', plain: true, onPress: actions.close }),
            ],
          }),
        ],
      }),
    )

    // 全部交付总览（>1 张卡时出现；一行一次交付，点击跳卡）
    if (ctx.overview.rows.length > 1) {
      rows.push(Text({ children: [clip(`全部交付 ${ctx.overview.rows.length} 张${ctx.overview.more > 0 ? `（更早 ${ctx.overview.more} 张未列）` : ''}`, width)], bold: true }))
      for (const row of [...ctx.overview.rows].reverse()) {
        const current = row.id === delivery.id
        const mark = current ? '▸' : '○'
        const unitPart = row.total > 0 ? ` · ${row.done}/${row.total}` : ''
        rows.push(
          Button({
            key: `pick-${row.id}`,
            label: clip(`${mark} ${row.title} · ${row.statusWord}${unitPart}`, width),
            plain: true,
            dimColor: !current,
            onPress: () => actions.pick(row.id),
          }),
        )
      }
      rows.push(Text({ children: [' '], dimColor: true }))
    }

    // 阶段轨道（产物在即算数）
    rows.push(
      Box({
        flexDirection: 'row',
        flexWrap: 'wrap',
        columnGap: 2,
        children: delivery.stages.map(stage => {
          const label = `${stage.isDone ? '✓' : '·'} ${stage.label}${stage.detail !== undefined ? ` ${stage.detail}` : ''}`
          return Text({ children: [label], ...(stage.isDone ? { color: 'green' as const } : { dimColor: true }) })
        }),
      }),
    )

    // 各门 verdict（SUMMARY 白名单提取；未列的门不猜）
    if (delivery.verdicts.length > 0) {
      rows.push(Text({ children: ['各门结论'], bold: true }))
      for (const line of delivery.verdicts) {
        const view = verdictViewOf(line.verdict)
        rows.push(
          Box({
            flexDirection: 'row',
            columnGap: 1,
            children: [Text({ children: [`${view.mark} ${line.gate}`] }), Text({ children: [view.word], color: view.color })],
          }),
        )
      }
    }

    // 单元进度（TASKS 唯一进度源；未完成单元置顶）
    if (delivery.tasks.length > 0) {
      const done = delivery.tasks.filter(row => row.status === 'done').length
      rows.push(Text({ children: [`单元 ${done}/${delivery.tasks.length}`], bold: true }))
      const open = delivery.tasks.filter(row => row.status !== 'done')
      for (const row of open.slice(0, 4)) {
        const state = row.status !== '' ? row.status : '未开工'
        const rounds = /^\d+$/.test(row.rounds) && Number(row.rounds) > 0 ? ` · 返${row.rounds}轮` : ''
        rows.push(
          Box({
            flexDirection: 'row',
            columnGap: 1,
            children: [
              Text({ children: [`○ ${row.unit}`], bold: true }),
              Text({ children: [clip(`${row.name} · ${state}${rounds}`, Math.max(10, width - 12))], dimColor: true }),
            ],
          }),
        )
      }
      if (open.length > 4) rows.push(Text({ children: [`（其余 ${open.length - 4} 个未完成单元见 TASKS.md）`], dimColor: true }))
    }

    // 下一步
    rows.push(Text({ children: ['下一步'], bold: true }))
    if (delivery.next !== null) {
      rows.push(Text({ children: [clip(delivery.next.reason, width)], dimColor: true }))
      rows.push(
        Box({
          flexDirection: 'row',
          justifyContent: 'space-between',
          children: [
            Text({ children: [clip(delivery.next.text, Math.max(12, width - 14))] }),
            Button({ key: 'fill-next', label: '填入输入框', onPress: actions.next }),
          ],
        }),
      )
    } else {
      const word = delivery.intent.status === 'done' ? '交付已完成' : '各门已过'
      rows.push(Text({ children: [`${word}。汇总与证据见交付目录 SUMMARY.md——面板不代答收尾确认。`], color: 'green' }))
    }
  } else {
    rows.push(Text({ children: ['没有交付卡'], bold: true }))
    rows.push(Text({ children: ['从 /agile-dev:director <需求> 开始。'], dimColor: true }))
  }

  // 会话角色时间线（无论有没有交付卡，链在跑就显示）
  const active = activeCountOf(timeline)
  if (timeline.entry !== null || timeline.agents.size > 0) {
    const tok = tokensOf(timeline)
    rows.push(
      Text({
        children: [clip(`会话 · ${timeline.entry !== null ? `入口 ${timeline.entry} · ` : ''}角色 ${active} 活跃/${timeline.agents.size} · tok ${shortTok(tok.inTok)}/${shortTok(tok.outTok)}`, width)],
        bold: true,
      }),
    )
    for (const row of recentDoneOf(timeline, 3)) {
      rows.push(
        Text({
          children: [clip(`✓ ${row.role} · tok ${shortTok(row.inTok)}/${shortTok(row.outTok)} · ${agoOf(row.lastMs, ctx.nowMs)}前`, width)],
          dimColor: true,
        }),
      )
    }
  }

  return Box({ flexDirection: 'column', children: rows })
}
