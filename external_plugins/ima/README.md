# ima

腾讯 IMA 官方知识库与笔记 skill，内容取自 ima.qq.com 发布的 `ima-skills-1.1.10.zip`，已按 Claude Code skill 目录规范重组。

## 目录结构

```
skills/ima-skill/
├── SKILL.md                 # 唯一入口：全局规则、模块决策、凭证、API 调用模板
├── references/
│   ├── notes.md             # 笔记模块流程
│   ├── knowledge-base.md    # 知识库模块流程
│   ├── notes-api.md         # 笔记接口字段
│   └── knowledge-base-api.md# 知识库接口字段
└── scripts/                 # ima_api、图片处理、上传预检与 COS 上传
```

## 它是什么

一个 skill 覆盖两块能力：

| 模块           | 能力                                                 |
| -------------- | ---------------------------------------------------- |
| notes          | 搜索、浏览、读取、新建、追加笔记，插入图片           |
| knowledge-base | 上传文件、添加网页、关联笔记到知识库，搜索与读取原文 |

主入口 [skills/ima-skill/SKILL.md](skills/ima-skill/SKILL.md) 先读模块决策表，再按意图加载 `references/notes.md` 或 `references/knowledge-base.md`。

## 凭证配置

1. 打开 https://ima.qq.com/agent-interface 获取 Client ID 与 API Key。
2. 写入全局配置目录：

```bash
mkdir -p ~/.nexusops/ima
printf '%s' '<CLIENT_ID>' > ~/.nexusops/ima/client_id
printf '%s' '<API_KEY>' > ~/.nexusops/ima/api_key
chmod 700 ~/.nexusops/ima
chmod 600 ~/.nexusops/ima/client_id ~/.nexusops/ima/api_key
```

skill 脚本优先读 `IMA_OPENAPI_CLIENTID` / `IMA_OPENAPI_APIKEY` 环境变量，其次读 `~/.nexusops/ima/`，再回退到旧路径 `~/.config/ima/`。凭证只发往 ima.qq.com；文件上传另用接口返回的临时 COS 凭证，不发往其他目的地。

## 怎么用

安装并启用：

```bash
claude plugin install ima@nexusops-plugins --scope user
```

启用后，Claude 在用户提到知识库、笔记、备忘录、文件上传、网页收藏等意图时自动加载；也可显式 `/ima:ima-skill` 调。

## 与其他插件的分工

- 本插件管个人 IMA 知识库与笔记的读写。
- 项目级文档沉淀与知识库治理归 `harness` 系列 skill。
- 日常检索项目代码与文档不回写 IMA，除非用户明确要求。
