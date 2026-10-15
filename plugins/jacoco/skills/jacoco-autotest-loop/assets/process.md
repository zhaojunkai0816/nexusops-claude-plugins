# autotest-loop · 轮次台账

> 每轮：产物 → analyze/suggest → 补测结论 → commit。只记事实，不写密钥。  
> JSON 快照见 `rounds/`；这里写给人看的结论。

## 模板（复制一节追加）

### YYYY-MM-DD · label=`…`

- **exec / classfiles**：见 `config.yaml`（或本轮覆盖路径）
- **store label**：…
- **Top 缺口**：（类 / 方法 / missed 行概要）
- **本轮动作**：（写了哪些测试 / 判定死代码）
- **diff 验收**：（DELTA / 目标类 MISSED 变化）
- **rounds**：`rounds/YYYY-MM-DD-<label>-analyze.json` …
- **commits**：`<repo> <sha>` …
- **结论**：…
