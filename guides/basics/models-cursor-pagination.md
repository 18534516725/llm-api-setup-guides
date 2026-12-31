---
title: "OpenAI Python SDK 3.77.0 中 Models 页 next_page_info() 返回 None 的排查"
description: "说明 OpenAI Python SDK 3.77.0 同步与异步 Models 分页的兼容行为，并给出使用 httpx.MockTransport 的离线验证脚本。"
last_verified: 2026-12-31
---

# OpenAI Python SDK 3.77.0 中 Models 页 next_page_info() 返回 None 的排查

在 OpenAI Python SDK 3.77.0 中，同步与异步的 Models 分页均已支持游标翻页。但仅针对 Models 页，无参调用 page.next_page_info() 为了保持向后兼容，固定返回 None。因此，即使结果集还有下一页，无参调用结果依然是 None。

## 离线分页验证示例

以下代码使用 openai 3.77.0 与 httpx.MockTransport 模拟 GET /v1/models 两页响应，不发起任何真实网络请求

```python
import httpx
from openai import OpenAI

requests_seen = []

def handler(request: httpx.Request) -> httpx.Response:
    assert request.url.path == "/v1/models"
    assert len(requests_seen) < 2, "unexpected third request"
    requests_seen.append(str(request.url))
    after = request.url.params.get("after")
    if after == "model-1":
        payload = {
            "object": "list",
            "data": [{"id": "model-2", "object": "model", "created": 1700000002, "owned_by": "org"}],
            "has_more": False,
            "first_id": "model-2",
            "last_id": "model-2",
        }
    else:
        payload = {
            "object": "list",
            "data": [{"id": "model-1", "object": "model", "created": 1700000001, "owned_by": "org"}],
            "has_more": True,
            "first_id": "model-1",
            "last_id": "model-1",
        }
    return httpx.Response(200, json=payload)

client = OpenAI(
    api_key = "dummy",
    base_url="https" + "://" + "example.invalid/v1",
    http_client=httpx.Client(transport=httpx.MockTransport(handler)),
)

first_page = client.models.list()
assert first_page.next_page_info() is None
assert first_page.has_next_page() is True
print("next_page_info(include_cursor=True)", first_page.next_page_info(include_cursor=True))

ids = [m.id for m in first_page]
assert ids == ["model-1", "model-2"]
assert len(requests_seen) == 2
print("ids", ids, "request_count", len(requests_seen))
```

预期输出中，first_page.next_page_info() 为 None，has_next_page() 为 True，next_page_info(include_cursor=True) 会返回包含 after 参数的下一页请求信息（仅检查不拉取），自动迭代 first_page 得到 ["model-1", "model-2"]，总请求次数为 2。

## 排错分支与验证边界

* 只拿到第一页时，若代码只读取 first_page.data，则仅包含本页数据。需要完整列表时应直接对分页对象进行迭代，异步对应 async for。
* 误用无参判断结束时，请改用 page.has_next_page() 判断是否还有下一页。若只想检查下一跳参数而不触发请求，显式传入 page.next_page_info(include_cursor=True)。
* 验证边界方面，本脚本依赖 openai 3.77.0 与 httpx.MockTransport 离线运行，未验证线上 API 实际返回的模型字段扩展或服务端分页限流策略。

## 参考与相关链接

* [OpenAI Python SDK v3.77.0 Release](https://github.com/openai/openai-python/releases/tag/v3.77.0)
* [openai-python v3.77.0 models.py](https://github.com/openai/openai-python/blob/v3.77.0/src/openai/resources/models.py)
* [模型 ID 与 404 排查](openai-model-id-404.md)
* [教程总目录](../教程总目录.md)
