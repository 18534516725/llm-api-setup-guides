---
title: "macOS 下使用 TinyASR 与 Python ctypes 实现中文会议录音离线转写"
description: "基于 TinyASR 固定提交构建 Rust 原生动态库，配合 Python ctypes 离线转写中文 PCM 录音，并将逐字时间戳 JSON 合并为带首尾时间的纯文本稿件。"
last_verified: 2026-12-31
---

# macOS 下使用 TinyASR 与 Python ctypes 实现中文会议录音离线转写

在回顾跨部门会议录音时，常见需求是从录音里快速定位某项安排的时间点，例如“会议上什么时候提到提交测试报告”。如果把整段录音发往云端接口，既涉及内网素材外发，也增加批处理链路依赖。完成本教程后，你将得到一个仅含中文与 VAD 权重的本地推理目录、编译好的 TinyASR 动态库（`libtinyasr.dylib`）、可重复运行的 Python `ctypes` 转写脚本（输出逐字 JSON 行数组），以及将逐字输出按句合并为带首尾时间戳纯文本的后处理脚本。

本方案纯本地离线运行，无需 API Key，不启动 HTTP 端点，也没有远端协议或按分钟计费。适用版本锁定至 TinyASR 提交 `c2e03f26442ab2e4b9e14c3919a85eede2f86d84`（Rust 2024 edition），仅覆盖中文（`zh`）与该提交内置的 Silero VAD 模型；本方案不识别说话人身份，也无法直接回答“谁提到的时间”，只能从文字稿里核对原话上下文。最后核验日期：2026-12-31。[返回教程总目录](../教程总目录.md)

## 适用系统与环境准备

本文命令统一基于 macOS 的 bash/zsh 环境编写。若在 Linux 上执行，动态库扩展名由 `.dylib` 变为 `.so`，语音合成测试命令 `say` 需替换为现有音频文件；Windows 用户需在 WSL2（Ubuntu）中按 Linux 步骤操作。

