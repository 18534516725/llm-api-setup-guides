---
title: "LiteLLM 流式工具名只剩后半截？按两层 index 还原调用"
description: "用交错的工具调用片段复现名称丢失，核对 LiteLLM v1.116.0 如何处理分段名称、重复名称及并行调用。"
last_verified: 2026-12-30
---

# LiteLLM 流式工具名只剩后半截？按两层 index 还原调用

工具注册表里有 `lookup_stock`，调用时却只找得到 `stock`。如果同一任务在非流式模式下能成功，先检查每个增量事件里的 `function.name`。名称也可能被切开。只保留最后一个非空值，就会把前缀丢掉。

LiteLLM v1.116.0 的发布记录包含对 `stream_chunk_builder` 的修复。下面用一组模拟数据复算名称合并，不会真正执行工具。

## 把交错的事件分开

在 Chat Completions 的流中，先取 `choices[].index`，再取对应 `delta.tool_calls[].index`。只看内层编号会把两个候选回答中的第一个工具合并。只看外层编号则会混淆同一回答中的并行工具。

假设每对编号在本次回放中始终指向同一次调用。将以下脚本保存为 `names.py`，执行 `python3 names.py`。每一行元组依次表示回答编号、工具编号、名称片段。空值模拟只有参数增量的事件。

```python
from collections import defaultdict

events = [
    (0, 0, "lookup_"),
    (0, 1, "read_cart"),
    (1, 0, "list_"),
    (0, 0, None),
    (0, 0, "stock"),
    (1, 0, "stores"),
    (0, 1, "read_cart"),
]
groups = defaultdict(list)
for choice, call, piece in events:
    if isinstance(piece, str) and piece:
        groups[choice, call].append(piece)

for key, parts in sorted(groups.items()):
    name = parts[0] if all(p == parts[0] for p in parts) else "".join(parts)
    print(key, name)
```

预期得到三行。

```text
(0, 0) lookup_stock
(0, 1) read_cart
(1, 0) list_stores
```

第二个工具连续上报了两次相同的完整名称。如果无条件拼接，结果会变成 `read_cartread_cart`。该版本对整组完全相同的非空片段只保留一份，其他情况按到达顺序拼接。

## 有两种情况需要单独核对

- 如果真正的工具名是 `gogo`，却被切成两段 `go`，上述规则会得到 `go`。仅看这两个片段无法判断是重复还是拆分。用注册表和非流式结果做对照，遇到歧义先暂停分发。
- 若同一对编号出现新调用 ID 且同时携带名称，源码会在旧 ID 已存在且不同的情况下重置名称片段。示例省略了 ID 变更和自定义工具，不能直接替代完整的流解析器。

线上排查时在增量接收、合并完成、工具分发三个位置分别核对名称。第一处已经少了前缀，就先检查事件采集是否完整。第二处正确而第三处出错，再查本地别名映射。共享日志时使用虚构工具名，保留编号和切分方式即可，无需附上用户参数。

## 核对来源与延伸阅读

- [LiteLLM v1.116.0 发布记录](https://github.com/BerriAI/litellm/releases/tag/v1.116.0)
- [工具名分段修复与限制](https://github.com/BerriAI/litellm/pull/58586)
- [该版本流式合并源码](https://github.com/BerriAI/litellm/blob/v1.116.0/litellm/litellm_core_utils/streaming_chunk_builder_utils.py)
- [LiteLLM Proxy 接入教程](litellm-proxy.md) · [教程总目录](../教程总目录.md)
