---
name: gherkin-syntax
description: Gherkin 语法在 pytest-bdd 中的完整支持——Feature/Background/Scenario Outline（多表+tag）/Rule/Datatable/Docstring/多语言。pytest-bdd skill 的 reference。
---

# Gherkin 语法支持（pytest-bdd 实现版）

> pytest-bdd 实现的是 Gherkin 官方规范的**子集 + 若干扩展**。写 feature 文件前过一遍这张能力地图，别按 Cucumber 全集想象。蒸馏自 pytest-bdd 源码（gherkin-official 解析器）与官方文档。

## 结构元素

- **一文件一 Feature**（硬约束，多 Feature 报错）。
- **Feature**：标题 + 3 段式描述（作为…我希望…以便…）——团队约定。
- **Background**：该文件内**所有场景**的公共前置，在每个场景自己的 Given 之前执行。
  - **只允许 Given 步骤**——When/Then 是动作与验证，放 Background 语义冲突（官方明确禁止）。
  - 团队落点：`Given 已用超管建立会话登录` 这类每场景都要的前置提进 Background，省得每个 Scenario 重复写。
- **Scenario / Example 是别名**，功能完全一致（Rule 下常用 `Example:`）。
- **Rule**：Feature 内的场景分组；**Rule 上的 tag 自动下传给组内所有场景/示例表**（过滤时整组筛）。

## 步骤关键字

- `Given` / `When` / `Then`：三种类型，step 定义按类型匹配（除非用通用 `@step` 装饰器）。
- `And` / `But`：继承上一非连接词关键字的类型（`But` 不表达否定语义，只是可读性）。
- `*`（星号）：同 And/But，跟随前一步类型。步骤本身不分 Given/When/Then 时用来去冗余。

## Scenario Outline（参数化场景）

- 步骤里 `<var>` 模板**只在 Scenario Outline 内解析**（普通 Scenario 里的 `<var>` 是字面文本——历史版本曾都解析，已移除）。
- 每行 Examples 生成一个参数化用例，测试 id 为各列值拼接。
- **多 Examples 表**：一个 Outline 可挂多张表（如正向一组、负向一组），**表可打 tag**——按 tag 过滤时只跑对应表：
  ```gherkin
  Scenario Outline: 按状态过滤成员
      Given 已有 <status> 状态的成员
      Then 查询返回 <count> 条
      @positive
      Examples: 有数据
          | status | count |
          | 0      | 3     |
      @negative
      Examples: 无匹配
          | status | count |
          | 9      | 0     |
  ```
  `-m positive` 只跑第一张表（tag→mark 机制）。
- **参数可嵌进 Docstring 和 Datatable**（`<username>` 在表内/文档字符串内同样替换）——复杂配置类场景不用拼字符串。
- **空单元格默认是 `""`**（空串），要 `None` 得在 step 定义配 converters（见 [step-definitions.md](step-definitions.md)）。
- **已移除**（6.0 起，别写）：Feature 级 Examples、竖排 Example 表、Outline 与 pytest `parametrize` 组合。

## Datatable（步骤数据表）

步骤下方缩进表格，step 函数加 `datatable` 参数即得 `list[list[str]]`（含表头行，自己切）：

```gherkin
Given 以下用户已存在:
    | username | email             |
    | alice    | alice@example.com |
    | bob      | bob@example.com   |
```

```python
@given("以下用户已存在:")
def _users_exist(datatable, user_service):
    header, *rows = datatable          # 首行当表头
    for row in rows:
        user_service.create(username=row[0], email=row[1])
```

- 步骤**没有**挂表却声明 `datatable` 参数 → 执行时报错。

## Docstring（步骤多行文本）

`"""` 包裹的多行文本，`docstring` 参数得一整条字符串（`\n` 连接，前导缩进剥离）。适合放 JSON/配置原文：

```gherkin
Then 创建请求的载荷应为:
    """
    {"username": "alice", "gender": 1}
    """
```

- 同样：无 docstring 却声明参数 → 报错。

## tag（→ pytest mark）

- 四个层级可打 tag：**Feature / Rule / Scenario / Examples 表**；`@` 自动剥掉，tag 名即 pytest mark 名。
- 过滤即标准 pytest 表达式：`pytest -m "scenario and smoke"`、`-m "not slow"`。
- **tag 名必须是合法 Python 标识符**（字母/下划线开头），否则 mark 挂不上。
- `--strict-markers` 模式下所有 tag 都要在 pytest 配置 `markers` 注册（团队默认注册 `scenario`/`smoke`）。
- tag→mark 的转换可被 `pytest_bdd_apply_tag` hook 接管（如 `@todo` → skip，见 [hooks-and-reporting.md](hooks-and-reporting.md)）。

## 多语言（`# language:`）

feature 文件首行 `# language: zh-CN` 后可用中文关键字（假如/当/那么/而且/但是/场景/功能/背景/规则/场景大纲/例子）。团队默认**英文关键字 + 中文步骤文本**；要给非技术读者看全中文剧本时可开。

## 注释

`#` 开头行是注释（`# language:` 头是特例）。

## 团队使用边界速览

- 常用：Background、Outline（2~3 组示例）、tag、`And`/`But`。
- 慎用：多 Examples 表（确有正负分组需求才用）、Datatable/Docstring（步骤参数超过 2 个时的可读性方案——更早考虑拆 step）。
- 不用：Rule（feature 粒度已够分组，多一层概念增加心智）、`*` 星号（And 足够）、全中文关键字（与团队存量风格不一致）。
