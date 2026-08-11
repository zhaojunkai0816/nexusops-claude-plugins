# pytest 陷阱清单

> api-test-method skill 的踩坑 reference：AI 写 pytest 测试易踩的陷阱。每条 `❌ 错误 → ✅ 正确 → 为什么`。
> 接口测试方法论（AO 四层 / 两层断言 / Allure / DB 断言 / Model / Gate4）详见 `pytest:api-test-method` SKILL 正文与本 skill 其他 references。
> 本文件是跨项目公共陷阱骨架，项目专属陷阱由 `ainmm:init` 探索代码库提取填实到项目 `.claude/rules/known-bad-patterns.md`，不在此。

## 目录 / 包名

### pytest 测试目录禁用连字符
- ❌ `tests/epic-workspace-management/`（连字符）放 `__init__.py` 或建模块级 conftest
- ✅ `tests/epic_workspace_management/`（**下划线**，合法 Python 包名，对应 requirements kebab 名）
- **为什么**：连字符不是合法 Python 包名，pytest 按包导入报 `ModuleNotFoundError`。下划线才能 `__init__.py` + 模块级 conftest。用例组织详见 [pytest-test-structure.md](pytest-test-structure.md)。