`python3` 与 Rust 工具链必须处于同一 CPU 架构（例如同为 `arm64` 或同为 `x86_64`），否则 `ctypes.CDLL` 加载动态库会因架构不匹配失败。缺少工具时可参考官方安装入口：Rust 官方见 [https://rustup.rs](https://rustup.rs)，FFmpeg 官方见 [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)，Git 官方见 [https://git-scm.com/downloads](https://git-scm.com/downloads)。

| 组件 | 作用 | 核验命令与要求 |
| --- | --- | --- |
| `git` | 按指定提交部分检出源码与模型 | 支持 `--filter=blob:none`，执行 `git --version` |
| `rustc` / `cargo` | 编译 TinyASR 的 Rust C ABI 动态库 | Rust stable（支持 2024 edition），执行 `rustc --version` |
| `ffmpeg` | 将录音转换为 16kHz 单声道 float32 PCM | 执行 `ffmpeg -version` |
| `python3` | 通过标准库 `ctypes` 调用动态库并合并字幕 | Python 3.12（后处理使用 `str \| None` 联合类型注解，3.9 会报错），执行 `python3 --version` |
| `shasum` / `gzip` | 校验模型压缩包完整性并解压 | macOS 系统自带，执行 `gzip --version` |

先核对工具版本与当前架构，确认工作目录具备读写权限且可用空间充足：

```bash
uname -m
python3 -c 'import platform; print(platform.machine())'
git --version
rustc --version
cargo --version
ffmpeg -version | head -n 1
python3 --version
```

## 部分检出固定提交与模型校验

仓库根地址为 [https://github.com/dkaraush/tinyasr](https://github.com/dkaraush/tinyasr)，对应固定提交树为 [https://github.com/dkaraush/tinyasr/tree/c2e03f26442ab2e4b9e14c3919a85eede2f86d84](https://github.com/dkaraush/tinyasr/tree/c2e03f26442ab2e4b9e14c3919a85eede2f86d84)。为避免拉取数十个语言包并在脚本中硬编码地址，新建空目录后通过 `read -r REPO` 读入仓库根地址执行部分检出：

```bash
mkdir -p tinyasr-zh-local
cd tinyasr-zh-local
git init
printf "请输入仓库根地址: "
read -r REPO
git remote add origin "$REPO"
git fetch --depth 1 --filter=blob:none origin c2e03f26442ab2e4b9e14c3919a85eede2f86d84
git restore --source=FETCH_HEAD -- Cargo.toml src include models/zh.tzf.gz models/silero_vad.onnx.gz
```

解压前核对字节数与 SHA-256 校验值，防止传输损坏或混用其他权重：

```bash
ls -l models/zh.tzf.gz models/silero_vad.onnx.gz
shasum -a 256 models/zh.tzf.gz models/silero_vad.onnx.gz
```

核对标准：

* `models/zh.tzf.gz`：大小为 `37248441` 字节，SHA-256 为 `5c381dab6ed388ac485c957835e3fe0d67edaebf00c98163b0666dabab478eea`。
* `models/silero_vad.onnx.gz`：SHA-256 为 `4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13`。

通过校验后用 `gzip -dc` 解压至当前目录：

```bash
gzip -dc models/zh.tzf.gz > zh.tzf
gzip -dc models/silero_vad.onnx.gz > silero_vad.onnx
ls -lh zh.tzf silero_vad.onnx
```

## 编译 C ABI 动态库

启用 `c-api` feature 并以 `--release` 构建 `cdylib`，避免 Debug 模式下解码过慢：

```bash
cargo rustc --release --features c-api --lib --crate-type cdylib
ls -lh target/release/libtinyasr.dylib
```

在 Linux 上产物为 `target/release/libtinyasr.so`。

## C ABI 契约与参数说明

头文件声明见 [https://github.com/dkaraush/tinyasr/blob/c2e03f26442ab2e4b9e14c3919a85eede2f86d84/include/tinyasr.h](https://github.com/dkaraush/tinyasr/blob/c2e03f26442ab2e4b9e14c3919a85eede2f86d84/include/tinyasr.h)：

```c
tinyasr_models *tinyasr_load_file(const char *asr_path, const char *vad_path, char *err, size_t err_len);
void tinyasr_free(tinyasr_models *m);
tinyasr_file *tinyasr_file_new(const tinyasr_models *m, const char *lang, uint32_t beam, char *err, size_t err_len);
void tinyasr_file_push(tinyasr_file *f, const float *pcm, size_t n);
void tinyasr_file_finish(tinyasr_file *f);
const char *tinyasr_file_next(tinyasr_file *f);
void tinyasr_file_free(tinyasr_file *f);
```

| 参数或配置 | 取值 | 原因与边界 |
| --- | --- | --- |
| `asr_path` / `vad_path` | `zh.tzf` / `silero_vad.onnx` | 指向已解压权重；`err` 缓冲区用于读取初始化失败原因 |
| `lang` | `b"zh"` | 匹配中文模型权重 |
| `beam` | `4` | 束搜索宽度，兼顾解码速度与候选路径覆盖 |
| `pcm` / `n` | `float32` 指针与采样点数 | 必须为 16kHz、单声道、小端浮点；`n` 为采样点数 |

`tinyasr_models` 与 `tinyasr_file` 需在 `finally` 中按相反顺序释放；`tinyasr_file_next` 返回的字符串为只读指针，应在下次调用前消费且不手动释放。

## 准备素材与转换 PCM

使用 macOS `say` 生成不含隐私的合成语音，再转换为 16kHz 单声道小端 `float32` 裸 PCM（不加 `-y`，避免静默覆盖已有同名文件）：

```bash
say -v Tingting -o test.aiff '今天下午三点开会，请带上测试报告。'
ffmpeg -i test.aiff -ac 1 -ar 16000 -f f32le test.pcm
ls -lh test.aiff test.pcm
```

原始音频多声道取舍：会议录音若为双声道或会议麦克风阵列多声道，本方案统一使用 `-ac 1` 混合降为单声道，避免通道错位或翻倍内存；若某路发言人音量极低导致被 VAD 过滤，应先在外部音频软件单独导出该轨道再转 PCM，而不是保留多声道直接送入。真实会议录音（如 `meeting.m4a`）使用相同命令转换为 `meeting.pcm`。

## Python ctypes 转写脚本

创建 `transcribe_pcm.py`（要求 Python 3.12），完整绑定 C ABI 签名、检查错误缓冲、分块推送 PCM 并释放句柄。代码中不包含任何 URL：

```python
import array
import ctypes
import json
import os
import sys
from pathlib import Path


def load_lib(base_dir: Path) -> ctypes.CDLL:
    env_lib = os.environ.get("TINYASR_LIB_PATH")
    if env_lib:
        lib_path = Path(env_lib)
    else:
        ext = "dylib" if sys.platform == "darwin" else "so"
        lib_path = base_dir / "target" / "release" / f"libtinyasr.{ext}"
    if not lib_path.is_file():
        raise FileNotFoundError(f"动态库不存在: {lib_path}")

    lib = ctypes.CDLL(str(lib_path))
    lib.tinyasr_load_file.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_size_t]
    lib.tinyasr_load_file.restype = ctypes.c_void_p
    lib.tinyasr_free.argtypes = [ctypes.c_void_p]
    lib.tinyasr_free.restype = None
    lib.tinyasr_file_new.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32, ctypes.c_char_p, ctypes.c_size_t]
    lib.tinyasr_file_new.restype = ctypes.c_void_p
    lib.tinyasr_file_push.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_float), ctypes.c_size_t]
    lib.tinyasr_file_push.restype = None
    lib.tinyasr_file_finish.argtypes = [ctypes.c_void_p]
    lib.tinyasr_file_finish.restype = None
    lib.tinyasr_file_next.argtypes = [ctypes.c_void_p]
    lib.tinyasr_file_next.restype = ctypes.c_char_p
    lib.tinyasr_file_free.argtypes = [ctypes.c_void_p]
    lib.tinyasr_file_free.restype = None
    return lib


def drain(lib: ctypes.CDLL, handle: ctypes.c_void_p) -> None:
    while True:
        ptr = lib.tinyasr_file_next(handle)
        if not ptr:
            break
        raw = ptr.decode("utf-8", errors="replace").strip()
        if not raw:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            data = [{"raw": raw}]
        print(json.dumps(data if isinstance(data, list) else [data], ensure_ascii=False))


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: python3 transcribe_pcm.py <input.pcm>", file=sys.stderr)
        return 2

    base = Path(__file__).resolve().parent
    pcm_path = Path(sys.argv[1])
    asr_path = Path(os.environ.get("TINYASR_ASR_MODEL", base / "zh.tzf"))
    vad_path = Path(os.environ.get("TINYASR_VAD_MODEL", base / "silero_vad.onnx"))
    for p in (pcm_path, asr_path, vad_path):
        if not p.is_file():
            print(f"文件不存在: {p}", file=sys.stderr)
            return 1

    lib = load_lib(base)
    err = ctypes.create_string_buffer(1024)
    models = lib.tinyasr_load_file(str(asr_path).encode("utf-8"), str(vad_path).encode("utf-8"), err, len(err))
    if not models:
        print(f"tinyasr_load_file 失败: {err.value.decode('utf-8', errors='replace')}", file=sys.stderr)
        return 1

    session = None
    try:
        err.value = b""
        session = lib.tinyasr_file_new(models, b"zh", ctypes.c_uint32(4), err, len(err))
        if not session:
            print(f"tinyasr_file_new 失败: {err.value.decode('utf-8', errors='replace')}", file=sys.stderr)
            return 1

        chunk_samples = 16000
        with pcm_path.open("rb") as f:
            while True:
                buf = f.read(chunk_samples * 4)
                if not buf:
                    break
                usable = len(buf) - (len(buf) % 4)
                if usable == 0:
                    continue
                samples = array.array("f")
                samples.frombytes(buf[:usable])
                if sys.byteorder != "little":
                    samples.byteswap()
                c_arr = (ctypes.c_float * len(samples)).from_buffer(samples)
                lib.tinyasr_file_push(session, c_arr, ctypes.c_size_t(len(samples)))
                drain(lib, session)

        lib.tinyasr_file_finish(session)
        drain(lib, session)
    finally:
        if session:
            lib.tinyasr_file_free(session)
        lib.tinyasr_free(models)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## 按句合并逐字 JSON 的后处理脚本

该提交的中文输出为逐字条目，形如 `{"text":"今","start":0.04,"end":0.08}`，后续字可能带 `"join": true`。直接逐字换行不利于阅读。创建 `json_to_txt.py`（要求 Python 3.12，使用 `str | None` 联合类型注解），跨 JSON 数组保持缓冲，按 `text`、`start`、`end` 合并，遇 `。`、`？`、`！` 或累计达到 36 字换行，文件结束时冲刷末尾缓冲：

```python
import json
import sys
from pathlib import Path

BOUNDARY_CHARS = set("。？！")
MAX_CHARS = 36


def fmt_ts(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, millis = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{millis:03d}"


class SentenceBuffer:
    def __init__(self) -> None:
        self.parts: list[str] = []
        self.start: float | None = None
        self.end: float | None = None

    def flush(self) -> str | None:
        if not self.parts:
            return None
        text = "".join(self.parts).strip()
        start, end = self.start, self.end
        self.parts.clear()
        self.start = None
        self.end = None
        if not text:
            return None
        if start is not None and end is not None:
            return f"[{fmt_ts(start)} - {fmt_ts(end)}] {text}"
        if start is not None:
            return f"[{fmt_ts(start)}] {text}"
        return text

    def feed(self, item: dict) -> list[str]:
        text = item.get("text")
        if not isinstance(text, str) or not text:
            return []
        start = item.get("start")
        end = item.get("end")
        if self.start is None and isinstance(start, (int, float)):
            self.start = float(start)
        if isinstance(end, (int, float)):
            self.end = float(end)
        self.parts.append(text)

        out: list[str] = []
        if text[-1] in BOUNDARY_CHARS or len("".join(self.parts)) >= MAX_CHARS:
            line = self.flush()
            if line:
                out.append(line)
        return out


def main() -> int:
    stream = Path(sys.argv[1]).open("r", encoding="utf-8") if len(sys.argv) == 2 else sys.stdin
    buf = SentenceBuffer()
    try:
        for raw in stream:
            line = raw.strip()
            if not line:
                continue
            arr = json.loads(line)
            if not isinstance(arr, list):
                continue
            for item in arr:
                if isinstance(item, dict):
                    for merged in buf.feed(item):
                        print(merged)
        tail = buf.flush()
        if tail:
            print(tail)
    finally:
        if stream is not sys.stdin:
            stream.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

时间戳与跨数组断句说明：`SentenceBuffer` 在整份文件读取期间跨 JSON 行数组持续累积，句首取第一条有效字词的 `start`，句尾随最新字词的 `end` 更新，因此合并后区间表示整句起止时间；当遇到 `。`、`？`、`！` 或累计字符数达到 `36` 时立即冲刷并重置起止时间，避免长句无标点时撑爆单行，也避免分块推送导致跨行拆句。

## 运行验收与会议定位工作流

执行以下命令完成验证：

```bash
python3 transcribe_pcm.py test.pcm > test.jsonl
head -n 5 test.jsonl
python3 json_to_txt.py test.jsonl > test.txt
cat test.txt
```

验收与复核要点：

* `test.jsonl` 退出码为 `0`，条目包含 `text`、`start`、`end`（及可能的 `join`）。
* 实测该段合成素材时，最终输出为 `[00:00:00.040 - 00:00:03.800] 今天下午3点开会，请带上测试报告。`（这仅是这一段合成素材的实测结果，不代表所有录音效果，也不承诺固定准确率）。
* 处理真实会议录音时，使用以下四行命令生成 `meeting.txt`：

```bash
ffmpeg -i meeting.m4a -ac 1 -ar 16000 -f f32le meeting.pcm
python3 transcribe_pcm.py meeting.pcm > meeting.jsonl
python3 json_to_txt.py meeting.jsonl > meeting.txt
cat meeting.txt
```

回听与校对专有名词和人数：在 `meeting.txt` 中检索时间词、项目代号或数字后，用播放器按对应时间戳区间回听原音；由于模型不输出说话人标签、也不加载热词表，涉及“谁说的”“具体几个人参会”以及英文缩写、姓氏同音字时，必须对照原音或参会签到记录人工复核，不能仅凭文本统计人数。

## 隐私、授权与排错

* **隐私与费用**：全程本地 CPU 推理，无网络请求与 API 费用。
* **授权边界**：代码与权重遵循各自开源许可，企业内部分发或商用前需核对仓库与模型许可条款。
* **架构不匹配**：`uname -m` 与 `python3 -c 'import platform; print(platform.machine())'` 不一致时，改用对应架构的 `rustup` 工具链与 Python 解释器重新编译。
* **Python 版本报错**：若运行 `json_to_txt.py` 时因 `str | None` 报错，确认当前调用的是 Python 3.12 而非 3.9。
* **校验失败或空输出**：确认 `zh.tzf` 与 `silero_vad.onnx` 已解压且哈希匹配，并确认 PCM 为 `16000` Hz、单声道、`f32le`。

## 备份、升级与卸载

备份时保留 `transcribe_pcm.py`、`json_to_txt.py`、`models/zh.tzf.gz` 与 `models/silero_vad.onnx.gz`。升级应另建目录按固定提交重走流程；卸载只需删除 `tinyasr-zh-local` 目录。

## 参考来源与延伸阅读

* 官方仓库：[https://github.com/dkaraush/tinyasr](https://github.com/dkaraush/tinyasr)
* 固定提交树：[https://github.com/dkaraush/tinyasr/tree/c2e03f26442ab2e4b9e14c3919a85eede2f86d84](https://github.com/dkaraush/tinyasr/tree/c2e03f26442ab2e4b9e14c3919a85eede2f86d84)
* 头文件声明：[https://github.com/dkaraush/tinyasr/blob/c2e03f26442ab2e4b9e14c3919a85eede2f86d84/include/tinyasr.h](https://github.com/dkaraush/tinyasr/blob/c2e03f26442ab2e4b9e14c3919a85eede2f86d84/include/tinyasr.h)
* 站内延伸阅读：[LocalAI 本地服务配置](localai.md)
