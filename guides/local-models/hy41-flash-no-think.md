---
title: "Hy4.1-flash 的 no_think 没生效？检查参数层级和工具重试分支"
description: "对照腾讯 Hy4.1-flash 模型卡和 Jinja 模板，核对 Transformers 与 OpenAI 兼容请求中的 reasoning_effort，离线排查字段缺失、错位和非法值。"
last_verified: 2026-12-27
---

# Hy4.1-flash 的 no_think 没生效？检查参数层级和工具重试分支

腾讯 Hy4.1-flash 的指令模型模板在没有收到 `reasoning_effort` 时默认使用 `high`。如果你明明填了 `no_think`，却只在工具重试时看到行为变化，先分两步查。第一步确认参数有没有传到模板，第二步检查模板是否进入了覆盖该值的分支。

本文以模型仓库提交 `e08355106a4203e212bc512c809912a28d2509ff` 为准。自己部署的服务如果替换过聊天模板，应先对照实际加载的版本。

## 两种调用方式，参数放在不同位置

直接使用模型卡中的 Transformers 处理器时，参数传给 `apply_chat_template`。下面假设已有 `processor` 和 `messages`，只展示模板调用。

```python
inputs = processor.apply_chat_template(
    messages,
    add_generation_prompt=True,
    tokenize=True,
    return_dict=True,
    return_tensors="pt",
    reasoning_effort="no_think",
)
```

使用模型卡示范的 OpenAI Python 客户端时，把下面的字典作为 `client.chat.completions.create` 的 `extra_body` 参数值。它只是扩展参数，调用时仍需传入模型和消息。

```json
{
  "chat_template_kwargs": {
    "reasoning_effort": "no_think"
  }
}
```

在 SDK 代码中检查 `extra_body` 的值，在序列化后的请求体中检查顶层的 `chat_template_kwargs`。不要再手动包一层名为 `extra_body` 的 JSON 对象。兼容服务是否接收并传递该字段，需要单独验证。

## 用四个样本检查字段有没有放错

把以下代码保存为 `check_mode.py`，运行 `python3 check_mode.py`。输入是扩展字典，脚本只检查模型卡示例使用的路径，不发送消息。

```python
def inspect_mode(body):
    options = body.get("chat_template_kwargs", {})
    if not isinstance(options, dict):
        return "invalid container"
    if "reasoning_effort" not in options:
        return "missing"
    value = options["reasoning_effort"]
    return value if value in ("high", "no_think") else "invalid"

assert inspect_mode({"reasoning_effort": "no_think"}) == "missing"
assert inspect_mode({"chat_template_kwargs": {}}) == "missing"
assert inspect_mode({"chat_template_kwargs": {"reasoning_effort": None}}) == "invalid"
assert inspect_mode({"chat_template_kwargs": {"reasoning_effort": "no_think"}}) == "no_think"
print("4 checks passed")
```

第一行的 `missing` 表示指定路径上没有值。第三行的空值与省略字段不同，模板明确拒绝空值。这个版本只接受 `high` 和 `no_think`，不要把其他模型的 `low` 直接搬过来。

## 为什么只在工具重试时出现差异

打开下方模板，搜索 `reasoning_toolcall_retry`。当 `fallback_strategy` 等于这个值时，模板会把 `reasoning_effort` 重新设为 `high`，同时将 `add_generation_prompt` 设为假。即使初始值合法，也可能走到这里。

排查时对照一次普通请求和一次出现问题的重试，记录模板版本、实际传入的模式与是否命中该分支。无需保存用户消息或工具返回内容。只看到回答变长，无法证明服务启用了该分支。以上检查覆盖参数结构和模板逻辑，未运行模型推理。

关于扩展参数的合并方式，可核对 [OpenAI Python SDK v3.76.1 请求构造源码](https://github.com/openai/openai-python/blob/v3.76.1/src/openai/_base_client.py) 中的 `extra_json` 和 `_merge_mappings`。

## 核对来源与延伸阅读

- [Hy4.1-flash 官方模型卡](https://huggingface.co/tencent/Hy4.1-flash/blob/e08355106a4203e212bc512c809912a28d2509ff/README.md)
- [同一提交的聊天模板](https://huggingface.co/tencent/Hy4.1-flash/blob/e08355106a4203e212bc512c809912a28d2509ff/chat_template.jinja)
- [SGLang 部署教程](sglang.md) · [教程总目录](../教程总目录.md)
