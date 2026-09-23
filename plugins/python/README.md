# python 插件

Python 编码规范 skill 集（当前：代码格式化）。跨项目通用、自包含（规则真相源在本插件 reference，不读项目本地 rules）。提炼自 bosssoft-autotest 的格式化工具链实践（black + isort + flake8 + pre-commit，行宽 120 全套配置与门禁）。

## 组成

- **skills/python-formatting**：方法论主文件——一个真相源防工具打架（black 唯一真相源/行宽三处一致/isort profile=black/flake8 冲突规则让路）、四件套职责分工、import 三段排序、命令速查、格式化验证门禁（Gate1）、常见坑 7 条。
- **references/formatting-toolchain.md**：四份配置全文模板（pyproject black+isort 片段 / .flake8 / .pre-commit-config.yaml / .editorconfig），每条 ignore 带理由，版本配套 pin，存量项目首次接入五步。
- **references/formatting-gates.md**：格式化验证门禁命令与通过标准、修复顺序、排障表（打架/漂移/误报/插件漏装）、style 提交标注。

## 为什么没有 lint hook

格式化规则的机械执行者就是 black/isort/flake8 工具本身（AST 级重排，比 grep hook 准），插件不重复造一层 grep 兜底；skill 的价值在「工具不打架的配置纪律 + 门禁化流程 + 排障」。
