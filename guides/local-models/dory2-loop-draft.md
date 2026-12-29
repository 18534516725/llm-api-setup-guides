---
title: "Dory2.0 从四轮改成一轮，为什么要一起检查 draft_loops？"
description: "对照 NVIDIA Dory2.0 4B BF16 模型卡，离线检查循环次数、自推测解码和 KV 缓存配置，避免把实验分支参数直接用在普通 vLLM 环境。"
last_verified: 2026-12-29
---

# Dory2.0 从四轮改成一轮，为什么要一起检查 draft_loops？

把 NVIDIA Dory2.0 的 `n_recurrent_loops` 从 4 改成 1，如果仍保留示例中的 `draft_loops: 1`，两者会相等。模型卡要求启用 `loop_draft` 时，**草稿轮数必须严格小于验证轮数**。要测一轮基线，可以先移除整项 `--speculative-config`。

这里核对的是 Dory2.0 4B BF16 模型卡所引用的 vLLM 开发分支。核验时支持该模型的合并请求仍处于开放状态。先确认本地构建包含对应实现，再考虑调整参数。下文没有在 GPU 上启动推理服务。

## 先把两段配置放在一起

模型卡示例把循环次数放在 `--hf-overrides` 中，把草稿策略放在 `--speculative-config` 中。两者使用同一个检查点。草稿阶段用较少轮数生成候选，再按请求的轮数验证。

| 验证轮数 | 草稿轮数 | 怎么解释 |
|---:|---:|---|
| 4 | 1 | 模型卡启动示例中的组合 |
| 2 | 1 | 满足轮数关系，适合加入对照组 |
| 1 | 1 | 两者相等，不满足约束 |
| 1 | 关闭推测解码 | 可作为单轮基线 |

`num_speculative_tokens` 控制草稿 Token 数量。把它从 3 改成 1，仍然无法解决轮数相等的问题。

## 在加载权重前检查

保存为 `check_loops.py`，执行 `python3 check_loops.py`。下面只检查模型卡中这一种方法和正整数轮数，不会访问网络。用 `None` 表示实际启动命令中省略了整项推测配置。

```python
def check(overrides, spec):
    loops = overrides["n_recurrent_loops"]
    if type(loops) is not int or loops < 1:
        return "check loop count"
    if spec is None:
        return "speculation off"
    if spec.get("method") != "loop_draft":
        return "other method"
    draft = spec.get("draft_loops")
    if type(draft) is not int or not 1 <= draft < loops:
        return "check draft_loops"
    return "loop counts OK"

spec = {"method": "loop_draft", "num_speculative_tokens": 3, "draft_loops": 1}
for n in (4, 2, 1):
    print(n, check({"n_recurrent_loops": n}, spec))
print(1, check({"n_recurrent_loops": 1}, None))
```

前两行应显示 `loop counts OK`，第三行提示检查 `draft_loops`，最后一行显示 `speculation off`。这仅说明数字关系，无法验证运行库是否认识这些字段。

## 怎么做公平的速度对照

先关闭推测解码，用相同的输入集、输出上限和并发分别测一轮、两轮。然后固定两轮，只改变是否开启草稿。分别记录完成时间、实际输出长度和任务通过率，避免把输出缩短当成解码提速。

同时固定 `recurrent_kv_cache_mode`。默认的 `per_loop` 为各轮分别保留 KV，`last_loop` 只保留末轮的结果。若同时改动缓存策略和轮数，就难以解释显存差异。模型卡建议以两轮为起点，实际选择仍要看自己的测试集。

## 核对来源与延伸阅读

- [NVIDIA Dory2.0 4B BF16 固定版本模型卡](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16/blob/9707c00c3ead134b9aa301a8ee568b03607e25a3/README.md)
- [vLLM 对 Dory2.0 的支持进展](https://github.com/vllm-project/vllm/pull/69214)
- [vLLM 部署教程](vllm.md) · [教程总目录](../教程总目录.md)
