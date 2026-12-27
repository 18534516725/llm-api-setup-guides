---
title: "vLLM 首字延迟怎么查？复算 TTFT 的 P99，避免混用秒和毫秒"
description: "用 Python 复算 vLLM v0.36.0 流式压测的首个 token 延迟，区分原始 ttfts 和汇总毫秒值，识别失败请求与小样本带来的误差。"
last_verified: 2026-12-27
---

# vLLM 首字延迟怎么查？复算 TTFT 的 P99，避免混用秒和毫秒

一次流式压测里，四个请求很快开始输出，另一个等了两秒。中位数只有 140 毫秒，P99 却接近两秒。要复查这种偶发卡顿，先确认三件事：**统计的请求是否成功、时间单位是什么、百分位数怎样计算**。

以下对应 vLLM v0.36.0 的 `vllm bench serve` 文本生成压测，假设启用了流式输出、加载了 tokenizer，并且所选指标和百分位包含 TTFT 与 P99。TTFT 记录到首个 token 的时间，不能直接用整段响应结束时间代替。

## 为什么明细和汇总对不上

查看已有结果文件，先找这几个字段。

| 字段 | 含义 | 常见误读 |
|---|---|---|
| `completed`、`failed` | 成功数和失败数 | 只看成功请求的延迟，漏掉失败率 |
| `ttfts` | 按请求保存的原始时间，单位为秒 | 对全部记录直接取分位数 |
| `median_ttft_ms`、`p99_ttft_ms` | 成功样本的汇总值，单位为毫秒 | 再乘一次 1000 |

源码中，计算统计量时先检查 `outputs[i].success`，满足条件才把时间加入列表。保存原始数组时则遍历所有输出。因此，只要存在失败请求，就要先核对样本归属。不要靠删除所有零值来猜测哪一条失败，也不要将缺失的 TTFT 填成零。

如果只有汇总结果，检查原来的保存设置。该版本保存单次结果可用 `--save-result`，保留逐条数据还需要 `--save-detailed`。详细结果可能含生成文本和错误信息，不建议把原文件发到公开工单。

## 用五个成功样本复算 P99

下面是模拟数据，额外放入了一条明确标为失败的记录。布尔标记来自这个例子，不能假定实际结果文件自带同名标记。把代码保存为 `ttft.py` 后运行 `python3 ttft.py`，只需 Python 标准库。

```python
from math import floor, ceil
from statistics import median

samples = [
    (True, 0.10), (True, 0.12), (False, 0.00),
    (True, 0.14), (True, 0.16), (True, 2.00),
]
times = sorted(t for ok, t in samples if ok)
if not times:
    raise SystemExit("no successful samples")

pos = (len(times) - 1) * 0.99
lo, hi = floor(pos), ceil(pos)
p99 = times[lo] + (times[hi] - times[lo]) * (pos - lo)
print("success", len(times), "failed", len(samples) - len(times))
print(f"median {median(times) * 1000:.1f} ms")
print(f"p99 {p99 * 1000:.1f} ms")
```

预期成功 5 条、失败 1 条，中位数 140.0 毫秒，P99 为 1926.4 毫秒。按 NumPy 默认的线性插值，位置是 3.96，从下标 3 的 0.16 秒向下标 4 的 2 秒移动 96%。所以这个 P99 并不对应某一条请求的实际耗时。

## 判断下一轮该看什么

把最后一个成功样本由 2.00 改成 0.18，再运行一次。中位数保持 140.0 毫秒，P99 降为 179.2 毫秒。五个样本足以演示计算过程，却不足以估计线上每一百次会卡几次。

对照真实压测时，固定模型和输出上限，先按输入长度分组，再比较同组不同并发下的成功数、失败数、中位数和 P99。若客户端 P99 变大，继续对齐服务端排队时间和首个 token 时间。没有同批请求的对应记录，无法把延迟归因于网络、排队或模型计算中的某一段。

## 核对来源与延伸阅读

- [vLLM v0.36.0 发布记录](https://github.com/vllm-project/vllm/releases/tag/v0.36.0)
- [压测统计与结果保存源码](https://github.com/vllm-project/vllm/blob/v0.36.0/vllm/benchmarks/serve.py)
- [NumPy 百分位数的线性插值规则](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html)
- [vLLM 前缀缓存对照实验](vllm-prefix-cache.md) · [教程总目录](../教程总目录.md)
