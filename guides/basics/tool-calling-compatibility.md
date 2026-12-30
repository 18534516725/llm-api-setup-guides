---
title: Tool Calling 兼容性怎么测：从 schema 到工具结果
description: 验证 AI API 工具调用的 JSON Schema、参数生成、工具结果回传、并发和拒绝行为。
last_verified: 2026-09-21
---

# Tool Calling 兼容性怎么测：从 schema 到工具结果

**直接结论：普通聊天成功不代表 Tool Calling 兼容。至少要验证工具声明、参数 JSON、工具结果和多轮结束状态。**

## 怎样在 NexoToken 验证一次完整的工具往返？

使用只返回固定字符串的本地测试函数，例如 `test_zone()` 返回 `Asia/Shanghai`。选择支持工具的模型，明确要求调用这个函数，不要接入支付或发送消息等有副作用的操作。

- Responses 返回 `function_call` 时，取它的 `call_id`。下一轮将 `function_call_output` 与该 `call_id` 配对，并保留前一轮所需上下文。
- Messages 返回 `tool_use` 时，取其 `id`。下一条用户消息用 `tool_result.tool_use_id` 对应它，保留上一条助手消息。

两种格式都要等参数接收完整后再解析。记录函数实际执行次数、模型是否使用了返回值和最终文本。若只看到工具名，继续查[流式分片与上下文检查](streaming-tools-context-testing.md)。

## 四步测试

1. 注册一个只读工具，参数只包含一个必填字符串。
2. 让模型生成工具调用，严格解析参数 JSON。
3. 把工具结果作为下一轮输入回传。
4. 验证模型最终回答、usage 和结束原因。

逐步增加可选参数、数组、枚举和多个工具。每次失败都记录原始请求结构和服务端返回的公开错误摘要。

## 需要记录的能力

| 能力 | 结果 |
|---|---|
| JSON Schema 校验 | 通过 / 失败 |
| 工具参数完整性 | 通过 / 失败 |
| 工具结果回传 | 通过 / 失败 |
| 并行工具调用 | 未测试 / 通过 / 失败 |
| 流式工具事件 | 未测试 / 通过 / 失败 |

不要因为服务端“接受了 tools 字段”就标记为完整兼容。

## 相关教程

- [兼容 API 上线验收](compatible-api-evaluation.md)
- [Responses API 与 Chat Completions](responses-vs-chat-completions.md)

