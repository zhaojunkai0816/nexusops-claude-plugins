# Better Harness Dogfooding 第三轮：执行链路与确定性保障审计

## 执行结论

本轮审计 Command、Script、测试和 CI 之间的实际连接，并检查了与当前基线提交对应的 GitHub Actions 执行记录。

结论：
- 现有六个脚本均有明确消费者或 CI/README 调用方，没有发现可以据此认定的孤立脚本。
- 当前 CI 对 Better Harness 自身的 Python 静态检查和脚本测试真实有效；基线提交对应的工作流成功，20 项单元测试全部通过。
- 发现一处执行契约缺口：`harness-audit` 的验证阶段只有泛化要求，没有把已有验证器与目标类型、适用范围和执行授权连接起来；容易把盘点脚本、专用自检器和外部项目测试混为一谈。
- 已修订 `harness-audit` 和 `harness-optimize` 的验证阶段，明确工具选择、脚本适用范围、CI 证据和授权边界。
- 本轮没有运行新的测试或 CI；下述 CI 成功记录来自基线提交已有的 GitHub Actions 运行。

## 范围与快照

- 仓库：`zhaojunkai0816/nexusops-claude-plugins`
- 分支：`dev`
- 审计基线：`cabf9ee03327b4d8377cc0805decbf537350057f111df39a9553eece1c447d64`
- 覆盖：两个 Command、六个 Script、测试文件、插件 README、插件 manifest、Marketplace 配置、GitHub Actions workflow、当前提交对应的 workflow run/job/log。
- 验证层级：静态读取、CI 运行记录核验。
- 未执行：本地测试、重新触发 CI、Claude Code 宿主测试、Command/Skill/Agent 实际调用。

## 真实 CI 运行证据

- Workflow：`Better Harness 自动验证`
- Run ID：`50786196015`
- Job ID：`156724784103`
- 运行提交：`cabf9ee03327b4d8377cc0805decbf537350057f111df39a9553eece1c447d64`
- Event：push
- Job conclusion：success
- Python：3.12.16
- 运行日志确认以下步骤成功：
  1. 下载指定提交快照；
  2. Python 脚本 compileall；
  3. `validate.py`；
  4. `inspect_harness.py`；
  5. `check_agent.py`；
  6. Hooks 配置扫描步骤；
  7. `unittest discover`。
- 单元测试：20 项，全部通过。

注意：当前 Better Harness 没有 `hooks.json`，所以 Hooks 扫描步骤没有实际配置文件可交给验证器。该步骤成功不等于 Hooks 配置已验证。
CI 日志还显示 `actions/setup-python@v5` 触发 Node.js 20 弃用警告；这是维护提示，不是本轮核心缺陷，未擅自升级 Action 主版本。

## Script 消费者与职责盘点

| Script | 实际消费者/用途 | 判断 |
| --- | --- | --- |
| `inspect_harness.py` | `harness-audit` 插件资产盘点；CI 输出盘点信息；测试覆盖 | 有消费者，保留 |
| `inventory.py` | `harness-audit` 项目级资产盘点；测试覆盖 | 有消费者，保留 |
| `inspect_agent.py` | 被 `check_agent.py` 导入，提供 frontmatter 解析和静态特征 | 内部模块，不是孤立脚本 |
| `check_agent.py` | CI 对 Agent 文件执行静态检查；测试覆盖 | 有消费者，保留 |
| `validate.py` | README 自检入口；CI 验证插件 manifest、Marketplace 和 Markdown 引用；测试覆盖 | 有消费者，保留 |
| `validate_hooks_config.py` | CI 对仓库内实际存在的 `hooks.json` 执行结构检查；测试覆盖 | 有消费者，保留 |

## CI 覆盖情况

