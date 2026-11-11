---
name: zvec-grep-doc-retrieval-eval
description: 阿里 zvec-grep (zg) 本地语义检索工具已评估为文档型知识库检索缺口的候选——先个人试用（中文模型实测）再谈插件化，尚未拍板
metadata:
  node_type: memory
  type: project
  originSessionId: session_df1d4aad629ab2bb18c685261292af70
---

用户自述缺口：「文档型知识库的检索工具」。2026-10-19 评估了阿里 Zvec 团队开源的 zg（zvec-grep，v0.2.1，Apache-2.0，TS/Node≥22，npm @zvec/zvec-grep），源码已拉到 `/Users/zhaojunkai/Code/open/zvec-grep`。

评估结论（我的分析，用户未拍板）：
- **契合**：MCP 默认只暴露一个 `zvec_grep_search`（语义/BM25/混合/rg 四路由 + RRF 融合），契合其「少工具调用」插件哲学；本地 markdown 结构感知切分（标题章节+面包屑），覆盖 ainmm 知识库/docs/requirements/docs/spec；与 CRG（代码结构）、yuque-personal（云端）、antd_semantic（厂商预建）互补不重叠。
- **三个坑**：①默认模型 potion-code-16m-v2 是代码/英文导向，中文知识库必须换 `potion-multilingual-128m` 或 `qwen3-embedding-0.6b`，且官方评测数字用远程 embedding 跑的、本地小模型不等值——成败变量，需拿真实知识库实测；②PDF/Word/PPT 二进制跳过不支持（路线图项）；③v0.2.1 刚开源，Rust 实现另线开发，schema 可能动。
- **形态裁定（我的建议，待用户认）**：以「全局基础设施」形态接入（npm 全局装 + `zg install`），不走插件分发；好用后再插件化，插件增量=检索选型方法论 skill（何时 Grep/CRG/zg、中文模型约定、索引维护约定）——CRG「基础设施在外、方法论 skill 在插件」同构模式。
- 实用细节：索引嵌入式存 `<root>/.zvec-grep/`；MCP 是 loopback HTTP（127.0.0.1:7999/mcp）客户端无关；模型下载 HF 不通自动 fallback ModelScope（国内友好）；本地模型零凭据，远端 embedding 需显式授权。

关联：知识库装配裁定 [docs/decisions/adr-20261111-knowledge-standard-structure-mandatory.md](../../docs/decisions/adr-20261111-knowledge-standard-structure-mandatory.md)、[[nexusops-plugins-open-items]]。
