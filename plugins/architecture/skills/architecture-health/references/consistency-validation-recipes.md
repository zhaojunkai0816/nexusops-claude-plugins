# 一致性校验配方

## 校验规则

| 规则 | 检查 | 失败信号 |
| --- | --- | --- |
| 引用存在 | 产物引用的文件/节点/边存在 | 模块已删除/改名 |
| sourceRefs 可解析 | 证据路径存在 | 断链 |
| 图源语法 | DOT/DSL/Mermaid 可解析 | 语法错误 |
| 节点/边稳定 ID | ID 未无故变化 | diff 噪声 |
| 技术栈一致 | 图说 A，代码是 B | 实现漂移 |
| 边界一致 | 图边界与模块/部署一致 | 边界失效 |
| 所有权一致 | 图 owner 与团队映射一致 | 责任不清 |
| 确定性一致 | 图 ≤ 正文确定性 | 未知被画成确认 |
| 唯一真相源 | 同一事实不多处复制 | 三处各说一套 |

## 机械检查 vs 语义检查

| 类型 | 能证明 | 不能证明 |
| --- | --- | --- |
| 机械（文件/语法/链接） | 产物结构完整 | 架构正确 |
| 语义（对照代码/配置/ADR） | 架构仍成立 | 语法正确 |

两者都要做；机械通过不等于语义正确。

## 检查命令示例

```bash
# 图源清单
find docs/architecture -type f \( -name '*.dot' -o -name '*.dsl' -o -name '*.mmd' \)

# DOT 语法（已装 graphviz）
dot -Tcanon docs/architecture/system-model.dot > /dev/null

# Structurizr DSL（已装 CLI）
structurizr-cli validate -w docs/architecture/workspace.dsl

# 最近代码变更 vs 架构产物
git log --oneline --since='90 days ago' -- src/ services/ | head -20
git log --oneline --since='90 days ago' -- docs/architecture/ | head -20
```

## 报告格式

```text
范围：
对照表：断言 | 证据 | 当前状态 | 建议
过期清单：
无法验证：
一致项：
可重复命令：
```

## 判定

- **一致**：有当前证据支持。
- **过期**：与当前代码/配置/ADR 明确冲突。
- **缺失**：系统有关键结构但产物没有。
- **无法验证**：证据不可得，标待验证，不武断判过期/一致。

## 规则

- 不为了「健康」掩盖未知。
- 同类合并。
- 不擅自改产物。
- 引用项目内文件用相对项目根路径。

## 检查

- [ ] 机械与语义检查都做了。
- [ ] 四态判定清晰。
- [ ] 每条过期项有证据与建议。
- [ ] 给出可重复命令。
