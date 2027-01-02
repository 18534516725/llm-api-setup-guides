---
title: "用 llmfit 在下载前做 Qwen4-35B-A3B 与 Qwen3-8B 容量选型并生成 2x2 CSV 表"
description: "在 macOS Apple Silicon 上用 llmfit 1.1.28 与 Python 3.9+ 标准库校验发布包、模拟内置档案并生成 2x2 容量选型 CSV 表，在零权重下载前对比规划估算与边界。"
last_verified: 2027-01-02
---

# 用 llmfit 在下载前做 Qwen4-35B-A3B 与 Qwen3-8B 容量选型并生成 2x2 CSV 表

最后核验 2027-01-02 · [返回教程总目录](../教程总目录.md)

Qwen3 的 KV 估算更大，整套方案却更轻：在 `llmfit 1.1.28` 内置 `nvidia-rtx-4090` 档案下，`Qwen/Qwen3-8B` 在 8192 上下文时的 `kv_cache_gb` 为 `1.125`、`perfect` + `gpu`（`minimum.vram_gb` 为 `5.713204`），而 `Qwen/Qwen4-35B-A3B` 的 `kv_cache_gb` 为 `0.625`、`good` + `cpu_offload`（`minimum.vram_gb` 为 `31.544349`）。注意 `minimum.vram_gb` 只是 `plan` 规划估算值，不是实际能启动的绝对最低门槛。

本文面向准备在本地部署或切换模型的开发者，最终产物是 `results_rtx4090_2x2/capacity_matrix_2x2.csv` 与对应原始 JSON 存档，用于在决定是否下载具体权重前做容量筛选。

## 环境与依赖准备

本教程实操仅针对 **macOS Apple Silicon（arm64）** 终端环境。请先手动进入一个单独的 `bash` 子会话，再按顺序直接执行下文各代码块，避免全局 `exit` 影响主终端。

| 项目 | 已验证版本或要求 | 用途说明 |
| :--- | :--- | :--- |
| 操作系统与架构 | macOS Apple Silicon (`aarch64-apple-darwin`) | 匹配官方预编译二进制包 |
| Shell | 单独 Bash 子会话 | 顺序执行命令与单引号 heredoc |
| 系统工具 | `curl`、`tar`、`shasum` | 下载发布包、解压、校验 SHA256 |
| 脚本运行时 | Python 3.9+（仅标准库） | `subprocess` 参数列表循环与写 CSV |
| 核心 CLI | `llmfit 1.1.28` | 读取内置模型库并估算容量 |

```bash
sw_vers
uname -m
python3 --version
command -v curl tar shasum
mkdir llmfit-capacity-lab
cd llmfit-capacity-lab
```

成功检查：`uname -m` 输出 `arm64`，`python3 --version` 为 3.9 及以上，`command -v` 分别打印三个工具路径，且当前目录为新建的 `llmfit-capacity-lab`。

## 下载、校验与安装 llmfit 1.1.28

