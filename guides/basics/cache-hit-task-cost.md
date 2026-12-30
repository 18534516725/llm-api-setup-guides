---
title: "缓存命中率从 90% 提到 95%，Agent 成本能减半吗？"
description: "按 Responses API 的输入、缓存读取、缓存写入和输出分别算账，用一组可复算样本区分未命中量、输入成本与任务总成本。"
last_verified: 2026-12-28
---

# 缓存命中率从 90% 提到 95%，Agent 成本能减半吗？

**输入总量固定时，缓存读取占比从 90% 升到 95%，没有读到缓存的 Token 数量确实减半。** 但命中的部分可能仍然收费，Agent 还会生成输出、调用工具、重试。只看命中比例，算不出完成任务省了多少钱。

## NexoToken 的缓存费用怎样和命中率一起看？

先按同一模型和计价档位分组，对两段时间分别求和。最有用的两列是“每个成功任务的缓存读取量”和“每个成功任务的实扣”。前者上升而后者没有下降时，再看写入、输出和重试费用是否增加。

对照[Claude Code 的缓存账单说明](https://www.nexotoken.net/official/guides/claude-code-cache-cost?ref=github-guide)时，先区分 Messages 与下文的 Responses 用量结构。Messages 的普通输入、缓存创建与读取分别报告，不要再从普通输入扣一遍缓存。价格表未列出的读写单价应保留为未知。

## 先明确分母

这里用的是同一任务所有调用的缓存读取 Token 合计，除以所有调用的输入 Token 合计。如果某个仪表盘统计的是“至少命中一次的请求占比”，就不能直接套这个算法。

例如第一轮输入 100 个 Token，没有命中。第二轮输入 9,900 个，读取了 9,000 个。按请求数是 1 次命中除以 2 次请求，得到 50%。按 Token 数是 9,000 除以 10,000，得到 90%。两种数字都可以正确，却回答了不同的问题。

## 拆开一次任务的成本

按文末 Responses API 缓存文档中分别报告读取和写入的示例，`usage.input_tokens` 已经包含这两类输入。读取数来自 `input_tokens_details.cached_tokens`，写入数来自 `input_tokens_details.cache_write_tokens`。普通输入等于总输入减读取再减写入。字段未上报时先标记未知，不能把它自动填为零。

下面用假设计价单位演示，每千个普通输入计 1，读取计 0.1，写入计 1.25，输出计 4。两组任务各输入 100,000 个 Token、输出 2,000 个，写入明确为零，忽略其他费用。这些数字只为演算，不能用来核对某个平台的实际报价。

| 每个任务 | 90% 命中 | 95% 命中 |
|---|---:|---:|
| 普通输入费用 | 10 | 5 |
| 缓存读取费用 | 9 | 9.5 |
| 输出费用 | 8 | 8 |
| 总费用 | 27 | 22.5 |

输入费用从 19 降到 14.5，降幅约 23.7%。计入输出后，总费用只降了约 16.7%。

## 用 Python 做一次反向检查

保存为 `cost.py`，用 `python3 cost.py` 运行。要求每个计数都是非负整数，读取和写入之和不能超过总输入。

```python
def cost(total, read, write, output):
    counts = (total, read, write, output)
    if any(type(n) is not int or n < 0 for n in counts):
        raise ValueError("unknown or invalid count")
    ordinary = total - read - write
    if ordinary < 0:
        raise ValueError("inconsistent input counts")
    return (ordinary + read * 0.1 + write * 1.25 + output * 4) / 1000

before = cost(100000, 90000, 0, 2000)
after = cost(100000, 95000, 0, 2000)
longer = cost(100000, 95000, 0, 3500)
print(before, after, longer)
print(f"{1 - after / before:.1%}")
```

预期第一行是 `27.0 22.5 28.5`，第二行是 `16.7%`。第三组仍有 95% 的命中率，但多输出了 1,500 个 Token，整项费用反而超过第一组。

实际对照时固定任务集、成功标准、模型和价格版本，按每次调用适用的费率分别计算。写入若有多档有效期，先拆档再计费。把失败尝试、重试和工具费计入整批成本，最后除以成功完成的任务数。成功数为零时单独报告失败，不计算单个成功任务的均价。

## 核对来源与延伸阅读

- [OpenAI Prompt Caching 使用量和成本公式](https://developers.openai.com/api/docs/guides/prompt-caching/)
- [Token 与 Agent 成本核算](token-context-agent-cost.md) · [教程总目录](../教程总目录.md)
