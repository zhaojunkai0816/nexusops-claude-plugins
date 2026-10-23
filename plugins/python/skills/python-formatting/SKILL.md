---
name: python-formatting
description: Python 代码格式化规范：black + isort + flake8 + pre-commit 四件套落地（black 唯一真相源防工具打架/行宽三处一致/import 三段排序/docstring 检查与中文放宽/格式化验证门禁）。当用户要「Python 代码格式化、格式检查不过、配置 black、配置 isort、配置 flake8、配置 pre-commit、import 排序、行宽设置、Python 代码风格统一」，或提到 Python 格式化工具链、Python 代码规范时使用。不要用于：pytest 测试方法论与用例设计（归 autotest 插件）、f-string/format 等字符串格式化语义问题、Java/前端等非 Python 格式化、业务逻辑审查。
user-invocable: false
paths:
  - "**/*.py"
---

# python-formatting —— Python 代码格式化四件套

Python 代码格式化统一用 **black + isort + flake8 + pre-commit** 四件套：black 管格式、isort 管 import、flake8 管风格 lint、pre-commit 把三者在提交前自动跑齐。本 skill 给方法论与纪律，配置全文模板在 [`references/formatting-toolchain.md`](references/formatting-toolchain.md)，验证门禁与排障在 [`references/formatting-gates.md`](references/formatting-gates.md)。

## 一、核心原则：一个真相源，工具不打架

**black 是格式化唯一真相源**。isort、flake8 都向 black 对齐，不允许各写各的风格——格式问题以 black 的输出为准，人不在 black 之外手工维护格式。

三条不打架纪律（破了就会「改完又被改回」死循环）：

1. **行宽三处一致**（默认 120）：`pyproject.toml` 的 `[tool.black] line-length`、`[tool.isort] line_length`、`.pre-commit-config.yaml` 里 black/isort 的 `--line-length` 参数。改一处必同步其余，否则手动跑和提交钩子互相打架。
2. **isort 配 `profile = "black"`**：isort 默认风格与 black 冲突，profile 一步对齐，不逐项手调兼容参数。
3. **flake8 给 black 让路**：`ignore` 掉与 black 输出冲突的规则——`E501`（行长，black 按行宽重排管掉）、`W503`（运算符换行位置）与 `E203`（切片冒号前空格，black 官方要求忽略的两条）。flake8 只报 black 不管的部分（F 逻辑类、D docstring 类）。

## 二、四件套职责分工

| 工具 | 职责 | 关键配置 |
| --- | --- | --- |
| **black** | 代码格式化（唯一真相源，只改格式不改语义） | `line-length=120`、`target-version` 对齐项目 Python 版本 |
| **isort** | import 排序 | `profile="black"`、`line_length=120` |
| **flake8** | 风格 lint（只报不改，兜 black 之外的部分） | `select=E,W,F,D`、`docstring-convention=google`、ignore 冲突规则 |
| **pre-commit** | 提交前自动跑全套 + 基础卫生钩子 | trailing-whitespace / end-of-file-fixer / check-yaml / check-json / check-merge-conflict / detect-private-key |
| **.editorconfig** | 编辑器层基础卫生 | utf-8 / lf / 末尾空行 / 去行尾空白 / .py 4 空格缩进 |

分工记法：**格式归 black、顺序归 isort、报错归 flake8、自动跑归 pre-commit**。遇到格式类问题先分清归谁管，再动手。

docstring 检查（flake8-docstrings，google 风格）对中文项目要放宽三条：`D415`（首行须以标点结尾）、`D200`（单行 docstring 格式）、`D403`（首词大写——中文 docstring 首词常是英文小写标识符，强查全是误报）。

## 三、import 三段排序

import 按三段分组，组间空一行。isort 自动执行，人要能看懂它的检查结果：

```python
# 标准库
import os
from typing import List, Optional

# 第三方库
import pytest
from pydantic import BaseModel

# 项目内部
from utils.api_client import APIClient
from models.user_models import UserResponse
```

## 四、命令速查

```bash
# 自动格式化（写完/改完就跑）
black . && isort .

# 检查（门禁/CI 用，只报不改）
black --check .
isort --check-only .
flake8

# pre-commit：首次 install，之后每次 commit 自动跑
pre-commit install
pre-commit run --all-files   # 存量代码全量修一遍

# poetry 项目：以上命令全部加 poetry run 前缀
```

修复顺序：报红了先 `black . && isort .` 自动修，剩下的 flake8 手动修（D 类补 docstring、F 类删未用 import/未用变量），不要手改 black 管的格式。

## 五、格式化验证门禁（Gate1：语法/风格门）

任何 .py 改动，进下一批/提交前先过格式门，红即修，不攒批——攒着改到最后一起验证，定位成本指数级上升：

| 检查 | 命令 | 通过标准 |
| --- | --- | --- |
| black 格式 | `black --check .` | All done（零 reformat） |
| isort 顺序 | `isort --check-only .` | 零错 |
| flake8 风格 | `flake8` | 零错（含 docstring） |
| pre-commit 全量 | `pre-commit run --all-files` | 全绿 |

> 存量脏的项目第一次接四件套：先 `pre-commit run --all-files` 一次性修完存量，单独一个 `style(format)` 提交落账，之后增量改动保持零 reformat。

## 六、常见坑

1. **手工微调格式**（对齐空格、换行）——下次 black 一跑就被冲掉。格式归 black，人不手工调。
2. **行宽只改一处**（只改 pre-commit args 没改 pyproject）——手动跑和提交钩子互相打架，改完又被改回。
3. **isort 漏配 `profile=black`**——isort 与 black 互相改对方输出，pre-commit 反复失败改不完。
4. **中文项目不放宽 D403/D415/D200**——docstring 误报刷屏，掩盖真问题。
5. **新机器/CI 忘 `pre-commit install`**——钩子静默失效；CI 侧用 `pre-commit run --all-files` 兜底。
6. **工具版本漂移**——本地与 CI 的 black 版本不同输出不同。pre-commit 的 `rev` pin 死版本，升级全链路一起升。
7. **flake8-docstrings 漏装**——`select` 里的 D 类检查静默缺失，docstring 全不查。装完 `flake8 --version` 确认插件在列。