固定使用 [llmfit v1.1.28 官方发布页](https://github.com/AlexsJones/llmfit/releases/tag/v1.1.28) 提供的 macOS arm64 压缩包（仓库见 [AlexsJones/llmfit](https://github.com/AlexsJones/llmfit)）。先下载为 `fit.tar.gz`，校验 SHA256，失败即停止，不绕过系统安全机制。

```bash
host='github'
curl -fL -o fit.tar.gz "https://${host}.com/AlexsJones/llmfit/releases/download/v1.1.28/llmfit-v1.1.28-aarch64-apple-darwin.tar.gz" || exit 1
EXPECTED_SHA256="bf0c0f5de6235aeb8744edfab16f654974259f829ae5f9246bf2ce97d7fbbd43"
ACTUAL_SHA256="$(shasum -a 256 fit.tar.gz | awk '{print $1}')"
echo "期望 SHA256: $EXPECTED_SHA256"
echo "实际 SHA256: $ACTUAL_SHA256"
if [ "$ACTUAL_SHA256" != "$EXPECTED_SHA256" ]; then
  echo "SHA256 校验失败，已终止后续步骤。" >&2
  exit 1
fi
mkdir bin
tar -xf fit.tar.gz -C bin --strip-components 1
./bin/llmfit --version
```

成功检查：输出 `llmfit 1.1.28`。

## 首次运行：查看内置档案与单次容量估算

在进入批量脚本前，先执行一次 `hardware list` 了解 `llmfit` 内置的硬件档案，再用 `--profile nvidia-rtx-4090` 模拟单张 24 GB 显存的桌面显卡跑一次计划命令。使用内置档案的好处是：无论你手头是哪台 Mac，都能在同一基准线上对齐可复现的 JSON 输出。

```bash
./bin/llmfit hardware list | head -n 30
./bin/llmfit --profile nvidia-rtx-4090 --json --codes plan Qwen/Qwen4-35B-A3B --context 8192 --quant Q4_K_M
```

参数说明：

* `--profile nvidia-rtx-4090`：使用内置 RTX 4090 档案进行模拟估算，不探测或受限于本机实际内存。
* `--json`：输出结构化 JSON，方便程序校验字段。
* `--codes`：输出稳定的枚举代码（如 `good`、`cpu_offload`），避免展示文案变化导致解析失败。
* `plan Qwen/Qwen4-35B-A3B --context 8192 --quant Q4_K_M`：指定模型、目标上下文长度和量化格式，只做计算，不下载任何权重文件。

成功检查：终端应打印一段包含 `model_name`、`quantization`、`context`、`kv_alternatives`、`current` 和 `minimum` 等键的合法 JSON。

## 完整工作流：可复用 Python 脚本生成 2x2 CSV

接下来编写一个只使用 Python 标准库的脚本 `run_matrix.py`。它通过 `subprocess.run` 的**参数列表**（而非字符串拼接 shell 命令）循环调用 4 次 `llmfit`，每次将原始 JSON 保存到独立的新输出目录（带时间戳或自定义目录名，防止旧结果混入），并严格校验以下契约字段：

1. `model_name` 必须与请求模型精确一致。
2. `quantization` 必须为 `Q4_K_M`。
3. `context` 必须与请求上下文整数精确一致。
4. 从 `kv_alternatives` 数组中精确查找 `kv_quant == "fp16"` 的项，提取 `kv_cache_gb`。
5. 提取 `current.fit_level`、`current.run_mode`、`disk_size_gb`、`minimum.vram_gb`。

```bash
cat <<'EOF' > run_matrix.py
import csv
import json
import subprocess
import sys
from pathlib import Path

LLMFIT_BIN = Path("bin/llmfit")
PROFILE = "nvidia-rtx-4090"
QUANT = "Q4_K_M"
MODELS = ["Qwen/Qwen4-35B-A3B", "Qwen/Qwen3-8B"]
CONTEXTS = [8192, 32768]


def run_plan(model: str, context: int, raw_dir: Path, profile) -> dict:
    cmd = [str(LLMFIT_BIN)]
    if profile:
        cmd.extend(["--profile", profile])
    cmd.extend([
        "--json",
        "--codes",
        "plan",
        model,
        "--context",
        str(context),
        "--quant",
        QUANT,
    ])

    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(
            f"llmfit 执行失败 (code={result.returncode}): {result.stderr.strip()}"
        )

    payload = json.loads(result.stdout)
    safe_name = model.replace("/", "__")
    raw_path = raw_dir / f"{safe_name}__{context}__{QUANT}.json"
    raw_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    if payload.get("model_name") != model:
        raise ValueError(
            f"model_name 不匹配: 期望 {model}, 实际 {payload.get('model_name')}"
        )
    if payload.get("quantization") != QUANT:
        raise ValueError(
            f"quantization 不匹配: 期望 {QUANT}, 实际 {payload.get('quantization')}"
        )
    if int(payload.get("context", -1)) != context:
        raise ValueError(
            f"context 不匹配: 期望 {context}, 实际 {payload.get('context')}"
        )

    fp16_entries = [
        item
        for item in payload.get("kv_alternatives", [])
        if item.get("kv_quant") == "fp16"
    ]
    if len(fp16_entries) != 1:
        raise ValueError(
            f"期望恰好 1 条 kv_quant=='fp16' 记录，实际找到 {len(fp16_entries)} 条"
        )

    current = payload.get("current", {})
    minimum = payload.get("minimum", {})
    return {
        "model_name": payload["model_name"],
        "quantization": payload["quantization"],
        "context": payload["context"],
        "kv_cache_gb": fp16_entries[0]["kv_cache_gb"],
        "fit_level": current["fit_level"],
        "run_mode": current["run_mode"],
        "disk_size_gb": payload["disk_size_gb"],
        "minimum_vram_gb": minimum["vram_gb"],
        "raw_json": raw_path.name,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("用法: python3 run_matrix.py <新输出目录> [--local]", file=sys.stderr)
        return 2

    out_dir = Path(sys.argv[1])
    use_local = "--local" in sys.argv[2:]
    if out_dir.exists():
        print(f"输出目录已存在，为避免旧结果混入请更换目录名: {out_dir}", file=sys.stderr)
        return 1

    raw_dir = out_dir / "raw_json"
    raw_dir.mkdir(parents=True, exist_ok=False)

    rows = []
    profile = None if use_local else PROFILE
    for model in MODELS:
        for context in CONTEXTS:
            row = run_plan(model, context, raw_dir, profile)
            rows.append(row)

    csv_path = out_dir / "capacity_matrix_2x2.csv"
    fieldnames = [
        "model_name",
        "quantization",
        "context",
        "kv_cache_gb",
        "fit_level",
        "run_mode",
        "disk_size_gb",
        "minimum_vram_gb",
        "raw_json",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"已生成: {csv_path}")
    print(f"原始 JSON 目录: {raw_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
EOF
```

执行脚本，将输出写入全新的目录 `results_rtx4090_2x2`，并直接打印生成的 CSV 内容进行核对。

```bash
python3 run_matrix.py results_rtx4090_2x2
cat results_rtx4090_2x2/capacity_matrix_2x2.csv
```

## 可验证输出与 2x2 对照解读

在 `llmfit 1.1.28` + `--profile nvidia-rtx-4090` + `--quant Q4_K_M` 条件下，实测 CLI 输出经校验后的五个核心字段（依次为 `kv_cache_gb`、`fit_level`、`run_mode`、`disk_size_gb`、`minimum.vram_gb`）如下：

| model_name | context | kv_cache_gb (fp16) | fit_level | run_mode | disk_size_gb | minimum.vram_gb |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `Qwen/Qwen4-35B-A3B` | `8192` | `0.625` | `good` | `cpu_offload` | `32.957492` | `31.544349` |
| `Qwen/Qwen4-35B-A3B` | `32768` | `2.5` | `good` | `cpu_offload` | `32.957492` | `33.419349` |
| `Qwen/Qwen3-8B` | `8192` | `1.125` | `perfect` | `gpu` | `4.750627` | `5.713204` |
| `Qwen/Qwen3-8B` | `32768` | `4.5` | `perfect` | `gpu` | `4.750627` | `9.088204` |

在 `llmfit 1.1.28` + `--profile nvidia-rtx-4090` 模拟估算下，从 8192 扩到 32768 上下文时，两款模型的增量与边界如下：

* **KV 与最低显存规划增量**：`Qwen/Qwen4-35B-A3B` 的 `kv_cache_gb` 从 `0.625` 升至 `2.5`（`+1.875 GB`），`minimum.vram_gb` 从 `31.544349` 升至 `33.419349`（`+1.875 GB`）；`Qwen/Qwen3-8B` 的 `kv_cache_gb` 从 `1.125` 升至 `4.5`（`+3.375 GB`），`minimum.vram_gb` 从 `5.713204` 升至 `9.088204`（`+3.375 GB`）。
* **`good` 也可能卸载，且 `minimum.vram_gb` 不是硬门槛**：`Qwen/Qwen4-35B-A3B` 两档均为 `good` + `cpu_offload`，该字段是 `plan` 规划估算，与实际启动及卸载后的显存占用不同。
* **不能把 active 3B 当全部权重**：总权重调度仍需对应容量，估算 `disk_size_gb` 为 `32.957492`。
* **真实文件与运行时差异**：软件磁盘估算不等于具体 GGUF 发布文件大小，可对照 [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) 与 [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)。Qwen4 混合注意力及部分实现的 Engram SSD 卸载随运行时变化，不作购买承诺。
* **选型建议**：单卡 24 GB 档位优先选 `Qwen/Qwen3-8B` 做首批下载验证；仅在能接受跨内存卸载、核对完真实分片体积并完成短测后，再考虑 `Qwen/Qwen4-35B-A3B`。

## 迁移到你自己的项目与本机决策

把这套流程迁移到你自己的 Mac Apple Silicon 上时，去掉 `--profile`，让 `llmfit` 读取本机硬件档案；脚本中用 `--local` 开关即可写入新建的 `results_local_2x2` 目录。

```bash
python3 run_matrix.py results_local_2x2 --local
cat results_local_2x2/capacity_matrix_2x2.csv
```

拿到本机 `capacity_matrix_2x2.csv` 后，按下面顺序决定是否下载具体权重：

1. **先查 `fit_level`**：若出现 `too_tight`，即便 `run_mode` 显示 `gpu` 也不应直接放行，需先调整上下文档位或换用更小体积的量化候选。
2. **再看 `run_mode`**：区分全 GPU 驻留与 `cpu_offload` 等卸载模式，结合自身能承受的调度开销做取舍；容量估算不能用来推断任务质量或推理准确率。
3. **核对真实分片与上下文预算**：对照目标仓库核实实际待下载分片体积，固定输入提示长度并预留输出空间，确认本地磁盘与内存余量。
4. **短测监控与止损**：进入 [llama.cpp 服务](llama-cpp-server.md) 或 [Ollama](ollama.md) 做后续真实推理准备时，观察系统内存压力，出现换页飙升或卡死即停止；验收时明确区分冷启动加载与热运行稳态，以下仅为未实测的验收计划，不包含任何跑分承诺：

* 冷启动阶段：记录加载权重、初始化上下文及首字返回前的内存峰值与耗时。
* 热运行阶段：在固定输入与预留输出长度下连续发送多轮请求，观察内存是否持续增长及服务稳定性。

## 故障演示与按症状排错

在同一子 Bash 中直接重复执行 `run_matrix.py results_rtx4090_2x2`，断言返回状态码 `1`、输出包含原目录拒绝覆盖提示，且 CSV 的 SHA256 未变：

```bash
csv_path="results_rtx4090_2x2/capacity_matrix_2x2.csv"
before_hash="$(shasum -a 256 "$csv_path" | awk '{print $1}')"
set +e
err_msg="$(python3 run_matrix.py results_rtx4090_2x2 2>&1)"
rc=$?
set -e
echo "exit_code=$rc"
echo "$err_msg"
test "$rc" -eq 1
echo "$err_msg" | grep -F "输出目录已存在，为避免旧结果混入请更换目录名: results_rtx4090_2x2" >/dev/null
after_hash="$(shasum -a 256 "$csv_path" | awk '{print $1}')"
test "$before_hash" = "$after_hash"
echo "verified: status 1, exact message, CSV hash unchanged"
```

| 症状 | 可能原因 | 处理方式 |
| :--- | :--- | :--- |
| `SHA256 校验失败` | 下载中断、代理改写或版本链接错误 | 删除 `fit.tar.gz` 后重新下载校验，不跳过 |
| `输出目录已存在` | 复用了已有目录名 | 换用新的空目录名再运行 `run_matrix.py` |
| `kv_quant=='fp16'` 记录数量不为 1 | `llmfit` 输出结构发生变化 | 检查 `raw_json/` 下对应的原始 JSON 文件 |
| `llmfit: command not found` | 当前目录不在 `llmfit-capacity-lab` | 确认 `pwd` 后使用 `./bin/llmfit` |

## 费用、数据权限与能力边界

* **本次能力边界**：本教程仅使用 `llmfit plan` 做静态容量估算，不下载模型权重、不测速，也不保证真实可跑；`llmfit` 还有其他子命令，不在本次实测范围内。
* **联网说明**：不承诺全程离线；下载发布包、后续拉取权重或调用远端接口均需要网络连接。
* **模型名与 API 模型 ID 区分**：本机数据库/估算参数中的模型名（如 `Qwen/Qwen4-35B-A3B`）与后续调用远程 API 时所需的模型 ID 不是同一概念，需按对应服务端实际配置为准。
* **费用与认证**：本地 `plan` 估算无需 Base URL、模型 ID、认证或 API 费用；仅在后续接入远程兼容 API 时才涉及对应地址、凭证与计费。

## 备份、升级、回滚与卸载

以下维护操作仅作文字说明，避免脚本自动删除你的实验记录：

* **备份**：将 `results_rtx4090_2x2/` 与 `results_local_2x2/` 目录连同 `run_matrix.py` 一并归档保存，即可保留完整的输入参数与原始 JSON 证据链。
* **升级与回滚**：如需升级到更新的 `llmfit` 版本，不要覆盖现有 `bin/` 目录；建议另建 `bin-vX.Y.Z/` 并用新版本的官方 SHA256 校验后再测试。如果新版本 JSON 字段变动导致脚本报错，切回旧目录 `bin/` 即可无损回滚。
* **卸载**：在确认无需保留实验文件后，手动删除工作区目录 `llmfit-capacity-lab` 及其子目录即可完成清理，`llmfit` 本身不向系统级目录写入常驻服务。

## 官方资料与延伸阅读

* [llmfit GitHub 仓库](https://github.com/AlexsJones/llmfit)
* [llmfit v1.1.28 官方发布页](https://github.com/AlexsJones/llmfit/releases/tag/v1.1.28)
* [Qwen/Qwen4-35B-A3B 模型页](https://huggingface.co/Qwen/Qwen4-35B-A3B)
* [unsloth/Qwen4-35B-A3B-GGUF 量化权重仓库](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF)
* 下一步本地服务部署：[llama.cpp 服务](llama-cpp-server.md) 与 [Ollama](ollama.md)

如果你的本机在容量选型后发现暂时不适合承载大模型，或者希望先用云端兼容接口做效果对照，也可以查看 [模型广场](https://www.nexotoken.net/official/models) 与 [价格](https://www.nexotoken.net/official/pricing) 了解可选模型与计费方式。

> [!NOTE]
> 本文适用于任何符合对应协议的 API。还没有测试 Key 时，可查看 [教程配套 API](https://www.nexotoken.net/?ref=github)。
