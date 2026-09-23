# 格式化验证门禁（Gate1）

> 格式化是改动后的第一道门（语法/风格门）：代码先格式合规，再谈单测与集成。命令按项目实际包管理器选择形态。

## 命令与通过标准

| 检查 | 命令 | 通过标准 |
| --- | --- | --- |
| black 格式 | `black --check .` | 输出 All done，零 reformat |
| isort 顺序 | `isort --check-only .` | 零错 |
| flake8 风格 | `flake8` | 零输出（行宽 120，含 docstring 检查） |
| pre-commit 全量 | `pre-commit run --all-files` | 全绿（black+isort+flake8+基础卫生） |

poetry 项目全部加 `poetry run` 前缀（如 `poetry run black --check .`）。

## 修复顺序（报红怎么修）

1. 先 `black . && isort .` 自动修——能自动修的不手修。
2. 再跑 `flake8` 看剩余：D 类补/修 docstring，F 类删未用 import 与未用变量、修未定义引用，E/W 类逐条看（多为 black 不管的真实风格问题）。
3. 修完复跑四项确认全绿，再进下一批或提交。

## 何时跑

- **每批代码改完**：`black --check .` + `isort --check-only .` + `flake8`（快，秒级）。
- **提交前**：pre-commit 已 install 则 commit 时自动跑；未 install 先 `pre-commit install`。
- **CI**：`pre-commit run --all-files` 或三项分立命令，作为合入门禁。

## 排障

| 症状 | 根因 | 修法 |
| --- | --- | --- |
| pre-commit 与手动命令互相打架，改完又被改回 | 行宽多处不一致（pre-commit args vs pyproject） | 三处行宽对齐（见 formatting-toolchain.md） |
| isort 与 black 互相改对方输出 | isort 没配 profile=black | `[tool.isort] profile="black"` + pre-commit args 同步 |
| flake8 报 E203/W503 大片 | ignore 没配冲突规则 | .flake8 ignore 加 W503/E203 |
| docstring 误报刷屏（中文项目） | D403/D415/D200 未放宽 | ignore 加三条 |
| CI 格式红、本地绿 | 工具版本漂移 | pre-commit rev pin 死；依赖锁版本 |
| D 类检查像没生效 | flake8-docstrings 漏装 | additional_dependencies 装上，`flake8 --version` 确认插件在列 |

## 提交标注

纯格式改动（不影响功能）用 conventional commits 的 `style` 类型单独提交，与功能改动隔离：

```bash
git commit -m "style(format): 格式化代码"
```
