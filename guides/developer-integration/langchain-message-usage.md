---
title: "LangChain 工单多轮对话 Token 用量对账与单文件 JSONL 审计"
description: "用 uv 隔离运行 Python 3.12，通过单文件脚本完成 AIMessage 白名单脱敏写入、按 call_id 全局去重、冲突剔除与离线对账。"
last_verified: 2026-12-31
---

# LangChain 工单多轮对话 Token 用量对账与单文件 JSONL 审计

客服工单系统在多轮排查时经常加载历史线程、触发超时重试或切换路由。如果直接把每条 `AIMessage` 的用量相加，重放会把同一笔调用算两遍，重试新请求又可能漏记，再加上消息序列化还原时的字段错位，月底账单很容易和实际消耗对不上。读完这篇教程，你会得到一份可直接落地的本地 JSONL 对账方案：用严格白名单从 `AIMessage` 提取两处用量计数，按 `call_id` 全局去重，遇到冲突或非法数字时剔除整个 `call_id`，并把缺测、真零和旧嵌套回填分开统计。

适用版本与边界：命令统一面向 macOS 与 Linux `bash`，Windows 请在 WSL2 中执行；隔离运行基于 `uv` 与 Python 3.12；`langchain-core` 对照实验针对 `1.9.7` 与 `1.9.8`。本方案只统计拿到结果的非流式调用，无法看到 SDK 内部重试，且限定单写者、小账本与内存聚合，不连接外部模型接口，也无法补回历史上从未落盘的调用。最后核验日期：2026-12-31。[返回教程总目录](../教程总目录.md)

