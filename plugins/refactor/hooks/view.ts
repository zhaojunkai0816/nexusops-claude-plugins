// —— refactor mod 视图层：纯渲染函数，吃 Snapshot + actions，不碰引擎 ——
//
// 判定翻成人话（已证明 / 部分证明 / 未证明 / 未验证），图标 + 颜色 + 文字三重编码（不只靠颜色）。
// 本文件不 import 引擎运行时，只有类型。

import type { Elements, RenderElement } from 'claude-code'

import { TRACK_LABELS, reasonOf, verdictOf, type Snapshot } from './snapshot'

export type Kit = Pick<Elements['terminal'], 'Box' | 'Text' | 'Button'>

export type PaneActions = {
  /** 收起面板 */
  close: () => void
  /** 多工作区时切到下一个 */
  cycle: () => void
  /** 把下一步命令填进输入框（只填不跑，人按 Enter） */
  next: () => void
}

const clip = (text: string, width: number): string =>
  text.length <= width ? text : `${text.slice(0, Math.max(1, width - 1))}…`

const VERDICT_VIEWS: { key: string; word: string; mark: string; color: string | undefined }[] = [
  { key: 'PROVEN', word: '已证明', mark: '●', color: 'green' },
  { key: 'PARTLY PROVEN', word: '部分证明', mark: '▲', color: 'yellow' },
  { key: 'NOT PROVEN', word: '未证明', mark: '✕', color: 'red' },
]

const verdictViewOf = (verdict: string): { word: string; mark: string; color: string | undefined } => {
  const hit = VERDICT_VIEWS.find(v => v.key === verdict)
  return hit !== undefined ? { word: hit.word, mark: hit.mark, color: hit.color } : { word: '未验证', mark: '○', color: undefined }
}

/** 一行状态摘要（带状区 / 面板隐藏时的那一行共用）；没有工作区 → undefined 不画 */
export function statusLineOf(snapshot: Snapshot): string | undefined {
  const parts = [`重构 ${snapshot.name}`, TRACK_LABELS[snapshot.track]]
  const pending = snapshot.rules?.pending ?? 0
  if (pending > 0) {
    parts.push(`规则待确认 ${pending}`)
  } else if (snapshot.units.length > 0) {
    const proven = snapshot.units.filter(row => row.status === 'proven').length
    parts.push(`执行 ${proven}/${snapshot.units.length}`)
  }
  const verify = snapshot.verify
  if (verify !== null) {
    if (verify.not > 0) parts.push(`未证明 ${verify.not}`)
    else if (verify.proven > 0 || verify.partly > 0) parts.push(`已证明 ${verify.proven}`)
  }
  return clip(parts.join(' · '), 80)
}

/** 没有任何重构工作区时的空态 */
export function emptyPaneView(kit: Kit): RenderElement {
  const { Box, Text } = kit
  return Box({
    flexDirection: 'column',
    children: [
      Text({ children: ['没有进行中的重构'], bold: true }),
      Text({ children: ['从 /refactor:start <目标> 开始。跑起来后这里显示阶段轨道、门控状态与逐单元判定。'], dimColor: true }),
    ],
  })
}

