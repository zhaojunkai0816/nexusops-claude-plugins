# Gherkin 语法支持（pytest-bdd 实现版）

> pytest-bdd 实现的是 Gherkin 官方规范的子集加若干扩展，写 feature 前按这张能力地图对齐，别按 Cucumber 全集想象。

## 结构元素

- 一文件一 Feature（硬约束，多 Feature 报错）。
- Feature 标题加 3 段式描述（作为…我希望…以便…），团队约定。
- Background 只允许 Given 步骤（When/Then 是动作与验证，放 Background 官方禁止）。
  - 团队落点：`Given 已用超管建立会话登录` 这类每场景都要的前置提进 Background，免得每个 Scenario 重复写。
- Scenario 与 Example 是别名，功能一致（Rule 下常用 `Example:`）。
- Rule 是 Feature 内的场景分组，其 tag 自动下传组内场景与示例表（团队不用，见文末速览）。

## 步骤关键字

- `Given`/`When`/`Then` 的 step 定义按类型匹配，`And`/`But`/`*` 跟随前一步类型（`But` 无否定语义）。

## Scenario Outline（参数化场景）

- `<var>` 模板只在 Scenario Outline 内解析，普通 Scenario 里是字面文本。
- 每行 Examples 生成一个参数化用例（底层即 pytest parametrize，id 为各列值拼接）。
- 参数可嵌进 Docstring 与 Datatable，表内/文档字符串内同样替换，复杂配置类场景不用拼字符串。
- 空单元格默认是 `""`，要 `None` 得在 step 定义配 converters（见 [step-definitions.md](step-definitions.md)）。
- 多 Examples 表可各自打 tag，按 tag 过滤时只跑对应表（tag→mark 机制）。
- 已移除（6.0 起，别写）：Feature 级 Examples、竖排 Example 表、Outline 与 pytest `parametrize` 组合。

## Datatable（步骤数据表）

步骤下方缩进表格，step 函数加 `datatable` 参数即得 `list[list[str]]`（含表头行，自己切）：

```gherkin
Given 以下用户已存在:
    | username | email             |
    | alice    | alice@example.com |
```

```python
@given("以下用户已存在:")
def _users_exist(datatable, user_service):
    header, *rows = datatable          # 首行当表头
    for row in rows:
        user_service.create(username=row[0], email=row[1])
```

- 步骤没有挂表却声明 `datatable` 参数 → 执行时报错。

## Docstring（步骤多行文本）

`"""` 包裹的多行文本，`docstring` 参数得一整条字符串（`\n` 连接，前导缩进剥离），适合放 JSON/配置原文：

```gherkin
Then 创建请求的载荷应为:
    """
    {"username": "alice", "gender": 1}
    """
```

- 同样：无 docstring 却声明参数 → 报错。

## tag（→ pytest mark）

- Feature/Rule/Scenario/Examples 表四个层级可打 tag，`@` 自动剥掉，tag 名即 pytest mark 名。
- 过滤即标准 pytest 表达式：`pytest -m "scenario and smoke"`、`-m "not slow"`。
- tag 名必须是合法 Python 标识符（字母/下划线开头），否则 mark 挂不上。
- `--strict-markers` 模式下所有 tag 都要在 pytest 配置 `markers` 注册（团队默认注册 `scenario`/`smoke`）。
- tag→mark 的转换可被 `pytest_bdd_apply_tag` hook 接管（如 `@todo` → skip，见 [hooks-and-reporting.md](hooks-and-reporting.md)）。

## 多语言（`# language:`）

feature 首行 `# language: zh-CN` 后可用中文关键字（假如/当/那么/场景/功能/背景等）。团队默认英文关键字加中文步骤文本，给非技术读者看全中文剧本时才开。

## 注释

`#` 开头行是注释（`# language:` 头是特例）。

- 需求追踪：场景上方注释行写规范 ID `# ORDER-003-AC5`（canonical，grep 直接命中），按需求过滤另加合法 tag `@ORDER_003_AC5`（tag 不能含 `-`/`.`）。注释是追溯锚，tag 是过滤手段，两者并存。

## 团队使用边界速览

- 常用：Background、Outline（2~3 组示例）、tag、`And`/`But`。
- 慎用：多 Examples 表（确有正负分组需求才用）、Datatable/Docstring（步骤参数超过 2 个时先考虑拆 step）。
- 不用：Rule（feature 粒度已够分组）、`*` 星号（And 足够）、全中文关键字（与团队存量风格不一致）。