> [!NOTE]
> 本文适用于任何符合对应协议的 API。还没有测试 Key 时，可查看 [教程配套 API](https://www.nexotoken.net/?ref=github)。

## 安装与环境准备

先安装 `uv` 用于隔离依赖，不改动系统 Python。官方安装说明见 [uv 安装指南](https://docs.astral.sh/uv/getting-started/installation/)。在 macOS 或 Linux `bash`（或 WSL2）中执行以下命令确认工具链、Python 3.12 与工作目录读写权限：

```bash
uv --version
uv python install 3.12
mkdir -p ~/langchain-ledger
cd ~/langchain-ledger
```

协议、认证与模型别名说明：纯离线演练不需要 API Key 或 Base URL。接入真实 OpenAI 兼容或 Anthropic 兼容接口时，凭据只放在环境变量中，审计层只接收脱敏后的模型别名，不保存正文、密钥、工具参数或原始元数据。

## 最小验证：1.9.7 与 1.9.8 字段错位

在写审计脚本前，先用隔离环境复现 `langchain-core` 在 `1.9.7` 与 `1.9.8` 下的还原差异。把下面内容保存为 `roundtrip.py`：

```python
from importlib.metadata import version
from langchain_core.messages import AIMessage, convert_to_messages

usage = {"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}
before = AIMessage(content="ok", usage_metadata=usage)
payload = before.model_dump()
assert payload["usage_metadata"] == usage
after = convert_to_messages([payload])[0]
print(version("langchain-core"))
print("field:", after.usage_metadata)
print("nested:", after.additional_kwargs.get("usage_metadata"))
```

分别运行两个版本：

```bash
uv run --isolated --no-project --python 3.12 --with "langchain-core==1.9.7" python roundtrip.py
uv run --isolated --no-project --python 3.12 --with "langchain-core==1.9.8" python roundtrip.py
```

`1.9.7` 还原后顶层 `usage_metadata` 为 `None`，计数落在 `additional_kwargs` 里的同名字典；`1.9.8` 还原后顶层恢复为 `12/5/17`，嵌套位置为 `None`。生产里如果只读其中一个位置，或者把两处直接相加，都会算错。

## 配置字段与接入原则

每行 JSONL 记录一次审计事件，字段含义如下：

* `call_id`：应用在产生事件时分配的唯一调用标识。重放历史消息复用同一个 `call_id`，重试发起的新请求分配新的 `call_id`。
* `session_id`：工单会话编号，用于按线程排查，但去重必须跨会话按 `call_id` 进行。
* `model_alias`：脱敏后的模型别名，用于按模型分组汇总。
* `event_type`：事件标签，如 `invoke`、`replay`、`retry`。
* `top` 与 `nested`：分别记录顶层 `usage_metadata` 与 `additional_kwargs.usage_metadata` 的白名单三项数字（`input_tokens`、`output_tokens`、`total_tokens`）。

接入已有应用时，在 `model.invoke` 返回 `AIMessage` 之后调用写入函数。白名单只挑这三项整数（排除 `bool` 与负数），丢弃正文和任意嵌套字典，避免敏感数据进入账本。

## 已有应用接入示例

下面是一段完整示例，说明在现有非流式 `model.invoke` 之后如何分配随机 `call_id` 并调用写入函数；重放同一条 `AIMessage` 时保留同一个 `call_id`，不传入真实会话或工单号：

```python
import uuid
from langchain_core.messages import AIMessage
from audit_demo import append_aimessage_audit


class DummyModel:
    def invoke(self, prompt: str) -> AIMessage:
        return AIMessage(
            content=prompt,
            usage_metadata={"input_tokens": 20, "output_tokens": 10, "total_tokens": 30},
        )


def run_with_audit(model: DummyModel, prompt: str, ledger_path: str = "app_ledger.jsonl") -> AIMessage:
    call_id = uuid.uuid4().hex
    msg = model.invoke(prompt)
    append_aimessage_audit(ledger_path, call_id, "anon-scope", "alias-default", "invoke", msg)
    append_aimessage_audit(ledger_path, call_id, "anon-scope", "alias-default", "replay", msg)
    return msg
```

## 单文件主实验与完整代码

将以下代码保存为 `audit_demo.py`。无参数运行时使用 `x` 模式生成 8 行合成工单账本（不覆盖已有文件）；显式传入路径时只读汇总，文件不存在直接报错退出，不会创建样例。读取阶段对每条计数做严格校验：非整数、负数、布尔值、只填部分字段或三项加和不符均视为无效并剔除整个 `call_id`；三项全空记为缺测（只计次数，不当真零）；冲突剔除整个 `call_id`；旧嵌套回填仅按最终保留的 `call_id` 统计：

```python
import json
import sys
from pathlib import Path
from langchain_core.messages import AIMessage

ALLOWED_KEYS = ("input_tokens", "output_tokens", "total_tokens")


def _pick_counts(raw):
    if not isinstance(raw, dict):
        return None
    out = {}
    for k in ALLOWED_KEYS:
        v = raw.get(k)
        if v is None:
            out[k] = None
        elif isinstance(v, bool) or not isinstance(v, int) or v < 0:
            return "invalid"
        else:
            out[k] = v
    return out


def _validate_counts(block):
    if block is None:
        return "missing", None
    if block == "invalid" or not isinstance(block, dict):
        return "invalid", None
    vals = [block.get(k) for k in ALLOWED_KEYS]
    if all(v is None for v in vals):
        return "missing", None
    if any(v is None for v in vals):
        return "invalid", None
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in vals):
        return "invalid", None
    inp, outp, tot = vals
    if inp + outp != tot:
        return "invalid", None
    return "ok", {"input_tokens": inp, "output_tokens": outp, "total_tokens": tot}


def append_aimessage_audit(ledger_path, call_id, session_id, model_alias, event_type, msg):
    top = _pick_counts(getattr(msg, "usage_metadata", None))
    kwargs = getattr(msg, "additional_kwargs", None) or {}
    nested = _pick_counts(kwargs.get("usage_metadata") if isinstance(kwargs, dict) else None)
    row = {
        "call_id": call_id,
        "session_id": session_id,
        "model_alias": model_alias,
        "event_type": event_type,
        "top": top,
        "nested": nested,
    }
    target = Path(ledger_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def seed_sample(path):
    p = Path(path)
    with open(p, "x", encoding="utf-8") as f:
        f.write("")
    m1 = AIMessage(content="reply-1", usage_metadata={"input_tokens": 100, "output_tokens": 20, "total_tokens": 120})
    append_aimessage_audit(p, "call-1", "sess-1", "alias-fast", "invoke", m1)
    append_aimessage_audit(p, "call-1", "sess-2", "alias-fast", "replay", m1)
    m2 = AIMessage(content="reply-2", usage_metadata={"input_tokens": 110, "output_tokens": 30, "total_tokens": 140})
    append_aimessage_audit(p, "call-2", "sess-1", "alias-fast", "retry", m2)
    m3 = AIMessage(content="reply-3", additional_kwargs={"usage_metadata": {"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}})
    append_aimessage_audit(p, "call-3", "sess-2", "alias-pro", "invoke", m3)
    m4 = AIMessage(content="reply-4", usage_metadata={"input_tokens": 0, "output_tokens": 0, "total_tokens": 0})
    append_aimessage_audit(p, "call-4", "sess-3", "alias-fast", "invoke", m4)
    m5 = AIMessage(content="reply-5")
    append_aimessage_audit(p, "call-5", "sess-3", "alias-fast", "invoke", m5)
    dirty_rows = [
        {
            "call_id": "call-6",
            "session_id": "sess-3",
            "model_alias": "alias-pro",
            "event_type": "invoke",
            "top": {"input_tokens": 100, "output_tokens": 20, "total_tokens": 120},
            "nested": {"input_tokens": 200, "output_tokens": 20, "total_tokens": 220},
        },
        {
            "call_id": "call-7",
            "session_id": "sess-1",
            "model_alias": "alias-pro",
            "event_type": "invoke",
            "top": "invalid",
            "nested": None,
        },
    ]
    with open(p, "a", encoding="utf-8") as f:
        for r in dirty_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def summarize(path):
    grouped = {}
    total_lines = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total_lines += 1
            r = json.loads(line)
            grouped.setdefault(r["call_id"], []).append(r)

    replays = 0
    dropped_conflict = []
    dropped_invalid = []
    retained = []

    for cid, rows in sorted(grouped.items()):
        if len(rows) > 1:
            replays += len(rows) - 1
        bad_invalid = False
        bad_conflict = False
        sigs = set()
        chosen = None
        for r in rows:
            t_state, t_val = _validate_counts(r.get("top"))
            n_state, n_val = _validate_counts(r.get("nested"))
            if t_state == "invalid" or n_state == "invalid":
                bad_invalid = True
                continue
            if t_state == "ok" and n_state == "ok":
                if t_val != n_val:
                    bad_conflict = True
                eff_state, eff_val, legacy_used = "ok", t_val, False
            elif t_state == "ok":
                eff_state, eff_val, legacy_used = "ok", t_val, False
            elif n_state == "ok":
                eff_state, eff_val, legacy_used = "ok", n_val, True
            else:
                eff_state, eff_val, legacy_used = "missing", None, False
            sigs.add((r["model_alias"], eff_state, json.dumps(eff_val, sort_keys=True)))
            chosen = (r["model_alias"], eff_state, eff_val, legacy_used)
        if bad_invalid:
            dropped_invalid.append(cid)
            continue
        if bad_conflict or len(sigs) > 1:
            dropped_conflict.append(cid)
            continue
        retained.append((cid, chosen))

    missing_ids = 0
    zero_ids = 0
    legacy_recovered_ids = 0
    models = {}
    for _, (alias, state, eff_val, legacy_used) in retained:
        if legacy_used:
            legacy_recovered_ids += 1
        m = models.setdefault(alias, {"calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0})
        m["calls"] += 1
        if state == "missing":
            missing_ids += 1
            continue
        if eff_val["input_tokens"] == 0 and eff_val["output_tokens"] == 0 and eff_val["total_tokens"] == 0:
            zero_ids += 1
        for k in ALLOWED_KEYS:
            m[k] += eff_val[k]

    print(
        json.dumps(
            {
                "total_lines": total_lines,
                "unique_call_ids": len(grouped),
                "replay_duplicates": replays,
                "dropped_conflict_ids": dropped_conflict,
                "dropped_invalid_ids": dropped_invalid,
                "missing_ids": missing_ids,
                "zero_ids": zero_ids,
                "legacy_recovered_ids": legacy_recovered_ids,
                "by_model": models,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def main():
    if len(sys.argv) == 1:
        ledger = Path("tickets_ledger.jsonl")
        seed_sample(ledger)
        summarize(ledger)
        return
    if len(sys.argv) == 2:
        ledger = Path(sys.argv[1])
        if not ledger.is_file():
            raise FileNotFoundError(f"ledger file not found: {ledger}")
        summarize(ledger)
        return
    raise SystemExit("usage: python audit_demo.py [existing_ledger.jsonl]")


if __name__ == "__main__":
    main()
```

## 运行与预期结果核对

首次无参数运行会用 `x` 模式生成 `tickets_ledger.jsonl` 并输出汇总；传入已有路径则只读汇总，若文件不存在会直接抛出 `FileNotFoundError`：

```bash
uv run --isolated --no-project --python 3.12 --with "langchain-core==1.9.8" python audit_demo.py
uv run --isolated --no-project --python 3.12 --with "langchain-core==1.9.8" python audit_demo.py tickets_ledger.jsonl
```

对照代码生成的 8 行数据，核对指标如下：

| 指标 | 数值 | 说明 |
|---|---|---|
| `total_lines` | 8 | 5 条 `AIMessage` 写入加 1 条重放加 2 条手工脏行 |
| `unique_call_ids` | 7 | `call-1` 到 `call-7` |
| `replay_duplicates` | 1 | `call-1` 跨 `sess-1` 与 `sess-2` 重复 |
| `dropped_conflict_ids` | `["call-6"]` | 顶层与嵌套计数冲突，整个 ID 剔除 |
| `dropped_invalid_ids` | `["call-7"]` | 非法标记，整个 ID 剔除 |
| `missing_ids` | 1 | `call-5` 缺测，计入调用数且按 0 累加 |
| `zero_ids` | 1 | `call-4` 真零，保留记录 |
| `legacy_recovered_ids` | 1 | `call-3` 仅嵌套有值且最终保留，回填 `12/5/17` |

分模型汇总结果：

| model_alias | calls | input_tokens | output_tokens | total_tokens |
|---|---|---|---|---|
| alias-fast | 4 | 210 | 50 | 260 |
| alias-pro | 1 | 12 | 5 | 17 |

复核时先看 `dropped_conflict_ids` 与 `dropped_invalid_ids` 是否为空或符合预期，再用 `grep` 核对对应 `call_id` 的原始行，确认没有把同 ID 的不同数值误当成重放。

## 费用、隐私与分症状排错

* 费用与能力：本地 JSONL 审计不产生额外模型费用，仅用于对账与异常定位，不替代云账单结算。
* 隐私边界：写入函数只读 `usage_metadata` 与 `additional_kwargs.usage_metadata` 中的三项数字，不落盘对话内容或密钥。
* 症状 `FileExistsError`：目标账本已存在且无参数运行触发了 `x` 模式建档。改用新文件名或显式传入已有文件做只读汇总。
* 症状 `FileNotFoundError`：显式传入的路径不存在。脚本不会自动补建样例，需核对路径拼写。
* 症状 `dropped_conflict_ids` 非空：同一 `call_id` 在不同节点或序列化前后出现了不一致的计数，需排查上游幂等键复用。
* 症状 `dropped_invalid_ids` 非空：存在非整数、负数、布尔值、缺字段或加和不符的计数，需核对上游响应与转换逻辑。
* 症状 `missing_ids` 偏高：核对模型是否确实未返回用量，或区分请求在解析前抛异常未落盘的情况。

## 备份、恢复、升级与卸载

备份时直接复制 `tickets_ledger.jsonl` 到归档目录；恢复时放回路径后再次执行只读汇总。升级只需替换 `audit_demo.py` 或调整 `--with` 中的 `langchain-core` 版本；卸载时删除 `~/langchain-ledger` 目录即可。

## 官方项目与延伸阅读

* [langchain-core 1.9.8 发布记录](https://github.com/langchain-ai/langchain/releases/tag/langchain-core%3D%3D1.9.8)
* [消息字段修复与测试](https://github.com/langchain-ai/langchain/pull/42696)
* [1.9.8 消息转换源码](https://github.com/langchain-ai/langchain/blob/langchain-core%3D%3D1.9.8/libs/core/langchain_core/messages/utils.py)
* [LangChain 接入教程](langchain.md)
* [教程总目录](../教程总目录.md)
