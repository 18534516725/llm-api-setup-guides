---
title: PageIndex 中文教程：无向量 RAG、本地 PDF 索引与证据验证
description: 使用 PageIndexClient 完成本地 PDF 索引和问答，区分树检索、向量 RAG、云端视觉解析及引用验证，提供成本与排错清单。
---

# PageIndex 中文教程：无向量 RAG、本地 PDF 索引与证据验证

> 最后核验：2026-11-30。适用于官方当前 `PageIndexClient` SDK 用法。
> 核对公开文档和接口示例，未上传私有 PDF，也未进行付费模型实测。

[← 返回教程总目录](../教程总目录.md)

## 1. PageIndex 与传统 RAG 的区别

传统向量 RAG 通常切分文档，再通过语义相似度寻找候选片段。PageIndex 以文档树组织内容，让模型沿章节和上下文推理查找证据。

它适合有章节结构、问题需要上下文的长 PDF。不能由此推断它在所有文档、所有预算下都比向量检索好；需要在同一测试集上比较证据命中、回答正确率、延迟和成本。

“无向量”也不等于“无模型费用”，索引加工和问答依然可能调用模型。

| 环节 | 你应该检查 |
|---|---|
| 构建树 | 章节、页码和节点摘要是否正确 |
| 检索树 | 是否走到了能回答问题的章节 |
| 生成答案 | 是否严格基于找到的原文 |
| 引用 | 页码是否与 PDF 阅读器中的位置一致 |

## 2. 选择本地还是 Cloud

官方当前 SDK 同时提供本地和云端路径，但能力不能混写：

- 本地模式：在本机索引和保存文档，适合以文本为主的 PDF。
- Cloud：索引和存储在云端，官方提供视觉理解、复杂页面处理和相应引用能力。
- Cloud API Key 与模型 API Key 是不同凭证；选择云端索引并不代表后续模型推理免费。

2026 年 11 月官方还发布了 Agent 和 Page Extract 等服务。它们不能被当作安装开源 Python 包后自动具备的能力，需分别核对对应产品文档和账户权限。

## 3. 准备隔离环境

```bash
mkdir pageindex-demo
cd pageindex-demo
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pageindex
python -m pip show pageindex
```

Windows PowerShell 的激活命令为 `.\.venv\Scripts\Activate.ps1`。如果系统策略不允许激活，可以直接使用虚拟环境内的 Python，不必降低全局安全策略。

准备一份可公开分享、页数较少、能直接选择文字的 PDF，保存为 `report.pdf`。不要先拿扫描件测试本地文本流程。

## 4. 完整的本地问答脚本

下面以 OpenAI 模型服务为例，模型 ID 从环境变量读取，不绑定某个可能过期的名称。

先在当前终端配置 `OPENAI_API_KEY`、`PAGEINDEX_INDEX_MODEL`、`PAGEINDEX_CHAT_MODEL`。请通过本机安全输入方式设置真实 Key，不将它写进脚本或 Git。

保存为 `ask_pdf.py`：

```python
import os
from pathlib import Path
from pageindex import PageIndexClient

pdf = Path("report.pdf")
if not pdf.is_file():
    raise SystemExit("请先放入 report.pdf")

for name in (
    "OPENAI_API_KEY",
    "PAGEINDEX_INDEX_MODEL",
    "PAGEINDEX_CHAT_MODEL",
):
    if not os.environ.get(name):
        raise SystemExit(f"缺少环境变量：{name}")

client = PageIndexClient(
    index=os.environ["PAGEINDEX_INDEX_MODEL"],
    chat=os.environ["PAGEINDEX_CHAT_MODEL"],
)
submitted = client.submit_document(str(pdf))
doc_id = submitted["doc_id"]
print("文档 ID：", doc_id)

answer = client.chat(
    "这份文档的主要结论是什么？请指出对应章节和页码；"
    "找不到证据时明确说明。",
    doc_id=doc_id,
)
print(answer)
```

```bash
python ask_pdf.py
```

首次脚本会执行索引，重复测试时应保留文档 ID，并按 SDK 文档复用已索引文档，不要每次提问重新上传和加工一遍。当前 README 说明本地索引默认保存在 `./.pageindex`，该目录也要按敏感数据处理。

## 5. 切换 Cloud 时改什么

配置 `PAGEINDEX_API_KEY` 后，将客户端的 `index` 改为 `"cloud"`；模型问答仍使用你选择的 `chat` 模型。按官方示例使用 `submit_document(..., wait=True)` 等待云端索引准备完成，再问答。

正式上传前，检查数据所在地、留存政策、删除接口、文档权限、预算和供应商协议。调用成功不代表允许上传公司内部文件。

官方云端示例使用 `citations="cite_with_boxes"` 返回页面证据框。不要将这个参数的云端效果承诺给所有本地文档或旧版 SDK。

## 6. 建立一个不靠主观感觉的测试集

至少准备以下问题，每题人工标注正确页码和关键证据：

1. 标题中直接可找到的事实。
2. 需要跨两章核对的限制条件。
3. 表格里容易看错单位的数字。
4. 多个年份中指定一年的数据。
5. 文档完全没有回答的问题。

评价时把“找对页”和“答对题”分开。找对页却算错数字，是生成或计算问题；没有找到证据，则先排查索引与检索。不要只记录一个总体满意度。

成本记录至少分为一次性索引、每题检索与回答、失败重试三项。同一份 PDF 的第二次查询不能代替首次索引成本。

## 7. 排错和数据安全

| 现象 | 应对 |
|---|---|
| ImportError 或参数不存在 | 用当前虚拟环境执行 `pip show pageindex`，核对 SDK 代际 |
| PDF 很多页却提取不到字 | 检查是否扫描件、加密文件或字体编码问题 |
| 401 | 区分 PageIndex Key 和模型服务 Key |
| 很久不出结果 | 查看索引任务、模型限流及文件规模，别盲目重复上传 |
| 引用页码对不上 | 区分 PDF 物理页与文档印刷页码 |
| 答案引用了错误版本 | 核对 doc_id、文件哈希和索引日期 |

索引摘要、缓存和模型请求同样可能包含原文。清理时不仅处理 PDF，还要检查本地索引目录、日志和云端保存的文档。

## 官方资料

- [PageIndex 当前 SDK 与 Local/Cloud 对照](https://github.com/VectifyAI/PageIndex)
- [官方文档](https://docs.pageindex.ai/)
- [文档与集合管理](https://pageindex.ai/docs/documents/collections)
- [Page Extract 快速开始](https://pageindex.ai/docs/extract/quick-start)

相关教程：[PDF 解析工具选型](../document-processing/pdf-parser-comparison.md) · [RAGFlow](ragflow.md) · [RAG 评测](../api-testing/ragas.md)
