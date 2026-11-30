---
title: OpenViking 中文教程：上下文数据库、长期记忆与 CLI 入门
description: 通过官方安装向导和 ov CLI 完成资源导入、异步任务检查、目录浏览与检索，理解 L0/L1/L2 以及用户隔离边界。
---

# OpenViking 中文教程：上下文数据库、长期记忆与 CLI 入门

> 最后核验：2026-11-30。安装流程以 OpenViking 当前官方 README 和 CLI 文档为准。
> 本文核对公开资料，未使用真实 Key 执行 Embedding、视觉模型或长期记忆服务。

[← 返回教程总目录](../教程总目录.md)

## 1. 为什么需要上下文数据库

给 Agent 接一个聊天模型，不等于它能够稳定记住项目资料、用户偏好和以前的经验。把所有历史直接塞回提示词，既增加成本，也让信息来源与权限难以管理。

OpenViking 将资源、记忆和技能组织成可浏览的上下文空间，通过 `viking://` URI 访问。它适合需要跨会话检索和管理上下文的应用，不是更换一个模型 Base URL 就自动生效的功能。

### L0、L1、L2 不是三种记忆身份

| 层级 | 含义 | 用途 |
|---|---|---|
| L0 | 摘要 Abstract | 快速判断一个对象是否相关 |
| L1 | 概览 Overview | 理解目录或资源的主要内容 |
| L2 | 完整内容 | 对需要引用的部分进一步阅读 |

这三层描述内容粒度，不能写成“L0 人格、L1 知识、L2 对话”。检索命中摘要，也不代表已经拿到足以支持答案的原文。

## 2. 先选部署模式

| 模式 | 你负责什么 |
|---|---|
| 自建开源服务 | 运行环境、模型配置、认证、存储、备份和升级 |
| 托管服务 | 创建服务实例与用户 Key，核对地区、计费及数据条款 |
| 接入现有服务 | 只配置客户端地址、身份和权限，不重复搭建服务器 |

自建起点需要 uv、Python 3.10+，并准备 Embedding 和视觉语言模型（VLM）。只拥有普通聊天模型不代表满足全部要求；先核对模型能力和调用预算。

## 3. 安装和初始化服务器

```bash
uv --version
python3 --version
uv tool install openviking --upgrade
openviking-server init
```

向导会配置模型并写入 `~/.openviking/ov.conf`。按照实际供应商选择模型和认证方式，不照抄别人的模型 ID。

配置前确认四件事：

1. 工作目录有可写空间，且不是公开网站目录。
2. Key 通过本机向导或受控秘密系统输入，不贴进 GitHub Issue。
3. 先限制为本机访问；需要其他机器连接时，再配置认证与网络策略。
4. 记下服务实际地址和认证状态，不凭默认端口猜测。

保持服务终端运行，在另一个终端检查客户端：

```bash
ov --help
ov config --help
ov status
```

客户端身份配置与服务器模型 Key 不是同一回事。连接失败时先核对客户端目标地址和用户凭证，不要改 Embedding 模型来解决 HTTP 连接错误。

## 4. 导入一个公开资源

先用公开仓库熟悉流程，暂不导入客户合同、聊天历史或公司源码：

```bash
ov add-resource https://github.com/volcengine/OpenViking
```

记下返回的 `task_id`，替换下一条的 `TASK_ID`：

```bash
ov task status TASK_ID
```

等状态变为 `completed` 后继续。异步任务提交成功不等于解析、模型处理和索引都成功了。

```bash
ov ls viking://resources/
ov tree viking://resources/volcengine -L 2
ov find "what is openviking"
ov grep "openviking" --uri viking://resources/volcengine/OpenViking/docs/en
```

这些路径对应官方公开仓库示例；如果你的导入结果采用不同根目录，应使用 `ov ls` 返回的真实 URI，不强行拼接路径。

## 5. 怎样判断检索真正可用

先准备三类问题：明确存在的事实、需要跨章节查找的问题，以及资料中不存在的问题。

记录如下验收表，不需要先写复杂 Agent：

| 检查点 | 通过标准 |
|---|---|
| 导入状态 | completed，且无未处理错误 |
| 可浏览性 | 能从根目录找到对应资源 |
| 命中结果 | 返回 URI 可以定位到相应内容 |
| 证据完整性 | 阅读完整内容后，确实支持答案 |
| 未知问题 | 不把摘要中的相近词编成事实 |
| 删除验证 | 按官方接口移除资源后，旧内容不应继续被当作当前证据 |

不要只评价“回答像不像对的”，应检查实际命中了什么、引用来自哪里、旧资料有没有混入。

## 6. 接入编程 Agent 和长期记忆

官方提供记忆插件及 Python、Go、TypeScript SDK。先让 CLI 读取服务成功，再接插件；否则客户端、插件与数据库三个层面的错误会混在一起。

推荐接入顺序：

1. 使用普通用户 Key，不把 root 管理 Key 交给日常 Agent。
2. 只选择一个测试客户端和测试项目。
3. 不自动导入全量历史，先检查来源与敏感字段。
4. 存一条无敏感信息的测试偏好，再开新会话检查检索。
5. 验证其他用户或项目无法读取这条记忆。
6. 测试修改、遗忘和删除流程，然后再扩大导入量。

记忆系统能够持久化内容，也可能持久化错误。对“以后都这样做”的指令，应保留来源、时间和适用项目，不让文档中的不可信文本升级为操作权限。

## 7. 常见问题

| 现象 | 排查方向 |
|---|---|
| `ov status` 失败 | 服务是否运行、客户端地址和认证是否一致 |
| 导入成功但搜不到 | task 是否完成、检索 URI 和用户命名空间是否正确 |
| 文档能查但记忆不能写 | 是否误用了 root Key、用户身份与记忆权限是否匹配 |
| 换模型后检索异常 | Embedding 维度和旧索引是否兼容；需要时重建索引 |
| Token 费用突然增加 | 导入规模、摘要生成和重复重试，不只看聊天请求 |

生产部署另需核对认证、用户隔离、资源 ACL、持久化目录、恢复流程和开源组件许可证。启用某个权限选项不等于已经验证了跨租户隔离。

## 官方资料

- [项目与当前快速开始](https://github.com/volcengine/OpenViking)
- [服务器快速开始](https://docs.openviking.ai/en/getting-started/03-quickstart-server)
- [CLI 安装和客户端配置](https://docs.openviking.ai/en/getting-started/05-cli-setup)
- [认证指南](https://docs.openviking.ai/en/guides/04-authentication)
- [三层内容组织](https://docs.openviking.ai/en/concepts/03-context-layers)
