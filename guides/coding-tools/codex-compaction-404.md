---
title: "Codex 长对话压缩时报 404，怎样区分路径错误和历史项缺失？"
description: "用模拟日志区分 Codex 首次请求失败、独立压缩调用失败和服务端自动压缩，核对 Responses API 路径并保留排障证据。"
last_verified: 2026-12-29
---

# Codex 长对话压缩时报 404，怎样区分路径错误和历史项缺失？

如果同一个地址能正常对话十几轮，直到界面提示正在压缩上下文才报 404，先记下**哪一步失败**。正常生成和独立压缩可能使用不同的请求路径。同样的状态码，也可能指向某个找不到的历史项。此时直接改全局 Base URL，容易把原本能用的新会话也改坏。

2026 年 12 月 29 日，Codex 社区问题 #71467 报告了同一对话在远程压缩时反复遇到 404，错误多次指向同一个推理项。报告者后续查看的公开源码与实际桌面构建不同。下文用它说明要收集哪些证据，尚未在该构建上复现，也没有确认统一的修复方案。

## 从已有记录中取三行

优先找同一环境下的新会话首条请求、旧会话最后一次成功请求和紧接着的失败请求。只保留阶段、方法、去掉查询参数的路径和状态码。以下为模拟记录，路径采用官方 Responses API 的形式。

```text
new     POST /v1/responses          200
old     POST /v1/responses          200
compact POST /v1/responses/compact  404
```

这组记录能说明普通请求成功过，独立压缩调用失败。它还不能证明压缩路径一定不存在。下一步看已有错误分类是否明确提到了某一项，并与服务支持的接口清单对照。

| 观察结果 | 优先核对 |
|---|---|
| 新会话首次调用就出现 404 | 检查最终路径有没有重复版本段、接口类型是否匹配，以及错误是否明确指出模型不存在 |
| 普通请求成功，多个会话的独立压缩调用都失败 | 核对服务是否实现独立压缩、请求方法是否正确、代理是否转发了完整路径 |
| 仅某条旧会话反复报告同一项找不到 | 保留原会话，私下核对引用项在失败前是否已有缺失，记录客户端版本和发生时间 |
| 日志里没有单独的压缩请求 | 先确认是否使用服务端自动压缩，或日志是否覆盖了对应阶段 |

## 判断是不是路径拼接丢了版本段

下面用 Python 3 标准库演示 URL 合并规则。保存为 `paths.py`，执行 `python3 paths.py`。保留域名仅作字符串示例，代码不会发送请求。

```python
from urllib.parse import urljoin, urlsplit

base = "https://example.org/v1/"
for suffix in ("responses/compact", "/responses/compact", "v1/responses/compact"):
    print(urlsplit(urljoin(base, suffix)).path)
```

结果依次是 `/v1/responses/compact`、`/responses/compact`、`/v1/v1/responses/compact`。第二行以斜杠开头，会从站点根路径解析。第三行重复附加了版本段。这是 Python 的拼接示例，不能推断 Codex 内部用了同一函数。判断实际问题要看最终请求路径。

## 不要把两种压缩方式混在一起

官方独立接口使用 `POST /v1/responses/compact`。若采用服务端自动压缩，普通生成请求达到配置阈值后即可触发压缩，无需再发送单独的请求。不要因为日志里少了一行就手动补发旧对话。

提交问题时附上客户端版本、时区、是否仅旧会话受影响和脱敏后的对照表。用本地代号表示两次是否指向同一项，避免贴出真实标识、完整请求头、压缩内容或聊天记录。

## 核对来源与延伸阅读

- [Codex 社区问题 #71467](https://github.com/openai/codex/issues/71467)
- [Responses 上下文压缩指南](https://developers.openai.com/api/docs/guides/compaction/)
- [独立压缩接口参考](https://developers.openai.com/api/reference/resources/responses/methods/compact/)
- [Codex CLI 安装与配置](codex-cli.md) · [教程总目录](../教程总目录.md)
