# Python 格式化工具链配置模板

> 四件套全文模板，新 Python 项目照抄后按需调参，每条配置给「为什么」。
> 版本配套：black 24.4.2 / isort 5.13.2 / flake8 7.0.0 / flake8-docstrings 1.7.0 / flake8-bugbear 24.2.6（py312 项目实测配套；升级要全链路一起升并验证一次输出稳定）。

## pyproject.toml 片段（black + isort）

```toml
[tool.black]
line-length = 120
target-version = ["py312"]

[tool.isort]
# 与 .pre-commit-config.yaml 里 isort 的 --profile=black 保持一致
profile = "black"
line_length = 120
```

- 行宽 120 是行宽三处一致的第一、二处（此处 + pre-commit args），flake8 侧的 `max-line-length` 是第三处声明。
- `target-version` 对齐项目实际 Python 版本，black 据此选择合法语法形态。

## .flake8（全文）

```ini
[flake8]
# ---- 与 black 打架的规则，让路 ----
# E501 行长：black 按 line-length 重排管掉，flake8 再报就是重复+打架
# W503 二元运算符换行位置：与 black 输出冲突，官方要求忽略
# E203 切片冒号前空格：与 black 输出冲突，官方要求忽略
# ---- docstring 放宽（google 约定 + 中文项目误报）----
# D415 首行须以标点结尾：中文 docstring 常不满足
# D200 单行 docstring 格式：放宽格式强求
# D403 首词大写：首词常是英文小写标识符，强查全是误报
ignore =
    E501,
    W503,
    E203,
    D415,
    D200,
    D403

# 行长上限声明（与 black line-length 一致；E501 已 ignore，此处是配置语义声明）
max-line-length = 120

# 排除检查的文件/目录
exclude =
    .git,
    __pycache__,
    *.pyc,
    *.pyo,
    *.egg-info,
    venv,
    .venv

# E/W 风格、F 逻辑错误、D docstring
select = E,W,F,D

# docstring 样式
docstring-convention = google

# 标记为最顶层配置文件，停止向上查找父级配置
root = true
```

- D 类检查依赖 **flake8-docstrings** 插件（pre-commit 的 `additional_dependencies` 里装）；漏装则 D 类静默缺失。
- flake8-bugbear 提供额外 bug 检测；`select` 未含 B 时不启用，要启用加 B 并自行评估误报。

## .pre-commit-config.yaml（全文）

```yaml
repos:
  # ---- 基础卫生（全文件类型）----
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.6.0
    hooks:
      - id: trailing-whitespace    # 去行尾空白
      - id: end-of-file-fixer      # 文件以单个换行结尾
      - id: check-yaml             # YAML 语法
      - id: check-json             # JSON 语法
      - id: check-merge-conflict   # 合并冲突标记
      - id: detect-private-key     # 私钥泄露检测
  # ---- flake8：风格 + docstring + bug 检测 ----
  - repo: https://github.com/pycqa/flake8
    rev: 7.0.0
    hooks:
      - id: flake8
        additional_dependencies:
          - flake8-docstrings==1.7.0
          - flake8-bugbear==24.2.6
  # ---- isort：profile=black + 行宽一致，防打架 ----
  - repo: https://github.com/pycqa/isort
    rev: 5.13.2
    hooks:
      - id: isort
        args:
          - --profile=black
          - --line-length=120
  # ---- black：行宽与 pyproject 一致 ----
  - repo: https://github.com/psf/black
    rev: 24.4.2
    hooks:
      - id: black
        args:
          - --line-length=120
```

- `rev` 一律 pin 死版本，禁 floating；升级全链路一起升。
- 网络受限/内网环境：整仓替换为团队镜像源（如 gitee 上的 fork），`rev` 不变。
- isort/black 的 args 行宽必须与 pyproject、.flake8 一致（行宽三处一致纪律的第三处）。

## .editorconfig（全文）

```ini
root = true

[*]
# 统一字符编码
charset = utf-8
# 统一 LF（Unix）换行符
end_of_line = lf
# 每个文件末尾保留一个换行符
insert_final_newline = true
# 自动删除行尾多余空白（配合 pre-commit trailing-whitespace 双保险）
trim_trailing_whitespace = true

[*.py]
# Python 用 4 空格缩进
indent_style = space
indent_size = 4
```

- 编辑器层先兜一层卫生（行尾空白/末尾换行），与 pre-commit 的 trailing-whitespace/end-of-file-fixer 双保险。

## 首次接入存量项目的顺序

1. 四份配置落仓（pyproject 片段并入 `pyproject.toml`，其余三份独立文件放仓库根）。
2. `pip install pre-commit && pre-commit install`（poetry 项目 `poetry run pre-commit install`）。
3. `pre-commit run --all-files` 一次性修完存量（大 diff 属预期）。
4. 存量修复单独一个 `style(format): 格式化代码` 提交落账，与功能改动隔离。
5. 之后增量改动保持门禁零红。
