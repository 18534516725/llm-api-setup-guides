---
title: "OpenClaw 缓存写入量一样，为什么费用估算会差一倍？"
description: "对照 OpenClaw 的 Responses 用量处理源码，用 Python 验证只上报一个缓存有效期时，缺失值和零值怎样影响费用估算。"
last_verified: 2026-12-30
---

# OpenClaw 缓存写入量一样，为什么费用估算会差一倍？

两条 Responses 用量记录都写入 4,000 个 Token，实际都归在 12 小时档。第一条明确写了 30 分钟档为 0，第二条省略这个字段。在 OpenClaw v2026.12.23 的估算逻辑中，这一点差异可能改变估算金额，尤其是请求原本指定了 30 分钟时。

## 先分清三个数字

在一次调用的终态用量记录中，核对以下内容。示例只讨论缓存写入，不包含读取、输出或其他工具费用。

| 要核对的值 | 本例 |
|---|---|
| 客户端归一化后的写入总数 `usage.cacheWrite` | 4,000 |
| `input_tokens_details.cache_write_tokens_details.ttl_30m_tokens` | 缺失或 0 |
| `input_tokens_details.cache_write_tokens_details.ttl_12h_tokens` | 4,000 |

旧版的 `applyResponsesCacheWritePricing` 要求两档都有有效计数，且合计等于写入总数。缺一档时，它会按请求指定的有效期推算。若请求选择短档，就会把本次写入全部按短档估算。

12 月 30 日的修复提交调整了这一步。缺失或为空的档位按零参与核对，仍然要求两档之和与写入总数一致。这个处理只适用于已有总数时的分档检查，不能把缺失的写入总数也补成零。

## 复算同一条记录

假设全部使用短档时，这次写入的基础费用为 10 个计价单位。按该函数的计算方式，长档部分会再加一次对应比例的基础费用。下面用 Python 3 对照两种逻辑，保存为 `ttl.py` 后执行 `python3 ttl.py`。

```python
def estimate(short, long, *, fixed):
    total = 4000
    base = 10
    if fixed:
        short = 0 if short is None else short
        long = 0 if long is None else long
    complete = short is not None and long is not None
    if complete and short + long == total:
        extended = long
    else:
        extended = 0  # 本例请求选择 30 分钟
    return base + base * extended / total

for pair in [(0, 4000), (None, 4000), (None, 3000), (1000, 3000)]:
    print(pair, estimate(*pair, fixed=False), estimate(*pair, fixed=True))
```

| 30 分钟档、12 小时档 | 旧逻辑 | 修复后 |
|---|---:|---:|
| 0、4000 | 20 | 20 |
| 缺失、4000 | 10 | 20 |
| 缺失、3000 | 10 | 10 |
| 1000、3000 | 17.5 | 17.5 |

第三行还差 1,000 个 Token 才能解释全部写入。不要把剩余部分自行归到短档或长档，应标记分项不完整。表里的 10 是请求设置触发的回退估算，无法据此确认最终结算金额。

## 哪些记录值得回查

优先筛选有写入、只返回一档、该档等于写入总数且与请求有效期不同的记录。再检查运行版本是否包含下方修复提交。问题已关闭并不能证明已安装的发行包包含修复。

这里用假设单位复算了源码中的分支，没有读取真实账单，也没有对运行中的服务做计费测试。核对费用时请将客户端估算与相同时间段、相同计费项目的实际账单分开保留，避免把估算变化当成重复扣款。

## 核对来源与延伸阅读

- [OpenClaw 问题 #235902](https://github.com/openclaw/openclaw/issues/235902)
- [v2026.12.23 用量处理逻辑](https://github.com/openclaw/openclaw/blob/v2026.12.23/packages/ai/src/providers/openai-responses-terminal-usage.ts)
- [修复提交与回归样例](https://github.com/openclaw/openclaw/commit/f9fba191ec8c44dd7fe4e6bf48f54fe8a93d621c)
- [OpenClaw 接入教程](openclaw.md) · [教程总目录](../教程总目录.md)
