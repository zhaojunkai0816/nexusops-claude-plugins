# bosssoft-pcx-refactor：AC 追溯迁移到 nexusops-rules docs ac

> 2026-11-12 记录。背景：项目现有 `scripts/check_ac_coverage.py` 只判「任一测试引用即覆盖」，层级只打印不判定——UI/E2E 型 AC 被 API 用例引用也算通过；且只识别 `<域>-<NNN>-AC<n>` 形式，`### AC1` 形式的故事静默漏检。
> 已落（本仓侧）：CLI 0.18.0 `nexusops-rules docs ac`（无引用 / 层级缺口 / 缺层级标注三类判定，零配置内置默认）+ 规范补齐（product-design §12 层级标注、agile-dev:qa 层级核对、autotest 用例写全 ID）。
> **前置**：CLI 发布 ≥ 0.18.0 且全局升级（当前全局 0.10.1，未发布）。

## 迁移步骤（在 bosssoft-pcx-refactor 仓执行）

- [ ] **试点层级标注**：选 1–2 个 story，在每条 AC 行补 `层级：API/UI/E2E/UNIT`（可多选、斜杠分隔；R/BR/INV 条目按需标或后续 `--no-require-layer`）。确认标注语法与 `docs ac` 解析一致。
- [ ] **建项目配置** `.claude/nexusops-rules.yaml`（无凭据，随项目提交）：
  ```yaml
  ac:
    requirements:
      - "docs/requirements/**/story-*.md"
    # id_pattern 用默认（<域>-<NNN>-AC|R|BR|INV<n>）即可；项目特殊编号再加
    layers:
      API:
        - "autotest/**/api/**"
      UI:
        - "autotest/**/ui/**"
      E2E:
        - "autotest/**/e2e/**"
        - "autotest/**/*.feature"
      UNIT:
        - "autotest/unit_tests/**"
        - "server/**/src/test/**"
        - "web/test/**"
  ```
  按项目实际目录核对/调整（原脚本口径：`autotest/**/*.py`、`autotest/**/*.feature`、`server/**/src/test/**/*.java`、`web/test/**/*.js`；分层看 `/ui/`、`/e2e/`、`/api/` 路径段）。
- [ ] **全量层级标注**：其余 story 的 AC 逐条补层级；UI/E2E 型 AC 重点核对是否已有对应层测试（缺口即补测试或调整层级声明，不静默放宽）。
- [ ] **基线对齐**：当前 `docs ac --no-require-layer` 结果 91 条标识 / 覆盖 63 / 缺口 28（R/AC 混算）；标注完成后跑默认模式，缺口按「补测试 / 调整声明」逐条处置。
- [ ] **替换门禁**：项目 Gate / CI 的 `python3 scripts/check_ac_coverage.py` 改为 `nexusops-rules docs ac`（先 `--no-require-layer` 灰度，再默认严格）。
- [ ] **退役旧脚本**：删除 `scripts/check_ac_coverage.py` 及引用它的文档/CI 配置。
- [ ] **项目文档**：PREREQUISITES 补 `nexusops-rules ≥ 0.18.0`（`docs ac`）；AGENTS/README 的测试验收段指向新命令。

## 验收

- `nexusops-rules docs ac` 在项目根默认模式 exit 0（或剩余缺口有明确台账/豁免理由）。
- UI/E2E 型 AC 在对应层有测试引用（层级缺口清零）。
- `check_ac_coverage.py` 删除，CI/Gate 全量切 CLI。

## 备注

- 本文件是本仓过程产物（不入库）；执行在项目仓完成，完成后本文件删除。
- 原脚本的 `_layer` 报告能力（AC × 层矩阵）如仍需要，后续可给 `docs ac` 加 `--matrix` 输出，不阻塞迁移。