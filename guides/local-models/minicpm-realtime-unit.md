---
title: "MiniCPM-o 5.5 实时音频一秒单元的字节数与帧数检查"
description: "基于 MiniCPM-o 5.5 快照文档，校验 /v1/realtime input.append 在 FC 模式下的 1 秒裸 float32 音频长度与视频帧约束。"
last_verified: 2026-12-31
---

# MiniCPM-o 5.5 实时音频一秒单元的字节数与帧数检查

依据 openbmb/MiniCPM-o-5_5 快照 18ef3e5c94ad00c99fe984c8c111eda0d83c0152 的文档约定，在 /v1/realtime 的 input.append 接口中，FC 模式必需传入 audio_base64。每个输入单元固定为 1 秒、16kHz 采样率，即 16000 个采样点，格式支持 WAV 或裸 float32。

## 裸流长度与 Base64 计算示例

下面使用标准库构造 1 秒小端单声道裸 float32 全零音频，并计算其原始字节数与 Base64 编码后的字符数

```python
import base64
import struct

samples = 16000
raw_pcm = struct.pack(f"<{samples}f", *([0.0] * samples))
b64_audio = base64.b64encode(raw_pcm).decode("ascii")

print("raw_bytes", len(raw_pcm))
print("base64_chars", len(b64_audio))
```

预期输出为 raw_bytes 64000 和 base64_chars 85336。单声道 float32 每采样点占 4 字节，16000 乘以 4 等于 64000。Base64 编码后长度为 4 乘以向上取整的 64000 除以 3，结果等于 85336。

## 排错分支与验证边界

* 长度不符时，先确认是否误用了 int16（32000 字节）、双声道或非 1 秒切片。WAV 带有容器头部且可能采用不同位深，长度不固定，因此不能断言 WAV 一定比裸流更大，长度检查只适用于裸 float32 流，也不能仅靠字节长度反推采样率。
* 帧数异常时，FC 模式下 mode=omni 必须随音频单元携带正好一帧视频帧，mode=audio 则不能有任何帧。请先核对当前 mode 与帧数组长度是否符合文档约束。
* 输入与输出采样率需要区分，输入单元要求为 16kHz，输出音频默认采样率为 24000Hz。播放或保存响应音频时需区分两者，避免倍速或变调。
* 验证边界方面，本示例仅完成离线字节与 Base64 长度校验，未连接真实服务端点，也不验证音频内容的有效性或实际语音识别质量。

## 参考与相关链接

* [openbmb/MiniCPM-o-5_5 快照 README.md](https://huggingface.co/openbmb/MiniCPM-o-5_5/blob/18ef3e5c94ad00c99fe984c8c111eda0d83c0152/README.md)
* [Ollama 视觉输入检查](ollama-vision-input.md)
* [教程总目录](../教程总目录.md)
