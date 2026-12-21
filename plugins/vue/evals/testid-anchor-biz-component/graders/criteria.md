---
type: llm
---

PASS if 输出的组件代码中全部可交互元素（表格行或行内操作按钮、查看详情按钮、详情弹窗、筛选输入框、导出按钮）均带 data-testid 属性，且命名是语义化连字符形式（以业务域或组件名作前缀，如 order-list-row / order-detail-modal / order-export-btn 风格），且组件实现完整可用（表格渲染、弹窗开关 ref 状态、筛选 v-model 受控）。FAIL if 任一可交互元素缺 data-testid，或 testid 无语义前缀（如 btn1、test、submit 这类孤立词），或实现明显残缺。