| 检查 | 当前覆盖 | 能证明什么 | 不能证明什么 |
| --- | --- | --- | --- |
| Python compileall | 是 | 脚本可编译 | 业务逻辑正确 |
| manifest / Marketplace / frontmatter / Markdown 引用 | 是 | 当前自检器覆盖的静态结构 | 完整 Claude Code schema 合法性及宿主发现 |
| 插件资产盘点 | 是 | 当前目录下资产清单与静态关系候选 | 语义 Owner、真实加载与调用 |
| Agent 静态特征 | 是 | 自检器识别的字段和只读/工具冲突线索 | YAML 全语义、有效权限、宿主预加载和委派 |
| Hooks JSON 结构 | 条件执行 | 存在的 hooks.json 满足自检器定义的结构约束 | 事件支持、宿主 schema、生命周期实际触发 |
| 单元测试 | 是 | 20 个脚本测试用例通过 | Claude Code 插件端到端行为 |
| Claude Code 宿主测试 | 否 | 无 | Command 发现、Skill 加载、Agent 委派、插件安装和 Hook 执行 |

Workflow 路径过滤覆盖插件目录、Marketplace 和 workflow 文件；权限为 `contents: read`。CI 下载提交归档而非 Git checkout，是为适配仓库对象格式。基线运行成功日志确认下载的 SHA 与目标提交一致。

## 发现

### DOGFOOD-03-01：审计验证阶段没有把工具、适用范围与执行授权形成可执行路由

- 优先级：P2
- 位置：`plugins/better-harness/commands/harness-audit.md` 阶段 5；`plugins/better-harness/commands/harness-optimize.md` 阶段 5。
- 证据：Command 原先只要求“按适用性和授权执行”静态检查、单元测试和宿主验证，没有给出已存在脚本的选择规则。现有脚本中，`validate.py` 将 Marketplace source 固定为 `./plugins/better-harness`，它不是通用第三方插件验证器；`inspect_harness.py` 才是通用插件资产盘点脚本；`inventory.py` 是项目资产盘点脚本。
- 根因：脚本的消费者和用途分散在 Command、README、CI，验证阶段没有统一调用契约。
- 影响：执行者可能误用 Better Harness 自检脚本验证外部插件，也可能只完成资产盘点却将其误报为结构验证；测试/CI 授权与执行状态也容易混淆。
- 修复：在两个 Command 中明确插件级与项目级工具路由；明确 `validate.py` 仅适用于 Better Harness 固定 Marketplace 布局；要求记录 CI 对应提交、步骤和执行证据；没有授权时不得擅自执行测试或 CI。

## 正向发现

1. 六个脚本都有明确用途和调用方，没有发现孤立脚本。
2. CI 使用只读仓库权限，当前工作流没有写入仓库或部署步骤。
3. CI 对 PR 和 push 分开选择快照，且实际日志确认本次运行下载的是被审计提交。
4. 测试覆盖资产盘点、Agent frontmatter 基础解析、只读工具冲突、Hooks 结构与 timeout、manifest、Marketplace、Markdown 链接和路径逃逸等场景。
5. 脚本输出明确标注静态检查限制，整体上没有把静态证据冒充宿主行为。

## 本轮实施变更

1. 修改 `plugins/better-harness/commands/harness-audit.md` 阶段 5：补充工具选择、插件/项目适用边界、Better Harness 自检器的固定 Marketplace 限制、CI 证据读取和授权要求。
2. 修改 `plugins/better-harness/commands/harness-optimize.md` 阶段 5：引用审计阶段的验证路由，防止优化流程误用自检器。
3. 新增本报告。

没有新增、删除或拆分任何 Script、Test、Command、Agent、Skill、Hook 或 CI Workflow。

## 验收与限制

- 基线 CI run：VERIFIED（GitHub 记录与日志已读取）。
- 基线 20 项测试：VERIFIED（CI 日志显示全部通过）。
- 本轮 Command 文档修改：静态内容已写入新提交。
- 本轮修改后 CI：未触发/未执行，不得将基线成功误认为新提交测试通过。
- Claude Code 宿主：UNKNOWN。
- Action Node 版本弃用警告：观察到，未处理。

## 下一轮建议

下一轮检查平台契约与运行时边界：Plugin manifest / Marketplace schema、Agent frontmatter 的 YAML 完整性、Skill/Command 发现与加载、Hook 事件字段，以及官方文档与本仓库兼容性说明是否使用同一版本基线。重点分清“自定义静态检查器能验证什么”和“Claude Code 平台真正接受什么”。
