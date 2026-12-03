# rounds/

每轮 CLI 输出的 JSON 归档，便于对比「补测前后队列 / 覆盖变化」。

## 命名

```text
YYYY-MM-DD-<label>-analyze.json
YYYY-MM-DD-<label>-suggest.json
YYYY-MM-DD-<label>-diff.json   # 有 before/after 时
```

`<label>` 与 `project.yaml` 分节 `autotest_loop.label`（或本轮 `--label`）一致，勿含 `/`。

## 约定

- `*.json` 默认 gitignore（体积/噪音）。需要团队共享某轮时可强制 `git add -f`。
- 闭环仍以 `coverage.db` 为准，本目录只是快照。
