---
title: AG-UI 1.0 中文教程：Agent 事件流、工具进度与前端接入
description: 理解 AG-UI 与 MCP、A2A 的分工，用无模型费用的事件示例检查文本流、工具调用、状态和结束语义，再接入真实后端。
---

# AG-UI 1.0 中文教程：Agent 事件流、工具进度与前端接入

> 最后核验：2026-11-30。AG-UI 1.0 已有正式版本化规范；SDK 包版本号不等于协议版本号。
> 本文提供协议学习与本地事件演练，未宣称完成任意框架、SDK 和模型组合的端到端兼容测试。

[← 返回教程总目录](../教程总目录.md)

## 1. AG-UI 为什么不只是 SSE

SSE 能传输事件，但不规定“文本开始”“工具参数片段”“状态更新”和“任务结束”分别是什么意思。AG-UI 为 Agent 与用户界面之间定义这些交互语义。

| 协议或机制 | 主要解决的问题 |
|---|---|
| AG-UI | Agent 的执行过程怎样呈现在用户界面 |
| MCP | Agent 怎样连接工具和上下文服务 |
| A2A | 不同 Agent 服务之间怎样协作 |
| SSE | 服务器怎样向客户端持续传输事件 |

一个应用可以同时使用它们。给接口加上 `text/event-stream` 不会自动变成 AG-UI 兼容实现。

## 2. 先理解最小生命周期

一次简单文本运行通常需要：

```text
RUN_STARTED
  TEXT_MESSAGE_START
  TEXT_MESSAGE_CONTENT ...
  TEXT_MESSAGE_END
RUN_FINISHED
```

`threadId` 用来关联会话，`runId` 关联一次运行，`messageId` 关联文本消息。前端应以 ID 合并事件，不能每收到一个片段就新建一条聊天消息。

工具调用也不是一段普通文本。工具名、调用 ID、参数片段和结果需要按对应事件关联。工具参数分片可能不是完整 JSON，应先拼接，再在适当边界解析。

状态事件适合传递结构化应用状态；不要把工具的原始错误、后台凭证或调试日志直接作为公共状态发送。

## 3. 不调用模型，先准备一份演练事件

下面是**用于理解顺序的简化事件 fixture**，不是替代完整 1.0 Schema 的生产报文；正式接入要由匹配的 SDK 生成并校验版本声明、结束 outcome 等字段。

```json
[
  {"type":"RUN_STARTED","threadId":"demo-thread","runId":"demo-run"},
  {"type":"TEXT_MESSAGE_START","messageId":"answer-1","role":"assistant"},
  {"type":"TEXT_MESSAGE_CONTENT","messageId":"answer-1","delta":"你好，"},
  {"type":"TEXT_MESSAGE_CONTENT","messageId":"answer-1","delta":"这是本地事件测试。"},
  {"type":"TEXT_MESSAGE_END","messageId":"answer-1"},
  {"type":"RUN_FINISHED","threadId":"demo-thread","runId":"demo-run"}
]
```

保存为 `events.json`，再用标准库检查基本关联。保存为 `check_events.py`：

```python
import json
from pathlib import Path

events = json.loads(Path("events.json").read_text(encoding="utf-8"))
assert events[0]["type"] == "RUN_STARTED"
assert events[-1]["type"] == "RUN_FINISHED"
assert events[0]["runId"] == events[-1]["runId"]

opened = set()
text = {}
for event in events:
    kind = event["type"]
    if kind == "TEXT_MESSAGE_START":
        mid = event["messageId"]
        assert mid not in opened
        opened.add(mid)
        text[mid] = ""
    elif kind == "TEXT_MESSAGE_CONTENT":
        mid = event["messageId"]
        assert mid in opened
        text[mid] += event["delta"]
    elif kind == "TEXT_MESSAGE_END":
        opened.remove(event["messageId"])
assert not opened
print(text["answer-1"])
```

```bash
python3 check_events.py
```

这个脚本只检查教学 fixture 的一小部分顺序规则，不是 AG-UI 合规测试器。它的价值是先排除你自己的消息拼接错误，再接 SDK、HTTP 和模型。

## 4. 接入真实前后端的顺序

1. 在官方集成列表中选择与你的 Agent 框架匹配的适配器。
2. 固定前后端 SDK 版本，将协议版本与 npm/PyPI 包版本分别记录。
3. 后端先用固定回复输出合法事件，不接模型。
4. 使用官方客户端或编码器消费和生成事件，不手写不完整的生产 JSON。
5. 验证纯文本，再增加工具调用和状态同步。
6. 最后接入真实模型、认证、取消、错误和恢复流程。

后端模型 Key 必须留在服务器。浏览器接入 AG-UI 所需的应用会话认证，不应直接使用供应商 Key。

## 5. 1.0 迁移要注意什么

官方迁移文档以 Schema 作为类型来源，旧事件不应继续当作新规范扩展。例如旧的 `THINKING_*` 事件已退出 1.0 协议，生产者应按迁移指南使用 `REASONING_*`，不能假设所有消费端都有旧流兼容层。

推理事件也不意味着应向用户暴露模型隐藏思维。只发送供应商和产品允许公开的摘要或内容，内部调试数据与用户界面采用不同通道。

结束不总等于成功。正常完成、错误、取消或等待用户确认，应使用当前协议与 SDK 定义的相应状态，不能全部渲染成“完成”。

## 6. 流式接口验收清单

| 测试 | 预期 |
|---|---|
| 中文字符分片 | 不出现乱码或重复字符 |
| 两条消息交错 | 按 messageId 归并，不串内容 |
| 工具参数分片 | 完整收齐后正确解析，不执行半成品参数 |
| 用户取消 | 后端与 UI 状态一致，不继续悄悄执行高风险动作 |
| 网络断开 | 明确提示中断，不显示假完成 |
| 旧版本客户端 | 按版本协商或兼容策略处理，不静默吞事件 |
| 恶意文本 | 作为文本显示，不能注入 HTML 或脚本 |

代理层不要任意缓冲整个事件流。生产验收应通过公网 TLS 和真实反向代理路径测试，不能只看 localhost 的即时输出。

## 官方资料

- [AG-UI 项目](https://github.com/ag-ui-protocol/ag-ui)
- [1.0 规范](https://docs.ag-ui.com/spec/1.0)
- [1.0 迁移指南](https://github.com/ag-ui-protocol/ag-ui/blob/main/docs/migrating-to-1-0.mdx)
- [弃用与兼容说明](https://github.com/ag-ui-protocol/ag-ui/blob/main/DEPRECATIONS.md)

相关教程：[A2A](../basics/a2a-protocol.md) · [MCP 入门](../basics/mcp-basics-security.md) · [SSE 排错](../basics/sse-streaming-debug.md)
