---
title: "vLLM 结构化输出：choice 枚举约束与 JSON 校验的边界"
description: "区分 vLLM choice 约束在生成阶段封死取值范围与 json/json_schema 只保证格式合法。用 Python 标准库离线复现两者差异，含可运行命令、预期输出和失败分支，适用于已能起 vLLM 服务或仅需离线评估的读者。"
last_verified: 2026-12-24
---

# vLLM 结构化输出：choice 枚举约束与 JSON 校验的边界

场景很常见：让模型只返回三个枚举值之一，比如 `positive`、`negative`、`mixed`。你有两条路——用 vLLM 的 `structured_outputs.choice` 在生成时约束，或者只让模型输出 JSON 再在代码里校验。两者看起来都是"拿到合法结果"，但失败方式完全不同。本文只做这一件事：用离线实验说清楚 choice 到底约束了什么、JSON 校验又只保证什么。

适用环境：已安装 vLLM 并能通过 OpenAI 兼容接口（`http://localhost:8000/v1`）调用任意已加载模型；离线实验只用 Python 标准库，无需模型、无需 GPU。

## 一、先明确两种机制的分工

根据官方结构化输出文档，`choice` 的语义是"输出必定是列表中给出的值之一"，约束发生在解码过程内部；`json` 走 JSON Schema、或 `response_format` 走 `json_schema`，同样是解码期约束，但只约束 JSON 结构和字段类型。如果你选择完全不加约束、只在拿到结果后用 `json.loads` + 自己写检查，这属于应用层校验，约束力更弱。

关键差异在于约束发生的时刻：

- `choice`：词表级约束，模型在生成阶段就不可能产出枚举外的 token。
- JSON Schema：结构级约束，保证字段存在、类型正确、枚举字段（如果 schema 里写了 `enum`）也受约束。
- 事后 `json.loads` 校验：只在拿到完整字符串后判断，模型已生成完毕，浪费的 token 和延迟已经付出去了。

注意一个容易被忽略的点：JSON Schema 中的 `enum` 字段在解码期就能被约束，但你如果用 Pydantic `Enum` 导出 schema，它是否被下游约束依赖 vLLM 后端对该关键字的支持；而 `choice` 是独立的顶层参数，不走 schema。

## 二、离线最小实验：区分根因

下面的脚本模拟三种情形，全部用标准库，不需要任何服务：

```python
import json

ENUM = ["positive", "negative", "mixed"]

# 情形一：模拟 choice 约束的输出，模型只能给出枚举值
constrained = '{"sentiment": "positive"}'

# 情形二：模型自由生成的 JSON，枚举值不合法
bad_json = '{"sentiment": "mostly positive"}'

# 情形三：模型输出了非 JSON 文本（模拟加了前缀说明）
not_json = 'Here is the result: {"sentiment": "positive"}'

def parse_and_check(raw: str, name: str) -> None:
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"{name}: JSON 解析失败 -> {e}")
        return
    if "sentiment" not in obj:
        print(f"{name}: 缺少字段 sentiment -> {obj}")
        return
    if obj["sentiment"] not in ENUM:
        print(f"{name}: 枚举非法 -> {obj['sentiment']!r}")
        return
    print(f"{name}: 通过 -> {obj}")

parse_and_check(constrained, "choice-约束")
parse_and_check(bad_json, "json-schema-enum")
parse_and_check(not_json, "自由文本")
```

运行 `python3 -I check_structured.py`，预期输出：

```text
choice-约束: 通过 -> {'sentiment': 'positive'}
json-schema-enum: 枚举非法 -> 'mostly positive'
自由文本: JSON 解析失败 -> Expecting value: line 1 column 1 (char 0)
```

读这三行就能区分三类根因：

1. `json.loads` 失败：模型输出了 JSON 之外的内容（前缀、markdown 围栏、解释文字）。这是格式问题，重试或改 prompt。
2. 解析成功但字段缺失或类型错：JSON 结构不满足约定。若你本该用 `response_format` 的 `json_schema`，说明约束没生效或没传对参数。
3. 解析成功、结构正确，但枚举值非法：这是 `json.loads` 的能力边界——它只保证是合法 JSON，不知道 `sentiment` 的业务取值范围。需要你自己写 `in ENUM` 这类检查，或改用 `choice` / schema `enum` 把约束下沉到解码期。

注意区分"约束"和"校验"：`json.loads` 是校验，不是约束。它不能阻止模型生成，只能在生成完后拒绝。要在生成阶段封死取值，必须用 `choice` 参数或 schema 里的 `enum`。

## 三、服务端的对应做法

在 OpenAI 兼容接口上，纯枚举选择用 `extra_body` 传 `structured_outputs.choice`；JSON 结构用 `response_format` 的 `json_schema`。两者可以分开验证：先发一个 `choice` 请求确认只返回枚举值，再发一个故意违反 schema 的请求（比如要求字符串字段返回数字）观察是否被约束层拦截而非返回非法 JSON。

失败分支和还原：如果服务端报错"unsupported structured outputs parameter"，检查你用的旧版字段名——v0.12.0 之前的 `guided_json`、`guided_choice` 等字段已被移除，应改用 `structured_outputs` 包裹；lm-format-enforcer 后端在 v0.35.0 已移除，`--structured-outputs-config.backend` 应改为 `auto`、`xgrammar` 或 `guidance`。本地实验不涉及这些，服务端验证失败时按此对照版本号排查。

## 四、边界

本文未实测任何具体 vLLM 版本的服务端行为，choice/JSON Schema 的约束强度以官方文档描述为准；后端差异（xgrammar 与 guidance 对同一 schema 的支持面）未覆盖。离线脚本仅演示校验逻辑，不代表模型实际输出分布。

最后核验日期：2026-12-24。未实测范围：vLLM 服务端各版本行为、具体模型输出质量。

来源：
- <https://docs.vllm.ai/en/latest/features/structured_outputs/>
- <https://github.com/vllm-project/vllm>

相关教程：[vLLM 离线推理参数速查](vllm.md)、[教程总目录](../教程总目录.md)
