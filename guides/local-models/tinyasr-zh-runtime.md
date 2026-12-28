---
title: "TinyASR 中文语音包下载后校验失败？先分清运行包和训练权重"
description: "用 Python 离线校验 TinyASR 中文 zh.tzf.gz，定位下载不完整、版本错位及误用 float32 权重摘要的问题。"
last_verified: 2026-12-28
---

# TinyASR 中文语音包下载后校验失败？先分清运行包和训练权重

下载的是 `models/zh.tzf.gz`，拿它和清单里名叫 `sha256` 的值比较，却总是失败。先别重复下载。TinyASR 的同一条清单记录描述两份文件，**压缩运行包对应 `runtime_sha256`，训练权重才对应 `sha256`**。

## 先确认你拿的是哪份文件

本文固定使用 TelegramMessenger/TinyASR 的提交 `7a22af6ecb5b28aab96afb92be6b528b079a4d7d`。从文末运行包目录下载中文文件，再从同版本清单页面下载原始 JSON。保留压缩包，不要解压后再计算摘要。

| 文件 | 本次快照的字节数 | 对应字段 |
|---|---:|---|
| `models/zh.tzf.gz` | 37,248,428 | `runtime_sha256` |
| `checkpoints/float32/zh/model.dequantized.safetensors` | 268,975,040 | `sha256` |

清单的 `bytes` 描述第二行的权重。看到压缩包比它小很多，不能直接判断下载中断。若只想核验运行包，不需要再下载更大的训练权重。

## 用标准库逐块读取

把原始清单保存为 `manifest.json`，与 `zh.tzf.gz` 放到同一个目录。在该目录新建 `verify_pack.py`，执行 `python3 verify_pack.py`。下面的代码不会解压文件或加载模型。

```python
import hashlib
import json
from pathlib import Path

pack = Path("zh.tzf.gz")
rows = json.loads(Path("manifest.json").read_text(encoding="utf-8"))
matches = [r for r in rows if r.get("model") == pack.name]
if len(matches) != 1:
    raise SystemExit("expected exactly one manifest entry")

digest = hashlib.sha256()
with pack.open("rb") as source:
    for chunk in iter(lambda: source.read(1024 * 1024), b""):
        digest.update(chunk)
actual = digest.hexdigest()
print(pack.stat().st_size, actual)
if actual != matches[0]["runtime_sha256"]:
    raise SystemExit("runtime checksum mismatch")
print("OK")
```

本次实际下载上述修订版的中文运行包，得到 37,248,428 字节，摘要如下。脚本最后应显示 `OK`。

```text
533cd1ccf30fc6f4e0308dfa81f80f0323bacc51a927c1850a24e7a8e176bb59
```

## 按失败位置处理

- 解析 JSON 就报错，先确认保存的是原始清单。浏览器另存的网页也可能被命名为 `manifest.json`。
- 匹配不到唯一条目，核对文件名、修订版及清单来源。若下载文件带有副本编号，先核实它确实来自对应路径。
- 摘要不同，先确认没有解压或重新压缩，再比较字节数。确认版本相同仍不匹配时，保留问题文件，另存一份重新下载并复查。

通过检查只能说明文件与所选清单一致。模型能否被本机运行库加载、对特定录音识别得怎样，仍需单独测试。

## 核对来源与延伸阅读

- [TinyASR 模型卡](https://huggingface.co/TelegramMessenger/TinyASR/blob/7a22af6ecb5b28aab96afb92be6b528b079a4d7d/README.md)
- [权重和运行包校验清单](https://huggingface.co/TelegramMessenger/TinyASR/blob/7a22af6ecb5b28aab96afb92be6b528b079a4d7d/checkpoints/manifest.json)
- [运行包文件目录](https://huggingface.co/TelegramMessenger/TinyASR/tree/7a22af6ecb5b28aab96afb92be6b528b079a4d7d/models)
- [LocalAI 本地服务配置](localai.md) · [教程总目录](../教程总目录.md)
