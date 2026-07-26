# Memory Index

> nexusops-plugins 仓库记忆索引。记忆存 [`.claude/memory/`](.claude/memory/)，规范见 [.claude/rules/](.claude/rules/)。
> 本仓库后续要从 nexusops 工作区拆出去独立维护，memory/rule 跟仓库走。

## 插件安装与机制
- [git source 安装机制](.claude/memory/plugin-marketplace-git-source-install.md) - git source clone 默认分支、缓存不自动刷新、push 后需重启才拉新 commit；诊断插件没装上三步法

## CRG 工具
- [CRG daemon CLI 陷阱](.claude/memory/crg-daemon-cli-gotchas.md) - daemon status 退出码恒 0、not running 含 running 子串；hook 脚本判断 daemon 必须解析输出内容（grep -qE "^Daemon:\s+running"）

## 插件配置
- [凭据 key 与代码分离](.claude/memory/wechat-notify-key-separation.md) - 凭据放 ~/.claude/.env（WECHAT_WEBHOOK_KEY），脚本 source .env 读，文档用占位符禁写真实值
- [复杂配置 YAML + Python 解析](.claude/memory/config-yaml-python-parsing.md) - 复杂配置用纯 YAML + pyyaml（非 frontmatter、非 bash awk）；awk 解析多行列表缩进坑是前车之鉴