/** 主面板：头部 → 阶段轨道 → 门控 → 需要处理 → 单元判定 → 下一步 */
export function paneView(
  kit: Kit,
  snapshot: Snapshot,
  ctx: { columns: number; names: string[] },
  actions: PaneActions,
): RenderElement {
  const { Box, Text, Button } = kit
  const width = Math.max(24, ctx.columns)
  const rows: RenderElement[] = []

  // —— 头部：工作名 + 轨（+ 目标一句话）｜ 多工作区切换 + 隐藏 ——
  const track = TRACK_LABELS[snapshot.track]
  const tailButtons = ctx.names.length > 1 ? 16 : 9
  const head = clip(
    `重构 ${snapshot.name} · ${track}${snapshot.title !== null ? ` · ${snapshot.title}` : ''}`,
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
            ...(ctx.names.length > 1
              ? [
                  Button({
                    key: 'cycle',
                    label: `切换 ${ctx.names.indexOf(snapshot.name) + 1}/${ctx.names.length}`,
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

  // —— 阶段轨道：产物在即算数（✓ / ·，执行带 n/m）——
  rows.push(
    Box({
      flexDirection: 'row',
      flexWrap: 'wrap',
      columnGap: 2,
      children: snapshot.stages.map(stage => {
        const label = `${stage.isDone ? '✓' : '·'} ${stage.label}${stage.detail !== undefined ? ` ${stage.detail}` : ''}`
        return Text({ children: [label], ...(stage.isDone ? { color: 'green' as const } : { dimColor: true }) })
      }),
    }),
  )

  // —— 门控：门① 完整解析；门②③没有确定性文件标记，只指路文件不代判 ——
  const rules = snapshot.rules
  if (rules !== null) {
    const pendingTail = rules.pending > 0 ? ` · 待确认 ${rules.pending}${rules.p0Pending > 0 ? `（P0 ${rules.p0Pending}）` : ''}` : ''
    rows.push(
      Text({
        children: [clip(`门① 规则确认 · 已确认 ${rules.confirmed}${rules.rejected > 0 ? ` · 已否决 ${rules.rejected}` : ''}${pendingTail}`, width)],
        color: rules.pending > 0 ? 'yellow' : 'green',
      }),
    )
  }
  const planDone = snapshot.stages.some(stage => stage.label === '计划' && stage.isDone)
  if (planDone && snapshot.verify === null) {
    rows.push(Text({ children: ['门② 计划批准 · 批准记录以 PLAN.md 为准'], dimColor: true }))
  }
  const verify = snapshot.verify
  if (verify !== null) {
    const color = verify.not > 0 ? 'red' : verify.partly > 0 ? 'yellow' : 'green'
    rows.push(
      Text({
        children: [
          clip(`门③ 证明签收 · 已证明 ${verify.proven} · 部分 ${verify.partly} · 未证明 ${verify.not} · 签收以 VERIFICATION.md 为准`, width),
        ],
        color,
      }),
    )
  }

  // —— 需要处理：工作区级原因（老仓脏 / HEAD 变化）——
  const attention = verify?.workspaceReasons ?? []
  if (attention.length > 0) {
    rows.push(Text({ children: ['需要处理'], bold: true }))
    for (const item of attention.slice(0, 4)) {
      rows.push(Text({ children: [`! ${clip(item, width - 3)}`], color: 'red' }))
    }
  }

  // —— 单元判定：脚本判定（VERIFICATION.json）优先，台账判定列兜底 ——
  const provenN = snapshot.units.filter(row => row.status === 'proven').length
  rows.push(Text({ children: [`单元 ${snapshot.units.length > 0 ? `${provenN}/` : ''}${snapshot.units.length}`], bold: true }))
  if (snapshot.units.length === 0) {
    rows.push(Text({ children: ['台账未建（计划批准后逐单元登记）'], dimColor: true }))
  } else {
    for (const row of snapshot.units) {
      const view = verdictViewOf(verdictOf(row, snapshot.verify))
      const commit = row.commit !== '' ? ` · ${clip(row.commit, 10)}` : ''
      rows.push(
        Box({
          flexDirection: 'row',
          columnGap: 1,
          children: [
            Text({ children: [`${view.mark} ${row.unit}`], bold: true }),
            Text({ children: [view.word], color: view.color }),
            Text({ children: [commit], dimColor: true }),
          ],
        }),
      )
      const reason = reasonOf(row, snapshot.verify)
      if (reason !== null && view.color !== 'green') {
        rows.push(Text({ children: [`    ${clip(reason, Math.max(12, width - 6))}`], dimColor: true }))
      }
    }
  }

  // —— 下一步：一条可粘贴命令；只填输入框不执行（人按 Enter）——
  rows.push(Text({ children: ['下一步'], bold: true }))
  if (snapshot.next !== null) {
    rows.push(Text({ children: [clip(snapshot.next.reason, width)], dimColor: true }))
    rows.push(
      Box({
        flexDirection: 'row',
        justifyContent: 'space-between',
        children: [
          Text({ children: [clip(snapshot.next.text, Math.max(12, width - 14))] }),
          Button({ key: 'fill-next', label: '填入输入框', onPress: actions.next }),
        ],
      }),
    )
  } else {
    rows.push(
      Text({ children: ['全部单元已证明。证明签收块在 VERIFICATION.md 末尾，由人手勾——面板不代签。'], color: 'green' }),
    )
  }

  return Box({ flexDirection: 'column', children: rows })
}
