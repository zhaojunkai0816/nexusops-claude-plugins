# 旧观测脚手架清理（≤0.10 项目）

> SKILL.md 步骤 10 读本文件：仅清理旧版项目级观测脚手架。采集已由插件级 hook 接管，台账落全局 `~/.nexusops/observation/`（不进 git）；本 skill 不往项目装任何观测脚手架。

1. 读项目 `.claude/settings.json`（无则零动作）。
2. 扫 `hooks` 键里 command 段的 `.claude/observation/scripts/obs-capture.sh` 旧条目。
3. 列出并说明「插件级 hook 已接管采集，项目级条目留着会双采重复计数」，确认后 python3 移除。
   - python3 读现有 → 删观测条目 → 保留其余 → 写回。
   - `json.loads` round-trip 校验，失败还原不落盘。
4. 旧版 `.claude/observation/` 目录不删不动，提示用户可自行归档或删除。
5. 全新项目零动作，输出说明「观测已由插件 hook 采集到全局 `~/.nexusops/observation/`」。

> settings.json 的 hooks 条目必须是 `{"matcher", "hooks": […]}` 嵌套结构。
> 扁平旧格式（`"hook"` 单数键）会让整个 settings.json 解析失败连累 permissions，检测到先修复为嵌套再移除（用户确认后改）。
> 采集架构与台账格式见 `ainmm:ainmm-observation` 与 `nexusops-observability`（CLI 仓 `@nexusops/plugins-observability`）。

完成判据：无旧条目或已确认清理；输出说明采集现状。
