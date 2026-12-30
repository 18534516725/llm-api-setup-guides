---
title: "MAGI-2 模型下载完整了吗？用索引检查 41 个权重分片"
description: "从 MAGI-2 的 weight_map 生成缺失文件清单，区分权重分片、音频统计文件和外部组件，不加载模型即可检查本地目录。"
last_verified: 2026-12-30
---

# MAGI-2 模型下载完整了吗？用索引检查 41 个权重分片

目录里有 41 个 `.safetensors` 文件，MAGI-2 仍然提示缺权重。先看文件名。一个可能的组合是 40 个主模型分片加一个音频统计文件。总数刚好是 41，主模型却还缺一片。

## 先用小文件查清下载范围

本文核对的是 `sand-ai/MAGI-2` 的提交 `b2622a9d6c127c66ca73d28a73fdd7050f9e171c`。下载文末索引的原始 JSON，按原名 `model.safetensors.index.json` 放在待检查目录中。若已有权重，确认它们来自同一版本，避免覆盖旧索引。

这份索引的 `weight_map` 有 **856 条映射，去重后指向 41 个分片**。每个键对应一个张量，多个张量可以共用一个文件。模型卡给出的 BF16 主模型体积约为 965 GB，仅核对索引无需准备这些权重。

## 按索引列出需要补齐的名字

将下方代码保存为 `check_magi.py`，从待检查目录运行 `python3 check_magi.py`。脚本只读取本地索引和文件属性，不联网、不加载权重。

```python
import json
from pathlib import Path

root = Path.cwd()
index = json.loads((root / "model.safetensors.index.json").read_text("utf-8"))
mapping = index["weight_map"]
names = sorted(set(mapping.values()))
expected = {f"model-{i:05d}-of-00041.safetensors" for i in range(1, 42)}
if set(names) != expected:
    raise SystemExit("unexpected index: check revision")

def present(name):
    path = root / name
    return path.is_file() and path.stat().st_size > 0

missing = [name for name in names if not present(name)]
print("entries", len(mapping), "shards", len(names), "missing", len(missing))
for name in missing:
    print(name)
print("audio stats present:", present("audio_latent_stats.safetensors"))
```

只有原始索引时，首行应显示 `entries 856 shards 41 missing 41`。再看最后一行。即使 41 个分片全部存在，`audio_latent_stats.safetensors` 仍需单独检查，它保存音频潜变量归一化所用的统计数据。

## 怎样判断下一步该下载什么

| 检查结果 | 处理方法 |
|---|---|
| 索引不符合预期 | 确认仓库与修订版，其他版本可能采用不同分片布局 |
| 缺少少量分片 | 按打印的完整文件名补齐对应版本，保留已有文件 |
| 分片齐全但加载失败 | 核对文件大小和官方校验信息，排除中断下载和仅保存了文件指针的情况 |
| 程序提示找不到编码器或解码器 | 再对照模型卡的组件表，核对文本编码器、视频 VAE、音频 VAE 和默认视频解码器所在目录 |

本次验证使用了官方索引和临时样本文件。非空文件也可能损坏，所以 `missing 0` 只表示指定文件存在且非空。磁盘空间和推理显存也需要分开估算，本次没有下载完整权重或启动视频生成。

## 核对来源与延伸阅读

- [MAGI-2 固定版本模型卡](https://huggingface.co/sand-ai/MAGI-2/blob/b2622a9d6c127c66ca73d28a73fdd7050f9e171c/README.md)
- [同版本权重索引](https://huggingface.co/sand-ai/MAGI-2/blob/b2622a9d6c127c66ca73d28a73fdd7050f9e171c/model.safetensors.index.json)
- [LocalAI 本地服务配置](localai.md) · [教程总目录](../教程总目录.md)
