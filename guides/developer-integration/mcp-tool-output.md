---
title: "MCP 工具 structuredContent 与文本兼容测试"
description: "用纯 Python 字典示例验证 MCP 工具返回 structuredContent 与 content 文本是否一致的兼容检查方法，不依赖真实服务。"
last_verified: 2026-12-24
---

# MCP 工具 structuredContent 与文本兼容测试

MCP 规范规定：工具可把结构化数据放在结果的 `structuredContent` 字段中；为向后兼容，服务端 **SHOULD** 同时把同一份 JSON 序列化后的文本放入 `content` 中的 `text` 类型块。本文只讲如何做一项**手工兼容性核验**：拿到一次 `tools/call` 的实际返回后，确认两边数据一致，而不需要启动任何真实服务。

## 先准备期望数据

测试前先定义一个固定的样例数据集，写成纯 Python 字典：

```python
weather_data = {
    "temperature": 22.5,
    "conditions": "Partly cloudy",
    "humidity": 65
}
```

用 `json.dumps` 得到它的序列化文本，这就是 `structuredContent` 应有的"孪生"内容：

```python
import json

serialized = json.dumps(weather_data, ensure_ascii=False)
print(serialized)
```

命令输出示例：

```text
{"temperature": 22.5, "conditions": "Partly cloudy", "humidity": 65}
```

## 观察一次 tools/call 的返回

客户端发起 `tools/call` 后，结果通常形如以下结构（以实际收到的 JSON 为准）：

```python
result = {
    "jsonrpc": "2.0",
    "id": 2,
    "result": {
        "content": [
            {"type": "text", "text": "..."}
        ],
        "structuredContent": {
            "temperature": 22.5,
            "conditions": "Partly cloudy",
            "humidity": 65
        },
        "isError": False
    }
}
```

核验步骤是纯 Python 检查，不触碰网络：

```python
import json

def check_compatible(call_result, expected_data):
    content = call_result.get("result", {}).get("content", [])
    structured = call_result.get("result", {}).get("structuredContent")

    # 1. structuredContent 必须存在且是 JSON 对象
    if not isinstance(structured, dict):
        return "FAIL: missing or non-object structuredContent"

    # 2. content 中必须有 text 块
    texts = [c.get("text", "") for c in content if c.get("type") == "text"]
    if not texts:
        return "FAIL: no text content block for compatibility"

    # 3. 序列化后的 text 必须与 structuredContent 表示同一份数据
    #    用解析比对，避免 key 顺序、空格差异造成误报
    if any(json.loads(t) != structured for t in texts if t.strip()):
        return "FAIL: text content does not match structuredContent"
    return "PASS"
```

调用方式：

```python
print(check_compatible(result, weather_data))
```

## 预期结果与反例

**预期成功**：`PASS`。此时 `content[0]["text"]` 的 JSON 解析结果与 `structuredContent` 字典完全相等——顺序和空白不同也不算问题，因为比对发生在解析后的数据层。

**失败反例一：服务端只返回结构化数据**。若返回中缺少 `content` 数组，或数组中没有 `type` 为 `text` 的项，检查返回 `FAIL: no text content block for compatibility`。旧客户端依赖文本块渲染，可能显示空白或报错。

**失败反例二：两边数据不一致**。例如 `structuredContent` 中 `"humidity": 65`，而 text 块里是 `"humidity": 60`（或条件字段不同），检查返回 `FAIL: text content does not match structuredContent`。这常见于服务端对文本做了人工摘要而非直接序列化。

**排除干扰**：不要比对字符串字面值——`json.dumps` 的 key 顺序、`ensure_ascii`、空格都会让原始文本不同但数据相同。脚本统一用 `json.loads` 后再 `!=` 比较。若 text 块含中文，建议双方都用 `ensure_ascii=False` 的序列化口径，或仅以解析结果为准。

## 下一步

检查失败时，按结果定位：缺文本块说明服务端未实现兼容输出，应补充 `content` 中的 `text` 项；数据不一致则以 `structuredContent` 为权威源，修正文本序列化逻辑使其由同一份数据派生，而不是各写一份。若工具定义了 `outputSchema`，还应额外用该 schema 校验 `structuredContent`，这属于另一层验证，与本文的文本兼容检查相互独立。

核验日期为 2026-12-24。依据公开资料编写，示例为预期结果，未做线上实测。

[官方参考](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)

[相关教程](fastmcp.md) · [教程总目录](../教程总目录.md)
