---
title: "自部署 vLLM 压测流式服务：确定并发上限与 TTFT P99 门槛"
description: "面向 vLLM v0.36.0 本地流式服务，按并发 1、4、8 分档压测并复算 TTFT P99、失败数与吞吐，定位并发上限与排错。"
last_verified: 2026-12-31
---

# 自部署 vLLM 压测流式服务：确定并发上限与 TTFT P99 门槛

在内部文档问答助手的草稿补全接口上线前，单并发延迟低不代表多路流式请求下依然符合预期。读完本教程，你将得到一套双终端压测与逐档人工复核流程、一份严格校验并复算 TTFT P99 的 Python 脚本，以及在给定失败数与 P99 门槛下从已测档位中挑选并发上限的方法。

适用版本为 **vLLM v0.36.0**，面向已有兼容 GPU 与本地模型目录的 **Linux** 环境；命令行示例统一按 **Linux Bash 5** 编写（macOS 与 WSL2 请在对应 Bash 5 环境下核对兼容性）。前置条件请先完成 [vLLM 部署教程](vllm.md) 与官方安装指南中的环境准备。最后核验日期：`2026-12-31`。[返回教程总目录](../教程总目录.md)

> [!NOTE]
> 本文适用于任何符合对应协议的 API。还没有测试 Key 时，可查看 [教程配套 API](https://www.nexotoken.net/?ref=github)。

安全与合规边界：仅允许在本人获授权、回环隔离（`127.0.0.1`）的临时测试服务上执行压测，严禁对生产环境或公共 API 发起压测。压测会持续占用显存、GPU 算力与电力成本；若出现显存溢出（OOM）、连续请求失败或温控降频，应立即停止并降档。文中合成样例仅用于验证脚本与算式，不构成实测性能承诺。

## 官方安装、适用系统与版本确认

若尚未安装 vLLM v0.36.0，应在独立虚拟环境中安装指定版本，避免与系统 Python 包冲突：

```bash
python3 -m venv .venv-vllm
source .venv-vllm/bin/activate
pip install --upgrade pip
pip install "vllm==0.36.0"
python3 - <<'PY'
import vllm
print(vllm.__version__)
PY
nvidia-smi
```

确认输出包含 `0.36.0` 且 `nvidia-smi` 能识别目标 GPU。在 WSL2 下需先确认 Windows 主机驱动已向 WSL2 暴露 GPU 设备，且模型目录位于 Linux 文件系统或挂载路径中。

## 准备、权限与目录约定

- 权限与隔离：确认机器、端口 `8000` 与模型目录归属本机测试用途，防火墙不对外暴露回环端口；服务端与压测端都不加载其他密钥或外部凭证。
- 本地模型与分词器：使用同一份支持文本补全的本地模型目录，`--model` 与 `--tokenizer` 指向相同路径，`model_id` 直接使用该路径且不另设别名。
- 磁盘与环境变量：开启 `--save-detailed` 会写入逐条明细，需预留磁盘空间；服务地址由环境变量拼接，压测主线固定回环 `127.0.0.1` 与 `8000`。

## 配置字段逐步填法与原因

- `--host 127.0.0.1 --port 8000`：强制绑定本地回环，阻止外部网络访问测试端口。
- `--backend openai --endpoint /v1/completions`：对齐文本补全流式压测路径。
- `--dataset-name random --random-input-len 256 --random-output-len 64`：固定输入 256、输出 64 的合成长度，便于同组对照。
- `--ignore-eos`：避免提前停机导致输出长度抖动。
- `--request-rate inf`：在 `--max-concurrency` 约束下尽可能压满并发槽位。
- `--seed 42`：固定随机种子，减少单轮输入分布漂移。
- `--num-warmups 2`：先跑 2 轮预热，降低首次分配与图捕获对首轮的干扰。
- `--percentile-metrics ttft,tpot,e2el --metric-percentiles 50,95,99`：采集 TTFT、TPOT、E2EL 分位数。
- `--save-result --save-detailed --result-dir ... --result-filename ...`：将单档汇总与明细写入独立文件，避免覆盖。

## 双终端启动与最小冒烟验证

**终端 A** 启动服务（将 `/data/models/your-completion-model` 替换为真实本地模型路径）：

```bash
export MODEL_PATH="/data/models/your-completion-model"

vllm serve "${MODEL_PATH}" \
  --tokenizer "${MODEL_PATH}" \
  --served-model-name "${MODEL_PATH}" \
  --host 127.0.0.1 \
  --port 8000
```

等待服务就绪后，打开 **终端 B** 激活同一虚拟环境并做最小冒烟验证（不使用 `curl`）：

```bash
source .venv-vllm/bin/activate
export MODEL_PATH="/data/models/your-completion-model"

python3 - <<'PY'
import json
import os
import urllib.request

host = os.environ.get("VLLM_SMOKE_HOST", "127.0.0.1")
port = os.environ.get("VLLM_SMOKE_PORT", "8000")
base = "http://" + host + ":" + port
payload = {
    "model": os.environ["MODEL_PATH"],
    "prompt": "用一句话说明流式补全：",
    "max_tokens": 32,
    "temperature": 0.0,
    "stream": False,
}
req = urllib.request.Request(
    base + "/v1/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(req, timeout=30) as resp:
    data = json.loads(resp.read().decode("utf-8"))
print("status:", resp.status)
print("text:", data["choices"][0]["text"].strip())
PY
```

## 逐档压测脚本与手工确认升档

保存为 `run_bench_tiers.sh`。要求明确传入一个**全新结果目录**作为第一个参数（若目录已存在则立即退出，避免混入不同批次）；脚本中 `bench` 主线固定 `127.0.0.1` 与 `8000`，不被外部变量覆盖；每跑完一档都会暂停，需人工确认 `failed` 与日志后再决定是否继续升档：

```bash
#!/usr/bin/env bash
set -euo pipefail

: "${MODEL_PATH:?请先设置 MODEL_PATH 为本地模型目录}"
: "${NUM_PROMPTS:=40}"

RESULT_DIR="${1:?用法: $0 <全新结果目录>}"
if [[ -e "${RESULT_DIR}" ]]; then
  echo "结果目录已存在，拒绝覆盖或混批: ${RESULT_DIR}" >&2
  exit 1
fi
mkdir -p "${RESULT_DIR}"

HOST="127.0.0.1"
PORT="8000"
BASE_URL="http://${HOST}:${PORT}"
TIERS=(1 4 8)

for conc in "${TIERS[@]}"; do
  filename="conc_${conc}_prompts_${NUM_PROMPTS}.json"
  vllm bench serve \
    --base-url "${BASE_URL}" \
    --backend openai \
    --endpoint /v1/completions \
    --model "${MODEL_PATH}" \
    --tokenizer "${MODEL_PATH}" \
    --dataset-name random \
    --random-input-len 256 \
    --random-output-len 64 \
    --ignore-eos \
    --request-rate inf \
    --seed 42 \
    --num-prompts "${NUM_PROMPTS}" \
    --max-concurrency "${conc}" \
    --num-warmups 2 \
    --percentile-metrics ttft,tpot,e2el \
    --metric-percentiles 50,95,99 \
    --save-result \
    --save-detailed \
    --result-dir "${RESULT_DIR}" \
    --result-filename "${filename}"

  echo "已完成并发 ${conc}，请先手工复核 ${RESULT_DIR}/${filename}"
  if [[ "${conc}" != "${TIERS[-1]}" ]]; then
    read -r -p "输入 y 继续下一档位，其他键停止: " ok
    [[ "${ok}" == "y" || "${ok}" == "Y" ]] || exit 0
  fi
done
```

运行示例（新建目录并跑三档）：

```bash
chmod +x run_bench_tiers.sh
./run_bench_tiers.sh ./bench_run_20261231_01
```

## 复算与筛选脚本（`analyze_bench.py`）

硬性要求 `failed == 0`（不提供 `--max-failed`），`--max-p99-ms` 必须为正有限数；严格校验字段与类型、剔除 `incomplete`、`completed != num_prompts`、明细长度不符、非有限或负值、以及复算 P99 与汇总 P99 差值超过 `0.1 ms` 的记录；按 `(model_id, num_prompts)` 分组后选出同组最大合格并发，无合格档位时不输出推荐：

```python
import argparse, json, math, statistics, sys

REQ = ("model_id", "num_prompts", "max_concurrency", "completed", "failed",
       "median_ttft_ms", "p99_ttft_ms", "output_throughput", "ttfts")

def num_ok(v, allow_zero=True):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return False
    return v >= 0 if allow_zero else v > 0

def p99_ms(vals):
    s = sorted(vals)
    pos = (len(s) - 1) * 0.99
    lo, hi = math.floor(pos), math.ceil(pos)
    return (s[lo] + (s[hi] - s[lo]) * (pos - lo)) * 1000.0

def check_one(path):
    d = json.loads(open(path, encoding="utf-8").read())
    if not isinstance(d, dict) or d.get("status") == "incomplete":
        return None, "status incomplete or not object"
    for k in REQ:
        if k not in d:
            return None, f"missing {k}"
    if not (isinstance(d["model_id"], str) and d["model_id"]):
        return None, "invalid model_id"
    for k in ("num_prompts", "max_concurrency"):
        if isinstance(d[k], bool) or not isinstance(d[k], int) or d[k] <= 0:
            return None, f"invalid {k}"
    for k in ("completed", "failed"):
        if isinstance(d[k], bool) or not isinstance(d[k], int) or d[k] < 0:
            return None, f"invalid {k}"
    for k in ("median_ttft_ms", "p99_ttft_ms", "output_throughput"):
        if not num_ok(d[k], allow_zero=True):
            return None, f"invalid {k}"
    if d["failed"] != 0:
        return None, f"failed={d['failed']} != 0"
    if d["completed"] != d["num_prompts"]:
        return None, "completed != num_prompts"
    ttfts = d["ttfts"]
    if not isinstance(ttfts, list) or len(ttfts) != d["completed"] or not ttfts:
        return None, "ttfts incomplete or length mismatch"
    if not all(num_ok(x, allow_zero=True) for x in ttfts):
        return None, "ttfts contains invalid/negative/non-finite"
    calc_p99 = p99_ms(ttfts)
    if abs(calc_p99 - float(d["p99_ttft_ms"])) > 0.1:
        return None, f"p99 diff > 0.1ms ({calc_p99:.2f} vs {d['p99_ttft_ms']})"
    d["_calc_p99"] = calc_p99
    d["_calc_med"] = statistics.median(ttfts) * 1000.0
    d["_file"] = path
    return d, None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--max-p99-ms", type=float, default=1500.0)
    args = ap.parse_args()
    if not num_ok(args.max_p99_ms, allow_zero=False):
        print("--max-p99-ms 必须为正有限数", file=sys.stderr)
        sys.exit(2)
    rows, groups = [], {}
    for p in args.files:
        rec, err = check_one(p)
        if err:
            print(f"[剔除] {p}: {err}", file=sys.stderr)
            continue
        rows.append(rec)
        groups.setdefault((rec["model_id"], rec["num_prompts"]), []).append(rec)
    for r in sorted(rows, key=lambda x: (x["model_id"], x["num_prompts"], x["max_concurrency"])):
        ok = r["_calc_p99"] <= args.max_p99_ms
        print(f"{r['_file']} conc={r['max_concurrency']} med={r['_calc_med']:.1f}ms "
              f"p99={r['_calc_p99']:.1f}ms tps={r['output_throughput']:.1f} pass={ok}")
    for key, items in sorted(groups.items()):
        passed = [x for x in items if x["_calc_p99"] <= args.max_p99_ms]
        if passed:
            best = max(passed, key=lambda x: (x["max_concurrency"], x["output_throughput"]))
            print(f"同组 {key[0]} (n={key[1]}) 推荐最大合格并发: {best['max_concurrency']} ({best['_file']})")
        else:
            print(f"同组 {key[0]} (n={key[1]}) 无合格档位")

if __name__ == "__main__":
    main()
```

## 三份合成离线输入、算式说明与实际复验

下方 Bash 脚本会在 `./synth_verify` 下生成三份合成离线输入，用于校验脚本字段检查、差值拦截与分组选档逻辑。三份样本均采用 5 条合成 `ttfts`（仅用于验证脚本与算式，不能实际推断性能）：并发 1 与并发 4 为假设的正常递增基线，并发 8 为假设的少数请求特别慢场景，用于检验高尾延迟是否被门槛拦截。

| 档位文件 | 并发 | 完成/失败 | 中位数(ms) | 汇总P99(ms) | 吞吐(tok/s) | 样例定位 |
|---|---:|---:|---:|---:|---:|---|
| `sample_c1.json` | 1 | 5 / 0 | 120.0 | 178.4 | 42.0 | 基线达标 |
| `sample_c4.json` | 4 | 5 / 0 | 210.0 | 384.4 | 118.0 | 达标且吞吐更高 |
| `sample_c8.json` | 8 | 5 / 0 | 140.0 | 1926.4 | 135.0 | 假设少数请求特别慢超标 |

线性插值算式为 `pos = (n - 1) * 0.99`，取 `lo = floor(pos)`、`hi = ceil(pos)`，`p99_ms = (s[lo] + (s[hi] - s[lo]) * (pos - lo)) * 1000`。5 条样本时 `pos = 3.96`，在下标 3 与 4 之间插值 96%：并发 1 为 `0.14 + (0.18 - 0.14) * 0.96 = 0.1784s`（`178.4 ms`），并发 4 为 `0.25 + (0.39 - 0.25) * 0.96 = 0.3844s`（`384.4 ms`），并发 8 为 `0.16 + (2.00 - 0.16) * 0.96 = 1.9264s`（`1926.4 ms`）。脚本会严格核对字段类型、`completed == num_prompts`、`len(ttfts) == completed`、`failed == 0` 以及复算与汇总差值不超过 `0.1 ms`，任一不符即剔除并输出原因。

在 `--max-p99-ms 1500` 门槛下，并发 1 与并发 4 均满足零失败与延迟上限，并发 8 因 `1926.4 ms` 超标被排除；同组 `(model_id, num_prompts)` 内按最大合格并发选择，因此样例中仅选出并发 4。

异常验证请从初始样例分别开始，不要重新执行下方的 `cat` 建档脚本，以免覆盖修改：

- 验证失败剔除：编辑 `./synth_verify/sample_c8.json`，保持其他所有字段不变，仅将 `"failed": 0` 改为 `"failed": 1`，随后只重新运行完整命令 `python3 analyze_bench.py ./synth_verify/sample_c1.json ./synth_verify/sample_c4.json ./synth_verify/sample_c8.json --max-p99-ms 1500`。
- 还原后验证长度校验：先将 `./synth_verify/sample_c8.json` 还原为初始内容（`"failed": 0` 且 `ttfts` 为 5 项），再仅删除 `ttfts` 的最后一项 `2.00`（`completed`、`failed`、`num_prompts` 与 `p99_ttft_ms` 全部保留不变），随后只重新运行完整命令 `python3 analyze_bench.py ./synth_verify/sample_c1.json ./synth_verify/sample_c4.json ./synth_verify/sample_c8.json --max-p99-ms 1500`。

从保存到实际运行离线合成样例的完整 Bash 5 示例：

```bash
mkdir -p ./synth_verify
cat <<'EOF' > ./synth_verify/sample_c1.json
{
  "model_id": "/data/models/demo-7b",
  "num_prompts": 5,
  "max_concurrency": 1,
  "completed": 5,
  "failed": 0,
  "median_ttft_ms": 120.0,
  "p99_ttft_ms": 178.4,
  "output_throughput": 42.0,
  "ttfts": [0.10, 0.11, 0.12, 0.14, 0.18]
}
EOF
cat <<'EOF' > ./synth_verify/sample_c4.json
{
  "model_id": "/data/models/demo-7b",
  "num_prompts": 5,
  "max_concurrency": 4,
  "completed": 5,
  "failed": 0,
  "median_ttft_ms": 210.0,
  "p99_ttft_ms": 384.4,
  "output_throughput": 118.0,
  "ttfts": [0.18, 0.20, 0.21, 0.25, 0.39]
}
EOF
cat <<'EOF' > ./synth_verify/sample_c8.json
{
  "model_id": "/data/models/demo-7b",
  "num_prompts": 5,
  "max_concurrency": 8,
  "completed": 5,
  "failed": 0,
  "median_ttft_ms": 140.0,
  "p99_ttft_ms": 1926.4,
  "output_throughput": 135.0,
  "ttfts": [0.10, 0.12, 0.14, 0.16, 2.00]
}
EOF

python3 analyze_bench.py \
  ./synth_verify/sample_c1.json \
  ./synth_verify/sample_c4.json \
  ./synth_verify/sample_c8.json \
  --max-p99-ms 1500
```

带入同一批真实生成的三份 JSON 复验命令（显式指定同一目录，禁止跨批通配）：

```bash
BATCH_DIR="./bench_run_20261231_01"
python3 analyze_bench.py \
  "${BATCH_DIR}/conc_1_prompts_40.json" \
  "${BATCH_DIR}/conc_4_prompts_40.json" \
  "${BATCH_DIR}/conc_8_prompts_40.json" \
  --max-p99-ms 1500
```

## 读表、抉择、诊断、偏差与排错

按同一 `model_id` 与 `num_prompts` 比较前，必须确认硬件型号与驱动版本、前缀缓存与 KV 缓存状态、输入输出长度及停机策略一致。实际复跑多轮时，应按轮次分别统计稳定性，**不要从跨轮文件里挑最好的一轮**作为上线依据。

- 真实服务诊断与下一步：
  - 首字偏高（TTFT 升）但单步输出平稳（TPOT 低）：优先排查调度器排队、长 prompt 预填充抢占或批次合并等待；若并发升高后仅少数请求飙升，检查长尾输入与抢占日志。
  - 首字正常但 TPOT 随并发拉长：多与解码阶段显存带宽争用、KV Cache 碎片或上下文增长相关，应核对显存占用与最大并发槽位，而非盲目拉长超时。
  - 预热不足与缓存状态：首次运行或重启后若未充分预热，CUDA 图捕获与缓存冷启动会与稳态并发耦合；观察到并发与延迟同涨时，只能说明同批观测到的共变关系（相关），需做控制变量重测（如固定缓存状态或单因子调参）才能确认因果。
  - 吞吐变化后的决策：若吞吐随并发上升且 P99 仍在门槛内，可按业务交互要求评估是否继续分批试探；若吞吐平台期且 P99 恶化，回退到已测合格档位。
- 抉择与加测：离线批处理可接受较高 P99 换吞吐；交互式流式补全应守住 `failed == 0` 与 P99 门槛，只从已测档位选上限。相邻档位接近红线或样本过少时应补测中间并发与更大 `num_prompts`。
- 偏差与隐私：合成随机数据不可宣称真实性能；预热不足、前缀缓存命中、重复种子、回环网络与长短混部都会影响线上表现。`--save-detailed` 可能包含生成内容或报错信息，禁止直接发往公开工单。

| 症状 | 常见原因 | 处理 |
|---|---|---|
| 脚本报 `failed != 0` | 超时、连接中断或服务端报错 | 核对终端 A 日志与并发槽位，降档重测 |
| 脚本报 `p99 diff > 0.1ms` | 汇总与明细不一致或文件损坏 | 确认 `--save-detailed` 完整，丢弃异常文件 |
| `同组 ... 无合格档位` | 门槛过严或全部未通过 | 保持无推荐状态，调整并发或排查瓶颈 |

## 备份、恢复、升级与卸载

归档单次完整目录（如 `bench_run_20261231_01`）与 `MODEL_PATH` 版本即可恢复；升级请建新虚拟环境保留旧目录对照；卸载停止双终端进程并删除结果目录与 `.venv-vllm`。

## 核对来源与延伸阅读

- [vLLM 官方安装指南](https://docs.vllm.ai/en/latest/getting_started/installation/)
- [vLLM v0.36.0 发布记录](https://github.com/vllm-project/vllm/releases/tag/v0.36.0)
- [压测统计与结果保存源码](https://github.com/vllm-project/vllm/blob/v0.36.0/vllm/benchmarks/serve.py)
- [NumPy 百分位数的线性插值规则](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html)
- [vLLM 部署教程](vllm.md)
- [vLLM 前缀缓存对照实验](vllm-prefix-cache.md)
- [教程总目录](../教程总目录.md)
