---
title: "GLM-5.4 转换后只剩一个 EOS ID？用 Python 核对三处停止标记"
description: "离线检查 GLM-5.4 的 config.json 和 generation_config.json，定位 eos_token_id 被转成单个整数、列表缺项或嵌套配置丢失的位置。"
last_verified: 2026-12-26
---

# GLM-5.4 转换后只剩一个 EOS ID？用 Python 核对三处停止标记

如果转换工具导出的配置只写了 `154820`，先保留原文件。GLM-5.4 的这份官方快照在三个位置都列出了 **[154820, 154827, 154829]**。只查看顶层字段，可能漏掉文本模型或生成配置中的差异。

## 先锁定对照版本

本文使用模型仓库提交 `e123c583d8cea643b7fec941d9b4b925a4ca4c2b`。从文末两个 JSON 链接下载原始文件，按原名保存到同一个空目录。无需下载权重。浏览器若保存了网页，Python 会在解析 JSON 时失败。

| 文件 | 字段路径 |
|---|---|
| config.json | eos_token_id |
| config.json | text_config.eos_token_id |
| generation_config.json | eos_token_id |

后两处的同级字段 `pad_token_id` 也都是 154820。它用于标识填充符，单看这个数字无法还原完整的 EOS 列表。

## 离线检查脚本

保存为 `check_eos.py`，在两个 JSON 所在目录执行 `python3 check_eos.py`。脚本只读取配置，退出码 0 表示三处一致，1 表示字段不同，2 表示文件读取或解析失败。

```python
import json
from pathlib import Path

expected = [154820, 154827, 154829]
checks = {
    "config.json": ["eos_token_id", "text_config.eos_token_id"],
    "generation_config.json": ["eos_token_id"],
}
missing = object()
failed = False
for name, paths in checks.items():
    try:
        data = json.loads(Path(name).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(name, type(exc).__name__)
        raise SystemExit(2)
    for path in paths:
        value = data
        for key in path.split("."):
            value = value.get(key, missing) if isinstance(value, dict) else missing
        ok = value == expected and all(type(v) is int for v in value)
        failed |= not ok
        detail = "MISSING" if value is missing else repr(value)
        print(name, path, "OK" if ok else "DIFF", detail)
raise SystemExit(int(failed))
```

## 验证脚本能抓到缺项

先在原始快照上运行，应看到三行 `OK`。再复制整个目录做实验，只把副本中 `generation_config.json` 的列表缩短为 `[154820]`，从副本目录重新执行。前两行应保持不变，最后一行应为：

```text
generation_config.json eos_token_id DIFF [154820]
```

如果输出是 `DIFF 154820`，说明该值已经变成整数。如果看到 `DIFF MISSING`，沿打印的路径检查父节点是否仍是对象。把转换前后的输出放在一起，就能定位哪一步开始出现差异。

这个检查严格比较列表顺序，调换顺序也会报告差异。它只回答配置是否与指定快照一致。要判断生成为什么没有停止，还需查看推理框架实际加载的参数和请求覆盖项。不要仅凭差异就改写生产配置，更不能据此断定某个 ID 对应的字符或框架的匹配顺序。

## 官方快照与延伸阅读

- [GLM-5.4 模型卡](https://huggingface.co/zai-org/GLM-5.4/blob/e123c583d8cea643b7fec941d9b4b925a4ca4c2b/README.md)
- [config.json](https://huggingface.co/zai-org/GLM-5.4/blob/e123c583d8cea643b7fec941d9b4b925a4ca4c2b/config.json)
- [generation_config.json](https://huggingface.co/zai-org/GLM-5.4/blob/e123c583d8cea643b7fec941d9b4b925a4ca4c2b/generation_config.json)
- [vLLM 本地部署教程](vllm.md) · [教程总目录](../教程总目录.md)
