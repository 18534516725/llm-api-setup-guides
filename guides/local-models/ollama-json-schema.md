---
title: "Ollama 结构化输出提取发票字段：空值与空串的处理办法"
description: "针对用 Ollama JSON Schema 抽取发票字段时的三类失败：返回不是合法 JSON、必填字段缺失触发校验错误、可选字段被填成空串。给出不依赖模型运行的 Pydantic 离线对照实验、区分根因的反例和还原说明。"
last_verified: 2026-12-24
---

# Ollama 结构化输出提取发票字段：空值与空串的处理办法

适用环境：本地运行的 Ollama（默认地址 `http://localhost:11434`），Python 3.9 以上，安装 `pip install ollama pydantic`。注意官方文档明确写着 Ollama 的云端当前不支持结构化输出，如果你的请求走的是云端地址，`format` 参数不会生效，这是第一类故障的常见来源，换本地服务即可区分。模型名以 `ollama.com/library` 里实际可拉取的为准，本文一律用占位名 `gpt-oss` 表示。

症状通常是三种之一：解析 `response.message.content` 时抛 JSON 解析错误；Pydantic 校验抛 `ValidationError` 并指向某个字段；校验通过但可选字段的值是空字符串 `""` 而不是 `None`，下游入库时变成脏数据。三者的根因不同，修法也不同。

最短路径：用 Pydantic 定义发票模型，把 `model_json_schema()` 传给 `chat()` 的 `format` 参数，可选字段声明为 `Optional[str]` 并给默认值 `None`，再把 temperature 设为 0。官方建议同时把 JSON Schema 以字符串形式放进提示词里，让模型对照 schema 填字段，这比只靠 `format` 参数更稳。官方文档还提醒结构化输出可以通过 OpenAI 兼容接口的 `response_format` 使用，两种入口约束结果是一样的。

先做不花一分钱算力的对照实验：下面这段程序完全不调用模型，只用 Pydantic 和几段手写的 JSON 字符串，验证"缺字段、null、空串"三种输入各自的归宿。它是完整可解析的程序，存成 `invoice_null_check.py` 后用 `python invoice_null_check.py` 运行。

```python
from typing import Optional

from pydantic import BaseModel, ValidationError, field_validator


class InvoiceLine(BaseModel):
    name: str
    qty: float
    unit_price: float


class Invoice(BaseModel):
    invoice_number: str
    seller: str
    total_amount: float
    buyer_tax_id: Optional[str] = None
    remark: Optional[str] = None
    lines: list[InvoiceLine]

    # 空串和纯空白统一归为 None，schema 本身管不到这层语义
    @field_validator("buyer_tax_id", "remark", mode="after")
    @classmethod
    def _blank_to_none(cls, v: Optional[str]) -> Optional[str]:
        if v is None or not v.strip():
            return None
        return v.strip()


# 以下样本是示例算例，用于演示校验分支，不代表任何模型的实际输出
samples = {
    "null 可选字段": '{"invoice_number": "A1", "seller": "甲公司", "total_amount": 100.0, "buyer_tax_id": null, "lines": [{"name": "键盘", "qty": 1, "unit_price": 100.0}]}',
    "缺失可选字段": '{"invoice_number": "A1", "seller": "甲公司", "total_amount": 100.0, "lines": []}',
    "空串可选字段": '{"invoice_number": "A1", "seller": "甲公司", "total_amount": 100.0, "buyer_tax_id": "", "remark": "   ", "lines": []}',
    "缺失必填字段": '{"seller": "甲公司", "total_amount": 100.0, "lines": []}',
    "字段类型错误": '{"invoice_number": "A1", "seller": "甲公司", "total_amount": "很多钱", "lines": []}',
}

for label, raw in samples.items():
    try:
        inv = Invoice.model_validate_json(raw)
        print(label, "-> 通过, buyer_tax_id =", repr(inv.buyer_tax_id), ", remark =", repr(inv.remark))
    except ValidationError as e:
        err = e.errors()[0]
        print(label, "-> ValidationError, 位置 =", err["loc"], ", 原因 =", err["msg"])
```

预期结果：前两个样本通过，`buyer_tax_id` 为 `None`；第三个样本通过，但经校验器归一后 `buyer_tax_id` 和 `remark` 都变成 `None`——这正是空串问题的解法所在；后两个样本分别抛 `ValidationError`，错误位置指向 `invoice_number` 和 `total_amount`。运行输出只打印到终端，脚本不写任何文件，做完直接删除即可，没有需要还原的状态。

这组反例就是排障时的分型依据。拿到线上报错后按下面归类：

| 现象 | 根因 | 处理 |
| --- | --- | --- |
| `JSONDecodeError` 或内容不是 JSON | 没传 `format`，或请求走了不支持结构化输出的云端 | 本地重试并带上 schema |
| `ValidationError` 指向某字段 | 该字段在 schema 里是 required 但输出缺失，或类型不符 | 改成 `Optional[...] = None`，或在提示词里给出字段填写规则 |
| 校验通过但字段是 `""` | 模型把"没有"填成了空串，schema 只管结构不管语义 | 用 `field_validator` 归一，别指望换参数解决 |

把实验里的模型类直接接到 Ollama 上，就是生产形态（此调用形态改写自官方示例，本文未实际运行）：

```python
from typing import Optional

from ollama import chat
from pydantic import BaseModel

import invoice_null_check  # 复用上面的 Invoice 定义也可，直接复制类定义更简单


class Invoice(BaseModel):
    invoice_number: str
    seller: str
    total_amount: float
    buyer_tax_id: Optional[str] = None


response = chat(
    model="gpt-oss",
    messages=[
        {
            "role": "user",
            "content": (
                "从下面文本中抽取发票字段，缺失的字段填 null，不要填空字符串。"
                "输出符合这个 JSON Schema："
                + str(Invoice.model_json_schema())
                + "\n文本：发票号码 A1，销售方甲公司，合计 100.00 元。"
            ),
        }
    ],
    format=Invoice.model_json_schema(),
    options={"temperature": 0},
)
invoice = Invoice.model_validate_json(response.message.content)
print(invoice)
```

发票这类票据抽取还有一条官方支持的路线：视觉模型同样接受 `format` 参数，官方文档给出了图片描述加 `Optional[str]` 字段的示例，把图片路径放进 `images` 即可对扫描件做同样的 schema 约束，思路与上文一致。开始之前建议先过一遍 [Ollama 本地安装与 REST API 基础](ollama.md)，确认服务在本地端口上可用再接结构化输出。更多专题见 [教程总目录](../教程总目录.md)。

本文的方法边界：离线对照实验可在任何装了 Pydantic 的环境复现；涉及模型调用的代码段只保证与官方文档的参数用法一致，未实际运行，发票抽取在不同模型上的字段齐全率、空串出现频率均未实测，也不给出任何排名结论。

最后核验日期：2026-12-24。

官方来源：

- <https://docs.ollama.com/capabilities/structured-outputs>
- <https://github.com/ollama/ollama>
