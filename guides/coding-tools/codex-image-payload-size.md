---
title: "Codex 多图请求过大但上下文仍有余量的离线估算与排查"
description: "基于社区反馈 #41338，用 Python 标准库离线估算多图 Base64 Data URI 的 JSON 序列化体积，并给出单变量排查步骤。"
last_verified: 2026-12-31
---

# Codex 多图请求过大但上下文仍有余量的离线估算与排查

社区 issue #41338 反映了多图请求在上下文窗口仍有余量时触发请求过大错误的个案。单一社区个案不足以说明存在统一限制或固定根因，也不能把个案中的数值当作官方上限。排查时可先在本地估算请求体的序列化膨胀。

## Base64 与 JSON 序列化体积离线估算

以下示例仅使用标准库 base64 与 json，对比 1 个与 4 个各 3 MiB 模拟字节块拼装为演示用 data URI 字符串数组后的 UTF-8 序列化字节数

```python
import base64
import json

block_3mib = b"\x00" * (3 * 1024 * 1024)
b64_data = base64.b64encode(block_3mib).decode("ascii")
uri = "data:application/octet-stream;base64," + b64_data

for count in (1, 4):
    payload = {"images": [uri] * count}
    raw_json_bytes = len(json.dumps(payload, ensure_ascii=False).encode("utf-8"))
    print(f"count={count}, single_b64_len={len(b64_data)}, json_utf8_bytes={raw_json_bytes}")
```

Base64 编码后的字符长度公式为 `4 * ceil(n / 3)`，计算时先将 n 除以 3 再向上取整再乘以 4。3 MiB（3145728 字节）模拟块经 Base64 编码后变为 4194304 字符，增长比例约为 1.333 倍。按上述脚本运行，1 个与 4 个块的预期 JSON 字节数分别为 4194357 和 16777392。

## 排错分支与验证边界

* 概念区分方面，本地测得的 JSON UTF-8 字节数、链路传输时的网络压缩体积、模型计费与窗口的 Token 数，以及网关或服务端校验的实际服务限额是四个独立维度，上下文有余量并不代表请求体未超限。
* 单变量排查时，保持提示词与模型不变，每次只调整一个变量，例如依次测试图片数量、单张图片分辨率或压缩质量、是否剥离多余元数据，记录出现错误的临界变化，避免同时改动多项导致无法定位。
* 隐私提示方面，模拟块只在线下使用，真实服务仅用无隐私的有效图片，切勿在公开 issue 或日志中粘贴包含个人隐私或敏感业务信息的图片与完整 Base64 字符串。
* 验证边界方面，本示例中的模拟块仅做本地测量不能上传，也不是有效图片，构造的 payload 也不是 Codex 的实际请求协议，仅用于离线演示 Base64 膨胀与 JSON 序列化体积计算。

## 参考与相关链接

* [openai/codex issue #41338](https://github.com/openai/codex/issues/41338)
* [Python 标准库 base64 文档](https://docs.python.org/3/library/base64.html)
* [Python 标准库 json 文档](https://docs.python.org/3/library/json.html)
* [Codex CLI 配置](codex-cli.md)
* [教程总目录](../教程总目录.md)
