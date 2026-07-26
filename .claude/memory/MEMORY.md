# Memory Index

> nexusops-plugins 仓库记忆索引。记忆存 [`.claude/memory/`](.claude/memory/)，规范见 [.claude/rules/](.claude/rules/)。
> 本仓库后续要从 nexusops 工作区拆出去独立维护，memory/rule 跟仓库走。

## 插件安装与机制
- [git source 安装机制](.claude/memory/plugin-marketplace-git-source-install.md) - git source clone 默认分支、缓存不自动刷新、push 后需重启才拉新 commit；诊断插件没装上三步法

## CRG 工具
- [CRG daemon CLI 陷阱](.claude/memory/crg-daemon-cli-gotchas.md) - daemon status 退出码恒 0、not running 含 running 子串；hook 脚本判断 daemon 必须解析输出内容（grep -qE "^Daemon:\s+running"）

## 插件设计
- [凭据 key 与代码分离](.claude/memory/wechat-notify-key-separation.md) - 凭据放 ~/.claude/ 全局目录不进 git，脚本 env+文件 fallback 读，文档用占位符禁写真实值
- [frontmatter YAML 列表解析](.claude/memory/frontmatter-yaml-list-parsing.md) - 多行列表须匹配缩进 ^[[:space:]]+- ，禁内联数组，禁 ^- 漏缩进行
